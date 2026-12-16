# 用户指南

这里描述最终用户如何安装、运行和使用本项目。

当前模板只提供项目骨架；创建新项目后，应在这里补充稳定的用户入口、配置、
环境变量、输出位置和故障处理。不要把 coding agent 的内部规则写在这里，
也不要把项目开发讨论复制到这里。

## 选择反馈入口

先看页面左上角的仓库名。反馈下游产品时，从该产品所在仓库进入。

| 你要做的事 | 在当前仓库从哪里开始 | 何时有结果 |
| --- | --- | --- |
| 问“从 release tag 创建项目后怎样升级？” | Discussions → Q&A | 提问者或维护者标记能解决问题的回答。 |
| 讨论“多个维护者是否需要一个版本看板？” | Discussions → Ideas | 维护者总结选择及理由；需要实施时回帖给出 Issue。 |
| 报告“运行升级命令后已有反馈链接消失” | Issues → New issue → Bug | 给出版本、复现步骤、预期和实际结果。 |
| 提出“在升级输出中列出需审阅的链接”，并能说明验收方式 | Issues → New issue → Feature | 维护者确认范围后即可排期。 |

仓库没有 Discussions 标签时，按本项目 README 的联系说明提问，也可以进入本仓库的 Issues。
本模板上游接收有关**模板自身**的提问和设计建议。[模板上游讨论区](https://github.com/a-green-hand-jack/coding-agent-project-template/discussions)

## 选择模板版本

普通使用从 GitHub 的 **Use this template** 开始，它使用默认分支的最新版本。
需要固定版本时，从 release tag 克隆，再替换为新项目的 remote；具体命令和其余
起步手续见根目录 [RELEASE_NOTES.md](RELEASE_NOTES.md) 的 `## Starting from this template`。

创建下游仓库时优先选择 **Private**，并在首次推送前确认目标仓库和可见性。
如需设置集成分支，按[起步步骤](RELEASE_NOTES.md#starting-from-this-template)单独初始化。准备公开前，检查凭据、私有数据、日志、本机路径以及 Issue/PR 内容。

下游项目发现模板的跨项目缺陷或改进点时，按照
`.agents/skills/shared/template-feedback/` 的说明向模板仓库提交 Issue，附上
模板版本、复现步骤、影响范围和建议的通用修复。

## 改造已有项目

如果已有项目还没有采用本模板，可以把下面的 prompt 交给该项目中的 coding
agent。它会先检查仓库并给出迁移地图；涉及本地规则或产品行为时，等你批准后
才修改：

```text
请使用本仓库采用的 template-adoption skill，把当前项目迁移到
https://github.com/a-green-hand-jack/coding-agent-project-template 的 <TEMPLATE_TAG>。
先读取当前仓库的 AGENTS.md、开发文档、git 状态、入口、运行状态和资产布局，
再读取目标模板的 release notes、AGENTS.md 和相关 shared skills。不要替换产品
代码、项目历史、领域文档、现有测试或项目专属 memory/knowledge/skills。
先输出 adopted/adapted/preserved/rejected 的迁移地图、冲突和验收计划，等待
我的批准；批准后在 Issue branch 中实现，并运行 setup、diagnose、public CLI
和适用的 seam checks。最后报告迁移文件、保留内容、证据和未解决风险。
```

## 升级已有模板项目

如果项目已经采用旧版本模板，把下面的 prompt 交给 coding agent。升级必须保留
下游项目自己的产品和定制：

```text
请使用本仓库采用的 template-upgrade skill，把当前项目从登记的模板版本升级到
https://github.com/a-green-hand-jack/coding-agent-project-template 的 <TEMPLATE_TAG>。
先检查当前 template registry、git 状态、Issue、memory、knowledge、skills、
资产和 worktree 状态。按 template-upgrade 的 “Run the target release command” 从所跟随
仓库取得目标 tag 的完整命令目录，用其中的脚本执行 --check 并报告计划。
低于目标版本声明的 minimum_upgrade_source 时改走 template-adoption。
计划给出 Light path: yes 时走轻量路径：在 Issue branch
中运行该命令和项目检查，然后开 PR。否则以计划为起点输出逐路径迁移地图，区分
shared addition、required adaptation、local conflict、obsolete behavior 和
intentionally skipped change；涉及冲突、公开行为或资产路径时等待我的批准。
批准后在 Issue branch 中只应用批准的变化，更新 CLAUDE.md、AGENTS.md 层级、
registry 和模板版本，运行 setup、diagnose、public CLI、seam checks 及适用的
长时运行监督验证，最后报告证据和风险。
```
