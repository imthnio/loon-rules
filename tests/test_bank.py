"""在仓库根目录运行 python3 tests/test_bank.py，也可设置 BANK_DIR 检查下载副本。"""
import os
import unittest
from pathlib import Path

BANK = Path(os.environ.get("BANK_DIR", Path(__file__).resolve().parents[1] / "bank"))
VARIANTS = {"": None, "-AliDNS": "223.6.6.6", "-DNSPod": "doh.pub"}


def sections(path):
    result = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("["):
            current = result.setdefault(line, [])
        else:
            current.append(line)
    return result


class BankVPNGuard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = {v: sections(BANK / f"BankVPNGuard{v}.plugin") for v in VARIANTS}

    def test_destinations(self):
        # 官网跳转前后、支付主备接口、深层子域名均应保留相同分流。
        hosts = """
            www.suningbank.com www.smb956101.com eibs.smb956101.com
            www.gtja.com www.gtht.com www.cmschina.com.cn www.cmschina.com
            mch.weixin.qq.com pay.weixin.qq.com api.mch.weixin.qq.com api2.mch.weixin.qq.com
            wx.tenpay.com mybank.icbc.com.cn m.abchina.com.cn wap.boc.cn
            m.ccb.com creditcard.bankcomm.com pbank.psbc.com alipay.com
        """.split()
        outside = "weixin.qq.com mp.weixin.qq.com mail.qq.com notccb.com ccb.com.example.org bochk.com".split()
        for variant, cfg in self.files.items():
            suffixes = [s.split(",")[1] for s in cfg["[Rule]"] if s.startswith("DOMAIN-SUFFIX,")]
            def matches(host):
                return any(host == s or host.endswith("." + s) for s in suffixes)
            with self.subTest(variant=variant):
                self.assertEqual([h for h in hosts if not matches(h)], [])
                self.assertEqual([h for h in outside if matches(h)], [])

    def test_resolver_scope(self):
        for variant, cfg in self.files.items():
            wanted = {
                "": [],
                "-AliDNS": ["AND,((DEST-PORT,443),(IP-CIDR,223.6.6.6/32,no-resolve)),DIRECT"],
                "-DNSPod": ["AND,((DOMAIN,doh.pub),(DEST-PORT,443)),DIRECT"],
            }[variant]
            with self.subTest(variant=variant):
                self.assertEqual([s for s in cfg["[Rule]"] if not s.startswith("DOMAIN-SUFFIX,")], wanted)

    def test_config_consistency(self):
        expected = None
        for variant, cfg in self.files.items():
            with self.subTest(variant=variant):
                self.assertEqual(set(cfg), {"[General]", "[Rule]", "[Host]", "[MitM]"})
                rules = [s for s in cfg["[Rule]"] if s.startswith("DOMAIN-SUFFIX,")]
                for rule in rules:
                    self.assertRegex(rule, r"^DOMAIN-SUFFIX,[a-z0-9.-]+,DIRECT$")
                domains = {s.split(",")[1] for s in rules}
                self.assertEqual(len(domains), len(rules))
                self.assertGreaterEqual(len(domains), 228)
                if expected is None:
                    expected = domains
                self.assertEqual(domains, expected)
                patterns = domains | {"*." + d for d in domains}
                server = VARIANTS[variant]
                dns = f"https://{server}/dns-query" if server else "system"
                self.assertCountEqual(cfg["[Host]"], [f"{h} = server:{dns}" for h in patterns])
                for section, keys in [("[General]", ["real-ip", "skip-proxy"]), ("[MitM]", ["hostname"])]:
                    fields = [s.split(" = ", 1) for s in cfg[section]]
                    self.assertCountEqual([k for k, v in fields], keys)
                    for key, value in fields:
                        prefix = "-" if key == "hostname" else ""
                        self.assertCountEqual(value.split(","), [prefix + h for h in patterns])


if __name__ == "__main__":
    unittest.main()
