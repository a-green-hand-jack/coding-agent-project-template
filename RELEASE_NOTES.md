# Release notes

## v0.1.45 — 网页与命令行使用同一份写作引导

### 版本变化

Bug、Feature 和模板反馈现在按仓库声明的顺序显示六个栏目，每栏一个问题。
维护者在一处修改共用提示，仅为需要不同问法的栏目填写覆盖项。Q&A 与 Ideas
各有分类表单，PR 有三个中文栏目。评论、commit 和发布说明也有对应草稿。

### 用户影响

| 从哪里写 | 从哪里取引导 |
| --- | --- |
| GitHub 网页 | 选择 Issue 类型、PR 或 Discussion 分类后直接填写 |
| 命令行或 agent | 在仓库根目录运行 `python3 .agents/scripts/shared/writing.py draft pr` 等命令，填写草稿后交给 Git 或 gh |
| 模板维护者 | 在配置中更新共用问题，运行 `writing.py sync --write` 刷新已采用生成方式的表单 |

### 验证与边界

对照网页表单文件与 CLI 草稿的栏目顺序和提示；独立夹具覆盖改一次共用问题、
下游使用不同语言及栏目、保留自定义表单，以及关闭讨论时只使用 Issue 的场景。
GitHub 仓库开关由项目维护者管理。使用 CLI 的 Python 环境需已安装 PyYAML。

### Upgrading a project from v0.1.44

1. 运行升级预览，保留本项目的 `writing` 配置及已有表单。决定是否采用新的写作模板，
   按项目语言审阅 PR、评论、commit、Release 和两种 Discussion 表单。关闭 Discussions
   的项目可省略分类表单。
2. 采用自动生成 Issue 表单时，按本项目栏目调整 `.github/issue-writing.yml`，
   把已有表单中的本地字段和元数据合并到配置中；无法映射的自定义表单继续独立维护。
   按写作入口运行同步，审阅变更，验证草稿。继续独立维护表单的项目可直接读取它们。

[写作入口](https://github.com/a-green-hand-jack/coding-agent-project-template/blob/v0.1.45/.agents/skills/shared/development-writing/SKILL.md#draft-a-record) · [完整版本比较](https://github.com/a-green-hand-jack/coding-agent-project-template/compare/v0.1.44...v0.1.45)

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
