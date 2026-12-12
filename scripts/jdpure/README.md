# JDPure Stash 维护

版本：v1.0
日期：2026-12-12（北京时间）

## 1. 文件和边界

1. `Stash/Override/JDPure.stoverride` 是唯一固定导入入口，适配版 v1.3；`Stash/Override/JDPure.md` 是安装与维护说明。
2. 本目录 `upstream.lock.json` 记录已采用的作者提交、三份来源的 SHA-256、适配版本及独立设置页哈希。作者模块编号 v19、脚本文件名 v18 和本仓库 v1.3 分别维护。
3. `build.py` 从经审核的 Surge / Loon 京东文件生成原生覆写；`settings.js` 是独立编写的 Stash 设置页，构建时内置；`test.cjs` 是虚构样本行为检查；`verify.py` 下载固定源码、核对哈希、完整重建并验证，临时来源使用后自动删除。
4. 原作者京东脚本只以固定提交的 URL 引用，不上传其脚本正文，不依赖其 main 自动更新。`settings.js` 与内置 payload 必须逐字相同。
5. 工作流只读验证，不更新、不发通知、不建 PR、不合并；定期只读检查和条件通知由 ChatGPT 任务负责。作者无关软件的更新不触发京东通知。

## 2. 验证当前发布版

准备 Python 3.10+ 与 Node.js 20+，安装本目录 requirements.txt 的固定 PyYAML 依赖，在仓库根目录运行：

```sh
python scripts/jdpure/verify.py
```

已取得锁定源码时，可避免再次下载：

```sh
python scripts/jdpure/verify.py --source-dir /path/to/pinned-source
```

工作流入口：Actions → JDPure Stash verification → Run workflow。网络失败、源哈希变化或最终重建不一致应直接失败，不能以旧日志代替本次结果。结构与模拟检查通过不代表原生 Stash 导入或手机实际功能已验证。

## 3. 收到用户更新指令后

1. 先读取锁文件、安装说明和本轮问题。默认先通知后操作；“帮我更新京东 Stash 插件，弄好后让我确认”授权准备候选，不授权直接合并。
2. 对照作者当前京东 Surge、Loon 和脚本，检查脚本路径、规则、触发器、参数、压缩 / 加密协商、设置和新依赖。作者只改 README 或其他 App 时，不盲目升级京东。
3. 使用新的不可变提交取得锁文件列明的三个来源。若作者移动脚本或改变结构，需要修改构建器及验证，不靠改锁文件跳过失败。
4. 在独立目录运行 build.py，指定 `--source-dir`、`--upstream-sha`、`--version`、`--date`、`--output-dir`。适配按两段式递增，逢 9 进位；当前 v1.3 下一次为 v1.4。构建只写指定的候选目录。
5. 将候选覆写与锁文件放入待审核分支，更新安装说明的版本、来源、差异与状态；设置页有改动时一并核对原始 JS、payload 与哈希。执行最终 verify.py，检查所有 Git 差异均属京东范围，再建立 PR。不要改淘宝、银行规则或主配置。
6. 交代真实检查结果和未验证项，由 Garry 真机试用并确认后再合并。保留固定导入 URL，合并后提醒在 Stash 更新覆写与远程资源；回退通过 Git 恢复特定京东文件，不能声称恢复服务端和 App 缓存。

## 4. 本次记录

v1.0 / 2026-12-12：为重建的 JDPure Stash v1.3 建立来源锁定、可复现构建、21 项行为检查与只读验证工作流。没有自动拉取机场订阅、测速或读取京东账户。
