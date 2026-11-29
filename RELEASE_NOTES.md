# Release notes

## v0.1.44 — 外部贡献和版本维护

上一版接通了 Discussions 和 Issues。本版补上反馈被采纳后的两条路径：
贡献者如何从自己的 fork 提交修订，以及维护者如何看版本进度、定位回归并选择仓库设置。

| 谁在使用 | 从哪里开始 |
| --- | --- |
| 外部贡献者 | 在 README 打开 fork 指南，配置 upstream、建立贡献分支并更新同一个 PR。 |
| 版本维护者 | 在开发指南按 Milestone 查看交付范围，按 Assignee 找执行者，按阻塞关系决定顺序。 |
| 排查回归的人 | 用已知好坏提交与同一检查运行 bisect，在修复分支上 revert 后重新验证。 |

开发指南同时给出仅本地验收、服务端要求检查的配置条件，以及 CODEOWNERS、
安全告警、私下报告、Wiki、Pages、Packages 与 Codespaces 各自的维护责任和用户入口。

### Upgrading a project from v0.1.43

1. 运行升级预览。README 和开发指南由项目维护者审阅，在自己的贡献分支、版本管理和 CI 约定中选用适用段落。没有 DEV.md 的项目可以把需要的指引放入已有贡献指南。
2. 从 README 检查贡献入口、目标分支及反馈渠道。托管规则和服务只在项目决定采用后配置。

在本地独立的上游仓库与 fork 上完成两次贡献分支推送；bisect 找到预置的坏提交，
revert 后原检查恢复通过。这次 fork 演练覆盖 Git 操作，GitHub 发布使用模板仓库自己的发布 PR。

[工作计划](https://github.com/a-green-hand-jack/coding-agent-project-template/issues/204) · [版本管理与贡献](https://github.com/a-green-hand-jack/coding-agent-project-template/issues/207) · [治理与分发](https://github.com/a-green-hand-jack/coding-agent-project-template/issues/208) · [完整版本比较](https://github.com/a-green-hand-jack/coding-agent-project-template/compare/v0.1.43...v0.1.44)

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
