# Coding-Agent Project Template

给需要与 coding agent 协作的项目提供一个可升级的起点。产品代码放在 `src/`，
开发工具集中在 `.agents/`，本地状态写入 Git 忽略的 `.project/`。
日常修改从产品行为和已有测试开始。简单项目可以只维护一份面向用户的 README。

## 快速开始

**新项目**可用 GitHub 的 **Use this template** 创建仓库，或从
[正式版本](https://github.com/a-green-hand-jack/coding-agent-project-template/releases/latest)
起步。在仓库根目录执行一次本地初始化。

```bash
bash .agents/scripts/setup-worktree.sh
```

随后把本页换成产品介绍、安装方法和一个能运行的例子。请参照
[新项目清单](RELEASE_NOTES.md#starting-from-this-template)处理模板专用内容。
初始化不会推送分支或更改 GitHub 设置。

**已有项目**可按[首次采用](.agents/skills/template-adoption/SKILL.md)或[升级流程](.agents/skills/template-upgrade/SKILL.md)操作。写论文请从
[论文模板](https://github.com/a-green-hand-jack/paper-agent-project-template)开始。

## 目录

| 位置 | 用途 |
| --- | --- |
| `src/` | 产品代码、配置和运行入口。可换成项目自己的产品树 |
| `AGENTS.md` | Agent 的工作边界，`CLAUDE.md` 指向同一份文件 |
| `.agents/` | 脚本、技能、记录和开发检查，按需建立 |
| `.project/` | 当前工作区的本地状态和构建产物，不提交 |
| `assets/` | 大型外部资产的清单和本地链接 |

产品应能独立构建和运行。按需替换或移除 Python、容器和安装脚本骨架。
只有使用说明或开发流程需要单独展开时，才保留 `USER.md` 或 `DEV.md`。

## 参与维护

本地检查见本仓库的 `DEV.md`。[版本变化与升级步骤](RELEASE_NOTES.md) ·
[使用讨论](https://github.com/a-green-hand-jack/coding-agent-project-template/discussions) ·
[报告模板问题](https://github.com/a-green-hand-jack/coding-agent-project-template/issues/new/choose)

反馈下游产品问题时，请使用该产品的反馈入口。向本公开仓库报告模板问题前，先去掉私有信息。
