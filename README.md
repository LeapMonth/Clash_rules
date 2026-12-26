# Clash Verge Rev 分流脚本

[打开 ClashVerge.js 源码](https://raw.githubusercontent.com/LeapMonth/Clash_rules/main/ClashVerge.js) · [Shadowrocket 版](https://github.com/LeapMonth/Shadowrocket-Rules)

给已有 Clash 订阅添加直连优先的分流规则。脚本使用订阅里的节点，内置 39 份规则集，不包含代理服务器或订阅凭据。适用于 Clash Verge Rev 的**订阅扩展脚本**。不要把 JS 地址填进节点订阅框。

## 安装与更新

1. 在「订阅」中找到要使用的订阅，右键打开「编辑脚本」或「扩展脚本」。先保存原脚本副本。
2. 打开上方源码链接，复制完整内容，替换该订阅的脚本并保存。无需改动全局脚本。若客户端未刷新，重新选择订阅。
3. 使用「规则」模式。在「🚀 节点选择」里手选一个节点或地区组，再检查「🐟 漏网之鱼」是否选中 DIRECT。
4. 在「规则」中确认加载了 85 条路由规则，规则集以 LM- 开头。若应用提示脚本错误，恢复原脚本并重新选择订阅。

节点订阅正常更新。脚本是规则快照，订阅刷新不会下载新脚本。规则更新后需重新粘贴新版。卸载时恢复原脚本，若先前没有自定义脚本，可恢复为：

```js
function main(config) { return config; }
```

## 分流与边界

| 目标 | 初始策略 |
| --- | --- |
| 国内服务、局域网、未匹配请求 | 直连 |
| Apple、微软常规服务、购物、支付、银行及券商 | 各自业务组默认直连 |
| 📦 软件更新 | 默认跟随主节点，覆盖 Clash Verge 新旧镜像、GitHub 发布资源、VS Code、Chrome 和 iTerm2 |
| 🧰 开发依赖 | 默认跟随主节点，覆盖 Homebrew、GHCR、PyPI、Cargo、Rust、Go 模块和 Maven Central |
| GitLab、npm、AWS 控制台、Atlassian | 开发服务，默认直连 |
| Google、YouTube、GitHub、Telegram、海外 AI、TikTok、Meta 等 | 手动选择的主节点 |
| 微信 DNS 例外 | 国内服务 |
| 命中拦截表的其他 HTTPDNS | 拒绝 |
| UDP 3478、5349、19302–19309 | 国内目标走国内服务，其他默认拒绝。可能影响语音通话。 |

- 更新主机和开发依赖主机在通用域名表之前匹配。两组可独立切换为 DIRECT。匹配以域名为准，`pypi.org` 页面和 `ghcr.io` 的其他镜像也会跟随该组。GitHub 主站、Raw 和重定向目标按各自规则分流。
- 终端工具可能忽略 macOS 系统代理。需要时为单次命令显式指定本机代理端口，建议在连接记录中查看命中情况。脚本不会修改系统环境变量。
- 脚本替换订阅的代理组、路由规则和规则集，保留节点及节点提供器。原订阅若有依赖旧组名的链式代理、公司内网或自定义 DNS 路由，请先检查依赖。节点按名称筛选，空地区组不显示。仅通过提供器引入的节点在主组手选。
- 启用 IPv6 和 DNS IPv6 解析。实际地址选择由系统、网络和节点决定，应用设置也可能覆盖脚本。未强制修改 DNS 服务器、端口、系统代理或 TUN，未转写小火箭专属的 DNS 劫持、QUIC、Host 和旁路设置。
- 只处理进入 Mihomo 的流量。系统代理模式无法保证接管所有应用和 UDP。脚本不使用自动选速，不能保证服务商的出口 IP 固定。
- 小火箭的 FINAL、PROTOCOL 分别转为 MATCH、NETWORK。IPv6 地址段转为 IP-CIDR6。仅按域名命中的列表保留精确和后缀匹配的区别。跳过 34 条 Mihomo 不支持的 USER-AGENT 规则。

## 从源规则构建

需要 Python 3、Node.js、Git 和 Mihomo。下面从公开的固定版本重建脚本，输出只包含规则，不读取本机订阅。请在此仓库根目录执行，源码依赖放在同级目录。

```sh
git clone https://github.com/LeapMonth/Shadowrocket-Rules.git ../sr-source
git -C ../sr-source checkout fd04136fd2d7c574f8f138011052df25abce15f5
git clone --filter=blob:none --no-checkout https://github.com/blackmatrix7/ios_rule_script.git ../ios-rules
git -C ../ios-rules sparse-checkout set rule/Shadowrocket/Lan rule/Shadowrocket/BlockHttpDNS rule/Shadowrocket/China
git -C ../ios-rules checkout 0b6897dc17e0c513d25449c935a9694818e32f0c
python3 tools/build.py ../sr-source ../ios-rules
node tools/test.js /tmp/clash-rules-test.json
mihomo -t -f /tmp/clash-rules-test.json
```

测试文件使用虚构节点，Mihomo 需能读取 Country.mmdb。已在 Clash Verge Rev 2.6.0、Mihomo 1.19.35 上验证。修改路由优先级和域名时，先改源规则再构建；调整节点筛选时，修改 `tools/template.js` 后重新生成。

## 来源与许可

- [LeapMonth/Shadowrocket-Rules](https://github.com/LeapMonth/Shadowrocket-Rules/tree/fd04136) 基于 LingJingMaster 的项目，[原项目许可](LICENSES/Shadowrocket-Rules-MIT.txt)。
- 内嵌的部分规则来自 [blackmatrix7/ios_rule_script](https://github.com/blackmatrix7/ios_rule_script/tree/0b6897dc17e0c513d25449c935a9694818e32f0c/rule/Shadowrocket)，转换时调整了规则格式并移除了 User-Agent 项。含这些规则的脚本按 [GPL v2](LICENSES/blackmatrix7-GPL-2.0.txt) 分发。
- 平台域名参考 [v2fly/domain-list-community](https://github.com/v2fly/domain-list-community) 和 [Telegram 官方网段](https://core.telegram.org/resources/cidr.txt)。
- [Clash Verge Rev 扩展脚本文档](https://www.clashverge.dev/guide/extend.html) · [Mihomo 规则集文档](https://wiki.metacubex.one/config/rule-providers/)
