# Release notes

## v0.1.52 — 发布说明单版本防呆、注册表更新时间对齐与仓库卫生清理

### 版本变化

- **`RELEASE_NOTES.md` 单当前版本契约修复与防回归单测**：按 `DEV.md`“HEAD 的 `RELEASE_NOTES.md` 只保留当前版本的条目，旧条目在各 release tag 的 `RELEASE_NOTES.md` 里”的契约，移除 `v0.1.51` 发布时误留的上一版 `## v0.1.50` 历史段落，并在 `.agents/tests/project/test_template_development.py` 新增 `test_release_notes_retains_only_current_release_section` 回归单测，自动校验 HEAD 的 `RELEASE_NOTES.md` 仅包含当前 `template.version` 版本小节（或准备期的 `Unreleased`）与 `## Starting from this template`。
- **注册表 `updated` 元数据对齐与 `.dockerignore` 补齐**：
  - 对 `.agents/content-registry.yaml` 中实际内容发生过更新但 `updated` 字段滞后或仍为 `unknown` 的条目（含近期变更的共享脚本、共享技能、记忆/知识记录与模板测试模块），按非纯目录迁移的真实 Git 内容提交日期逐项对齐 `updated` 字段；
  - 在 `.dockerignore` 中补充排除根目录两份模板示例文档 `DEVELOPMENT_WRITING_EXAMPLE.md` 与 `RELEASE_EXAMPLE.md`，与其余根目录 human 文档保持一致的容器构建上下文隔离边界。

### 用户影响

直接通过 **Use this template** 或克隆默认分支起步的新项目获得干净的单条目 `RELEASE_NOTES.md` 与更完整的默认 `.dockerignore` 排除列表；已采用模板的下游项目在升级时无任何脚本命令行、退出码或 `content-registry.yaml` schema 变更。仓库同时清理了已合并历史分支 `fix/issue-185-assets-optional` 并刷新本地 `.project/state/current-recovery.md` 恢复导航索引。

### 验证与边界

本版在本地 `dev` 分支通过 `setup-worktree.sh`、`check-development.sh`（137 项注册记录、六类目录、链接与索引一致）、`check-shells.sh`（11 个 Shell 文件）、`diagnose-environment.sh`、`inspect-state.sh`、`writing.py sync`、全仓 Markdown 锚点与私有下游名零泄漏扫描，以及全部 208 项模板单元测试（含新增 `RELEASE_NOTES.md` 单当前版本结构防呆单测及 `v0.1.51 -> v0.1.52` 等全量历史版本升级回归）。

### Upgrading a project from v0.1.51

**Command only.** 按[目标版本命令规程](https://github.com/a-green-hand-jack/coding-agent-project-template/blob/v0.1.52/.agents/skills/shared/template-upgrade/SKILL.md#run-the-target-release-command)执行升级即可自动同步注册表元数据与可选 `.dockerignore` 变更，并完整保留各项目自己的 `RELEASE_NOTES.md` 与 `## In this repository` 本地适配段。

[完整版本比较](https://github.com/a-green-hand-jack/coding-agent-project-template/compare/v0.1.51...v0.1.52)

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
