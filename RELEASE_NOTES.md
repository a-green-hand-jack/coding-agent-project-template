# Release notes

## v0.1.46 — 核对指令是否在任务中生效

### 版本变化

`engineering-change` 增加了一种验收方法。声称 skill 或指令改变了 agent 行为时，先指出目标任务和预期动作，再核对指令如何到达当次执行，以及最终产物是否满足任务要求。

### 用户影响

审阅者可以沿用 PR 的「验证」「证据」栏区分两件事：读取、调用或当轮输入可以说明指令到达；实际动作或产物可以说明任务完成情况。无法观察的环节记为未知。判断是否有改善时，再与可比较的旧结果对照。

### 验证与边界

中文案例对照两次公开发布：#210 的正文漏掉了已有标题，#211 通过 CLI 从仓库模板起草，线上正文保留三个标题。该例可以用草稿与模板的文件对比以及 GitHub 上的 PR 正文复核。下游历史快照用于检查共享文件的升级影响，本次未在下游开展新的 agent 行为实验。

### Upgrading a project from v0.1.45

**Command only.**

先运行 `bash .agents/scripts/shared/upgrade-template.sh --check v0.1.46` 查看本项目的升级计划。共享 skill 按现有升级机制处理；中文案例属于模板仓库专属文档。

[中文案例](https://github.com/a-green-hand-jack/coding-agent-project-template/blob/v0.1.46/DEVELOPMENT_WRITING_EXAMPLE.md) · [PR #210](https://github.com/a-green-hand-jack/coding-agent-project-template/pull/210) · [PR #211](https://github.com/a-green-hand-jack/coding-agent-project-template/pull/211) · [版本比较](https://github.com/a-green-hand-jack/coding-agent-project-template/compare/v0.1.45...v0.1.46)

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
