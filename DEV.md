# 开发者指南

## 开发边界

项目声明的产品树是产品面，默认是 `src/`，声明写在 `AGENTS.md` 的“三个平面”
和 `README.md` 的目录表；`.agents/` 是 coding agent 开发面；`README.md`、
`USER.md` 和本文是 human 面。一个主题只在一个权威位置展开，其他位置链接过去。
运行状态、日志、receipt 和临时产物进入当前 worktree 的 `.project/`，不进入
tracked source，也不写到未知的全局目录。

非代码产品树（例如论文的 `paper/`）同样自包含：只复制产品树本身就能构建，
不读取 `.agents/` 中的任何文件；构建输出和中间文件写入 `.project/`（例如
`.project/build/`），不写回产品树或仓库根目录。

结构性变更和模板采用先明确项目服务谁、交付什么、核心概念和非目标，再给出
现有路径到目标路径的逐项映射，区分产品、开发、human、运行状态和资产。读取
源目录和目标目录的 `AGENTS.md` 指令链与 registry，按稳定产品概念组织路径，
不按实验批次设计通用目录，也不强制迁移已有测试。README 负责定位，USER 负责
使用，本文负责扩展和维护；memory 只保留决定和理由。契约冲突必须显式解决，
不能靠 adaptation 段自行授权；步骤见 `template-adoption` 与 `issue-workflow`。

## Issue、branch 和 PR

根据任务、checkout 状态及并行活动选择直接在 `dev` 开发或使用隔离 worktree；
任务规模本身不要求派出新会话。开始前检查已有改动和正在运行的任务，保留他人的工作。
Issue、审阅和 PR 的需要分别按风险、用户要求及项目规则判断；直接开发不自动授予
提交或推送权限。

需要派出 Herdr worktree 时，派遣前请维护者确认本次 coding agent、具体模型和
thinking level；已明确提供的选择不重复询问，缺少任何一项时等待答复。选择不可用或
需要更换时重新确认受影响的选择，不静默 fallback。按 `issue-workflow` 使用 Herdr
创建 worktree 和生成交接；相关新 Issue 可以交给原 session 在原 worktree 继续处理，
明确范围、责任和交付，不因单纯复用重复确认。子 Issue、依赖和可选父集成分支的
验收与交付关系见该 skill。

撰写 Issue、PR、Discussion、评论、commit 或 Release 时，从
[写作入口](.agents/skills/shared/development-writing/SKILL.md#draft-a-record) 选择类型。
[中文对照案例](DEVELOPMENT_WRITING_EXAMPLE.md) 展示实际改写。项目的写作语言和 Issue
栏目顺序在 `.agents/content-registry.yaml` 的 `writing` 中维护。

实现依赖与验收依赖分开记录。接口固定且可以独立推进的部分可以提前开发，
但须在上游合并后同步目标分支并完成集成验收；真实 blocked-by 不得绕过，混合
范围需要拆成依赖准确的子任务。执行者负责所承接 Issue 的实现、验证和证据回报；
协调者在 dev checkout 负责跨 PR 的合并及集成冲突，并负责依赖重评估、通知与复核。
等待记录写明事件、责任人、关联 head/run、未完事项和后续动作。通信的提交、
接收确认与任务完成分别记录，具体传输与权限边界见 `agent-communication`。

实现者在实现/验收完成、PR 创建、影响审阅的新 head、阻塞或验收失败，以及职责或
关闭条件变化时，主动向交接中指定的协调者发送带事件 ID、确定版本、证据和未完义务
的回报。发送成功、明确 ACK、实际完成分别记录；没有 ACK 就保留负责人、恢复入口
和有界重试/下一检查条件，不能只在自己的最终回复中宣布交付。没有交付授权时报告
ready-for-review 并等待，通知不授予提交、开 PR、合并或发布权限。
协调者在恢复、接到结果或状态更新、准备结束本轮、合并前及 head 变化后的活动检查点，
先读任务摘要和收据，按接收分类归并已经到达的积压，再决定是否核对 GitHub PR/head。
已被终态证据覆盖的事件默认只留本地处置记录，不新增查询、派发、测试、消息/ACK 或
用户完成汇报；异 ID 同结果也如此。状态未知、矛盾、新职责或用户主动询问才触发必要
核对；实际审阅、合并和新 head 的验证门槛仍须满足。发现漏报的 PR 要按其当前职责
接收并核验证据；旧 head 验收不证明
新 head 已完成。完整触发点见
[`issue-workflow`](.agents/skills/shared/issue-workflow/references/coordination.md#delivery-reporting-and-coordinator-reconciliation)，
收据、去重、乱序和恢复规则见
[`agent-communication`](.agents/skills/shared/agent-communication/SKILL.md#delivery-events-and-recovery)。
会话未运行时不承诺持续感知；下次活动检查点恢复，不新增常驻轮询。
任务摘要保留最终版本、已覆盖结果、完成或经 ACK 转移的职责、风险及证据入口，随
现有收据迁移，并在协调者状态中登记可恢复路径。迟到失败、未转移职责和同 ID 内容
冲突必须保留并归并实际增量；用户真正的新指令不受事件去重影响，旧消息里的授权
也不成为新授权。客户端若仍启动空转 turn 或要求可见回复，应单独记录这一限制；
本协议不修改底层消息队列，也不承诺隐藏通知。

协调者和执行者在同一 checkout 上验收前，按
[`验收写入责任`](.agents/skills/shared/issue-workflow/references/acceptance.md#acceptance-write-responsibility)
登记确定版本（含未提交输入）、负责人、相关写入者、保护路径及允许的输出。所有
相关写入者明确确认暂停后才开始；验收可以写约定的日志和产物，只读评审照常进行。
独立不可变快照保留来源与隔离证据，无需冻结开发 checkout。新修改要求、漂移、
失联或重启都不能默默解冻：先结束或作废旧验收，确认运行停止或隔离，再明确归还
写入责任并由接收方确认。超时不是授权，前后相同 HEAD 也不能排除中途修改后恢复。

按 [`消息节奏`](.agents/skills/shared/agent-communication/SKILL.md#message-cadence)
及时发送关键交接、失败和影响对方下一步的变更；同一检查点、同一版本的结果与
待办合并，普通进度只记本地。收据可以捎带在有内容的消息里，但依赖该交接的动作
仍须等待明确 ACK；ACK 不再要求 ACK，重复事件只在发送方仍有待确认义务时返回
已有收据。不循环催问或心跳，等待期间继续独立工作。
[`场景审阅`](.agents/skills/shared/agent-communication/references/acceptance-scenarios.md)
覆盖失败分支，不能替代授权双方真实暂停、验收、归还及合并结果消息的运行证据。

PR 描述应说明改了什么、为什么改、验收和 CI 要求的每项检查的命令与结果，以及
顺带修复的相关缺陷；只有维护者本人才能完成的步骤写成具体阻塞，说明维护者要做
什么。真实运行、构建和发布证据放在 Issue 或 PR 中，不靠 agent 的自述代替。

Issue 的 Dispatch 段记录派出这个 session 的 agent、provider、model 和 effort。
普通测试、回归检查、文档和机械改动默认用最便宜的 token 来源和模型；只有改动
直接涉及昂贵 provider 的请求格式、权限、模型能力或真实行为时才使用它。廉价
运行仍然必须是真实 provider-backed 运行，不能替代验收需要的能力验证；计划
和 PR 说明每次运行的 agent、provider、model 和 effort、证明了什么、为什么必须
跑，换掉其中任何一项都按 re-dispatch 记录。规则见
`.agents/memory/shared/provider-cost-routing.md`，派出步骤见
`.agents/skills/shared/issue-workflow/` 的 “Dispatch by difficulty”。

选择派出 Issue worktree 时，使用 Herdr 的原生 worktree 命令从声明目标
（默认 `dev`，子任务可用已声明的父集成目标）创建 Issue branch，并在新 pane
启动独立的 coding-agent session。不要在当前 agent 窗口
直接 `git switch -c`。新 session 的第一步是运行 setup；父 session 可用下面的命令
生成包含 Issue 链接、分支、读取范围和验收要求的初始 prompt：

```bash
bash .agents/scripts/shared/new-agent-prompt.sh 123 fix/issue-123-example
```

第三个可选参数指定已声明的 PR 目标，省略时为 `dev`；该参数不授予创建、提交或
合并权限。
第四个可选参数是 `.project/state/` 下的本地协调者交接文件：包含协调者名字、pane、
原生 session/thread 或无法解析的原因、任务/角色/attempt、回报授权、恢复入口和
下一检查条件。脚本原样附入生成结果；省略时会提示派出前补齐。发送前检查实际生成
内容，私有地址不写入公开 Issue；接收者须先 ACK 范围与授权。

命名使用稳定任务键 `<project>-issue-<N>`：workspace label 追加简短主题，tab
追加 implement / review / tests 等角色，Herdr agent 遵守长度、字符和 live 唯一性
限制；原生 session 支持时采用相同任务键与角色，否则登记 thread ID 映射。重派
保留任务键，记录新 ID 与 attempt，旧会话活着时使用唯一后缀。标识符只取自返回值，
不从显示名推断，也不为改名移动 worktree；完整示例见 `issue-workflow` 的
“Task names and identifiers”。只调整本 Issue 管理的会话。

Herdr 不可用时应报告阻塞，不能改用当前窗口直接实现。

## 维护一个版本

假设下一版要改进导入体验。父 Issue 记录目标和验收条件，子 Issue 分别实现解析和错误提示。
需要合并解析器才能做错误定位时，给后者登记 `blocked-by`。在两个子 Issue 的
**Milestone** 选同一版本，维护者在 Issues → Milestones 可看到该版本剩余事项。
把实际执行者填入 **Assignee**；协调多个 session 的人仍登记在 Dispatch。
用 **Label**（例如 `bug`）描述工作性质。版本、负责人和类型可以分别筛选，
例如在 Issues 输入 `is:open milestone:"下一版" label:bug`。

跨仓库跟进时，在自己的 GitHub Project 中用 **Add item** 引入这些 Issue；
以 Status 分组做看板，以 Milestone 分组查看版本，Roadmap 使用项目的日期字段。
计划或验收变化时改原 Issue，看板继续引用它。单仓库也可以只看 milestone。

## 从外部 fork 提交修改

先在目标 GitHub 仓库点 **Fork**。以下示例假定贡献目标是 `dev`。
把大写的 OWNER、FORK_OWNER、REPO 换成实际值；先确认原仓库的贡献约定和目标分支。

```bash
git clone https://github.com/FORK_OWNER/REPO.git
cd REPO
git remote add upstream https://github.com/OWNER/REPO.git
git fetch upstream
git switch -c docs/feedback upstream/dev
```

编辑文件并运行目标项目的本地检查。用 `git diff` 审阅工作区，按路径
`git add` 后用 `git diff --cached` 核对本次提交。提交并推到自己的 fork 后开 PR：

```bash
git commit -m "说明反馈入口"
git push -u origin docs/feedback
gh pr create --repo OWNER/REPO --base dev --head FORK_OWNER:docs/feedback
```

收到审阅意见时在同一分支修改、检查、提交并 `git push`，原 PR 会显示新提交。
需要同步上游时先 `git fetch upstream`，再在贡献分支合并 `upstream/dev`，
解决冲突并重新验证。发布和回收由目标仓库的维护者按其约定完成。

## 定位回归和撤回变更

已知旧提交通过、新提交失败，而且每个候选都能执行相同检查时，在干净的诊断副本运行：

```bash
git bisect start BAD_SHA GOOD_SHA
git bisect run ./check-import
git bisect reset
```

将占位符替换为两个提交，并将命令替换为实际能区分好坏的检查。检查通过返回 0，
能复现回归返回 1，无法测试的候选返回 125。记录 Git 找到的首个坏提交，
核对其差异并复现一次，再决定修复或回滚。

已合并到共享分支的普通提交需要撤回时，从当前目标分支创建修复分支，
执行 `git revert BAD_SHA`，解决冲突后用 `git revert --continue` 完成，
或用 `git revert --abort` 取消冲突中的操作。执行原本失败的检查后提交回滚 PR。
若要撤回 merge commit，先查 `git show --no-patch --pretty=%P MERGE_SHA`，
确认哪个父提交属于需要保留的主线，再选择相应的 `git revert -m <序号> MERGE_SHA`。

## GitHub 仓库设置

| 维护需求 | 由谁设置、在哪里设置 | 怎样判断配置可用 |
| --- | --- | --- |
| 本地检查决定合并 | 维护者在项目开发指南记录本地命令。模板默认由 `<LOCAL_CHECK>` 决定合并，托管 CI 只标记 PR、不阻塞合并；在目标分支保护或 ruleset 中不要把依赖外部大包下载或易受镜像波动影响的 CI job 设为 `required_status_checks`（开启 `enforce_admins` 时镜像超时会直接锁死合并）。托管 CI 关闭或无法启动时，只选择实际可满足的条件。 | 本地命令通过，PR 可按约定合并；运行 `diagnose-environment.sh` 核对 `main` 与集成分支的 `required_status_checks` 提示（只读检查，远程不可读时降级为 `skip`，不修改远程配置）。 |
| 服务端要求 CI 通过 | 有此要求的下游维护者在 Settings → Rules → Rulesets 为目标分支启用 required status checks，选择最近实际运行的检查。若必须强制重型检查，优先缓存重型依赖包并将依赖相同环境的检查合并到同一 job，同时更新本项目的合并门槛及 `issue-workflow` 的本地适配说明。 | 用一个 PR 核对失败会阻止合并、修复后放行。检查名、触发分支及路径过滤均应覆盖受保护 PR；本模板可选 CI 仍由本地检查验收。 |
| 特定目录需要审阅 | 维护者在默认或目标分支的 `.github/CODEOWNERS` 登记有写权限的负责人，在目标分支规则中要求 code owner review。 | 改动匹配路径的 PR 会请求正确负责人，规则页能看到所需审批。 |
| 依赖和代码告警 | 维护者按仓库可用功能启用 Dependabot alerts、更新 PR、code scanning 或 secret scanning，指定处理告警的人。 | 在 Security 中核对覆盖范围和告警去向；版本更新使用仓库实际的包生态。 |
| 私下报告安全问题 | 公开仓库的安全维护者启用 private vulnerability reporting，在安全说明写明私密入口及负责团队。 | 从 Security 页面能找到 Report a vulnerability，报告人可在私下沟通。 |

项目采用 merge queue 时，还应让必需的 Actions 检查响应 `merge_group` 事件；
仓库管理员负责核对套餐、仓库可见性和权限。当前项目采用哪些约束，写在本仓库的开发说明中。

## 知识、站点和分发

| 用户需要什么 | 维护位置与责任人 | 用户从哪里进入 |
| --- | --- | --- |
| 起步、安装、版本配套说明 | 产品维护者更新 README、仓库内文档；发布人把升级步骤写进 Release Notes | 仓库首页和对应版本的 Release |
| 多人持续编辑的主题索引 | 指定 Wiki 编辑者维护导航、来源和失效链接 | README 链接至本项目 Wiki |
| 对外文档站 | 文档维护者用 Pages 部署已选来源，检查发布 URL | README 的文档站链接 |
| 下载固定版本、构建产物 | 发布负责人将文件附到对应 tag 的 Release 并核对下载 | Releases |
| 供包管理器安装或拉取镜像 | 包维护者选择 Packages 的 registry、命名空间和访问权限 | README 的安装命令和 Packages 页 |
| 浏览器内一致的开发环境 | 开发环境维护者选择 Codespaces 配置并试跑启动与本地检查 | Code → Codespaces，README 列出运行条件 |

在 README 链接本项目实际维护的入口。更改站点、包或 Wiki 的归属时，同步更新入口与负责人。

## Worktree 生命周期

每个 worktree 都是独立的工作单元，必须拥有自己的状态根、运行目录、输出目录
和资产入口。创建 worktree 后，在其中运行：

```bash
bash .agents/scripts/shared/setup-worktree.sh
```

setup 会写入 `.project/home` 和 `.project/worktree.env`，创建本地状态目录，
检查工具和资产 manifest，并记录当前 branch、commit 和路径。不要手工复用另一个
worktree 的 `.project/`。具体项目可以提供可执行的
`.agents/scripts/project/setup-project.sh` hook；setup 会在基础初始化后调用它。

合并 PR 后不要直接删除目录。回收顺序固定为“停进程 → 迁移状态和资产 → 确认
没有唯一副本 → 移除 worktree 和 branch”：

1. 先核对 Issue/PR 承诺、`.project/state/` 等待记录和后台运行。`idle` / `done`
   只描述前台会话，PR 已合并也不代表后台验收、审计或承诺已完成。仍承担这些职责
   时保留 worktree，直到完成，或在授权下明确移交责任、状态和产物并得到接收确认。
   不得为回收而默认终止承担验收的运行。职责结清后，确认 agent session 已
   `idle` 或 `done`。用项目自己的 monitor
   命令列出这个 worktree 启动的运行，逐个通过项目自己的 stop 命令停止，直到
   monitor 不再列出任何运行。不要用通用的 `pkill`、`killall` 或按名字匹配的
   进程清理：只有项目自己的 stop 命令可以停止进程。本模板没有产品运行，所以
   仓库里没有 stop 命令；有产品的项目在 `issue-workflow` 的 `<MONITOR_CMD>` /
   `<STOP_CMD>` 槽位登记自己的命令。
2. 再查 monitor 看不到的部分：`.project/runs/` 记录的进程身份是否都已消失，
   以及 `.agents/scripts/shared/inspect-state.sh` 列出的挂载这个 worktree 的容器（运行中
   或已停止）。仍有运行、无法停止或无法确认时停下来报告，不继续回收。
3. 确认没有运行后迁移。先运行：

   ```bash
   bash .agents/scripts/shared/teardown-worktree.sh --migrate-to /path/to/canonical-project
   ```

   该命令会检查 ignored state、复制 `.project/state`、`runs`、`artifacts`、
   `manifest`、`migrate-project.rules` 标记 `copy` 的条目和资产软链接，逐项校验
   并写入迁移记录；它不会自动删除 worktree。校验需要 Python 3，按相对路径和
   类型核对目录项，比较普通文件内容与软链接目标；FIFO、socket 和设备节点只
   核对类型，不读取内容。缺项、多项、类型或内容不符、读取错误都会使校验失败。
   复制仍使用系统的 `cp -a`；若它不复制 socket（如 macOS 的 BSD cp），迁移会
   拒绝不完整的副本，不会忽略缺失的节点或自动重建 socket。
   `setup-project.sh` 在 `.project/`
   下创建的条目，在 `.agents/scripts/project/migrate-project.rules` 里逐行写明迁移方式
   （`NAME|ACTION|WHY`，ACTION 为 `copy`、`drop` 或 `login`），否则 teardown 会
   停下来要求决定。`NAME` 可以是 shell 通配符，一行管一类文件，例如
   `plan-*.md|copy|`；通配符不能含 `/`、不能是 `login`、不能匹配模板自己处理的
   条目，同名的精确规则优先于通配符。模板只为自己创建的条目定规则；
   `setup-project.sh` hook 与工具环境创建的条目（例如 `.project/tools/<tool>/`
   和 `.project/venv/`）是项目条目，由项目写 `tools|drop|WHY`、`venv|drop|WHY`
   这样的规则，模板不替它决定是否保留。Issue session 自己的工作文件放在
   `.project/state/`，teardown 总会复制它，不需要规则。确认迁移输出里的
   `verified:` 覆盖上述条目和每个资产链接、资产软链接在 dev checkout 可解析、
   没有唯一副本留在旧目录后，再用 worktree 管理工具销毁 worktree 和 branch。

## 环境变量与资产

`.env.example` 只声明变量名、用途和文件路径约定，不包含秘密。采用模板后由
`llm-credentials` 在根目录建立受跟踪的 `credentials.yaml`，按名字登记项目需要的
凭据：需要设备清单 `inventory.yaml` 的哪些行、工具用什么名字读取、给哪个沙箱或岗位、
必需还是可选（本模板自身不调用 LLM，没有这个文件）。setup 运行
`bash .agents/scripts/shared/probe-credentials.sh --check`，对缺行、空占位和未设置的
必需凭据报错；diagnose 运行只读探测，逐个报告 `credential <name>: ok | failed |
not-probed`。任何输出都不包含凭据值；格式和检查见
`.agents/knowledge/shared/credential-inventory.md`，规则见
`.agents/memory/shared/llm-credentials.md`，操作步骤见
`.agents/skills/shared/credential-setup/`。

大资产放在外部存储时，在仓库内的 `assets/` 登记稳定逻辑入口，并在
`assets/MANIFEST.yaml` 登记：用途、来源、版本、checksum、可重建性和删除 worktree
前的保留要求。维护者把目标映射写入被忽略的 `.project/assets.links`，setup 读取后在 `assets/<name>` 创建软链接；不要提交软链接或其绝对目标路径。

## Memory 与 knowledge

`.agents/memory/` 记录长期决策，`.agents/knowledge/` 记录有来源和刷新条件的
事实。两个目录的 `AGENTS.md` 只包含规则和简短索引；正文按主题拆成独立 Markdown
文件，放入 `shared/` 或 `project/`，并使用对应的 `entry-template.md` front
matter。新增或迁移条目时以 `content-registry.yaml` 为身份、归属、生命周期和摘要的唯一权威，
用 `check-development.sh --write-indexes` 生成分组索引；正文只维护内容来源、日期和适用范围。
六类目录、命名例外和 schema 2 格式见 `.agents/AGENTS.md`。registry 只记录当前状态：
没有旧清单、采纳快照或迁移表，历史在 Git 与各 release tag 里。升级支持的最老来源写在
`minimum_upgrade_source`；更老的仓库用 `template-adoption` 重新采用，而不是回放历史。
模板自用 tests/harvest 位于 project/ 但保持 template 分类。

## 分支模型与仓库可见性

模板采用 `dev` 集成、`main` 发布的双分支模型。在本地 `main` 分支运行 setup 时会初始化集成分支；设置 `CI=true`、`GITHUB_ACTIONS=true` 或 `SKIP_BRANCH_INIT=1` 可跳过。初始化和诊断使用 `BRANCH_MODEL_REMOTE`（默认 origin）及 `BRANCH_MODEL_BRANCH`（默认 dev），GitHub 设置针对所选 remote 的唯一 push URL；也可以
显式运行 `bash .agents/scripts/shared/init-branches.sh`。诊断会报告缺失项和修复命令。

采用模板时优先选择 **Private**，直到产品、筛选记录和实验结果准备公开。公开前
检查凭据、私有数据、Issue/PR 内容、日志和本机路径；模板仓库本身是公开的，向它
提交的 Issue 会显示下游仓库名称和描述，因此模板反馈只能包含通用、脱敏的复现
信息，并只说明下游是私有还是公开仓库；仅当下游公开且其维护者同意时才写出仓库名称。

## 验证策略

测试只用于验证真实风险、历史缺陷和生产接缝。不为 coverage 机械增加测试。
产品完成至少需要经过适用的 public entrypoint、真实构建或运行路径；局部测试
通过不能替代产品验收。

开发面检查使用 Python 3、PyYAML 6 和 markdown-it-py（
`python3 -m pip install 'PyYAML>=6.0,<7' 'markdown-it-py>=3,<5'`）；
在所选的 Python 环境安装依赖后运行检查。该静态检查解析已登记 skill 的 YAML
前置段并检查名称和描述，不代表实际 agent 已成功加载该 skill。第三方 skill 同样
检查，但不会自动改写其内容或许可。
检查器以 Python 的隔离模式启动；应将依赖安装到所选虚拟环境或系统环境，不能
依赖仅对用户 site-packages 可见的安装。继承命令（`check-development.sh`、
`upgrade-template.sh`、`migrate-assets.sh`、`probe-credentials.sh`）和
`diagnose-environment.sh` 按同一顺序选择 Python：设置了 `AGENTS_PYTHON` 就用它；
否则用 `.project/venv/bin/python3`（存在且可执行时，`setup-project.sh` 和
`uv venv` 把依赖装在这里）；再否则用仓库根 `.venv/bin/python3`（存在且可执行时）；
都没有时用 `PATH` 上的 `python3`。解释器拒绝
`pip install`（PEP 668 “externally managed”）时，把两项依赖装进 `AGENTS_PYTHON`
指向的虚拟环境，或装进 `.project/venv` / `.venv`，无需再导出变量。
`diagnose-environment.sh` 用选中的解释器执行 `-I -c 'import yaml, markdown_it'`
检查依赖，缺失时输出 `FAIL` 和上述处理办法。
检查器检查 Git 可见的 `.agents/` Markdown 中的相对链接和 Markdown 标题锚点；代码
块及行内代码不作为链接，外部链接不检查网络可达性。示例和历史路径应写在代码中；
第三方文档中的真实相对链接须能在采用项目中解析。registry 身份与迁移关系仍由
registry 校验，项目专属占位符应保留为代码而不是损坏链接。
Git 忽略的缓存不参与布局检查；已跟踪或未忽略的内容仍会检查。测试模块仍要求
`test_` 前缀；本模板不使用 pytest 的 `conftest.py`，需要它的采用项目应通过现有
命名例外机制声明原因，而不是放宽全部测试命名规则。

```bash
bash .agents/scripts/shared/check-development.sh
bash .agents/scripts/shared/check-shells.sh
bash .agents/scripts/shared/diagnose-environment.sh
bash .agents/scripts/shared/inspect-state.sh
```

模板仓库自己的脚本测试是 `.agents/tests/project/test_template_*.py`（只属于模板，下游
不复制）：

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s .agents/tests/project -p 'test_template_*.py'
```

直接运行 Python 入口（测试发现、单项脚本）时设 `PYTHONDONTWRITEBYTECODE=1`，
或在直接入口里设 `sys.dont_write_bytecode = True`；继承的 Shell 命令在启动
Python 前自行导出该变量。`__pycache__` 被 Git 忽略，留着不会被发现或清理，
却会让 teardown 的 `ignored source-side state` 多出内容。

升级命令的回归测试（`test_template_upgrade.py`、`test_template_upgrade_release.py`）
默认测试本仓库的 `.agents/scripts/shared/`。把 `TEMPLATE_COMMAND_DIR` 设为另一份
命令目录（含 `upgrade-template.sh` 与 `content_registry.py`）即测试那一份，例如
派生模板同步后的副本；fixture 模板仍取自本仓库的 release tag：

```bash
TEMPLATE_COMMAND_DIR=/path/to/derived/.agents/scripts/shared \
  PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s .agents/tests/project -p 'test_template_upgrade*.py'
```

合并和发布以本地检查为门禁：上述检查和初始化 `setup-worktree.sh` 是本仓库的
`issue-workflow` `<LOCAL_CHECK>`。CI 的实际步骤见 `.github/workflows/template-check.yml`：
它安装检查依赖、检查 shell 与 registry、运行 setup、diagnose 和模板测试并获取 tags；
本地还运行 `inspect-state.sh`。两者结果分别记录。有 PR 时协调者在适用的 checkout 对 PR 最新提交运行检查，把提交
SHA、每条命令的结果和 CI 状态（通过、失败、没运行）写成 PR 评论；发布 PR（`dev`
→ `main`）也一样。本地检查全部通过并经维护者批准即可合并，CI 只在 PR 上标记，
不等它，也不因它没运行（例如 Actions 因计费不能启动）而停下；CI 失败而本地通过
时写进评论和报告，由维护者决定要不要查。

`.github/workflows/template-check.yml` 只在指向 `dev`、`main` 的 PR 和推送到
`dev`、`main` 时运行，同一 ref 的新运行取消旧运行，并有超时。它是可选内容：
`issue-workflow` 的 `<CI>` 为 `no` 的项目不采用它，模板升级也不会把它加回来；
`<LOCAL_CHECK>` 不论 `<CI>` 是什么都要填。

## 产品构建与安装骨架

需要 Python 包、容器或安装入口的项目从根目录的 `pyproject.toml`、`Dockerfile`
和 `install.sh` 占位文件开始，替换项目名、依赖、基础镜像和 public entrypoint。
包清单只从产品树（默认 `src/`）收集产品代码；`.dockerignore` 排除 `.agents/`、
`.project/`、`AGENTS.md`、`CLAUDE.md` 和开发文档。非 Python、非代码或不需要镜像的
项目可以删除或改写对应骨架，并在 adoption/upgrade 迁移地图中记录取舍。

## 与模板的关系

本仓库是 `coding-agent-project-template` 的模板仓库本身；当前模板版本记录在
`.agents/content-registry.yaml` 的 `template.version`，模板自己的发布历史在
`RELEASE_NOTES.md`，而 HEAD 只保留当前版本的条目；更早的条目在各 release tag
的 `RELEASE_NOTES.md` 里。

从模板创建的项目在自己的 registry 里记录它采用的 `template.repository` 与
`template.version`，并保留自己的 `RELEASE_NOTES.md`，不复制模板的发布历史。
升级到新的模板版本用 `.agents/skills/shared/template-upgrade/`：
按[目标版本命令规程](.agents/skills/shared/template-upgrade/SKILL.md#run-the-target-release-command)先预览，再用同一份命令按 registry 升级。
跨过的每个版本（逐个从它自己的 tag 读 `git show <tag>:RELEASE_NOTES.md`）的升级段
都是 **Command only.** 且预览无冲突、无手工步骤（`Light path: yes`）时走轻量路径，否则以命令的计划为起点走完整流程。
模板每个版本的 release notes 都写在该版本的 tag 里，含
`### Upgrading a project from <上一个 tag>` 段，以 **Command only.** 开头或列出
手动步骤（`release-doc-audit` 检查）；HEAD 的 `RELEASE_NOTES.md` 只保留当前版本的
条目，旧条目不再累加。跨过的版本没有 release notes 或未命名上一个 tag 时，
命令把它列为 manual 项而不是默认完成。发现模板本身的
缺陷或缺失能力时用 `.agents/skills/shared/template-feedback/` 向上游开 Issue；
模板维护者主动收集下游已沉淀的通用实践用 `.agents/skills/project/template-harvest/`
（只属于模板仓库，下游不复制）。只有 URL 是项目专用的，其余规则通用。

派生模板是从本模板建立、自己又作为模板供其他项目使用的仓库，例如论文模板
[`paper-agent-project-template`](https://github.com/a-green-hand-jack/paper-agent-project-template)。
它的 registry 用 `template` 记录它自己和它自己的版本，并用 `template.upstream`
记录它所跟随的上游模板：

```yaml
template:
  repository: <派生模板自己的仓库 URL>
  version: <派生模板自己的 release tag>
  upstream:
    repository: https://github.com/a-green-hand-jack/coding-agent-project-template
    version: <它跟随的本模板 release tag>
```

| 仓库 | `template.repository` / `template.version` | `template.upstream` |
| --- | --- | --- |
| 本模板 | 本模板，当前模板版本 | 无 |
| 从本模板创建的项目 | 本模板，采用的 tag | 无 |
| 派生模板 | 派生模板自己，它自己的 release | 本模板和它跟随的 tag |
| 从派生模板创建的项目 | 派生模板，采用的 tag | 无 |

一个仓库跟随的模板是 `template.upstream`（有这一字段时），否则是 `template`
（本模板自身除外）。`template-adoption` 写入这一字段，`template-upgrade` 从它读取
升级的源版本并把它更新到目标 tag，`template-feedback` 用它把派生模板从上游继承的
缺陷路由到上游仓库。从派生模板创建的项目只记录该派生模板，删除复制来的
`upstream` 块；它的反馈先到派生模板，由派生模板判断是否转给上游。

## 发布

发布正文从写作入口的 `release` 草稿开始。发布前按 [release-doc-audit](.agents/skills/shared/release-doc-audit/SKILL.md) 检查版本、升级步骤和页面渲染。

本仓库的[中文图文发布草稿](RELEASE_EXAMPLE.md) 展示 v0.1.20 到 PR #114 的实际
变化，图源和静态图在 `.github/release-examples/`；它们属于模板专属 human 示例，
下游不复制，也不代表新版本已经发布。共享 skill 保持英文，下游在末尾适配段
填写受众、发布面、图像托管、仓库 URL、release notes 归属与 `RELEASE_HEADING`。

发布前检查：工作树干净、文档与行为一致、资产 manifest 可解析、环境入口可用、
适用的回归和真实运行证据已记录。运行
`.agents/skills/shared/release-doc-audit/`，处理或记录每个文档审计发现。

发布顺序固定为 **dev → main → tag → Release**，不可颠倒：

1. 在 `dev` 上准备版本（registry 的 `template.version`、只描述当前版本的
   `RELEASE_NOTES.md`），本地检查通过；
2. 开 `dev` → `main` 的 PR 并合并（或按项目规则 fast-forward/merge `main`）；
3. 在 **`main` 的合并提交**上创建 annotated tag（`git tag -a <TAG> -m <TAG> <MAIN_SHA>`）；
4. 在该 tag 上发布 GitHub Release。

绝不在 `dev` 或任何开发/worktree 分支上打 tag，也不先打 tag 再合并：tag 必须
指向 `main` 上的提交，`main` 也必须已经包含该版本的全部内容。合并回 `main`
之后，仍按下述要求更新下游项目自己的 `RELEASE_NOTES.md`；模板仓库的
`RELEASE_NOTES.md` 只记录模板版本，不作为下游版本记录。
同时检查目标发布面的实际渲染、窄屏可读性和图链接；不支持内嵌图时使用可访问的
静态图。仅本地准备时记录预览面和托管检查缺口，不为预览而发布。历史验收与最终
候选验证分别说明，保留 `### Upgrading ...` 和 **Command only.** / 编号手动步骤
的机器读取协议；草稿不改历史 release、版本号或 registry 的模板版本。

模板仓库发布前按 `.agents/skills/project/template-harvest/` 检查本版相关的下游反馈和
兼容性风险，并记录范围、结果与未知；完整经验采集按需独立运行和记录。
该 skill 只属于模板仓库，下游项目不复制，也不在自己的发布清单中引用。

## CLI 与长时运行监督

项目的 setup、run、status、monitor、checkpoint、resume、artifact 和 release
操作应通过一个稳定的 public CLI 暴露。不要让 coding agent 或 human 通过私有
Python 函数、临时 provider SDK 或第二套脚本绕过产品入口。

如果产品运行时间超过一个交互回合：

- 在 `.project/runs/` 记录 worktree、状态根、配置、版本、输出目录和进程身份；
- 在独立的 Herdr pane、tmux 或 service 中运行，不占住 coding agent 的前台上下文；
- 提供一个只读 `status` 或 `monitor` 入口，展示进度、最后活动、错误、产物和恢复提示；
- 将结构化 receipt 和日志写进当前 worktree 的状态根；
- 明确定义 stop、checkpoint、resume、retry 和 terminal failure；
- 不修改活动运行下的代码：代码修改和合并在另一个 worktree 进行；运行中的
  checkout 里的脚本必须替换时，先写新文件再 rename 覆盖，不原地编辑；向该
  checkout pull 或 merge 前先用 monitor 入口确认没有活动运行；
- 将实现完成、运行验收和最终产物验收分开报告。

通用原则和最小操作清单见 `.agents/skills/shared/cli-first-operations/` 与
`.agents/skills/shared/long-running-supervision/`。
