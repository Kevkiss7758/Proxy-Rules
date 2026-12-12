# Stash｜Override

说明版本：v1.1
更新日期：2026-12-12（北京时间）

Stash 原生 YAML 覆写（.stoverride）。HTTPS 改写需要实际启用的 MitM 证书；公开文件不携带证书。

## 已有覆写

- [Taobao.stoverride](Taobao.stoverride)：淘宝去广告，适配修正版 v1.1；[安装与维护说明](Taobao.md)。
- [淘宝原始下载地址](https://raw.githubusercontent.com/Kevkiss7758/Proxy-Rules/main/Stash/Override/Taobao.stoverride)。
- [安装淘宝到 Stash](https://link.stash.ws/install-override/raw.githubusercontent.com/Kevkiss7758/Proxy-Rules/main/Stash/Override/Taobao.stoverride)。

- [JDPure.stoverride](JDPure.stoverride)：京东去广告与界面精简，适配修正版 v1.4；[安装与维护说明](JDPure.md)。
- [原始下载地址](https://raw.githubusercontent.com/Kevkiss7758/Proxy-Rules/main/Stash/Override/JDPure.stoverride)。
- [安装到 Stash](https://link.stash.ws/install-override/raw.githubusercontent.com/Kevkiss7758/Proxy-Rules/main/Stash/Override/JDPure.stoverride)。

安装入口为 Stash「覆写 → 从 URL 安装」。继续使用已有主配置；本文件不作为主配置导入。京东上游净化脚本从原作者的固定提交地址读取；设置页由 Stash 适配实现。适配差异、检查与真机待验证项见 [JDPure.md](JDPure.md)。

## 维护约定

按客户端和功能分别维护，保留原作者及来源；发布前核对完整文件、远程依赖和所有差异。导入、脚本执行和实际功能分别验证，不把格式检查当作真机测试。

目录已建立不代表其中所有客户端能力已经适配。后续按实际需求逐项加入内容；完整个人配置另行保存在私人位置。

淘宝和京东统一每周一北京时间 12:00 检查，有相关变化才通知；收到更新指令后再操作。2026-12-12 按 Garry 明确要求直接发布本轮修正版供手机试用，设备效果仍待反馈。
