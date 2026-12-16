# 维护模板

日常开发在 `dev` 进行。先验证受影响的行为，有覆盖缺口再补测试。
外部贡献者从 fork 提交 PR，说明改动、验证方法和剩余风险。发布分支为 `main`。

## 本地检查

在仓库根目录使用 Bash、Git 和 Python 3。先激活已有的开发环境，安装
PyYAML 6 和 markdown-it-py 3 或 4。让子进程也从 PATH 找到该环境。

```bash
bash .agents/scripts/setup-worktree.sh
bash .agents/scripts/check-development.sh
bash .agents/scripts/check-shells.sh
bash .agents/scripts/diagnose-environment.sh
bash .agents/scripts/inspect-state.sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s .agents/tests -p 'test_template_*.py'
```

以上是本模板合并和发布的本地验收。升级回归需要本仓库的历史标签。
脚本优先使用 `AGENTS_PYTHON`，其次取 `.project/venv`、`.venv` 或 PATH 中的 Python。
需要核对写作表单时执行 `python3 .agents/scripts/writing.py sync`。

下游使用自己的产品检查。模板自测和标为 `scope: template` 的内容不随项目采用。
合并前按[合并流程](.agents/skills/issue-workflow/references/merge.md)核实证据。
GitHub Actions 仅供参考，排队、失败或无法查询都无需等待。排查托管任务可用
`bash .agents/scripts/diagnose-environment.sh --hosted-ci`。

## 分支模型与仓库可见性

setup 只准备本地状态。需要初始化远端时，维护者先确认起点、仓库可见性和权限，
再执行 `bash .agents/scripts/init-branches.sh`。它会创建并推送缺失的集成分支，
用已登录的 `gh` 设置默认分支。目标由 `BRANCH_MODEL_REMOTE` 和
`BRANCH_MODEL_BRANCH` 指定，默认是 `origin/dev`。

## 按需查阅

| 任务 | 入口 |
| --- | --- |
| 增加脚本、技能、决策或事实 | [开发目录约定](.agents/AGENTS.md) |
| 派遣、共用工作区或回收 | [Issue 工作流程](.agents/skills/issue-workflow/SKILL.md) |
| 管理外部资产与凭据 | [资产管理](.agents/skills/asset-lifecycle/SKILL.md) · [凭据设置](.agents/skills/credential-setup/SKILL.md) |
| 起草 Issue、PR 或提交 | [写作入口](.agents/skills/development-writing/SKILL.md) · [历史示例](.github/examples/development-writing.md) |
| 采用或升级 | [采用指引](.agents/skills/template-adoption/SKILL.md) · [目标版本命令](.agents/skills/template-upgrade/SKILL.md#run-the-target-release-command) |

## 与模板的关系

本仓库的版本在 `.agents/content-registry.yaml` 的 `template.version` 中。
派生模板用 `template.upstream` 单独登记上游地址和版本。普通项目只登记直接采用的模板。
项目自己的 README、发布历史和定制内容由项目维护者管理。

## 发布

1. 在 `dev` 准备版本号和当前版本说明。保留 `### Upgrading a project from <上版标签>`，
   写明编号手工步骤或 `**Command only.**`。历史说明从各自的标签读取。
2. 按 [template-harvest](.agents/skills/template-harvest/SKILL.md) 核对本版下游风险，
   完成本地验收。按[发布审阅](.agents/skills/release-doc-audit/SKILL.md)检查版本、
   链接、实际渲染和窄屏可读性。[历史发布示例](.github/examples/release.md)仅供参考。
3. 经授权将 `dev` 合并到 `main`，核对合并后的树和验收结果。仅在 `main` 的合并提交
   上创建 annotated tag，再发布 GitHub Release。确认远端标签、版本和发布页一致。
