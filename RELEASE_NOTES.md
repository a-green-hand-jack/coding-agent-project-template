# Release notes

## v0.1.49 — 多会话协同、虚拟环境探测、Inode 巡检与宏观写作规程

### 版本变化

- **共享脚本自动探测仓库根 `.venv`（#220）**：`check-development.sh`、`diagnose-environment.sh`、`migrate-assets.sh`、`probe-credentials.sh` 与 `upgrade-template.sh` 统一按 `AGENTS_PYTHON` → `.project/venv/bin/python3` → `.venv/bin/python3` → `PATH` 上 `python3` 的顺序选择解释器；同步更新 `diagnose-environment.sh` 缺失依赖提示与 `DEV.md`、`README.md`。
- **文件系统 Inode 与本地小文件总数巡检（#222）**：`inspect-state.sh` 新增 `## filesystem` 段，以 POSIX 兼容方式报告仓库根（及不同挂载点上的 `.project`）的字节与 Inode 占用（`df -Ph` / `df -Pi`），并在 `## project state` 中用不跟随外部软链接、不跨设备的 `find -P .project -xdev -type f` 统计本地目录树总文件数，保持退出码契约（`0` / `3`）不变；`asset-lifecycle` 补充迁移与落盘前兼顾字节余量与 Inode 余量、避免海量散文件耗尽 Inode 的指引。
- **多会话协同与并行 PR 集成规程（#216、#221）**：
  - `project-memory-governance` 新增客户端私有记忆收割检查点（里程碑收尾、发版或换班前归并至 `.agents/`，不自动扫描或删除外部目录）；
  - `issue-workflow` 新增主协调者换班协议（`Coordinator handoff`）、复用既有 worktree 连续承接关联 Issue 的分支规程（区分前序 PR 已合并与 stacked PR），以及 `Merge` 阶段目标分支已前进但零文本冲突时的语义耦合检查与按需试合并重跑 `<LOCAL_CHECK>`；
  - `agent-communication` 明确跨会话 **No-FYI** 准则，以及承担消息接收职责的协调会话向维护者提问须用纯文本选项与推荐项、禁用使 pane 进入 `blocked` 状态的交互式弹窗工具。
- **共享宿主机与慢速存储长任务监督（#217）**：`long-running-supervision` 补充自检后台任务在客户端周期性空闲强制唤醒时的最小占位静默处置、两级无污染门禁（`/proc/pressure/io` 为 `0–100` 阻塞百分比、等待循环禁高频建删容器、挂起容器 I/O 用 `docker pause` 而非 `SIGSTOP`），以及慢盘按批复用单容器与 `tmpfs` 批处理注意事项（重置 `01777` 权限、流式 tar 排空尾部零块、`finally` 单次恢复属主、CPU 亲和性与并发上限）。
- **目录删除/迁移残留清理与离线占位凭据哨兵（#218、#223）**：`engineering-change` 新增 `Removing or relocating tracked directories` 收尾步骤（并在 `project-memory-governance` 交叉引用），在删除或迁移受跟踪目录后核对索引与磁盘残留、逐项清理可重建缓存并用 `rmdir` 移除空目录、保留未知文件与软链接；`screen-with-scriptable-fakes` 与 `credential-setup` 补充离线假边界占位凭据的可读非机密哨兵命名规则（防按值全文脱敏误伤与秘密扫描误报）。
- **宏观设计 / 论文定位类 Discussion 写作规范（#216、#219）**：`development-writing` 明确缺陷/改进 Issue、PR 与报告首句使用不含内部键名的自然语言；保留 `ideas.yml` / `q-a.yml` 与 `writing.py` 命令行接口不变，新增宏观蓝图 Discussion 双贴结构、原生 Markdown 表格、矢量 PDF + 固定 SHA 同源 PNG 预览与视觉检查、预期示意标注、科学克制文风与完整可点击 URL 规程，并附带 `references/macro-discussion.md` 对照案例与 `templates/research-blueprint.md` 参考模板。

### 用户影响

采用仓库根 `.venv` 的下游项目无需额外软链接或手工导出 `AGENTS_PYTHON` 即可直接运行全部共享检查与升级脚本；运维巡检可提前识别字节充足但小文件耗尽 Inode 的风险；长期多会话、慢盘批处理与科研/架构宏观 Discussion 协作获得开箱可用的共享技能规程。本次更新保持 `content-registry.yaml` schema 2、现有 `.project/venv` 优先级与 `writing.py` 接口完全向后兼容。

### 验证与边界

本版在本地 `dev` 分支通过 `check-development.sh`（136 项注册记录、六类目录、链接与索引一致）、`check-shells.sh`（11 个 Shell 文件）、`diagnose-environment.sh`、`inspect-state.sh` 及全部 201 项模板单元测试（含 `.venv`/`.project/venv`/`AGENTS_PYTHON` 五脚本优先级、Inode 与深层小文件计数及退出码 3、旧目录残留清理与用户文件/软链接保留夹具、宏观 Discussion 文档契约及历史版本升级回归）。`inspect-state.sh` 的容器阻塞分支与多版本 `gh` 分支保护场景使用离线替身脚本覆盖；本机实测为 Linux 环境，macOS 兼容性通过 POSIX `df -Pk`/`df -Ph`/`df -Pi` 与 `find -P -xdev` 约束保证。关联反馈：#216、#217、#218、#219、#220、#221、#222、#223。

### Upgrading a project from v0.1.48

**Command only.** 按[目标版本命令规程](https://github.com/a-green-hand-jack/coding-agent-project-template/blob/v0.1.49/.agents/skills/shared/template-upgrade/SKILL.md#run-the-target-release-command)执行升级即可自动更新共享脚本、技能、记忆条目以及 `development-writing` 新增的参考案例与蓝图模板，并保留各项目的 `## In this repository` 适配段。

[完整版本比较](https://github.com/a-green-hand-jack/coding-agent-project-template/compare/v0.1.48...v0.1.49)

## Starting from this template

1. 使用 **Use this template** 时，GitHub 创建仓库时就会产生初始提交。在自己的下一次推送前选定 CI 策略。
   若需要从第一次 push 就完全控制内容，先建立空的目标仓库，在本地从 release tag 起步：

   ```bash
   git clone --branch <TEMPLATE_TAG> https://github.com/a-green-hand-jack/coding-agent-project-template.git my-project
   cd my-project
   git switch -c main
   git remote remove origin
   git remote add origin https://github.com/OWNER/PROJECT.git
   ```

2. 在第一次自行推送前选定并记录 `<CI>`：
   - `yes`：保留 `.github/workflows/template-check.yml` 并确认 Actions 可运行。
   - `no`：从本地分支移除该 workflow，把删除纳入首次推送的提交。
   - `adopted-but-unavailable`：保留 workflow，在首次推送的提交信息中加入 `[skip ci]`。
     这会跳过该次推送触发的 Actions。目标仓库识别默认分支上的 workflow 后，
     在下一次推送前执行 `gh workflow disable template-check.yml --repo OWNER/PROJECT`；
     服务恢复后用 `gh workflow enable template-check.yml --repo OWNER/PROJECT`。已有必需检查的分支应遵循自己的合并规则。[GitHub 的跳过规则](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/skip-workflow-runs)
3. 设置 registry 的 `writing:` 或省略声明；生成表单时分别采用声明的栏目顺序或共用问题顺序。检查并提交以上本地改动，再推送。固定 tag 起步时使用 `git push -u origin main`；GitHub 生成的项目使用其已有分支。
4. 运行 `bash .agents/scripts/shared/setup-worktree.sh`。本地在 main 上会初始化并推送集成分支，GitHub CLI 可用时同时设置所选仓库的默认分支。若分支初始化失败，修复错误后重试；主动跳过时使用 `SKIP_BRANCH_INIT=1`。用 `diagnose-environment.sh` 核对结果。
5. 修改 `README.md`、`USER.md` 中的项目占位内容；`DEV.md` 保留时一并改（v0.1.35 起
   下游可以删除它）。产品树不是 `src/` 时，在 `AGENTS.md` 的“三个平面”和 `README.md`
   的目录表中写明。
   检查本仓库的 Discussions 开关和 New issue 选择页。启用讨论时把 README 和联系入口指向本项目；关闭时保留自己的 Issues 或支持渠道。
6. 删掉模板专用内容：registry 标 `scope: template` 的文件、本文档里的模板发布历史和这一节，
   换成项目自己的发布说明。
7. 让 coding agent 先读取 `AGENTS.md`、`.agents/AGENTS.md` 和当前 Issue，再开始修改；
   完整采用流程由 `template-adoption` 技能执行。

模板升级按[目标版本命令规程](.agents/skills/shared/template-upgrade/SKILL.md#run-the-target-release-command)执行，再根据预览中的 Light path 和手工步骤继续。跨项目反馈使用 template-feedback。
