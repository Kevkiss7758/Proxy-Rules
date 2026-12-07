# 客户端目录导航

更新日期：2026-12-07（北京时间）

本仓库按客户端存放可公开的规则、插件与覆写。目录组织参考 [Repcz/Tool 的 X 分支](https://github.com/Repcz/Tool/tree/X)，具体内容按各客户端实际用途独立维护。此次仅参考组织方式，未复制该仓库的规则、模块、配置或自动化任务。

| 客户端 | 规则 | 插件或覆写 |
| --- | --- | --- |
| Loon | [Loon/Rules](Loon/Rules/) | [Loon/Script](Loon/Script/) |
| Stash | [Stash/Rules](Stash/Rules/) | [Stash/Override](Stash/Override/) |
| Egern | [Egern/Rules](Egern/Rules/) | [Egern/Module](Egern/Module/) |
| Shadowrocket | [Shadowrocket/Rules](Shadowrocket/Rules/) | [Shadowrocket/Module](Shadowrocket/Module/) |
| Clash Verge Rev / Mihomo（PC） | [Clash/PC/Rules](Clash/PC/Rules/) | [Clash/PC/Override](Clash/PC/Override/) |
| clash.md（Apple） | [Clash/Apple/Rules](Clash/Apple/Rules/) | [Clash/Apple/Override](Clash/Apple/Override/) |

## 当前状态

已发布 Stash 的 [京东 JDPure 覆写](Stash/Override/JDPure.stoverride)。其余专属目录为后续维护入口，目前只有说明，未声称已有可用规则或插件。Clash 的 PC 与 Apple 客户端分别维护，目录名相同不表示支持同一套脚本接口。

根目录的 Garry-Direct.list、Garry-Reject.list、Garry-Proxy.list 保持原位置和地址；已有引用继续有效。需要跨客户端共用时先检查实际格式，不按目录数量复制相同规则。

客户端主目录可按需要放置经过审核的公开主配置，如 Stash/Stash.yaml。当前尚未制作公开配置样例，因此这些文件暂未创建；不会把个人完整配置直接迁入公开仓库。

本轮保留原 README.md；目录导航集中在本文件。

## 公开范围

公开内容限通用规则、已核对来源的模块/覆写和不含私人数据的说明。个人完整配置、机场订阅或解析凭证、私人媒体入口、CA 证书及口令不进入本公开仓库。后续如需公开配置样例，应单独生成并核查脱敏副本。

## 更新方式

各客户端独立维护，只在明确需求涉及对应客户端时新增或修改。固定 raw 文件路径用于日常引用，提交记录用于追溯。远程作者更新脚本不会自动把新模块规则同步进本仓库。
