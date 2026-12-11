# Release notes

## v0.1.51 — 跨仓里程碑镜像标签收敛与外部增量快照消费防呆

### 版本变化

- **跨仓配套协作的里程碑镜像标签与总单收敛规程（[#229](https://github.com/a-green-hand-jack/coding-agent-project-template/issues/229)）**：在 `issue-workflow` 的 `Phased work` 下新增可选小节 `Optional cross-repository milestone convergence`，规范两个或多个配套仓库（如上游运行/基准/服务仓与下游分析/报告/展示仓）围绕同一截止日期协同收敛时的对称追踪拓扑：
  - 在维护者授权下通过显式 `gh` 命令于各参与仓库建立成对截止标签（如 `before-<date>` 与 `after-<date>`），不引入跨仓后台守护进程或自动批量改写脚本，且单仓独立项目完全无需创建此类标签；
  - 各参与仓库将活跃追踪收敛为精简对称主线（通常为 1 个 `before-<date>` 里程碑前闭环主线单 + 1 个 `after-<date>` 里程碑后总单），两侧里程碑后总单使用 `<OWNER/REPO>#<N>` 双向互链；
  - 被延后并入总单的原分单打上 `after-<date>` 标签、留下指向新总单的说明评论并保留原始上下文后关闭，同时在同一轮收敛中同步核查并更新配套仓库内的跨仓 Issue 引用、行内待办标注、检查清单与 `.project/state/` 等待记录（跨仓写入前先核对仓库公开/私有可见性）。
- **消费外部或跨仓增量结果快照的显式口径与可读诊断约定（[#229](https://github.com/a-green-hand-jack/coding-agent-project-template/issues/229)）**：在 `asset-lifecycle` 新增第 7 条准则与 `Consuming external or cross-repository incremental snapshots` 专节，将配套仓库或长程运行产出的共享 JSON、JSONL 与表格快照明确界定为持续追加流而非静态单次切片，禁止下游聚合、出表、绘图或导出脚本隐式假设“每个主键仅有单条已完结非空记录”：
  - **显式锁定目标批次或选择规则**：按目标批次/轮次标识、冻结清单或显式去重规则过滤，防止后续补充波次或重试静默混入同一分母；
  - **按终态完结过滤并隔离 `null` / 在跑记录**：最终汇总仅纳入已声明完结状态的条目，显式跳过或单独统计进行中及指标为 `null` 的记录，杜绝生产侧启动下一轮运行后触发数值累加类型崩溃或均值偏移；
  - **结构漂移与异常多记录可读诊断**：汇总前校验必需字段与过滤后主键基数；遇字段缺失、已完结记录残留非预期 `null` 指标或同一主键在未声明多随机种子归约规则下出现多条完结记录时，输出包含快照路径、问题主键、观测计数/状态与违反契约的可读错误并非零退出。

| 跨仓协作切面 | 原有隐含假设与摩擦 | v0.1.51 共享防呆规程 |
| --- | --- | --- |
| 截止日前后跨仓 Issue 收敛（`issue-workflow`） | 生产仓单侧合并延后总单并关闭分单后，消费仓待办仍指向已关闭旧单且缺少对称截止标签 | 两侧对称 `before-<date>` / `after-<date>` 标签 + 里程碑后总单双向互链 + 同轮同步配套仓待办与等待引用（单仓项目零影响） |
| 消费外部增量快照（`asset-lifecycle`） | 默认每个主键仅有一条非空完结记录；生产仓追加下一轮在跑 `null` 记录即触发类型异常或混算分母 | 显式锁定批次/轮次 + 完结态过滤与 `null`/在跑隔离 + 字段缺失或重复完结主键可读诊断退出 |

### 用户影响

采取「生产运行仓 + 分析/报告/展示消费仓」双仓或多仓协作的项目在冲刺收敛与跨阶段并行推进时，可直接复用统一的跨仓里程碑对称收敛协议与增量快照消费契约，消除悬空跨仓引用、在跑 `null` 记录导致的汇总脚本崩溃及跨波次分母混算。单仓项目、既有共享脚本命令行接口、退出码契约与 `content-registry.yaml` schema 2 均保持 100% 向后兼容，无任何强制迁移负担。

### 验证与边界

本版在本地 `dev` 分支通过 `setup-worktree.sh`、`check-development.sh`（137 项注册记录、六类目录、链接与索引一致）、`check-shells.sh`（11 个 Shell 文件）、`diagnose-environment.sh`、`inspect-state.sh` 及全部 207 项模板单元测试（含共享技能项目无关性与无 `## In this repository` 残留校验、增量快照消费器在追加在跑 `null` 波次/重复完结主键/缺失字段下的过滤与可读诊断契约单测，以及 `v0.1.50 -> v0.1.51` 等全量历史版本升级回归），并对公开派生模板 `a-green-hand-jack/paper-agent-project-template` 当前 `dev` 快照完成只读升级接缝风险核查。关联反馈：[#229](https://github.com/a-green-hand-jack/coding-agent-project-template/issues/229)。

### Upgrading a project from v0.1.50

**Command only.** 按[目标版本命令规程](https://github.com/a-green-hand-jack/coding-agent-project-template/blob/v0.1.51/.agents/skills/shared/template-upgrade/SKILL.md#run-the-target-release-command)执行升级即可自动更新 `issue-workflow` 与 `asset-lifecycle` 的共享部分，并完整保留各项目的 `## In this repository` 本地适配段。

[完整版本比较](https://github.com/a-green-hand-jack/coding-agent-project-template/compare/v0.1.50...v0.1.51)

## v0.1.50 — 公开展示面审计、同文件零扰动暂存、配额降频与磁盘高水位巡检

### 版本变化

- **公开展示面与开发面分离及自明性审计（[#225](https://github.com/a-green-hand-jack/coding-agent-project-template/issues/225)）**：新增可选共享技能 `public-showcase-audit`（`.agents/skills/shared/public-showcase-audit/`，含 `references/showcase-cases.md` 对照改写案例），并在 `development-writing` 与 `release-doc-audit` 补充省略安全的行内路径路由：
  - 明确公开展示面必公开科学契约与必剥离工程管线细节对照表，摒弃教学腔与防御性工程自辩；
  - 区分有大模型参与的角色指令与零大模型参与的确定性验证源码（直接公开高亮核心代码并标明 `Zero LLM`），确立同目录 `<stem>.md` 英文权威运行输入 + `<stem>.<locale>.md`（如 `.zh.md`）读者译本配对、运行时容器物理剥离译本及四项结构/脱敏不变量单测；
  - 确立多波次题库扩充下「排行榜对称分母锚定不可变冻结批次清单」与「题库目录全量即时上线」解耦规则，以及任务拓扑卡、轨迹叠加缩略图、「严苛合规率实心条 + 表面完成率虚线底条」同轴对比图与亮暗主题柔和代码底色规范；
  - 规定导出黑名单单测 + 无头浏览器渲染截图实看双门禁，并补充 GitHub Pages 双孤儿分支首次 API 激活、`raw.githubusercontent.com` 懒加载缓存破坏参数、`1,024 MB` 单站上限多仓分片 `HTTP 200` 抽检与自定义 DOM 下拉组件四项平台检查。
- **共享检出同文件交错改动的零磁盘扰动暂存与纯快照门禁（[#226](https://github.com/a-green-hand-jack/coding-agent-project-template/issues/226)）**：`issue-workflow` 的 `Shared boundaries` 补充多会话在共享 `dev` 检出同时编辑同一公共文件不同区块时的提交隔离规程——禁止用 `git stash`、`git checkout --` 或覆盖磁盘源文件拆分他人改动，改以 `HEAD:<path>` 内存合成后通过 `git hash-object -w --stdin` 与 `git update-index --cacheinfo` 直接写入暂存索引；只要工作区仍残留其他会话未暂存修改或未跟踪文件，提交推送前须通过 `git checkout-index --prefix="<tmpdir>/" -a` 导出纯暂存快照并在隔离索引下独立跑通 `check-development.sh` 与 `<LOCAL_CHECK>`。
- **跨渠道配额重置账本、降频巡检与禁用凭据硬阻断（[#227](https://github.com/a-green-hand-jack/coding-agent-project-template/issues/227)）**：
  - `long-running-supervision` 第 7 条区分瞬时传输错误与滚动/周期配额窗口耗尽，要求停止已耗尽渠道的高频轮询，在 `.agents/knowledge/project/` 维护带 `refresh_after` 的已完成范围、各渠道重置时间尾项与外部硬件门控账本，并将巡检频率下调对齐至最早重置窗口；
  - `provider-cost-routing`、`llm-credentials`、`credential-inventory` 与 `probe-credentials.sh` 协同支持在项目 `credentials.yaml` 行级标记 `status: paused | excluded`（强制附带 `reason:`）：产品运行入口须 fail-closed 拒绝调用停用凭据，`probe-credentials.sh` 在 `--check` 中校验原因并在探测模式下跳过网络请求（输出 `not-probed`，由 `diagnose-environment.sh` 归为 `skip`），无需改动整机共享凭据文件。
- **磁盘高水位预警、外置子目录指针挂载巡检与删源窗口双目录读取（[#228](https://github.com/a-green-hand-jack/coding-agent-project-template/issues/228)）**：
  - `diagnose-environment.sh` 对仓库根、`.project`、`.project/*-dir` 单行绝对路径指针及 `assets.links`/`assets/*` 目标按挂载点去重检查字节与 Inode 占用率（兼容 Linux 与 macOS 9 列 `df -Pi`，默认阈值 `DISK_WARN_PCT=90`），超阈值输出非阻断 `warn` 并维持退出码不变；
  - `inspect-state.sh` 按挂载点去重报告上述外置挂载盘的字节与 Inode 概览，并在 `## containers mounting this worktree` 中对宿主机源路径已移走或不存在的容器追加 `(source path missing on host)` 提示（保持 `exit 3` 门禁契约不变）；
  - `product-state-root` 与 `asset-lifecycle` 补充 `.project/<name>-dir` 单一路径解析器、`migrate-project.rules` 登记约定，以及人工确认删源前并存窗口内「指针先行切向新盘止涨 + 读取侧按 `[外置指针目录, 本地默认子目录]` 优先级扫描并按主键去重」的无损切换模式。

### 用户影响

维护公开基准排行榜或评测展示站的项目可按需启用 `public-showcase-audit` 守住展示面脱敏、双语同步与分母对称；不具备公开展示站的项目无需引入任何额外文件或依赖。多会话共享 `dev` 并行提交、跨天多渠道配额等待及大容量外置数据盘卸载场景获得开箱即用的防破红、防误扣费与磁盘水位预警支持。本次更新保持 `content-registry.yaml` schema 2、既有 `credentials.yaml` 默认行语义及共享脚本退出码契约完全向后兼容。

### 验证与边界

本版在本地 `dev` 分支通过 `setup-worktree.sh`、`check-development.sh`（137 项注册记录、六类目录、链接与索引一致）、`check-shells.sh`（11 个 Shell 文件）、`diagnose-environment.sh`（在本机 `/` 分区 92% 水位下实测输出非阻断 `warn` 且退出码为 `0`）、`inspect-state.sh` 及全部 206 项模板单元测试（含 `public-showcase-audit` 省略兼容性、同文件交错改动零磁盘扰动暂存与纯暂存快照捕获缺失符号、`credentials.yaml` 的 `paused`/`excluded` 零网络探测与原因校验、Linux 与 macOS 9 列 `df -Pi` 高水位桩测试、外置 `*-dir` 挂载点去重与悬空容器源路径标注，以及 `v0.1.49 -> v0.1.50` 等全量历史版本升级回归；顺带补齐 `upgrade-template.sh` 连续版本升级下 `path_mappings` 已映射 Markdown 基底比较与多引用目录测试夹具）。关联反馈：[#225](https://github.com/a-green-hand-jack/coding-agent-project-template/issues/225)、[#226](https://github.com/a-green-hand-jack/coding-agent-project-template/issues/226)、[#227](https://github.com/a-green-hand-jack/coding-agent-project-template/issues/227)、[#228](https://github.com/a-green-hand-jack/coding-agent-project-template/issues/228)。

### Upgrading a project from v0.1.49

**Command only.** 按[目标版本命令规程](https://github.com/a-green-hand-jack/coding-agent-project-template/blob/v0.1.50/.agents/skills/shared/template-upgrade/SKILL.md#run-the-target-release-command)执行升级即可自动更新共享脚本、技能、知识与记忆条目，并保留各项目的 `## In this repository` 适配段；构建公开展示站或评测看板的项目可按升级报告的 `new optional content` 提示按需提取采用 `public-showcase-audit`，无公开展示面的项目直接保持省略即可。

[完整版本比较](https://github.com/a-green-hand-jack/coding-agent-project-template/compare/v0.1.49...v0.1.50)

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
