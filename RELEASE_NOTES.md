# Release notes

## v0.1.43 — 从提问到可交付的 Issue

采用模板的项目现在有四个反馈入口。使用问题进入 Q&A，开放方案进入 Ideas；
可复现缺陷和范围明确的需求直接进入 Bug、Feature 表单。维护者总结讨论决定后，
将来源和后续 Issue 双向关联。模板仓库已启用 Discussions，Q&A 支持标记答案。

| 反馈来自哪里 | 反馈应该到哪里 |
| --- | --- |
| 模板使用者讨论模板设计 | 模板的 Discussions，已采纳的工作进入模板 Issues |
| 下游用户反馈产品问题 | 下游自己的 Issues、Discussions 或已有支持渠道 |

New issue 中的上游链接以模板全名标明目的地，刚复制的项目也能区分两类反馈。

### Upgrading a project from v0.1.42

1. 运行升级命令的 `--check`，核对项目 README、Issue 选择页和本地支持渠道。
2. 保留已有表单、联系链接和空白 Issue 策略。已启用 Discussions 的项目可添加本项目讨论区的绝对 URL；未启用的项目继续使用自己的 Issues。应用升级并检查项目首页与 New issue 的目的地。

升级验收覆盖三种既有配置：仅 Issues、本项目 Discussions 和自定义支持站。三者运行实际升级命令后均保留原入口；本地套件 181 项通过，内容登记与 Shell 检查通过。

实施背景及跟进见[设计讨论](https://github.com/a-green-hand-jack/coding-agent-project-template/discussions/203)、[工作计划](https://github.com/a-green-hand-jack/coding-agent-project-template/issues/204)和[版本比较](https://github.com/a-green-hand-jack/coding-agent-project-template/compare/v0.1.42...v0.1.43)。

## Starting from this template

1. 在 GitHub 使用 **Use this template** 创建新仓库，并优先选择 **Private**；需要可复现的
   起点时，克隆一个 release tag（把 `<TEMPLATE_TAG>` 换成 Releases 页上的目标 tag，不要用
   默认分支的浮动内容）：

   ```bash
   git clone --branch <TEMPLATE_TAG> \
     https://github.com/a-green-hand-jack/coding-agent-project-template.git my-project
   cd my-project
   git switch -c main
   git remote remove origin
   git remote add origin https://github.com/OWNER/PROJECT.git
   git push -u origin main
   ```

   不要用 `--depth 1`：浅克隆的仓库不能推送。

2. 在 `.agents/content-registry.yaml` 的 `writing:` 写本项目的工作语言和 Issue 开头段落，
   或删掉这一块（不声明）。
3. 首推前定下托管 CI，也就是 `issue-workflow` 的 `<CI>` 槽位，三选一：`no` 删掉
   `.github/workflows/template-check.yml`；`yes` 保留并确认本仓库的 Actions 能启动；
   `adopted-but-unavailable` 保留文件但用 `gh workflow disable template-check.yml` 停掉
   跑不起来的运行（按量计费或额度用尽时，每次推送都会留下一个从未启动的红色运行），
   Actions 恢复后 `gh workflow enable template-check.yml`。不论哪种，合并门槛都是本地检查。
   不用等 adoption 清理完成再推：复制出来的仓库里，模板自己的测试中依赖模板 release
   历史的那几项会自行跳过，首推拿到的是真实结果。
4. 运行 `bash .agents/scripts/shared/setup-worktree.sh`：它建立 `.project/`；在 `main` 上
   运行时还会幂等创建、推送 `dev`，并把 GitHub 默认分支设为 `dev`。在其它分支上或需要
   换 remote 时，手工运行 `bash .agents/scripts/shared/init-branches.sh`。工作分支从 `dev`
   开始，发布才合并到 `main`。
5. 修改 `README.md`、`USER.md` 中的项目占位内容；`DEV.md` 保留时一并改（v0.1.35 起
   下游可以删除它）。产品树不是 `src/` 时，在 `AGENTS.md` 的“三个平面”和 `README.md`
   的目录表中写明。
   检查本仓库的 Discussions 开关和 New issue 选择页。启用讨论时把 README 和联系入口指向本项目；关闭时保留自己的 Issues 或支持渠道。
6. 删掉模板专用内容：registry 标 `scope: template` 的文件、本文档里的模板发布历史和这一节，
   换成项目自己的发布说明。
7. 让 coding agent 先读取 `AGENTS.md`、`.agents/AGENTS.md` 和当前 Issue，再开始修改；
   完整采用流程由 `template-adoption` 技能执行。

模板升级：`bash .agents/scripts/shared/upgrade-template.sh --check <TEMPLATE_TAG>` 输出计划，
去掉 `--check` 应用；跨过的每个版本都是 **Command only.** 且没有冲突时，一条命令加项目
检查就完成升级，否则按 `.agents/skills/shared/template-upgrade/` 走完整流程。跨项目反馈
按 `.agents/skills/shared/template-feedback/` 向模板仓库提 Issue。
