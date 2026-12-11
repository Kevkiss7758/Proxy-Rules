# 银行金融防 VPN 检测｜Loon

版本：v1.0
更新日期：2026-12-12（北京时间）
文件：[BankVPNGuard.plugin](BankVPNGuard.plugin)
状态：已完成来源核对与静态检查；待 Loon 真机导入及银行 App 验证。

## 1. 安装与使用

1. 在 Loon 的插件页面添加以下 URL，保存并启用。所有规则固定 DIRECT，无需选择代理节点或策略组。
   https://raw.githubusercontent.com/Kevkiss7758/Proxy-Rules/main/Loon/Script/BankVPNGuard.plugin
2. 将 Loon 的代理接管方式设为 TUN Only（仅 TUN），并使用分流模式。可通过[切换 TUN Only](https://www.nsloon.com/openloon/proxymode=tun)打开 Loon 执行切换；此设置会影响整个 Loon，插件无法自动切换。
3. 将本插件排在可能冲突的其他插件前面。Loon 的本地规则优先于插件，插件优先于订阅规则；插件不能强行覆盖主配置中冲突的本地规则。
4. 重新连接 Loon，彻底退出银行 App 后重新打开，使连接与 DNS 缓存重新建立。安装本插件不需要新建或安装 MitM 证书。
5. 在 Loon 请求记录中检查实际银行域名、命中规则与 DIRECT；确认没有对相应银行连接做 MitM。Wi-Fi 和蜂窝分别验证，先测试打开、登录和查询即可。
6. 停用插件并重新连接 Loon，可撤销此插件的规则、Host 映射与排除项。TUN Only 是手动设置，停用插件不会自动恢复此前接管方式。

## 2. 转换范围与差异

1. 原作的 138 个显式金融域名完整保留；覆盖银行、支付、清算、金融认证、证券及基金。直连分流使用 DOMAIN-SUFFIX；real-ip 和 Host 同时覆盖根域名与全部子域名。
2. 分域 DNS 使用 Host 的 server:system，仅这些域名使用系统 DNS，其余域名沿用主配置。未向全局 DNS 列表追加服务器。
3. 原作 138 个显式域名的全端口 MitM 排除，改用 Loon 原生负向 hostname，分别排除根域名和子域名。没有照搬 Stash 的 :* 端口写法；排除范围未扩大到分类补充域名。
4. 原作的 category-bank-cn 使用 v2fly 数据静态展开，递归解析 include 并保留 @-!cn 排除语义；得到 140 个后缀，与显式名单按字符串去重后补充 82 个，总计 220 个。补充项用于直连、真实 IP 与分域 DNS。
5. 分类数据固定在 af726614e140010acaafbc8f2c26899ba048de1e。这与原作依赖 Stash 实际安装的 GeoSite 数据不同，数据库版本不同可能导致覆盖差异；本插件不会自动跟随上游分类更新，需另行核验后维护。
6. 两条国内 DoH 端点的 443 直连辅助规则保留，DST-PORT 改为 Loon 的 DEST-PORT；只作用于 223.6.6.6 和 1.12.12.12 的 443 连接，不改变其他目的地址。
7. Stash 的 bank_dns 和 custom_domain 参数界面未迁移。Loon 官方参数文档没有提供这些 DNS、Host、Rule、Mitm 字段的同等通用变量绑定方式，本版使用可核验的静态原生语法；未保留无实际用途的 example.invalid 占位域名。
8. 没有加入脚本、响应改写、银行数据上传、测速、机场订阅更新、全局 DNS 替换或 TUN 绕过路由。远程图标只用于插件展示，规则、Host 和排除项均内置。

## 3. 需要调整时

1. 默认先使用系统 DNS。如果特定网络下金融域名解析失败，可维护独立副本，将 Host 区域内的 server:system 统一替换为 server:https://223.6.6.6/dns-query 或 server:https://1.12.12.12/dns-query，二选一；两条端点直连辅助规则已内置。不要据此修改整个主配置的 DNS，也不要叠加多个本插件副本。
2. 补充银行域名时，应使用从实际请求确认的根域名，并同步增加 DOMAIN-SUFFIX 直连、根域名及通配子域名 real-ip、两条 Host 映射和两条负向 MitM hostname。仅增加直连规则无法同时完成其余层的处理。
3. 如需上面任一调整，可按实际网络与域名发布后续修订；远程更新插件可能覆盖直接在 App 中编辑的内容。
4. 原作报告：工商银行、农业银行、招商银行、云闪付在其 Stash 环境通过，中国建设银行仍会报警。这些反馈不构成 Loon 实测结果。若 App 检查本机 VPN/utun 环境，以上域名措施仍可能无效。
5. 若银行 App 仍明确要求关闭 VPN，可在使用该 App 时断开 Loon；保持 DIRECT、真实 IP 和免 MitM，无法保证隐藏 VPN 网卡本身。

## 4. 验证范围

1. 核对原作的全部显式分流、Fake-IP 放行、分域 DNS、MitM 排除，以及两个 DNS 端点规则；分类 include、标签过滤和去重按固定快照检查。
2. 对最终文件检查段名、规则策略、域名格式、各层集合一致性、负向 MitM 范围、重复项与私人内容，检查没有残留 Stash 变量或不支持的 GEOSITE 规则。
3. 与仓库基线比较，本次只新增本插件和本说明，不修改既有规则、插件、目录说明或个人主配置。
4. 尚未执行 Loon 原生解析器导入、真机 DNS/连接/MitM 或银行 App 检测验证；静态检查不等于这些检查已通过。

## 5. 来源与维护

1. 原作者：[your98k/Rule-Hub](https://github.com/your98k/Rule-Hub)。
2. 原作版本：BankVPNGuard.stoverride v1.0.0，日期 2026-12-10；[固定源码](https://github.com/your98k/Rule-Hub/blob/abbd116440f85abce12e93a4eecfd370ef686173/Stash/BankVPNGuard.stoverride)。保留原作者署名及“仅供学习研究与个人自用，请勿商用”的使用说明。
3. 分类：[v2fly/domain-list-community 的固定 category-bank-cn](https://github.com/v2fly/domain-list-community/blob/af726614e140010acaafbc8f2c26899ba048de1e/data/category-bank-cn)。相关 MIT 许可全文保留在插件末尾注释中。
4. Loon 官方依据：[插件](https://nsloon.app/docs/Plugin/)、[真实 IP 等通用设置](https://nsloon.app/docs/General/)、[DNS 映射](https://nsloon.app/docs/DNS/hostmap)、[MitM](https://nsloon.app/docs/MitM/)、[规则优先级](https://nsloon.app/docs/Rule/)、[逻辑规则](https://nsloon.app/docs/Rule/logic_rule)、[TUN Only 与导入链接](https://nsloon.app/docs/Scheme/)。
5. v1.0 / 2026-12-12：首次 Loon 适配，保留四层网络处理；明确参数界面、GeoSite 数据更新和接管模式的转换差异，真机效果待验证。
