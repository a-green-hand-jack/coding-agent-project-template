# Release notes

## Unreleased

### 日常开发

普通产品改动按风险验证。已有检查足够时，只需改产品。协作、派遣和合并步骤
按需查阅。合并前可复用同一提交上可核实的本地检查，集成和发布仍独立验收。
登记表保留已有日期，新条目可以省略 `updated`，修改历史由 Git 提供。

GitHub Actions 仅供参考。默认环境诊断不查询 Actions，单独排查时使用
`bash .agents/scripts/diagnose-environment.sh --hosted-ci`。升级不会修改远端分支保护。

### 开发目录按需建立

模板的脚本、技能、记录和测试直接放在各自的目录下。登记表中的 `scope` 决定复用范围，
`kind` 区分决策和有时效的事实。没有内容时无需建目录、规则文件或索引。

### Upgrading a project from v0.1.52

1. 使用目标版本的升级命令。检查预览中提示的本地适配，保留项目的验收要求。
2. 如果建仓流程依赖在 `main` 上执行 setup 自动推送分支，请改成由维护者单独执行
   `bash .agents/scripts/init-branches.sh`。已有分支配置的仓库无需重跑。
3. 如果项目引用了 `issue-workflow/SKILL.md` 的旧章节，按该入口中的链接更新到
   `references/` 下对应文件。本地适配继续放在原来的 `SKILL.md` 末尾。
4. 新工作区默认只建 `.project/home` 和 `.project/state/`。如果项目依赖预建的
   `runs/`、`artifacts/` 或 `manifest/`，在首次写入前创建所需目录。依赖
   `worktree.env` 的调用方改用 Git 查询，或由项目 setup hook 准备所需值。
   现有目录不清理，旧工作区的普通 `worktree.env` 仍随 setup 刷新。
5. 用目标版本的 `.agents/scripts/upgrade-template.sh` 预览并执行。模板提供的文件按稳定
   ID 迁移，去掉分类下的 `shared/`、`project/`，`knowledge/` 的事实移入 `memory/`，
   其示例改名为 `knowledge-template.md`。检查本地调用、CI、链接和适配段中的旧路径。
   仅有模板规则的分类和分组入口退役。保留自有内容、扩展规则与原有脚本钩子。
   同名冲突先核实归属，禁止直接覆盖。旧目录仅在确认没有其他内容后移除。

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
4. 运行 `bash .agents/scripts/setup-worktree.sh` 准备本地环境。需要建立集成分支时，维护者确认远端和权限后单独执行 `bash .agents/scripts/init-branches.sh`，再用 `diagnose-environment.sh` 核对。
5. 修改 `README.md`、`USER.md` 中的项目占位内容；`DEV.md` 保留时一并改（v0.1.35 起
   下游可以删除它）。产品树不是 `src/` 时，在 `AGENTS.md` 的“三个平面”和 `README.md`
   的目录表中写明。
   检查本仓库的 Discussions 开关和 New issue 选择页。启用讨论时把 README 和联系入口指向本项目；关闭时保留自己的 Issues 或支持渠道。
6. 删掉模板专用内容：registry 标 `scope: template` 的文件、本文档里的模板发布历史和这一节，
   换成项目自己的发布说明。
7. 让 coding agent 先读取 `AGENTS.md`、`.agents/AGENTS.md` 和当前 Issue，再开始修改；
   完整采用流程由 `template-adoption` 技能执行。

模板升级按[目标版本命令规程](.agents/skills/template-upgrade/SKILL.md#run-the-target-release-command)执行，再根据预览中的 Light path 和手工步骤继续。跨项目反馈使用 template-feedback。
