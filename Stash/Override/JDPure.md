# 京东 / 京东外卖｜Stash 原生适配 v1.3

更新日期：2026-12-12（北京时间）

固定导入地址：
https://raw.githubusercontent.com/Kevkiss7758/Proxy-Rules/main/Stash/Override/JDPure.stoverride

原作者：Hey-sayiwanna。原模块 JDPure v19、原脚本文件 JDPure.v18.js。本仓库适配版本独立编号，v1.3 为按完整原作重新核对后的候选。适用 Stash 5.1.0 及以上正式版；原作者注明的 App 基线为京东 16.2.0、京东外卖 16.1.83。

当前状态：来源、完整结构与 21 项脚本行为模拟检查通过；尚未执行 Stash 原生解析器和京东真机验证，不将候选标为效果已验证的正式成品。

## 1. 安装和三个开关

1. 如果之前已从上述固定 URL 安装京东覆写，在 Stash 更新该覆写即可，无需改地址。停用其他京东覆写，避免旧版与新版同时处理。主配置继续使用原来的文件。
2. 首次使用时，将上述地址添加到 Stash 的覆写中并启用。开启改写、脚本与 MitM；安装并完全信任当前 Stash 自己的 CA 证书。本覆写不包含证书、节点或机场订阅。
3. 在远程资源中确认 JDPure 脚本下载成功；地址应含固定提交号和 `/JD/JDPure.v18.js`。原脚本仍由作者仓库提供，没有复制到本仓库。
4. 重新连接 Stash，彻底退出并重开京东。三个开关可在本覆写的参数页修改，也可进入京东「我的 → 设置 → 去广告设置」。默认保留特价、隐藏新品、隐藏钱包；其他净化按原作执行。
5. 京东内设置页保存的值优先。在该页面点「恢复默认」，会清除这一层选择，重新跟随 Stash 覆写参数；不一定恢复成作者初始值，因为你可能改过覆写参数。
6. 如果京东菜单入口暂未出现，可在 Stash 已连接且 MitM 正常时打开 https://pro.m.jd.com/jdpure/settings 。此页由本机脚本返回，不应向京东服务器取得页面；若显示真实网站的 404，应先排查脚本下载、开关和证书。
7. 作者注明，首次使用可能需要卸载重装京东才能清除消息页底部抽屉缓存；其他广告不必因此全部重装。先退出并重开检查效果，仍残留时再决定是否按作者方法处理。重装前确认能重新登录。

## 2. 保留的功能与区别

1. 承接原作对开屏、弹窗、首页营销楼层、搜索推广、消息、购物车、我的、商品详情、订单 / 支付完成、秒送与京东外卖页面的处理。底栏「逛」等原作者注明由客户端写死的项目沿用原有限制。
2. 38 条规则按原作顺序保留。`DEST-PORT` 转为 Stash 的 `DST-PORT`，规则协议判断由 `HTTPS` 转为 `TLS`，仅去掉 Surge 的 `extended-matching`。保留当前 Stash 支持的 `REJECT-NO-DROP` 与 19 条合法 `pre-matching`；协议判断不加提前匹配。
3. 两条“443 且非 TLS”限制仅针对 `api.m.jd.com`、`beta-api.m.jd.com`。保持原作对 `api-ai.jd.com` 的例外，不扩展到整个 `jd.com`。TLS 的嗅探与实际回退时机仍需在 Stash 上实测，不能保证与 Surge 完全相同。
4. 13 份 Map Local 内容完整转为原生 `http.mock`，包括原始成功 JSON、空页面和 1×1 PNG；6 条请求头删除转为 `request-del`；25 个 MitM 主机和调试域名 Host 映射保留。对这 25 个主机的 80 端口显式启用 HTTP 引擎，使原作 HTTP 匹配也能进入处理，不启用全网端口接管。
5. 两条响应触发器继续执行作者原脚本，保留正文大小上限与超时，使用 Stash 的 JSC 引擎。三个 Stash 参数通过 JSON 字符串传入，原脚本原生解析这些键。
6. 设置页单独使用本仓库编写的 Stash 脚本，内置于覆写；保留三个开关及原作 `JDPure_settings` 存储键，便于承接旧设置。保存后回读核验；恢复默认写入空字符串，符合 Stash 仅接收字符串的接口约定，避开原作传 `null` 的差异；存储失败显示失败，不虚报成功。不清理其他插件的数据。
7. 原脚本固定为提交 `73f4aac7853cc4b31261787314cfb1796629276c`。虽然 Stash 可以刷新这个资源，固定 URL 内容不会随作者 main 更新。更新后必须经过审核再改变快照，避免新脚本与旧规则混用。

## 3. 与旧 v1.2 的实际改动

1. 脚本从旧根目录 `/main/JDPure.v18.js` 改为已核对的固定提交 `/JD/JDPure.v18.js`；不再每日跟随作者 main。
2. 补回旧版缺少的两条核心网关私有协议限制；恢复 `REJECT-NO-DROP`、合法的提前拦截，按 Stash 当前原生字段处理。
3. 增加三个原生覆写参数及独立设置页，修正恢复默认的存储类型，并提供明确的保存失败反馈。
4. 13 份本地响应、6 个头部动作、25 个解密主机、原有直连业务域名与原作页面净化逻辑没有自行删减。新增的定期检查只有通知，不自动更新。
5. 不改动淘宝、银行插件、节点、机场订阅、策略组、IPv6、主配置 DNS 或证书。Host 映射仅涉及原作的 `*.jddebug.com`，各京东业务分流范围按模块本身列明。

## 4. 验证与故障反馈

1. 已核对三份源文件的 SHA-256、固定提交、完整重建、规则顺序、原始 mock 内容、参数引用、脚本触发器和解密范围。来源和适配锁定信息见 [upstream.lock.json](../../scripts/jdpure/upstream.lock.json)。
2. 21 项模拟检查覆盖设置页脚本语法、参数保存、回读、恢复默认、存储失败、旧值优先级、特价 / 新品 / 钱包开关、首页商品、开屏、商品详情局部删除、普通推荐流保留、购物车商品和金额、订单与支付字段、设置入口、H5 页面和异常响应放行。测试仅使用虚构数据，不访问京东账户。
3. 尚未验证 Stash 的原生导入、设备上的协议嗅探与回退、实际接口加密 / 压缩、页面缓存和远程脚本资源加载。模拟测试无法替代这些检查。
4. 手机验收顺序：Stash 能连接 → 远程脚本能下载 → 首页 / 搜索 / 消息 / 我的 → 三个开关保存和恢复默认 → 商品详情 / 购物车 / 订单与支付选项 → 京东外卖或秒送（使用时再测）。无需为测试实际付款。
5. 报错时提供完整错误文本；去广告效果不足时说明具体页面、App 版本和开关状态；页面卡住时说明打开路径、等待时间及是否仅发生在冷启动。不要分享 Cookie、完整请求参数、订单、地址或支付信息。
6. 回退：停用本覆写并重连。京东本地缓存、接口下发配置、设置页保存值不会因停用自动撤销；需要重置开关时应在停用前使用「恢复默认」。Git 历史保留旧 v1.2 内容，但不能据此恢复 App 服务端或缓存状态。

## 5. 后续更新

1. ChatGPT 每周检查一次，仅关注本作者的京东模块、京东脚本及相关兼容变化，不订阅腾讯视频、微博、拼多多等内容；和淘宝分别比对各自的作者与快照。
2. 作者有相关更新或发现明确失效问题时，先通知 Garry 并说明影响；无相关更新不通知。未经后续更新指令，不改文件、不生成或合并更新 PR。
3. 收到通知后直接说：“帮我更新京东 Stash 插件，弄好后让我确认。” 技术配置官读取本说明与锁文件，核对上游、适配、检查并准备待审核版本；确认后再正式替换。
4. 仓库的 [验证工作流](../../.github/workflows/jdpure-verify.yml) 只支持手动验证和相关 PR 的验证，没有定时同步、写入或自动合并权限。自动检查 / 通知任务在 ChatGPT 中维护。

## 6. 来源与维护

1. 原作者仓库：[Hey-sayiwanna/Surge-Modules](https://github.com/Hey-sayiwanna/Surge-Modules)。安装页面：https://hey-sayiwanna.github.io/Surge-Modules/ 。原作 [Surge 模块](https://github.com/Hey-sayiwanna/Surge-Modules/blob/73f4aac7853cc4b31261787314cfb1796629276c/JDPure.sgmodule)、[Loon 插件](https://github.com/Hey-sayiwanna/Surge-Modules/blob/73f4aac7853cc4b31261787314cfb1796629276c/JDPure.plugin)、[京东脚本](https://github.com/Hey-sayiwanna/Surge-Modules/blob/73f4aac7853cc4b31261787314cfb1796629276c/JD/JDPure.v18.js)。作者的非商业与使用限制见其 README，本仓库不重新发布其脚本源码，也不宣称取得作者授权或官方 Stash 支持。
2. Stash 依据：[规则类型](https://stash.wiki/rules/rule-types)、[HTTP 改写](https://stash.wiki/http-engine/rewrite)、[脚本接口](https://stash.wiki/script/syntax-and-interface)、[HTTP 脚本](https://stash.wiki/script/rewrite-requests)、[脚本资源](https://stash.wiki/script/manage-script)、[覆写参数](https://stash.wiki/configuration/override)、[Hosts](https://stash.wiki/features/hosts)、[App Store 正式版](https://apps.apple.com/us/app/stash-rule-based-proxy/id1596063349)。
3. 重建、验证与源码文件分工见 [维护说明](../../scripts/jdpure/README.md)。只维护这一份固定入口，旧内容由 Git 提交历史追溯。
4. v1.3 / 2026-12-12：从作者固定快照重建京东 Stash 适配，补齐规则与参数，独立实现 Stash 设置页，锁定原脚本，新增维护和验证工具；仅改京东相关文件。真机结果待 Garry 反馈。
