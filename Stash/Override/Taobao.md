# 淘宝去广告｜Stash 原生适配候选 v1.0

更新日期：2026-12-12（北京时间）
文件：[Taobao.stoverride](Taobao.stoverride)

固定导入地址：https://raw.githubusercontent.com/Kevkiss7758/Proxy-Rules/main/Stash/Override/Taobao.stoverride
状态：静态与脚本模拟检查通过；Stash 原生解析器、淘宝真机效果和性能待验证。
目标：苹果商店 Stash 5.1.0 及以上正式版。淘宝兼容范围以作者介绍的 V10.70.0 为参考，当前商店新版及服务端下发差异需实际验证。

## 1. 先解决截图中的问题

截图明确报错 invalid protocol: HTTPS。来源选择 Surge 模块、目标选择 Stash 覆写是正确的；转换结果残留了 Stash 当前规则不接受的协议名称。

本版将规则中的 PROTOCOL,HTTPS 改为 PROTOCOL,TLS，同时将 DEST-PORT 改为 DST-PORT。修改仅作用于规则字段，没有把 URL 中的 https 协议替换掉。

去广告规则涉及 QUIC 与私有协议回退，协议拒绝使用 Stash 5.1.0 正式版已提供的 REJECT-NO-DROP，以避免普通 REJECT 在高频重试时升级为静默丢弃。是否能消除淘宝约 14–16 秒的等待，尚无真机数据，不作保证。

## 2. 安装

1. 先停用 Script Hub 转换出来的旧淘宝覆写，以及其他重复处理淘宝的覆写，避免两份规则和脚本叠加。其他业务覆写保持原状。
2. 将本 .stoverride 文件下载到 iPhone，再通过 Stash 的覆写页面导入本地文件并启用。本文件不是主配置，不替换 Stash2.4-MagicRule。
3. 确认 Stash 的改写、脚本及 MitM 开关已开启，并确认 Stash 自己的 CA 证书已安装且在系统中完全信任。Loon 的证书不代替 Stash 证书；本文件不包含私人 CA。
4. 在本覆写的参数页面调整 19 个隐藏开关；默认全部开启。额外的“记录适配诊断日志”默认关闭。
5. 重新连接 Stash。在淘宝内清理缓存后彻底退出并重开，按作者说明处理原有页面缓存，不需要卸载 App。
6. 先查看首页、搜索、我的、消息、购物车及商品详情，再测试等待约 30 秒后重新打开商详、订单等页面的速度。确认下单页的金额、商品、地址与支付选项正常后再使用；无需为验证而实际下单。
7. 若启动仍报错，保留完整错误截图；若能启动但效果不足，开启本覆写的诊断日志，复现一个具体页面后查看对应脚本是否执行。日志只记录阶段及正文是否改变，不打印请求参数或正文。
8. 回退时停用本覆写并重连，必要时清理淘宝缓存后重开。HTTP 解析、协议拒绝和页面响应处理随本覆写停用撤销；不改动原主配置文件。

## 3. 功能与实现

1. 承接完整版的开屏、弹窗、首页金刚区、顶栏频道、信息流、搜索热词、我的页面、消息 AI 助手、购物车推荐、商详浮条、确认订单搭售、闪购和菜鸟等处理逻辑。实际表现以接口是否被命中、响应数据结构及 App 展示为准。
2. 以作者 Surge 版为功能依据，并采用同一仓库 Loon 版的网关正则、6 条备用网关规则及 19 项完整参数。Surge 元信息漏列的奢品、潮玩开关也可在 Stash 参数页调整。
3. 15 条静态空 JSON 响应改为 Stash 原生 http.mock；10 个请求头操作改为 header-rewrite，保留 gzip 与移除字典压缩头的处理。
4. 三份原始 JavaScript 的函数体逐字保留，分别嵌入独立函数作用域。统一入口将主处理脚本与全球版补充按 main → global 的顺序处理同一正文，视频角标单独分派，最终只调用一次 Stash 的 $done。无需依赖 Stash 对多条重叠脚本的执行次序。
5. 请求体拦截保留非首页推荐流的空响应，普通首页请求不拦截；脚本使用 require-body: true、binary-mode: false，保留原作对 JSON、SSE 及 Base64 的各自处理能力，没有自行增加新的解码层。
6. 覆写内置脚本，约 92 KB，导入后无需另外安装 JavaScript，也不会被上游脚本自动更新覆盖。后续维护应重新核对来源和所有差异。内置复杂脚本会增加配置解析工作量；本候选优先便于独立导入与复现，尚未实测设备启动耗时。
7. 没有改动节点、机场订阅、策略组、DNS、IPv6、TUN 接管方式或主配置中的证书。
8. 为承接原作同时匹配域名与裸 IP 的 AMDC HTTP 地址，追加 force-http-engine 的 *:80。此项会让 80 端口 TCP 请求进入 HTTP 引擎，现有 HTTP 改写也可能随之命中；本覆写自身只拒绝匹配原作 AMDC 条件的请求。HTTPS 只对列明的 8 个淘宝/闪购/弹窗及备用网关地址添加 MitM。
9. 相比 Loon 源文件的 *.gds.alibabadns.com，MitM 范围收窄为其规则明确列出的 3 个备用网关，不解密其他使用该公共后缀的服务。若淘宝实际使用了其他后缀网关，应根据连接证据补充。
10. 本次在 GitHub 新增独立候选覆写与说明，不修改现有主配置、已安装覆写、其他规则或银行插件。

## 4. 检查结果与边界

1. YAML 解析、21 条分流规则的完整转换比较、15 条 mock、10 个头部动作、8 个解密域名、20 项参数引用、脚本引用与内置源码一致性检查通过。
2. 18 项 Node.js 模拟测试通过：正则编译、普通及备用网关覆盖、首页商品保留、参数关闭恢复、领券中心开关、购物车结算和商品保留、商详浮条、下单商品/地址/支付字段保留、消息 AI 助手、推荐流请求拦截、首页请求放行、视频角标、双阶段响应处理、Base64 补充清理、SSE trailer 字节数、闪购、异常响应放行及请求阶段与原脚本的一致性。
3. 模拟样本由结构化假数据构造，未使用个人账户、订单或支付信息；这些检查不等于真实淘宝全页面已验证。
4. 未运行 Stash 原生解析器，未实际抓取淘宝网络流量，未验证银行插件共存、网页功能与交易页冷建连性能。遇到新错误应保留错误内容定位，不通过随意删除功能来掩盖报错。
5. 作者提到的“导购流版”不在本次给定链接及仓库文件清单中。本候选采用完整版，没有自行删减交易页面功能，也没有把自行删减版本标为作者导购流版。

## 5. 来源与追溯

原作者：杏九 / xingjiu29。
固定源码快照：e05a30779bbbdeba50520417ee3636e797f31d64。

- [Surge 完整模块](https://github.com/xingjiu29/Taobao/blob/e05a30779bbbdeba50520417ee3636e797f31d64/Taobao.sgmodule)
- [Loon 插件及补充项](https://github.com/xingjiu29/Taobao/blob/e05a30779bbbdeba50520417ee3636e797f31d64/Taobao.plugin)
- [主脚本](https://github.com/xingjiu29/Taobao/blob/e05a30779bbbdeba50520417ee3636e797f31d64/Taobao.js)
- [角标脚本](https://github.com/xingjiu29/Taobao/blob/e05a30779bbbdeba50520417ee3636e797f31d64/TaobaoBadge.js)
- [全球版补充脚本](https://github.com/xingjiu29/Taobao/blob/e05a30779bbbdeba50520417ee3636e797f31d64/TaobaoGlobal.js)
- [Stash 规则类型](https://stash.wiki/rules/rule-types)
- [Stash HTTP 改写](https://stash.wiki/http-engine/rewrite)
- [Stash 脚本接口](https://stash.wiki/script/rewrite-requests)
- [Stash 内置脚本管理](https://stash.wiki/script/manage-script)
- [Stash 覆写参数](https://stash.wiki/configuration/override)
- [Stash 苹果商店正式版与版本记录](https://apps.apple.com/us/app/stash-rule-based-proxy/id1596063349)

维护记录：v1.0 / 2026-12-12，首次适配候选；已核对上述完整原作及最终文件，原个人配置与仓库既有文件未改变。


## 6. 原作者更新与本仓库的关系

1. 原作者入口：https://github.com/xingjiu29/Taobao 。本适配采用固定源码快照，并完整内置脚本；作者更新不会直接覆盖当前正在使用的版本。
2. Stash 中订阅上面的固定导入地址，只会更新本仓库已发布的文件。原作者更新与本仓库更新是两步不同操作。
3. 后续同步应读取作者最新模块及三份脚本，保留 Stash 的 TLS、DST-PORT、REJECT-NO-DROP、参数传递和单入口处理方式，重新生成后执行结构比较与模拟测试；再经真机验证决定是否替换。
4. 不应直接把 script-providers 指向作者 Taobao.js。它会覆盖当前用于衔接多个阶段的统一入口，不能作为本适配的自动更新方式。
5. 恢复时可通过 Git 提交记录取回之前的覆写内容；这不能恢复淘宝服务端下发和 App 版本变化。


## 7. 已配置的上游联动

维护说明修订：v1.2 / 2026-12-12；覆写仍为 v1.0，内容未改。

ChatGPT 每周一北京时间中午 12:00 检查一次原作者的两份模块与三份脚本，从 2026-12-14 开始。有相关源码变化时通知 Garry，说明改动、影响与建议；无相关更新不通知。通知任务在 ChatGPT 中维护，仓库工作流不承担定时通知。

收到通知后发送：**“更新淘宝 Stash 插件，检查后生成 PR，先别合并。”** 技术配置官再核对上游差异、转换、检查并提交待审核 PR；收到后续明确合并指令才合并。未收到更新指令时，只检查并通知，不生成候选、不创建 PR、不修改已发布内容。

GitHub 每日定时触发已取消，工作流只保留手动运行与相关 PR 的只读验证。当前不启用 Actions 创建及批准 PR 的仓库权限；以后需要生成 PR 时可人工提交候选分支与 PR，按当时可用权限处理。

审核合并后，在 Stash 更新这个固定覆写地址即可获得新版，不需要换订阅地址。结构与模拟检查通过仍需核实实际页面效果。

维护脚本与源码锁定信息见 [scripts/taobao](../../scripts/taobao/README.md)，工作流见 [.github/workflows/taobao-upstream.yml](../../.github/workflows/taobao-upstream.yml)。
