---
name: issue-workflow
description: Coordinate Issue work directly in dev or through confirmed Herdr dispatch, with explicit ownership, integration and close-out.
---

# Issue workflow

## Direct work in dev

Read the task and any existing Issue. Check ownership, blockers, local edits,
other writers and live runs. Resolve competing claims before editing. Preserve
unrelated changes. Initialize the checkout once with
`bash .agents/scripts/setup-worktree.sh`.

Use [engineering-change](../engineering-change/SKILL.md) to verify the affected
behavior and meet the agreed acceptance criteria. Report the result and evidence.
For an ordinary solo change, stop here. No new Issue, branch, Herdr session,
PR, handoff or separate progress record is required by this workflow.

Decide review and isolation by risk and project rules. Commit, push, open a PR
or merge only with authorization. Check visibility before external writes.
Keep secrets, private data, local paths and raw logs out of them.

Local acceptance and authorization govern delivery. Do not wait for Actions,
require a lookup, or gate delivery on a hosted result. Report an actual server
refusal without bypassing protection or repeating unchanged local checks.

## When the task calls for more

Use only the applicable sections. Apply authorized project adaptations at the end of this
file and resolve placeholders before running commands.

- Writing an Issue, PR or commit → [writing conventions](references/writing.md).
- Sharing dev, staging around unrelated edits or pulling during a run →
  [checkout safeguards](references/checkout.md#working-in-dev).
- Another writer can change acceptance inputs → [protect the inputs](references/acceptance.md).
- Multiple owners, dependent Issues, milestones or handoffs →
  [coordination](references/coordination.md). Keep active duties and evidence
  pointers in `.project/state/current-recovery.md` without duplicating receipts.
- Creating or reusing a Herdr worktree → [dispatch](references/dispatch.md).
  Confirm agent, model and effort before new dispatch. For a related Issue in
  an existing session follow [reuse](references/dispatch.md#reusing-an-existing-worktree-for-a-related-issue).
  Before messaging read [agent-communication](../agent-communication/SKILL.md).
  Workers follow [Issue session rules](references/dispatch.md#issue-session-rules).
- Reviewing or integrating a PR → [merge](references/merge.md). The dev
  coordinator owns integration and conflicts. Require maintainer approval.
- After verified delivery of a worktree → [close-out](references/close-out.md).
  Merge approval covers close-out subject to its listed exceptions.

## Adaptation slots

Before first use, write the destination project's values in the
`## In this repository` section at the end of this file, as a table of slot and
value; a slot left out takes its default. Project-specific additions to a step
go in the same section, keyed to the step (see `template-adoption` step 5). Do
not edit this table or the text above that section, and never run a command
that still contains a placeholder. Everything else in this skill is
project-neutral.

| Slot | Meaning | Default |
| --- | --- | --- |
| `<BASE>` | Repository integration branch; default source and PR target for simple Issues and final target for a parent integration PR. A declared parent may give children a different target (below). | `dev` |
| `<REPO>` | `owner/name` that owns the Issues and PRs. Pass `--repo <REPO>` to every `gh` call when the clone has no unambiguous default repository. | this repository |
| `<AGENT_KINDS>` | Herdr agent kinds this project dispatches, in preference order, and the model family each may use: Codex its OpenAI/Codex family, Claude Code its Anthropic family, Pi the family of the provider configured for it. The maintainer confirms the concrete kind for each dispatch. `herdr agent start --help` lists the installed kinds. | `codex`, `claude`, `pi` |
| `<AGENT_KIND>` | Herdr agent kind explicitly confirmed by the maintainer for this dispatch. | project choice |
| `<AGENT_ARGS>` | Arguments after `--` for the agent CLI other than provider, model and effort, such as its permission mode. Take them from that CLI's own `--help` and use only what the maintainer authorized. | none |
| `<PROVIDER_ARGS>` | The agent CLI's arguments that select the provider, written with `{provider}`; empty when the provider follows from the model. | none |
| `<MODEL_ARGS>` | The agent CLI's arguments that set the model and reasoning effort, written with `{model}` and `{effort}`. Map the tier efforts onto the values the CLI accepts; where it has no higher level, use its highest. | project choice |
| `<MODEL_SELECTION>` | How to recommend a concrete model: current series order, authoritative availability sources and candidates to propose when unavailable; the maintainer confirms the final choice. | the tier slot's value as written |
| `<MODEL_LOW>`, `<MODEL_MID>`, `<MODEL_HIGH>` | Models for the dispatch tiers (see Dispatch by difficulty), as the agent CLI names them: a model name, an alias, or a series whose newest usable member is resolved at dispatch time. | project choice |
| `<EXCLUDED_MODELS>` | Models and providers never dispatched unless the maintainer asks for one by name. | none |
| `<FALLBACK_AGENT>` | Alternative agent to propose when the selected one is unavailable; it never starts without maintainer confirmation. | none |
| `<AGENT_PREFIX>` | Short lower-case project prefix. It forms the stable task key `<AGENT_PREFIX>-issue-<N>`; agent names add role/attempt only as needed and must fit the live-name limits in [Task names](references/dispatch.md#task-names-and-identifiers). | project choice |
| `<WORKSPACE_PREFIX>` | Display form of the same project prefix, optionally upper-case; preserve its mapping to the stable task key, not a second task identity. Workspace labels append the Issue number and short topic. | `<AGENT_PREFIX>` |
| `<MERGE_METHOD>` | `gh pr merge` method flag. Close-out's ancestry check assumes a merge commit. | `--merge` |
| `<CI>` | Record whether template CI is adopted (yes, no or adopted-but-unavailable) and why. See [CI settings](references/merge.md#ci-settings). | project fact |
| `<LOCAL_CHECK>` | The project's verification commands, always filled whatever `<CI>` is. They are the local merge gate; record any differences from hosted CI. | the developer guide's verification section |
| `<PRE_MERGE_GATE>` | Optional read-only product command that must pass before merging, for example `<cmd> archive --check`. | none |
| `<ARCHIVE_CMD>` | Product command that archives and registers non-rebuildable results before a worktree is retired. | none |
| `<MONITOR_CMD>`, `<STOP_CMD>` | Product commands that list live runs started in a checkout (the dev checkout or a worktree) and stop one. Close-out stops every run the worktree started through `<STOP_CMD>`, and never through a generic process killer. | none |
