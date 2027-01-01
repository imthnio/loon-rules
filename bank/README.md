# 银行金融直连 · Loon

在 Loon 的插件页添加远程插件，复制下表中的一个链接即可。默认选系统 DNS，三个版本只启用一个。

| DNS | 插件地址 |
| --- | --- |
| 系统 DNS（推荐） | https://raw.githubusercontent.com/imthnio/loon-rules/main/bank/BankVPNGuard.plugin |
| 阿里云 DoH | https://raw.githubusercontent.com/imthnio/loon-rules/main/bank/BankVPNGuard-AliDNS.plugin |
| DNSPod DoH | https://raw.githubusercontent.com/imthnio/loon-rules/main/bank/BankVPNGuard-DNSPod.plugin |

已安装旧版时，刷新原链接即可。若已固定插件版本，请先取消固定。使用分流模式，无需开启 MitM 或安装证书。

## 使用时检查

- **流量仍走代理**。先看 Loon 请求记录中的目标和命中规则。[本地规则优先于插件规则](https://nsloon.app/docs/Rule/)，请检查是否有冲突。插件只跳过系统 HTTP 代理，不会让连接绕过 TUN。
- **记录中只有 IP**。返回真实 IP 后，部分连接可能没有可供匹配的域名。可在主配置启用「SNI 辅助规则匹配」（[配置示例](https://nsloon.app/docs/Loon/config-example/)中的 `sni-sniffing = true`）。没有可识别域名的连接仍由原有 IP 规则处理。插件不会强制修改这一全局设置。
- **银行提示使用代理**。若使用 HTTP Proxy 与 TUN 混合模式，可尝试将代理模式改为仅 TUN。此选项影响全部应用。插件无法隐藏系统 VPN 状态，[Stash 原作者](https://github.com/your98k/Rule-Hub/blob/main/Stash/BankVPNGuard.stoverride)也标注了建设银行的限制。若仍有提示，请断开 VPN 后重新打开银行 App。
- **切换网络后解析失败**。先确认只启用一个版本，再试另一种 DNS。系统版不添加公共 DNS 服务器的直连规则。阿里云版只为 `223.6.6.6` 的 443 端口添加直连规则，DNSPod 版按[官方说明](https://cloud.tencent.com/document/product/302/110786)使用 `doh.pub`，只为该域名的 443 端口添加直连规则。这些规则也可能命中其他应用到同一地址的连接。

## 规则范围

保留 your98k 的 BankVPNGuard v1.0.0 所列 138 个域名，合并 [v2fly 银行分类快照](https://github.com/v2fly/domain-list-community/blob/6b562c47662274fd1c274e0ff6add469d31e3d14/data/category-bank-cn)中的 85 个补充后缀。快照不会随分类库自动更新。

另补充以下 5 个后缀，共 228 个。每个后缀的根域名和子域名均设置直连、跳过 HTTP 代理、真实 IP、分域 DNS 和 MitM 排除。插件不含脚本。

| 场景 | 新增后缀 |
| --- | --- |
| 苏宁银行旧站跳转至[苏商银行](https://www.smb956101.com/) | `smb956101.com` |
| 国泰君安旧站跳转至[国泰海通](https://www.gtht.com/) | `gtht.com` |
| [招商证券](https://www.cmschina.com/)从 .com.cn 跳转至 .com | `cmschina.com` |
| [微信支付商户平台](https://pay.weixin.qq.com/)及[主备接口](https://pay.wechatpay.cn/doc/v3/merchant/4012791856) | `mch.weixin.qq.com`、`pay.weixin.qq.com` |

如需补充域名，可在本地副本中同步修改 `[Rule]`、`[General]`、`[Host]` 和 `[MitM]`。此版本未提供原版的自定义域名输入框。

在仓库根目录运行 `python3 tests/test_bank.py` 可离线检查域名覆盖、DNS 规则范围及三个版本的配置一致性。
