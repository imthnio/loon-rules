// 在仓库根目录执行 swift tests/GoogleCN.swift，可附加待测插件路径。
import Foundation

let file = CommandLine.arguments.dropFirst().first ?? "goog/GoogleCN.plugin"
let plugin = try String(contentsOfFile: file, encoding: .utf8)
var section = ""
var hosts = Set<String>()
var rules: [(NSRegularExpression, String)] = []
for raw in plugin.components(separatedBy: .newlines) {
    let line = raw.trimmingCharacters(in: .whitespaces)
    if line.isEmpty || line.hasPrefix("#") { continue }
    if line.hasPrefix("[") { section = line.lowercased(); continue }
    if section == "[mitm]", line.hasPrefix("hostname = ") {
        hosts.formUnion(line.dropFirst("hostname = ".count).split(separator: ",").map {
            $0.trimmingCharacters(in: .whitespaces)
        })
    } else if section == "[rewrite]" {
        let parts = line.split(separator: " ").map(String.init)
        precondition(parts.count == 3 && parts[1] == "307", line)
        rules.append((try NSRegularExpression(pattern: parts[0]), parts[2]))
    } else {
        fatalError("意外配置 \(line)")
    }
}

var checks = 0, failures = 0
func check(_ url: String, _ expected: String? = nil) {
    let range = NSRange(url.startIndex..., in: url)
    let results = rules.compactMap { regex, target -> String? in
        guard regex.firstMatch(in: url, range: range) != nil else { return nil }
        return regex.stringByReplacingMatches(in: url, range: range, withTemplate: target)
    }
    checks += 1
    if results != (expected.map { [$0] } ?? []) {
        failures += 1
        print("FAIL \(url) → \(results), 预期 \(expected ?? "不跳转")")
    }
}

let home = ["google.cn", "www.google.cn", "g.cn", "www.g.cn"]
let maps = ["maps.google.cn", "ditu.google.cn"]
let sources = home + maps + ["translate.google.cn"]
precondition(hosts == Set(sources), "MitM 范围不符")
for (scheme, port) in [("http://", ":80"), ("https://", ":443")] {
    for host in sources {
        let isMap = maps.contains(host)
        let origin = home.contains(host) ? "https://www.google.com" :
            (isMap ? "https://maps.google.com" : "https://translate.google.com")
        for authority in [host, host.uppercased(), host + port] {
            let base = scheme + authority
            for suffix in ["", "/", "?q=a%2Bb", "/?q=%E4%B8%8A%E6%B5%B7&hl=zh-CN"] {
                let url = isMap ? "https://www.google.com/maps" + String(suffix.drop(while: { $0 == "/" })) : origin + suffix
                check(base + suffix, url)
                check(url)
            }
            for path in ["/search?q=a%2Fb&x=1&x=2", "/maps/place/Shanghai", "/maps/api/js?v=3", "/generate_204_extra", "/translate?sl=en&tl=zh-CN&text=hello%20world"] {
                check(base + path, origin + path)
                check(origin + path)
            }
            check(base + "/generate_204")
            check(base + "/generate_204?test=1")
        }
        for tail in [".example.org/", "@example.org/", ":8080/", ":4430/", scheme == "http://" ? ":443/" : ":80/"] {
            check(scheme + host + tail)
        }
    }
    for other in ["notgoogle.cn", "mail.google.cn", "maps.g.cn", "google.cn.evil.org", "example.org/google.cn", "example.org/?next=https://g.cn"] {
        check(scheme + other)
    }
}
print("\(rules.count) 条复写，\(hosts.count) 个 MitM 域名，\(checks) 项检查，失败 \(failures) 项")
exit(failures == 0 ? 0 : 1)
