# 银行金融直连 · Loon

在 Loon 的插件页添加远程插件，复制下表中的一个链接即可。默认选系统 DNS，三个版本只启用一个。

| DNS | 插件地址 |
| --- | --- |
| 系统 DNS（推荐） | https://raw.githubusercontent.com/imthnio/loon-rules/main/bank/BankVPNGuard.plugin |
| 阿里云 DoH | https://raw.githubusercontent.com/imthnio/loon-rules/main/bank/BankVPNGuard-AliDNS.plugin |
| DNSPod DoH | https://raw.githubusercontent.com/imthnio/loon-rules/main/bank/BankVPNGuard-DNSPod.plugin |

在分流模式下使用。若有其他规则将这些域名发往代理，请检查规则优先级。插件仅对列出的域名指定 DNS，不更改全局 DNS。无需开启 MitM 或安装证书。

插件无法隐藏设备的 VPN 状态。[Stash 原版](https://github.com/your98k/Rule-Hub/blob/main/Stash/BankVPNGuard.stoverride)作者反馈建设银行仍能检测到 VPN。遇到此类提示时，可断开 VPN 后重新打开银行 App。

## 规则范围

- 根据 your98k 的 BankVPNGuard v1.0.0 适配，保留 138 个域名和两个 DoH 服务器的 443 端口直连规则。
- 将 [v2fly 的 category-bank-cn](https://github.com/v2fly/domain-list-community/blob/6b562c47662274fd1c274e0ff6add469d31e3d14/data/category-bank-cn) 展开后新增 85 个域名后缀。这是静态快照，不会自动跟随分类库更新。
- 223 个后缀统一直连。根域名和子域名均跳过 HTTP 代理、返回真实 IP、指定 DNS 并排除 MitM。插件不包含脚本。
- 如需补充域名，请在本地副本中参照已有域名同步修改 `[Rule]`、`[General]`、`[Host]` 和 `[MitM]`。此版本未提供原版的自定义域名输入框。
