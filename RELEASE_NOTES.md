# Release notes

## v0.1.47 — 统一初始化、首推与升级流程

### 版本变化

分支初始化和诊断使用同一个 remote、push URL 和集成分支。多 remote 的项目可以显式指定目标；多个 push 地址需要先选定唯一目标。初始化命令失败时，setup 会以非零状态退出。

### 用户影响

新项目先决定首推的 CI 配置，再发布分支。原样副本省略 `writing` 时，Issue 表单沿用共用问题的顺序；采用完成后由项目自测接手。资产指南明确区分本地映射文件与实际软链接。下游经验采集使用现行 Issue 表单入口。

### 验证与边界

本版覆盖双 remote、自定义分支、初始化失败、无 writing 声明的副本，以及已有缓存缺少目标 tag 的升级预览。GitHub 管理写入在本地测试使用替身；模板仓库的正式发布使用真实 GitHub PR 与 Release。

### Upgrading a project from v0.1.46

1. 在下游根目录按[目标版本命令规程](https://github.com/a-green-hand-jack/coding-agent-project-template/blob/v0.1.47/.agents/skills/shared/template-upgrade/SKILL.md#run-the-target-release-command)取得目标 tag 的完整命令目录，用它执行预览和应用。起点低于目标声明的最低版本时，按 template-adoption 直接重新采用。
2. 审阅项目自有的起步和升级说明。使用自定义 remote 或集成分支时，给初始化和诊断传入相同的配置，并核对 GitHub 目标。

[完整版本比较](https://github.com/a-green-hand-jack/coding-agent-project-template/compare/v0.1.46...v0.1.47)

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
