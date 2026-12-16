# Release notes

## v0.1.53 — 精简日常开发与模板升级

普通产品改动已有足够验证时，可以只提交产品文件。使用说明和开发指南按需拆分，
简单项目只需维护一份面向人的 README。模板的写作和发布示例移入 `.github/examples/`。

| 操作 | v0.1.53 的变化 |
| --- | --- |
| 初始化 | setup 只准备本地状态，不创建远端分支或修改默认分支 |
| 查找开发资料 | 命令、技能、记录和测试直接放在各自目录，归属由登记表决定 |
| 验证 | 合并前可复用同一提交、相同输入和环境的有效本地结果，集成与发布另行验收 |
| 排查 Actions | 默认诊断不查询运行状态，按需加 `--hosted-ci`。远端保护规则保持不变 |

### Upgrading a project from v0.1.52

1. 按[目标版本命令规程](.agents/skills/template-upgrade/SKILL.md#run-the-target-release-command)
   提取本版完整的 `.agents/scripts/`，先用其中的 `upgrade-template.sh --check v0.1.53`
   预览。核实同名冲突、项目适配和手工项，再用同一脚本应用升级。
2. 检查项目自有脚本、CI 和文档里的旧路径。模板去掉了分类下的 `shared/` 和 `project/`，
   事实记录从 `knowledge/` 移到 `memory/`，仍用 `kind: knowledge`。本地钩子可沿用旧路径。
   `issue-workflow` 的详细流程移入该技能的 `references/`。本地适配仍留在 `SKILL.md` 末尾。
3. 新工作区默认只建 `.project/home` 和 `.project/state/`。写入运行记录、产物或清单前按需
   建目录。依赖 `worktree.env` 的调用方改用 Git 查询，已有普通文件仍会刷新。
4. 如果建仓流程依赖 setup 自动推送分支，改由维护者单独运行 `bash .agents/scripts/init-branches.sh`。
   已建立分支的项目无需重跑。保留自己的 README、发布历史和验收要求，核对产品入口和项目检查。

## Starting from this template

1. 在 GitHub 选择 **Use this template**，或从指定标签克隆后将 origin 换成自己的空仓库。
2. 运行 `bash .agents/scripts/setup-worktree.sh`。在 README 写明产品用途、安装和运行方法。
   默认产品树是 `src/`，如需更换，同步修改 README 和 AGENTS。按需保留 USER 和 DEV 指南。
3. 按[采用流程](.agents/skills/template-adoption/SKILL.md)移除标为 `scope: template` 的文件，
   包括模板自测、历史示例和本说明。核对反馈链接、写作语言及本地验收命令。
4. 首次推送前决定是否采用 `.github/workflows/template-check.yml`。不用就移除。若已采用但
   Actions 无法启动，可在首次自行推送的提交中写入 `[skip ci]`，待工作流可见后由维护者
   运行 `gh workflow disable template-check.yml --repo OWNER/PROJECT`。保留仓库原有保护要求。
