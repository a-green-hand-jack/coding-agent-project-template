# Release notes

## v0.1.48 — 分支保护与 CI 门禁漂移诊断

### 版本变化

`diagnose-environment.sh` 新增对发布分支（`main`）与集成分支（默认 `dev`）的只读 GitHub 分支保护及 Rulesets 检查。检测到 `required_status_checks` 时输出 `warn`（含检查名及 `enforce_admins: true` 标记），提示维护者核对是否与 `issue-workflow` 的 `<CI>` 约定一致；远程查询或权限不可用时降级为 `skip`，脚本不自动修改远程设置，也不因告警返回非零状态。

`DEV.md` 的 GitHub 仓库设置表与 `issue-workflow` 的 `<CI>` 槽位补充了分支保护与本地合并门禁的边界说明：不要把依赖外部大包下载或易受镜像波动影响的 CI job 设为 `required_status_checks`；下游若确需强制重型检查，应优先缓存依赖并将同环境检查合并到同一 job。

### 用户影响

下游仓库在运行 `diagnose-environment.sh` 时能及早发现远程分支保护把重型 CI 设为强制阻塞项导致的合并死锁风险，而不必等到发布 PR 被超时 CI 卡住才暴露。本次更新不改变现有 `<LOCAL_CHECK>` 合并门禁，也不影响未启用分支保护或无 `gh` 权限的环境。

### 验证与边界

本版在本地通过 `check-development.sh`、`check-shells.sh`、`diagnose-environment.sh`（针对本仓库真实 GitHub 分支保护/Rulesets API）、`inspect-state.sh` 及全部 194 项模板单元测试（含经典分支保护、Rulesets、`enforce_admins: true`、无保护 404、无权限 403 与仓库不可用场景的替身测试）。GitHub 分支保护告警分支在单元测试中使用替身 `gh`，本仓库 `main`/`dev` 真实检查均为无 `required_status_checks`。关联反馈：#214。

### Upgrading a project from v0.1.47

**Command only.** 按[目标版本命令规程](https://github.com/a-green-hand-jack/coding-agent-project-template/blob/v0.1.48/.agents/skills/shared/template-upgrade/SKILL.md#run-the-target-release-command)执行升级即可自动更新 `diagnose-environment.sh` 与 `issue-workflow` 共享正文；升级后可运行 `bash .agents/scripts/shared/diagnose-environment.sh` 核对目标分支的 `required_status_checks` 状态。

[完整版本比较](https://github.com/a-green-hand-jack/coding-agent-project-template/compare/v0.1.47...v0.1.48)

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
