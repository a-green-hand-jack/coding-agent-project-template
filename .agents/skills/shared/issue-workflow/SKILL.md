---
name: issue-workflow
description: Coordinate Issue work directly in dev or through confirmed Herdr dispatch, with explicit ownership, integration and close-out.
---

# Issue workflow

Use this skill to scope, implement, coordinate and deliver Issue work. The
maintainer and coordinator may work directly in the dev checkout or dispatch an
isolated Herdr worktree according to the task and checkout state; size alone
never mandates isolation. Issue, review and PR needs are decided independently.
Check live runs, concurrent writers and existing edits before modifying dev;
preserve other people's work. Commit, push, PR and merge require authorization.
A dispatched issue agent owns its assigned scope and delivery; the coordinator
in dev owns integration of PRs and conflicts. A related new Issue can be assigned
to the same existing agent and worktree with explicit scope, ownership and
delivery; reuse alone does not trigger a new dispatch or confirmation, and
follows the branch boundary in [Reusing an existing worktree for a related Issue](#reusing-an-existing-worktree-for-a-related-issue).

Before sending an Issue handoff or follow-up, read the shared
[`agent-communication`](../agent-communication/SKILL.md) skill. It separates
the pane, agent session and conversation/thread, selects Codex's native queue
when its thread is known, and defines the confirmation and stalled-send
evidence required by this workflow.

First establish scope, ownership, blockers and acceptance. Direct dev work follows
[Choosing where to work](#choosing-where-to-work) without requiring Herdr, a
branch, Dispatch fields, a worker or PR. Run **Start** only when dispatching a
worktree, **Merge** only for an authorized PR, and **Close-out** only for an
existing worktree after verified delivery. Merge approval covers its close-out
subject to the listed exceptions; direct work has no worktree to retire.

## Several coordinators

The dev checkout may host several coordinators at once, each in its own Herdr
pane; their number is not limited. Each claims one Issue, with its sub-Issues,
and owns it to the end: directly or through any authorized dispatch, review,
integration and worktree close-out that actually apply. Throughout
this skill, *the coordinator* is the one that claimed the Issue at hand.

- One claimant per Issue. A coordinator acts only on the worktrees, sessions,
  PRs and branches of the Issue it claimed; another coordinator's are only read.
- A sub-Issue belongs to the coordinator that claimed its parent.
- An Issue another coordinator claimed is not touched. Taking it over, also
  from a claimant whose pane is gone, is the maintainer's decision.
- An Issue that depends on one another coordinator claimed is recorded with
  accurate blocked-by relations ([Phased work](#phased-work)). Its blocked scope
  waits for the required delivery. Do not enter its worktree or press its
  session; use the maintainer for cross-coordinator routing unless explicitly
  authorized. Its claimant re-evaluates readiness after delivery.
- The dev checkout is common ground; see the shared dev checkout rules under
  [Shared boundaries](#shared-boundaries).

### Claim

For direct dev work, identify the responsible owner and check for conflicting
claims through the available Issue and checkout state; no Herdr name or Dispatch
section is required. Resolve an existing claim before editing. The following
steps apply when coordinating a Herdr dispatch.

1. Have a name others can find in Herdr. If
   `herdr agent get "$HERDR_PANE_ID" | jq -r .result.agent.name` prints `null`,
   name your own pane's agent, unique on the Herdr server:
   `herdr agent rename "$HERDR_PANE_ID" <AGENT_PREFIX>-coord-<N>`.
2. Check that nobody holds the Issue: the Dispatch section of
   `gh issue view <N> --repo <REPO> --json body --jq .body` has no
   `- coordinator:` line, or the line names you. A sub-Issue is claimed only by
   the parent's claimant. If someone else holds it, stop and tell the maintainer.
3. Write `` - coordinator: `<name>` `` as the first line of the Issue's Dispatch
   section, creating the section if needed (edit the body through a file, as in
   [Dispatch by difficulty](#dispatch-by-difficulty)). Read the body again
   before dispatching. There is no lock, so two claims can cross: whichever
   coordinator finds another name on that line, now or later, stops and reports
   to the maintainer.

### See what the other coordinators are doing

These commands only read:

```bash
# open Issues and their claimants
gh issue list --repo <REPO> --state open --limit 100 --json number,title,body \
  --jq '.[] | select(.body | test("(?m)^- coordinator:")) | "#\(.number) \(.body | capture("(?m)^- coordinator: (?<c>.*)$").c) \(.title)"'
# one Issue: its Dispatch section (claimant, sessions, branches) and sub-Issues
gh issue view <N> --repo <REPO>
gh pr list --repo <REPO> --state open
# coordinators and Issue sessions running now, and their state
herdr agent list | jq -r '.result.agents[] | select((.name // "") | startswith("<AGENT_PREFIX>-")) | "\(.name) \(.agent_status) \(.pane_id)"'
# this repository's worktrees, their branches and open workspaces
herdr worktree list --workspace "$HERDR_WORKSPACE_ID" \
  | jq -r '.result.worktrees[] | "\(.branch) \(.open_workspace_id // "-")"'
```

`herdr agent read <name> --source visible` shows a session's screen. Never
prompt, send keys to, rename, focus or close another coordinator's agent or its
Issue sessions.

### Coordinator handoff

When the main-checkout coordinator retires, hands over a shift or switches to a
different coding-agent client:

1. **Harvest client-private memory first.** Follow
   [`project-memory-governance`](../project-memory-governance/SKILL.md#harvesting-client-private-memory)
   so durable maintainer decisions and workflow boundaries live in `.agents/`
   rather than only in the outgoing client's local storage.
2. **Write a handoff record under `.project/state/`.** Include:
   - the overall goal and current milestone;
   - the current branch, checkout state, live runs and open Issues/PRs;
   - active collaborator/worker session addresses and pane/thread mappings
     (kept local under `.project/state/`, never in public Issues);
   - hard boundaries and off-limits paths, branches or actions;
   - the top three next actions in priority order;
   - the required repository documents to read first.
3. **Verify before retiring the outgoing session.** The incoming coordinator
   starts with a read-only check of the handoff record, branch, status, live
   runs and open Issues/PRs, then restates the core goal, current state, top
   priorities and off-limits boundaries in its own words. Keep the outgoing
   coordinator open until the maintainer confirms the takeover; once confirmed,
   close the outgoing session and leave the updated handoff record in
   `.project/state/`.

## Choosing where to work

Direct work in dev is a normal path for an Issue or another authorized task.
Inspect the branch, status, live runs and concurrent work before editing; do not
stage, overwrite or remove unrelated changes. Agree on scope and acceptance
appropriate to risk. Use a worktree when isolation or parallelism is useful,
not simply because a change spans files. When a running process consumes the
checkout, observe the optional `long-running-supervision` skill, when this
repository adopts it, before changing its inputs. Run
appropriate checks and report evidence; no path automatically authorizes Git
delivery. When dispatching, follow Start and the maintainer confirmation below.
In the canonical dev checkout, keep `.project/state/current-recovery.md` as a
concise pointer to active duties and existing evidence, preserving concurrent
owners' entries. It is a navigation index, not a second event or receipt store.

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
| `<AGENT_PREFIX>` | Short lower-case project prefix. It forms the stable task key `<AGENT_PREFIX>-issue-<N>`; agent names add role/attempt only as needed and must fit the live-name limits below. | project choice |
| `<WORKSPACE_PREFIX>` | Display form of the same project prefix, optionally upper-case; preserve its mapping to the stable task key, not a second task identity. Workspace labels append the Issue number and short topic. | `<AGENT_PREFIX>` |
| `<MERGE_METHOD>` | `gh pr merge` method flag. Close-out's ancestry check assumes a merge commit. | `--merge` |
| `<CI>` | Whether the project adopts the template's optional `.github/workflows/template-check.yml`. `yes`: adopted; its result is read and noted on the PR, never waited for and never a condition (see Merge). `no`: that workflow is left out (`template-adoption` step 3). `adopted-but-unavailable`: adopted, but hosted CI cannot start here — billing, a spending limit or no Actions minutes — so each push leaves a red run that never began; follow the first-push instructions when starting a repository. Once GitHub recognizes the workflow, `gh workflow disable template-check.yml --repo <REPO>` stops those runs and `gh workflow enable template-check.yml --repo <REPO>` restores them once Actions can start, with `<LOCAL_CHECK>` the gate throughout. Record which of the three holds and why. Keep branch protection and rulesets aligned with this boundary: do not put heavy jobs that download large external packages or depend on flaky mirrors into `required_status_checks` (especially with `enforce_admins` enabled), or merges can deadlock even when `<LOCAL_CHECK>` passes; where a downstream project does enforce a heavy check, cache its dependencies and consolidate checks sharing that environment into one job. `diagnose-environment.sh` checks `main` and the integration branch read-only and warns on configured `required_status_checks`. | project fact |
| `<LOCAL_CHECK>` | The project's verification commands, always filled whatever `<CI>` is. They are the local merge gate; record any differences from hosted CI. | the developer guide's verification section |
| `<PRE_MERGE_GATE>` | Optional read-only product command that must pass before merging, for example `<cmd> archive --check`. | none |
| `<ARCHIVE_CMD>` | Product command that archives and registers non-rebuildable results before a worktree is retired. | none |
| `<MONITOR_CMD>`, `<STOP_CMD>` | Product commands that list live runs started in a checkout (the dev checkout or a worktree) and stop one. Close-out stops every run the worktree started through `<STOP_CMD>`, and never through a generic process killer. | none |

### Task names and identifiers

Use one stable `<TASK_KEY>` = `<AGENT_PREFIX>-issue-<N>` across the layers. Derive
display names for their purpose; never derive IDs or paths from them:

| Layer | Name | Identity to record |
| --- | --- | --- |
| Git / worktree | `<type>/issue-<N>-<slug>`; keep Herdr's returned directory | branch, returned worktree path and repository |
| Herdr workspace | `<WORKSPACE_PREFIX>-issue-<N> <short topic>` | returned workspace ID |
| Herdr tab | `<TASK_KEY> <role>`; name even a single tab, not just `1` | returned tab ID and its workspace |
| Herdr agent | `<TASK_KEY>` for the sole worker; append a short role for multiple agents | live name and pane ID |
| Native session | same task key and role where supported; optional topic in display title | actual native name and thread/session ID |

Roles may be `implement`, `review` or `tests`. Herdr agent names must match
`[a-z][a-z0-9_-]{0,31}` and be unique on the server. Before start or rename,
validate the complete name including role/attempt suffix: at most 32 characters
and no live collision. Reject an invalid name and choose a recorded alias first.
Choose a short project prefix
that leaves room for Issue, role and attempt; if it cannot fit, explicitly record
an abbreviated alias to the full task key, never silently truncate or collide.
Coordinators use `<AGENT_PREFIX>-coord-<parent-or-topic>` under the same limits.
Re-dispatch preserves the task key and records the new native ID and attempt;
while an old agent is live, append a short unique suffix such as `-a2`. Keep the
old mapping until its responsibilities end.

Resolve native naming from the [dated client capability record](../../../knowledge/shared/agent-session-messaging.md)
and installed CLI. Use only an available, authorized naming surface with safe
input state; otherwise record the thread ID to Herdr name mapping. Never invent
a flag or infer a native address from a display name.

Start records planned names, then verifies actual workspace/tab/agent/native
names and returned IDs after launch in Dispatch and `.project/state/`. Only
rename sessions this Issue manages; never batch-rename existing downstream work.
The handoff carries the mapping, role, attempt and target branch so a receiver
can distinguish a display title from an address.

Example mapping (illustrative returned IDs, not live targets):

| Task / attempt | Branch / worktree | Workspace | Tab | Herdr agent / pane | Native session |
| --- | --- | --- | --- | --- | --- |
| `demo-issue-42`, implement, 1 | `feat/issue-42-import`; Herdr-returned path | `DEMO-issue-42 Import` / `w42` | `demo-issue-42 implement` / `w42:t1` | `demo-issue-42` / `w42:p1` | `demo-issue-42 implement` / returned thread A |
| same task, review, 1 | same Issue worktree, authorized read-only review | same workspace / `w42` | `demo-issue-42 review` / `w42:t2` | `demo-issue-42-review` / `w42:p2` | `demo-issue-42 review` / returned thread B |
| same task, implement, 2; first worker still live | same branch/path, handover before writes | same workspace / `w42` | `demo-issue-42 implement a2` / `w42:t3` | `demo-issue-42-a2` / `w42:p3` | naming unavailable: map thread C to `demo-issue-42-a2` |

The last row is a re-dispatch, recorded with its agent/provider/model/effort and
reason. It never lets two workers edit the same state concurrently: hand over
write ownership first, or use separately authorized isolation. Retain thread A's
mapping and duties until closed; changing a display name never transfers them.

## From a discussion to an Issue

Use the destination project's published channel. On GitHub, Q&A suits a usage
question and Ideas suits an open design choice. A reproducible bug or a bounded
feature can go straight to the repository's Issue form. With Discussions off,
use the project's existing support channel or Issues.

The maintainer following a design discussion summarizes the decision, reason
and remaining questions there. Search existing Issues first. If implementation
is agreed, link an existing Issue or create one with scope, acceptance and the
discussion URL. Reply to the discussion with the Issue link. For a resolved
usage question, mark the helpful answer when permitted. Record enduring changes
in the project document that owns the behavior.

## Writing conventions

Use [development-writing](../development-writing/SKILL.md) for the common
reader/evidence principles and the Issue, PR, comment and commit guidance.
Its [examples](../development-writing/references/four-cases.md) illustrate
ambiguous acceptance, conflicting records and head-specific evidence without
changing this workflow's acceptance or authorization gates.

A project declares how it writes in one place, the `writing:` block of
`.agents/content-registry.yaml`:

```yaml
writing:
  language: <working language>
  issue_sections: <first section>, <second section>, ...
```

- `language`: the working language of Issues, PRs, review and Issue comments,
  the Issue-specific section of a handoff prompt, and the human documents
  (the project's developer guide and release notes, whatever they are named).
  Commit messages use it too unless the project's `development-writing`
  adaptation explicitly chooses a different commit language or convention.
- `issue_sections`: the authority for the opening headings and their order.
  Use the local forms or the development-writing draft command. The template's
  GitHub forms are project-owned and reach downstream users as review diffs.
- Text the template ships keeps the template's language and is never
  translated: the text of shared skills and memory records above their
  `## In this repository` section, script output, and the fixed markers other
  tools read (such as the release notes' upgrade-section marker). Slot values
  and additions in that section may use the working language.
- Without the block, or without a field, nothing is declared for it: each file
  keeps the language it has, and Issues follow the forms' fields.

`new-agent-prompt.sh` prints the declaration into every handoff,
`template-adoption` writes the block, and `template-upgrade` never changes it.

## Phased work

Work that has several phases, each needing its own review, is one parent Issue
with one sub-Issue per phase, so that progress is checked off phase by phase.

1. The parent Issue holds the goal, the phases and a checklist with one line
   per phase (`- [ ] #<C> <phase>`). Phasing does not change scope: every phase
   stays part of the parent's plan. The parent closes only after every phase and
   parent acceptance obligation is fulfilled and the final delivery reaches
   `<BASE>`. The checklist says what the phases are; what must wait for what is
   recorded as blocked-by for implementation (step 3), with acceptance-only
   waits identified separately in the acceptance plan.
2. Each phase is a sub-Issue with its own scope and acceptance, linked to the
   parent with GitHub's sub-issue relation. Choose direct work, reuse or a
   confirmed dispatch for each; apply [Start](#start), [Merge](#merge) and
   [Close-out](#close-out) only when their worktree/PR exists. A PR says
   `Closes #<C>` and names the parent. A sub-Issue says who it belongs to;
   blocked-by says what comes first.
3. Before splitting, decide for every two sub-Issues which relation holds, and
   record and dispatch it as the table says:

   | Relation | Record | Dispatch |
   | --- | --- | --- |
   | Parallel: the two are unrelated. | Only the parent link. | Start together. |
   | Serial: B needs the merged code of A. | `gh issue edit <B> --add-blocked-by <A>` | Start B from its updated target after the required A delivery is verified; unrelated cleanup waits do not delay it. |
   | Synchronous: both must land together, because `<BASE>` breaks if either merges alone (an interface changed with all its callers). | Keep one sub-Issue/PR, or explicitly declare the parent integration branch and joint acceptance below. | Never deliver a partial set to `<BASE>`; the parent gate covers the complete set. |
   | Asynchronous: B can implement against A's fixed interface, but integrated acceptance needs A's merged behavior. | Fix the interface in the parent or an interface sub-Issue first. Keep implementation blockers distinct from acceptance dependencies in the parent and child acceptance plans. | Start only the independently implementable scope; after A merges, sync the current target, resolve conflicts and run the integrated acceptance. Never report B fully complete before that. |

4. The coordinator that claimed the parent claims every sub-Issue and chooses
   direct work, an existing session or a confirmed worktree dispatch. A sub-Issue starts when it has no open blocker
   (check blocked-by as in [Start](#start)); it does not wait in arrival order
   ([Independent Issues run in parallel](#independent-issues-run-in-parallel)).
   Every sub-Issue starts from its latest declared PR target: normally `<BASE>`,
   or the parent's integration branch below, never an arbitrary sibling branch.
   A fixed interface permits early implementation only when it can progress
   independently; it does not bypass a real open blocked-by. If one Issue mixes
   ready implementation and blocked integration, split the ready work into an
   accurately linked sub-Issue and keep the blocked acceptance scope waiting.
5. Link and relate Issues with `gh` (`gh issue create --help`,
   `gh issue edit --help`); the Issue number is the argument, a URL also works:

   ```bash
   # a sub-Issue of <P>, at creation or afterwards
   gh issue create --repo <REPO> --parent <P> --title ... --body-file ...
   gh issue edit <C> --repo <REPO> --parent <P>          # or: gh issue edit <P> --add-sub-issue <C>
   # <B> waits for <A>, at creation or afterwards
   gh issue create --repo <REPO> --blocked-by <A> --title ... --body-file ...
   gh issue edit <B> --repo <REPO> --add-blocked-by <A>  # or: gh issue edit <A> --add-blocking <B>
   # read them
   gh issue view <N> --repo <REPO> --json parent,subIssues,blockedBy,blocking
   # count of blockers that are still open (0: ready to start)
   gh issue view <N> --repo <REPO> --json blockedBy --jq '[.blockedBy.nodes[] | select(.state=="OPEN")] | length'
   ```

   `--remove-parent`, `--remove-sub-issue`, `--remove-blocked-by` and
   `--remove-blocking` undo a link. Closing a blocker does not remove the link;
   the reader counts only blockers whose `state` is `OPEN`. GraphQL's
   `issueDependenciesSummary { blockedBy }` also gives that count.

### Optional parent integration branch

Simple Issues continue to target `<BASE>`. For children that need joint review
or acceptance, the parent may declare a named integration branch. Record before
dispatch: parent goal and claimant, branch and starting `<BASE>` SHA, each child
PR's base, the final integration-to-`<BASE>` PR, joint acceptance and its owner,
and responsibility for archiving, dependency notifications and cleanup. These
records grant no commit, push, merge or cross-session permissions.

When a parent integration worktree is needed, create it with Herdr from
`<BASE>` and use its returned workspace and path. For each child, choose direct
work, reuse of an existing authorized session, or a newly confirmed dispatch;
record its declared target. No new scheduler is involved. Child PRs merge into the declared
integration branch; they do not deliver the parent to `<BASE>`. Recheck the latest
integration head after each merge and notify authorized dependent workers with
the exact head, scope and remaining acceptance dependencies.

In Start and Merge below, `<TARGET_BASE>` means the Issue's recorded PR target,
defaulting to `<BASE>`; `<target>` is its verified checkout, normally `<dev>` or
the parent's Herdr worktree. Locate it from Herdr and Git, not a guessed path.
Keep shared `<dev>` on `<BASE>`; do not switch it to the integration branch.
The coordinator in dev owns the integration and conflict decisions, preserving
concurrent work. A parent integration branch is a separate target; before
changing it, determine an authorized workflow that keeps dev on `<BASE>` and
respects the target checkout owner. Verify joint acceptance on the integrated
head and deliver the final PR to `<BASE>`. A child may close after its own declared deliverable is accepted in
integration; the parent stays open through final acceptance and delivery.
Retire children only after their obligations end; retire the parent integration
worktree/branch only after final delivery and the same close-out gate.

### Optional cross-repository milestone convergence

Single-repository projects use only the sub-Issue and `blocked-by` structure
above and never create milestone-cutoff labels for their own sake. When two or
more companion repositories (for example an upstream runtime, benchmark or
service repository and a downstream analysis, report or showcase repository)
coordinate toward a shared external cutoff date, keep their milestone tracking
symmetric when converging open scope:

1. **Mirror cutoff labels across companion repositories.** Under maintainer
   authorization, create matching cutoff labels around the shared date in each
   participating repository (such as `before-<date>` and `after-<date>`) with
   explicit `gh label create --repo <OWNER/REPO>` and
   `gh issue edit --repo <OWNER/REPO>` calls. Do not introduce a
   cross-repository daemon or bulk-rewrite script.
2. **Converge each side to a paired active mainline.** Keep each participating
   repository's open milestone tracking to a concise active set—typically one
   pre-cutoff closure Issue (`before-<date>`) for remaining must-ship
   obligations and one post-cutoff rollup Issue (`after-<date>`) for deferred
   work—and cross-link the companion repositories' post-cutoff rollup Issues
   bidirectionally (`<OWNER/REPO>#<N>` in each rollup body) so either
   repository shows the paired post-milestone scope at a glance.
3. **Defer split Issues without leaving dangling companion references.** When
   folding an open split or child Issue into a post-cutoff rollup:
   - label the deferred Issue `after-<date>`, leave a pointer comment naming
     the target rollup Issue (and any paired cross-repository rollup) while
     preserving its original scope and design context in its body and history,
     and close the deferred Issue;
   - in the same convergence pass, inspect and update cross-repository Issue
     references, inline TODO annotations, checklists and wait records
     (`.project/state/`) in every companion repository so no open checklist
     item, TODO marker or wait points at a closed pre-convergence Issue number.
   Verify each companion repository's visibility before writing cross-repository
   links or summaries ([Shared boundaries](#shared-boundaries)), keeping private
   repository names, internal logs and local paths out of any public companion.

### Delivery reporting and coordinator reconciliation

At dispatch, the claimant supplies its name, pane and native session/thread
mapping (or a recorded unresolved-address fallback), the task/role/attempt,
reporting authorization and recovery route in the local handoff. The worker
ACKs that scope before implementation. Public Dispatch keeps only safe task
and claimant names; machine-private routing lives under `.project/state/`.

The worker proactively sends these events to that claimant using
[`agent-communication`](../agent-communication/SKILL.md#delivery-events-and-recovery):

| Trigger | Report before ending the affected work/delivery turn |
| --- | --- |
| Implementation or acceptance finishes | Result, exact head/run (or base plus saved diff), checks/artifacts and remaining duties. Without delivery authorization, report ready-for-review and wait. |
| An authorized PR is created | PR-created with URL, base/head and evidence; do not rely on the worker's final user reply. |
| A new PR head affects review | Head-updated with old/new head, changed scope and checks that must be repeated. |
| Blocker or acceptance failure | Exact failure evidence, affected acceptance and owner/next action. |
| Responsibility transfer or changed close-out conditions | Duties, artifacts/recovery references, old/new owner and required transfer ACK. |

Record submission and explicit ACK separately. A failed send or missing ACK
remains pending with the worker as reporting owner, a recovery entry, bounded
retry/next check and authorized escalation route. Do not call it received or
silently end with only a local log. The communication skill owns receipt,
deduplication, old-head, re-dispatch and retry rules; do not duplicate them here.
Reporting never authorizes commit, push, PR creation, merge or release.

Use the communication skill's [message cadence](../agent-communication/SKILL.md#message-cadence):
handoffs, blockers and changes affecting the receiver's next action go promptly;
results at the same checkpoint and version can share one message, including a
PR-created event. Routine progress stays local. Combining events must retain
each event's identity, duties and required ACK; it cannot delay a critical handoff.

The claimant reconciles at active checkpoints: resume, received results or user
requests, before ending a coordination turn, before merge and after a head
change. First apply the communication skill's
[receive-time classification](../agent-communication/SKILL.md#receive-and-reconcile-before-acting)
to the local handoff/event/wait records and current/terminal summary. Fold already
delivered backlog without waiting for more messages. Covered terminal events
need no new GitHub query, dispatch, test, message/ACK or user completion report.
Unknown state, contradictions, new duties and genuine user questions trigger
only necessary checks; active review/merge and changed-head gates still require
current evidence. Query relevant Issue and PR state using `gh issue view`, `gh pr list --state all
--head <branch>` and `gh pr view <PR> --json url,state,baseRefName,headRefOid,mergedAt`.
Verify the Issue association and declared target, not just a matching branch.
Compare expected events, current head, acceptance and outstanding duties. On a
new head invalidate old-head readiness and apply the PR readiness gate anew.

If a PR exists without a received creation event, record a discovered event
with the observed PR/head, verify its evidence, update duties and explicitly
ACK/reconcile with the authorized worker when a current duty requires it; an
already covered milestone is recorded locally. Missing notification is neither
completion nor a reason to wait for the maintainer to relay the PR. Keep
receipt, independent GitHub observation, review, merge and close-out verdicts
separate. Save the current summary and pending owners before ending the turn,
including coverage, risks, transfer ACKs and whether completion was reported.
No unchanged polling is required: inactive sessions resume this work at their
next checkpoint; this workflow adds no always-on awareness or daemon.

### Coordination and waits

The Issue worker owns its assigned implementation, evidence and reporting in
its own worktree; the coordinator owns cross-Issue integration and conflict fixes. The claimant owns dependency re-evaluation, review, integration
and delivery, including after a PR merges. After an upstream delivery or changed
scope, read current heads and blockers, identify affected dependents, send an
authorized notification through `agent-communication`, obtain acknowledgement,
then verify their updated acceptance on the latest target. Another claimant's
work stays read-only unless the maintainer authorizes contact or takeover.

For each wait, record in the Issue or `.project/state/`: the event awaited, owner,
Issue/PR/head or run id, remaining obligation, next action and who resumes it.
Distinguish waiting for an interface, upstream merge, receiver acknowledgement,
background acceptance, review or a maintainer-only decision. Follow the event
rather than treating `idle` as completion or inventing a timer/scheduler. Pending
audit or acceptance obligations survive merge until fulfilled or explicitly
transferred under authorization, with a receiving owner acknowledgement.

### Acceptance write responsibility

Before either the coordinator or worker runs acceptance against a checkout that
another session can change, record the boundary in the existing event/receipt
under `.project/state/`. Identify the checkout, exact HEAD and run ID, acceptance
owner, every relevant writer, commands, protected source and inputs, and allowed
output/log paths. For uncommitted work, save the diff and checksum, including
staged changes and the content/identity of any untracked or ignored inputs the
run consumes. HEAD or a clean tree alone does not identify those inputs.

When a portable aggregate input manifest is useful, agree on the checkout-relative
path base and a deterministic byte representation before hashing. One option is
UTF-8 JSON with escaped control characters, fixed keys, no insignificant spaces,
and entries sorted by the UTF-8 bytes of their relative paths (independent of
locale). Record each entry's path, type, relevant executable mode, and regular
file content digest or exact symlink target; include untracked or ignored inputs
that the run actually consumes. Explicitly reject unsupported filename encodings
or special types unless the parties agree how to represent them. Compare entries
on a mismatch. Reuse an existing shared canonical format, or compare individual
files directly, when no aggregate is needed. A digest identifies inputs; it is
not a lock and cannot establish that no write occurred during acceptance.

1. **Pause and acknowledge.** Request each relevant writer to pause mutations of
   those paths, including edits, formatting, generated inputs, checkout, pull,
   merge and rebase. A writer confirms the boundary/version and that its active
   writers have stopped or are isolated; it then keeps the pause until explicit
   return. The acceptance owner ACKs responsibility and starts only after all
   required pause ACKs are recorded and the version is rechecked. A combined
   ready-for-review message may also be the sender's explicit pause confirmation
   and transfer request. Silence, idle status or successful delivery is not ACK.
2. **Run within the boundary.** The owner also refrains from protected writes.
   Acceptance may write only the agreed outputs/logs; a path consumed as an
   input cannot also be an unrestricted output. Read-only review and unrelated
   work may continue. An independently immutable source snapshot needs no pause
   of the development checkout: record its source HEAD/diff, content digest,
   isolation/read-only mechanism and input/output mapping, and run against that
   snapshot. A copy or before/after checksum alone does not prove immutability.
3. **Reconcile interruption before changing source.** A new authorized edit,
   head/diff/input drift, lost contact, crash or session restart does not release
   the pause. Preserve evidence and notify the other owner promptly. End or mark
   the old acceptance invalid; confirm its processes have stopped or are isolated
   from the paths before explicitly transferring write responsibility. If run
   state is unknown, keep the pause and report the concrete recovery blocker.
   On resume, read the saved boundary, run state and receipts before acting;
   a successor must acknowledge transfer. Recheck the new version and repeat
   affected acceptance after the edit. Never infer permission from elapsed time.
4. **Return explicitly.** On completion or invalidation, the acceptance owner
   records the exact version, result and artifacts, confirms no remaining run
   can read the protected paths, and returns write responsibility to named
   writers. Each recipient ACKs that return before resuming protected edits;
   combine it with the next substantive result where possible, without delaying
   a dependent action. The owner's final message can carry both the result and
   return; an ACK itself needs no ACK. Retain pending duties and their owners.

Both sides enforce their own obligations; the coordinator never sends a vague
"continue" while acceptance still reads the checkout, and the worker never
treats a fresh modification request as an implicit release. Matching HEAD and
clean status before/after cannot rule out a mid-run edit that was restored.
This is a coordination protocol, not a lock: it cannot prevent writes from
nonparticipants. Suspected interference invalidates the affected evidence.
The [scenario review](../agent-communication/references/acceptance-scenarios.md)
distinguishes rule/fixture coverage from a real authorized handoff.

## Shared boundaries

- Check `test "${HERDR_ENV:-}" = 1` and verify the caller identity below.
  Missing or stale variables leave identity unresolved; they do not establish
  that the visible session is outside Herdr. Until resolved, stop control and
  dispatch; only explicitly authorized read-only diagnosis may continue.
  Do not fall back to
  `git switch -c`, raw `git worktree add`, another worktree manager or a
  temporary directory.
- Operate only on the workspaces, worktrees, panes and agents created for the
  Issue you claimed. Never close or delete the dev checkout, another Issue's
  worktree or a workspace the maintainer opened.
- Read IDs, paths and state from Herdr's JSON output, never from sidebar order or
  examples. Absolute local paths are used at runtime only; do not write them to
  Git, Issues, PRs or this file.
- Do not routinely use `--trust-repository`, `--force` or `git branch -D`; ask
  the maintainer first.
- If a command fails, times out or leaves unexpected state, inspect with
  `herdr worktree list`, `herdr agent get` and `herdr agent read` before deciding.
  Do not retry blindly.
- Check repository visibility before any write to an Issue, PR or remote branch,
  and keep credentials, private data, local absolute paths and unredacted logs out
  of it.
- Commits, pushes and merges follow `AGENTS.md`: the PR merge needs the
  maintainer's review approval, and a conflict-resolution commit and its push need
  the maintainer's confirmation.
- Initialize the dev checkout once with `bash .agents/scripts/shared/setup-worktree.sh`
  so `.project/home` exists and diagnostics pass there.
- The dev checkout is shared by every coordinator:
  - The coordinator resolves integration conflicts in dev, after checking for
    unrelated changes, other writers and live runs. Never overwrite or stash
    another owner's work. Do not start an integration unless its boundary and
    authorization permit completion; communicate any interruption and preserve
    the conflict state until safely resolved or aborted.
  - Uncommitted edits and local commits you did not make belong to another
    coordinator or the maintainer: do not stage, stash, reset, check out or
    commit them.
  - When the maintainer asks to commit a change, `git add` only the files
    you changed (never `git add -A` or `git add .`), commit, and push at once, so
    the shared `<BASE>` never carries an unpushed commit of yours. A push refused
    because `origin/<BASE>` moved is reported, not forced.
    - **Interleaved same-file edits (zero-disk-perturbation index staging):** when a
      file authorized for your commit also contains uncommitted hunks from another
      concurrent session (such as `.agents/content-registry.yaml`, a shared CLI
      entrypoint or a shared test module), never split hunks on disk with
      `git stash`, `git checkout -- <file>` or temporary file overwrites that would
      disturb concurrent readers, editors or live runs. Instead, synthesize
      `git show HEAD:<path>` plus only your own hunks in memory or an out-of-tree
      buffer, write the resulting blob directly to the object store
      (`sha=$(git hash-object -w --stdin)`), and update the index without changing
      a single working-tree byte on disk
      (`git update-index --cacheinfo <mode>,"$sha",<path>`, preserving `<mode>`
      from `git ls-files -s -- <path>`, or `--add --cacheinfo <mode>,"$sha",<path>`
      for a new file), then inspect `git diff --cached`.
    - **Pure staged-snapshot gate before committing in a dirty shared checkout:**
      testing in place while another session's unstaged edits or untracked files
      remain in the checkout tests a mixed tree and can miss references from your
      staged change to another session's unstaged symbols. Whenever any unstaged
      modification or untracked file from concurrent work remains, export the
      staged index to an isolated scratch directory
      (`git checkout-index --prefix="<tmpdir>/" -a`), initialize a local index
      there (`git -C "<tmpdir>" init -q && git -C "<tmpdir>" add -A` so Git-backed
      checks such as `check-development.sh` resolve tracked files and `120000`
      symlink modes without touching the shared `.git`), pass the checkout's
      resolved `AGENTS_PYTHON` when `.project/venv` or `.venv` provides Python
      dependencies, and pass `bash .agents/scripts/shared/check-development.sh`
      and `<LOCAL_CHECK>` inside `<tmpdir>` before committing and pushing at once
      (removing `<tmpdir>` afterward). This read-only pre-commit verification
      export never substitutes for a Herdr worktree during development, is not
      required when the working tree holds no other session's unstaged or untracked
      changes, and complements Merge step 4's cross-branch semantic integration
      check.
  - When `git pull --ff-only` fails because of someone else's local changes or
    commits, report and wait.
  - Close-out migrates state into `.project/migrations/<worktree-dir>-<UTC-timestamp>/`,
    so close-outs by different coordinators do not overwrite each other.
- The dev checkout may drive a long-running product run, which fails when a
  pull changes the code under it (see the optional `long-running-supervision`
  skill, when adopted). Before every
  `git pull` in `<dev>` below, run the *dev live-run check*: when
  `<MONITOR_CMD>` is defined, `(cd <dev> && <MONITOR_CMD>)`. A live run it lists
  goes to the maintainer, and the pull waits until the run ends or the
  maintainer decides. Do not stop the run to make way for it.
- Herdr syntax in this skill was checked against herdr 0.9.4; the `worktree create`
  result paths in Start step 3 were last checked against 0.9.1. Run
  `herdr worktree --help`, `herdr agent --help` and `herdr pane --help`; the
  installed CLI is authoritative.
  General Herdr control rules: `herdr --skill`.

### Codex caller identity and isolation

A pane, a native thread and a tool process's inherited environment are distinct
identities. `HERDR_ENV=1`, an existing pane ID, a matching cwd or a familiar title
alone proves none of their correspondence. Apply this check before controlling
Herdr, and have each new worker repeat it from its own tool environment before
implementation. Keep private mappings and command evidence in `.project/state/`.

1. Inspect only `HERDR_ENV`, `HERDR_WORKSPACE_ID`, `HERDR_TAB_ID`,
   `HERDR_PANE_ID` and, when exposed, `CODEX_THREAD_ID`; never dump the environment.
   Record cwd, `git rev-parse --show-toplevel --git-common-dir`, branch and
   `git worktree list`. Compare them with the dispatch's Herdr-returned mapping,
   `herdr agent get <verified-target>`, `herdr pane current --current` (only with
   valid caller context), and `herdr worktree list --workspace <verified-ws>`.
   Match workspace, tab, pane, agent kind, native thread when available, worktree
   and common repository; a valid pane belonging to another session still fails.
2. On missing values, `agent_not_found`, `workspace_not_found`, `pane_not_found`
   or a live-but-wrong mapping, preserve the exact observation and stop mutations.
   With explicit maintainer authorization for diagnosis, use existing read-only
   Herdr discovery and inspect only candidate sessions within that scope. Match
   the current session's distinctive latest messages/tool activity with Herdr's
   returned pane, process and worktree ownership. Cwd/title alone is insufficient;
   ambiguous candidates remain blocked. Once confirmed, record the recovery
   evidence and use explicit verified IDs, not `--current` or focused defaults
   backed by stale/missing variables. Never export invented `HERDR_*` to pass a
   guard. Missing variables do not by themselves diagnose a daemon defect.
3. For a new Herdr Codex dispatch needing pane isolation, check `codex --version`
   and `codex --help`. When supported, include `--no-daemon` in `<AGENT_ARGS>`
   after Herdr's `--`; record actual returned argv and model/provider/effort.
   This uses a per-session server even when a shared daemon already exists.
   If unsupported, report the capability gap before launch; never silently omit
   isolation. A different per-session environment mechanism is acceptable only
   with recorded version-specific evidence and authorization. Other agent kinds
   retain their existing selection and arguments.
4. Bootstrap only an authorized identity-check handoff until the worker's tool
   context matches the returned mapping and it explicitly ACKs scope. An absent
   native thread is recorded as unresolved, not guessed from the agent name;
   use `agent-communication`'s preflighted fallback, then record the native ID
   when exposed. Test native queue reachability separately from environment
   isolation, including after bootstrap: queue submission is not actual receipt
   in the intended live session. Preserve failures and pending receipts before
   any eligible fallback; never infer daemon mode from queue success.
5. Diagnose an existing process only within authorized scope using public CLI
   status and read-only process inspection. Record process/parent identity,
   version, startup mode and only the allowlisted identity variables above.
   Inspect resolved PIDs, not all process environments. Do not read credential
   files or introduce a runtime wrapper. A shared daemon can retain old context;
   the dated [capability record](../../../knowledge/shared/agent-session-messaging.md)
   distinguishes observed evidence from a proposed causal reproduction.

Existing sessions are not bulk-migrated. Apply isolation to new dispatches first;
diagnose existing sessions and recover only within explicit authorization. Before
any shared daemon restart or termination, establish affected sessions, owners,
active work and maintainer approval. Other active sessions are a reason to bound
impact, never permission to close them. Do not restart a shared service, update
global integrations or kill processes just to repair a caller mapping. Record
restart request acceptance (including `shutdown_requested`), old process exit,
replacement identity/environment and worker scope ACK as separate facts. A
shutdown request alone is not recovery. Downstream adoption uses the normal
template upgrade and preserves project adaptations; no direct overwrite.

Illustrative dispatch after capability and hook review (replace placeholders
with resolved values, keep the permission mode authorized for this task):

```bash
herdr agent start <AGENT_NAME> --kind codex --pane <returned-pane> \
  --timeout 60000 -- --no-daemon --model <resolved-model> \
  -c 'model_provider="<provider>"' -c 'model_reasoning_effort="<effort>"'
```

Record CLI versions, startup arguments, intended/observed identities, receipt
transport and explicit ACK locally. Public Dispatch can record `startup:
--no-daemon` and a sanitized outcome, never private paths, session IDs or logs.

### Hook review before a session runs

Before starting an agent or accepting a lifecycle command that runs an agent
hook, inspect the hooks that Herdr will actually invoke (including
`SessionStart`) and record the review in `.project/state/`. Review each hook by
name, source, purpose, inputs and requested side effects. Approve only a hook
whose source and purpose are known, necessary for this Issue, and within the
repository's scope. An unknown, newly changed, or broader-than-needed hook is a
stop condition: do not select a blanket trust/all-approve option, do not guess
that it is harmless, and hand the exact hook name and inspection evidence to
the maintainer. A hook that cannot be inspected is also a stop condition.

The review receipt records `hook`, `source`, `purpose`, `decision`, and the
inspection command/output (with credentials and private paths removed). A
successful prompt or pane write is not hook approval. Re-review when the hook
set, source, or requested side effect changes.

## Start

This section applies only after choosing a new Herdr dispatch. Direct dev work
does not run these worktree/branch/session steps; establish scope, owner,
blockers, acceptance and safe checkout state using the available interfaces.

Input: Issue number `<N>` and a branch `<branch>` named per the project's developer
guide (`<type>/issue-<N>-<slug>`, with `<type>` one of `fix`, `feat`, `docs`, `chore`).

1. Claim the Issue ([Claim](#claim)) and confirm it has settled scope and
   acceptance: `gh issue view <N>`. For structural work, first state its users,
   deliverables, core concepts and non-goals and map existing paths to proposed
   product, development, human, state and asset destinations. Read the affected
   directory AGENTS.md chains and registry, not only root docs. Organize by
   product concepts, not experiment batches; preserve existing test placement
   unless the approved design needs it changed. Link the authoritative README,
   USER and DEV content; memory records the decision and reasons. Resolve
   contract conflicts explicitly before dispatch; an adaptation cannot authorize
   an exception (`project-positioning-before-layout`, `template-adoption`).
   Record `<TARGET_BASE>` and `<target>` (default `<BASE>` and `<dev>`).
   Confirm the Issue has no open implementation blocker; if it has,
   do not start it, and report which Issue it waits for:

   ```bash
   gh issue view <N> --repo <REPO> --json blockedBy \
     --jq '.blockedBy.nodes[] | select(.state=="OPEN") | "#\(.number) \(.title)"'
   ```

   It prints nothing when it may start. Acceptance-only waits still remain in
   the acceptance plan; split mixed blocked scope as in Phased work, never
   ignore an open blocked-by. Locate the dev checkout `<dev>`
   (`.result.source.source_checkout_path`) with
   `herdr worktree list --workspace "$HERDR_WORKSPACE_ID"`. Resolve `<target>`
   from that list and verify its repository and checked-out `<TARGET_BASE>`.
   Confirm `git branch --list <branch>` is empty, then bring the target up to date:

   ```bash
   git -C <target> fetch origin
   git -C <target> rev-list --count <TARGET_BASE>..origin/<TARGET_BASE>
   ```

   If the count is not 0, run the target's live-run check, then
   `git -C <target> pull --ff-only`. An unpublished parent branch is usable
   locally only with a recorded authoritative head; PRs require an authorized
   push. Do not pretend an absent remote target is synchronized.
2. Before creating the worktree, obtain the maintainer's explicit choice of
   coding agent, concrete model and thinking level for this dispatch. Recommend
   based on difficulty, current capabilities and cost; do not infer an answer.
   If any item is missing, ask and wait. Choices already explicitly supplied for
   this dispatch need no repeated question. Record the confirmed values and
   provider in Dispatch. Unavailability or any later change to agent, model or
   level requires confirmation of the affected choice before re-dispatch.
3. Create the worktree with Herdr's native command. Omit `--path` and keep the
   default location:

   ```bash
   herdr worktree create --workspace "$HERDR_WORKSPACE_ID" \
     --branch <branch> --base <TARGET_BASE> --label "<WORKSPACE_LABEL>" \
     --no-focus
   ```

   `<WORKSPACE_LABEL>` is `<WORKSPACE_PREFIX>-issue-<N> <short topic>` from Task
   names and identifiers. The label names the Issue workspace in `herdr workspace list`
   (`herdr worktree list` shows the open workspace id instead). Without it Herdr derives one from the branch, such as
   `issue-12-fix-parser`, which does not say which repository it belongs to.
   Close-out still locates the worktree by branch.

   From the returned JSON record the worktree path `<worktree>`, the workspace
   id `<ws>` and the root pane id `<pane>` (herdr 0.9.1: `.result.worktree.path`,
   `.result.workspace.workspace_id`, `.result.root_pane.pane_id`).
   Resolve that pane's tab from `herdr tab list --workspace <ws>`, record `<tab>`,
   and name it with `herdr tab rename <tab> "<TASK_KEY> <role>"`, even for a
   single tab. Never guess `<tab>` from its number.
4. Start the agent in the new pane, passing the chosen agent kind, provider,
   model and effort explicitly through the slots; never rely on the CLI's
   default. For Codex, first apply [caller identity and isolation](#codex-caller-identity-and-isolation)
   and include the supported `--no-daemon` in `<AGENT_ARGS>`:

   ```bash
   herdr agent start <AGENT_NAME> --kind <AGENT_KIND> --pane <pane> \
     --timeout 60000 -- <AGENT_ARGS> <PROVIDER_ARGS> <MODEL_ARGS>
   ```

   Resolve `<AGENT_NAME>` from the task key/role/attempt rules above and check
   live uniqueness before launch. Pass native naming only when supported, or
   record the native ID mapping after startup. Keep provider/model/effort explicit.

   - `agent_not_ready` means a dialog blocked startup. Look with
     `herdr agent read <name> --source visible`. If it is the agent's folder-trust
     prompt for this project's own worktree and the maintainer has authorized that
     routine confirmation, confirm the selection, run
     `herdr agent send-keys <name> enter`, then
     `herdr agent wait <name> --timeout 60000` until `idle`. Never answer any
     other dialog; hand it to the maintainer.
   - Confirm the dispatch that actually runs, not the intended one.
     `herdr agent get <name>` gives the agent kind, pane and status; the agent's
     screen, or its own model and status command, shows the provider, model and
     effort it runs. Herdr does not report the model itself, so that output is
     the evidence for it. If kind, provider, model or effort differs from the
     Issue's Dispatch section, do not deliver the prompt: re-dispatch and record
     it, or report to the maintainer.
5. The new pane is occupied by the agent, so initialize the worktree from the
   coordinator's own shell:

   ```bash
   (cd <worktree> && bash .agents/scripts/shared/setup-worktree.sh)
   ```

   Confirm the output's `root:` is `<worktree>` and `branch:` is `<branch>`. Asset
   links come only from what setup creates; do not hand-create them with `ln -s`.
6. Generate the handoff prompt and add the Issue-specific section below. The
   generated part carries the [Issue session rules](#issue-session-rules); the
   appended section adds what is specific to the Issue and never narrows them.
   Write it to `<worktree>/.project/state/initial-prompt.md`, which avoids shell
   quoting and leaves a handoff record, then deliver it and confirm the agent
   started:

   ```bash
   bash .agents/scripts/shared/new-agent-prompt.sh --worktree <worktree> \
     <N> <branch> <TARGET_BASE> \
     > <worktree>/.project/state/initial-prompt.md
   # Optional fourth argument: local coordinator handoff file (see below).
   # --worktree <path>: the worktree this step created; the prompt names it and
   # says not to create another. Omit it and the prompt asks the agent to
   # verify the branch instead.
   # append the Issue-specific section from the template below
   # Deliver using agent-communication's resolved native transport or its
   # conditional Herdr fallback, with input preflight and a message id.
   ```

   Record submission and receiver acknowledgement separately. A working-state
   transition is useful status evidence, not acknowledgement of this scope.
   On `blocked`, read the screen and hand it to the maintainer. A timeout does
   not mean the prompt was lost: inspect first, never resend blindly.
7. Verify actual names against the plan using workspace/tab lists, `agent get`
   and the native session's supported status/name surface. Correct an owned
   workspace label with `herdr workspace rename <ws> "<WORKSPACE_LABEL>"` and an
   owned tab label with `herdr tab rename <tab> "<TASK_KEY> <role>"` when needed;
   never rename downstream sessions. Add the identity
   mapping (task key, role, attempt, branch, workspace/tab/pane IDs, actual Herdr
   name and native name/ID) to Dispatch and local state; keep machine-private
   paths local. Add the session name and `<branch>` to the Issue's Dispatch section. Report
   `<ws>`, the agent name, `<branch>` and `<worktree>` to the maintainer, who
   switches to that workspace (or uses `herdr agent focus <name>` on request).
   From here the coordinator does not edit that worktree; cross-Issue
   integration is handled in dev at [Merge](#merge).

### Reusing an existing worktree for a related Issue

When an existing session and worktree take on a follow-up Issue `<M>`, establish
explicit branch boundaries before making new commits:

- **Previous PR already merged into `<TARGET_BASE>` (default `dev`).** Confirm
  there are no unsaved local changes in the worktree, run
  `git fetch origin <TARGET_BASE>`, and create a fresh branch
  `<type>/issue-<M>-<slug>` from `origin/<TARGET_BASE>`. Do not keep committing
  the follow-up Issue onto the already-merged branch.
- **Previous PR not yet merged, and `<M>` depends on it (stacked PR).** Create
  `<type>/issue-<M>-<slug>` from the previous Issue's branch, set the new PR's
  base to that previous branch, and state the dependency and merge order in the
  PR body. Once the previous PR merges into `<TARGET_BASE>`, retarget the new
  PR's base to `<TARGET_BASE>`, sync with the updated target and re-verify with
  `<LOCAL_CHECK>`.

### Independent Issues run in parallel

An Issue with no open blocker can start while other Issues are running. Choose
direct dev work, reuse of an existing session, or a newly confirmed dispatch;
assign its scope and owner explicitly. Do not queue
Issues by arrival order. What waits is an Issue that has an open blocker (see
[Phased work](#phased-work) for the relations and how they are recorded). This
changes when sessions start, never the checks each one runs
(`speed-and-parallelism-by-measurement`).

### Dispatch by difficulty

Judge the Issue by its scope, risk and uncertainty, not by its type (`feat`,
`fix`, `docs`, `chore`). When unsure between two tiers, take the higher one. When
a mistake is costly (credentials, isolation, data loss, externally visible
state), go one tier up.

| Tier | Typical Issue | Model | Effort |
| --- | --- | --- | --- |
| mechanical | Rename, sync documents and indexes, apply a change the Issue already spells out; no design. | `<MODEL_LOW>` | low or medium |
| routine | Feature or fix inside the existing design, several files, decisions already in the Issue, clear acceptance. | `<MODEL_MID>` | medium or high |
| hard | Needs design or judgment: isolation and credentials, processes and concurrency, cross-module change, a new workflow, real runs. | `<MODEL_HIGH>` | high or xhigh |
| hardest | Hard, plus large uncertainty or results that are hard to verify. | `<MODEL_HIGH>` | max |

Mechanical and routine work take the cheapest token source and model that can
judge it; they are still real provider-backed runs. An expensive provider or
model is used only when the change concerns it: its request format,
authentication or permissions, model capability, quota and error behavior, or
other real behavior only it exercises. The `reason` line then says so (see
`provider-cost-routing`).

### Agent, provider, model and effort

Use tiers, `<MODEL_SELECTION>` and cost routing to recommend a compatible agent,
provider, model and effort. Before proposing, check the installed CLI's current
capabilities and an authorized source for account availability and quota; do not
read or print credentials. Unknown availability stays unknown: report it rather
than assuming access. Resolve the model to the concrete identifier the CLI uses.
The maintainer explicitly confirms agent, concrete model and thinking level for
each new worktree dispatch before creation; no automatic default, series
selection or fallback replaces that answer. Pass the confirmed values explicitly.
If the choice cannot be used, ask for an alternative and wait. Reusing the same
session and worktree for a related Issue does not itself require reconfirmation.
An agent, model or level change or a re-dispatch requires confirmation again.

Record the dispatch in the Issue body as the last section, in this form. The
coordinator line is written when the Issue is claimed ([Claim](#claim)). A
coordinator that creates the Issue writes the rest then; otherwise Start step 2
adds it. Session and branch are added in Start step 7. Never write a workspace
id, a provider endpoint or local path here.

```markdown
## Dispatch

- coordinator: `<the claiming coordinator's Herdr agent name>`
- agent: <agent kind and permission mode>
- provider: `<provider>`
- model: `<resolved model>`; effort: `<effort>`
- startup: <actual isolation mode and CLI version; for applicable Codex, --no-daemon>
- reason: <tier>: <the scope, risk or uncertainty that decided it>, and <why an
  expensive provider or model was needed, when one was>
- session: `<AGENT_NAME>`, branch `<branch>`
```

Edit the body through a file rather than shell quoting:
`gh issue view <N> --repo <REPO> --json body --jq .body > .project/state/issue-<N>-body.md`,
edit that file, then `gh issue edit <N> --repo <REPO> --body-file .project/state/issue-<N>-body.md`.
The Issue forms in `.github/ISSUE_TEMPLATE/` have no Dispatch field on purpose:
whoever files the Issue cannot judge the dispatch, and the coordinator writes
the section.

**Fallback and re-dispatch.** An unavailable agent or model is a blocker until
the maintainer confirms an alternative. Record every changed selection and
reason in Dispatch; never substitute silently:

```markdown
- re-dispatched: <previous agent, provider, model, effort> → <new ones>: <reason>
```

### Issue session rules

`new-agent-prompt.sh` prints these rules into every handoff; change both
together.

- **Verify tool identity before implementation.** Apply [Codex caller identity
  and isolation](#codex-caller-identity-and-isolation): compare the worker's own
  allowlisted environment, repository and native thread with Herdr-returned
  identities, record actual startup mode/model/provider/effort, then ACK scope.
  Missing/stale context permits only authorized read-only diagnosis until
  resolved. Never fake variables or restart shared services as a default fix.
  Bootstrap and post-bootstrap queue receipt follow `agent-communication`.
- **Verify to completion.** The session runs every check the Issue's acceptance
  and `<LOCAL_CHECK>` call for, including real runs, and reports one definite
  result with the commands and their output. After a push it may read
  `gh pr checks` and report the CI state (passed, failed or not run), but it
  does not wait for it and does not stop because CI did not run (for example
  for billing); the local result is the evidence. The acceptance bounds the checks: none is skipped, and none is added
  for its own sake. Only a step the maintainer alone can perform (an
  interactive login, a decision) is named, as a blocker that says what the
  maintainer must do. There is no routine "not verified" section, and a check
  that was not run is never claimed.
- **Keep real runs small and sufficient.** Before a real run, judge whether the
  change can affect something the system must keep doing; a change the
  regression checks already cover needs no real run. A run that is needed uses
  the smallest task, the fewest components and a small budget to prove this
  change, reuses evidence that already answers the question, and avoids the
  most expensive providers unless the change concerns them. The plan and the PR
  name each run's agent, provider, model and effort, what it proves and why it
  must run. This does not relax "Verify to completion": every check the
  acceptance calls for still runs.
- **Route cost first.** Ordinary tests, regression checks, documentation and
  mechanical work use the cheapest token source and model that can judge them;
  an expensive provider or model is used only when the change concerns its
  request format, permissions, capability or real behavior, and the plan says
  why. A cheap run is still a real provider-backed run and never stands in for
  the capability the acceptance must prove. A change of agent, provider, model
  or effort is recorded as a re-dispatch ([Dispatch by difficulty](#dispatch-by-difficulty)).
- **Fix what you meet.** A defect met while solving the Issue that blocks it or
  is related to it is fixed in the same worktree, verified, and listed in the
  PR. That is part of the Issue, not an unrequested feature. Only an unrelated,
  larger problem is reported for a separate Issue.
- **Own the assigned Issue.** The coordinator handles multi-PR integration
  and conflicts in dev; do not take that duty by default. Report related new
  findings; the same session and worktree may take an explicitly scoped follow-up
  Issue without another dispatch. Preserve acceptance and delivery ownership.
- **Merge implies close-out.** The approval to merge the PR covers its
  [Close-out](#close-out): right after the verified merge, the coordinator
  checks outstanding responsibilities, then migrates `.project/` and removes
  the worktree when the close-out gate passes, without asking again. Background
  acceptance, pending audits and unfulfilled promises retain an owner even after
  merge; keep the worktree or explicitly transfer them under authorization.
  Results that cannot be rebuilt are archived before the merge.
- **Keep its own files in `.project/state/`.** The session's working files
  (plans, PR body drafts, messages to the coordinator) go under
  `.project/state/`, which Close-out always copies, not in the root of
  `.project/`, where a file without a `migrate-project.rules` rule stops the
  migration.
- **Proactively report delivery events.** Follow [Delivery reporting and
  coordinator reconciliation](#delivery-reporting-and-coordinator-reconciliation)
  for implementation/acceptance results, PR-created, head-updated, blockers or
  failures, and responsibility/close-out changes. Send to the handoff's claimant
  before ending the affected turn; preserve pending ownership when not ACKed.
  The session's own final reply or idle state is not coordinator receipt.
- **Classify received backlog first.** Apply agent-communication's receive-time
  classification before queries, replies or dispatch. Recover the current or
  migrated terminal summary; fold duplicates and covered outcomes locally with
  zero repeated actions, ACKs or user completion reports. Preserve conflicts,
  late risks and untransferred duties; genuine new user instructions remain
  actionable. Old event authorization grants no new permission. No timer or
  background consumer is added, and forced client turns remain a runtime limit.
- **Protect acceptance inputs.** Follow [Acceptance write responsibility](#acceptance-write-responsibility)
  before either session tests a shared checkout. Record version, writers,
  protected inputs and allowed outputs; require pause ACKs and explicit return.
  New edits, drift, restart or timeout never silently release responsibility.
  Use message cadence to combine results, keep routine progress local and avoid
  ACK loops; pending handoffs block only the actions that depend on them.
- **Separate implementation from delivery.** Implementation complete means the
  Issue's files are changed, the applicable checks and acceptance runs pass,
  artifacts or receipts were inspected, and the worktree status and diff are
  reported. Delivery complete is a separate gate: a named commit exists, the
  commit is pushed and the remote head is recorded, the PR targets `<TARGET_BASE>` and
  contains the Issue and evidence, the PR head and checks are read, required
  approval is present, the merge reaches `<TARGET_BASE>`, and close-out verifies state
  migration, Herdr worktree removal, local/remote branch cleanup, and a clean
  canonical checkout. An agent's self-report, a local commit, or a passing test
  alone never satisfies the delivery gate. A child passing it in integration
  still leaves the parent's final `<BASE>` delivery and joint acceptance open.
- **Write in the declared language.** When the registry declares
  [writing conventions](#writing-conventions), the session writes Issues, PRs,
  comments and human documents in that language and starts Issue bodies with
  the declared sections; template text keeps its language. The generated
  handoff carries this rule only when a language is declared.
  Commit language follows `development-writing` and its project adaptation.
  Use that skill for reader-focused bodies and current evidence; a writing
  prompt never authorizes sending or committing.

### Issue-specific section appended to the handoff prompt

```text
Also read first:
- `gh issue view <N>` for the Issue and `gh issue view <N> --comments` for the
  discussion (outside a terminal, `--comments` prints only the comments);
- <other files, linked Issues or references to read first>

Scope: <everything in the Issue's scope; what the Issue explicitly excludes>
Acceptance: <the Issue's acceptance evidence, as the checks to run>
Target: <TARGET_BASE; parent integration Issue/branch if used>
Identity: <task key, role, attempt; actual workspace/tab/pane IDs and labels;
           Herdr agent name; native name and thread/session ID or mapping fallback>
Coordinator: <claimant name; pane; native session/thread or unresolved reason>
Reporting authorization: <permitted events/contact; no implied delivery permissions>
Recovery: <local receipt entry; pending owner; next checkpoint/retry bound;
           permitted escalation route>
Waits: <implementation blockers and acceptance-only dependencies, event/owner/next action>

Constraints:
- Follow AGENTS.md: no credentials or machine-private paths; local state only
  under this worktree's .project/;
- Do not commit or push until the maintainer asks. Then open the PR from this
  worktree (repository `<REPO>`, base `<TARGET_BASE>`) and do not merge it;
- <If `<PRE_MERGE_GATE>` is defined: run it before opening the PR and fix what it lists>;
- ACK the handoff scope and reporting boundary before implementation. Send each
  required event to the coordinator, including the result with its evidence,
  `git status` and `git diff --stat`; record explicit ACK or pending recovery.
  Without further delivery authorization, report ready-for-review and wait.
```

The coordinator mapping/authorization/recovery lines may be saved in a local
file and passed as the fourth argument to `new-agent-prompt.sh`; the script
includes it verbatim. `--worktree <path>` (any position) names the worktree this
step created and adds the rule not to create another; it is peeled before the
positional arguments, so existing calls keep their meaning. Inspect the generated prompt before sending, fill every
mapping/constraint and keep private addresses out of public Issue/PR content.
Omitting the file preserves the existing invocation but leaves a conspicuous
instruction to append the local mapping before dispatch.

### Messages to a running Issue session

Initial handoffs and follow-ups use `agent-communication` for target and input
preflight, capability-based native transport, conditional fallback and separate
submitted/acknowledged/completed receipts. Dim suggestions are not human drafts.
Record scope revisions and exact commit/run ids so the receiver can acknowledge
the right change; a successful write or unrelated state transition is not receipt.

- **Do not blind-retry a stall.** After `agent_prompt_stalled`, inspect the
  target with `herdr agent get` and `herdr agent read --source visible`, preserve
  the exact failure and state in `.project/state/` or the Issue, and retry only
  after the input and status preconditions have changed safely.
- **Relay the result and the constraints, not the commands.** When passing on a
  maintainer decision, write the outcome to reach and the constraints it must
  respect. Leave the commands to the project's skills, which know what each
  command can and cannot change. A command named in the relay may not do what
  the coordinator assumed.
- **When the named way does not work,** the Issue session follows the path its
  project documentation gives, says where it deviated and why, and records that
  in the Issue.

## Merge

### PR readiness gate

Before asking for approval or merge, the coordinator checks the delivery
events and GitHub state at the reconciliation checkpoint above, then checks the
evidence in order: implementation result and local acceptance; `git status` and
`git diff --stat`; commit SHA and parent; `git push` result plus the remote head;
PR base/head, Issue closing reference and changed-file scope; local check
results on that exact head; CI state read once; review approval; merge result;
post-merge target pull and local checks; and close-out receipt. Record each
item as `pass`, `fail` with its output, or `blocked` with the maintainer-only
action. Do not label a PR ready from an agent report, a stale check, or a
commit that was not pushed. A failed item stops the gate and sends the exact
evidence back to the Issue session or maintainer.

The coordinator merges the PRs of the Issue it claimed into `<TARGET_BASE>`. PRs of
several coordinators may be open at once and conflict, for example when each
appends to the same index. The responsible coordinator integrates PRs and resolves conflicts in the dev
checkout, protecting concurrent work and live runs.

Handle one PR at a time and re-check the next one after each merge. Another
coordinator may merge in between: when `gh pr merge` refuses or `<TARGET_BASE>` has
moved, go back to step 2.

1. Resolve `<target>` and the recorded `<TARGET_BASE>` (default `<dev>` and
   `<BASE>`). Run the target live-run check first; with a live run, stop here
   and report before pulling. Otherwise `git -C <target> pull --ff-only`.
2. Inspect the PR:

   ```bash
   gh pr view <PR> --repo <REPO> --json state,baseRefName,headRefName,mergeable,mergeStateStatus
   ```

   `state` must be `OPEN` and the base `<TARGET_BASE>`. Maintainer approval must be
   visible on the PR or the Issue; without it, do not merge and report.
   `mergeable` `UNKNOWN` means GitHub is still computing it; query again.

   Run the full `<LOCAL_CHECK>` merge gate even if focused development checks
   passed. CI cannot replace it. A product-only diff can pass on existing
   evidence from these checks. Require test or documentation edits only for
   a specific gap or project requirement (see `engineering-change`).
   If no issue worktree exists, inspect
   the PR's exact latest head in an already authorized, safe checkout or an
   independently immutable snapshot, protect its inputs as specified in
   [Acceptance write responsibility](#acceptance-write-responsibility), and
   run the same gate there. Do not create an unauthorized worktree merely for
   review. When an issue worktree exists, locate `<worktree>` as in Close-out
   step 1, confirm it is at the PR's latest commit
   (`git -C <worktree> fetch origin` and compare `git -C <worktree> rev-parse HEAD`
   with `gh pr view <PR> --repo <REPO> --json headRefOid --jq .headRefOid`;
   if they differ, `git -C <worktree> merge --ff-only origin/<branch>` only after
   any prior acceptance has ended and write responsibility is returned).
   Establish [Acceptance write responsibility](#acceptance-write-responsibility)
   before running `<LOCAL_CHECK>` there; explicitly return it after the checks
   stop, including on failure. Leave one comment on the PR with:

   - the commit SHA the checks ran on;
   - each command and its result (pass, or fail with the failing output);
   - the CI state read once with `gh pr checks <PR> --repo <REPO>`: passed,
     failed or not run (for example because Actions could not start). Do not
     wait for it to finish.

   `<LOCAL_CHECK>` all passing and the maintainer's approval are enough to
   merge; if it fails, do not merge, and the responsible implementer fixes it. A CI
   failure with a passing `<LOCAL_CHECK>` does not block: say so in the PR
   comment and in the report to the maintainer, who decides whether to open an
   Issue to look into the difference. A new head after a push needs this step
   again.
3. Run `<PRE_MERGE_GATE>` when defined against the same protected checkout or
   immutable snapshot used for the PR head. If a worktree exists, locate it as
   in Close-out step 1 and run `(cd <worktree> && <PRE_MERGE_GATE>)`.
   - Passing: continue.
   - Failing: **do not merge.** Report the output. Arrange a fix with the
     responsible implementer under current authorization, then re-check the
     resulting PR head from step 2.
   - Continue past a failing gate only on the maintainer's explicit decision. Record
     what was deferred; Close-out handles it.
   - A gate command that itself errors (missing tool, missing worktree) is a
     failure to report, not a pass.
4. Merge. When `mergeable` is `MERGEABLE`, check whether `<TARGET_BASE>` has
   advanced since the PR branch diverged
   (`git rev-list --count HEAD..origin/<TARGET_BASE> > 0` in the PR's checkout).
   Zero text conflict does not rule out cross-file semantic drift such as a
   shared signature, enum/registry table, configuration key or test contract
   changed on `<TARGET_BASE>`. Inspect
   `git log --stat HEAD..origin/<TARGET_BASE>`: if it touches shared interfaces,
   registries, configuration keys or test contracts—or coupling cannot be ruled
   out—merge or trial-merge the latest `origin/<TARGET_BASE>` into the PR's
   protected worktree/checkout and rerun `<LOCAL_CHECK>` before merging.
   Independent changes with no shared contract overlap do not require rewriting
   branch history. Once the check passes, run
   `gh pr merge <PR> --repo <REPO> <MERGE_METHOD>` without `--delete-branch`.
   Then do step 5; Close-out removes a branch only when an associated worktree
   exists and its safeguards pass. Otherwise handle branch retirement separately
   under the applicable authorization before the next PR.

   When `mergeable` is `CONFLICTING`, the coordinator handles integration in
   dev, not by assigning the conflict to the issue agent. First verify repository,
   branch, current remote heads, live runs, concurrent writers and unrelated
   changes; stop if their state makes the operation unsafe. Under the user's Git
   delivery authorization, merge the exact PR head into the current target in
   dev and resolve conflicts while preserving both changes. Ask the maintainer
   when a substantive choice is unresolved. Run `<LOCAL_CHECK>` on the integrated
   result, complete authorized delivery, and verify the target and Issue/PR state.
   If a local integration cannot close the PR automatically, reconcile the PR
   and Issue explicitly under the same authorization. Never claim the old PR head
   itself passed integrated checks. Do not change a worker's checkout as a shortcut.

5. Verify the merged `<TARGET_BASE>`: run the target live-run check,
   `git -C <target> pull --ff-only`, then `<LOCAL_CHECK>` in `<target>`. Re-evaluate
   dependent implementation and acceptance waits on this exact head as in
   Coordination and waits, before cleanup; cleanup delays must not hide delivery
   from dependents. On failure, report the output; do not patch around it in the
   shared dev checkout. The CI run on this PR's merge commit is only
   noted in the report, not waited for:

   ```bash
   sha=$(gh pr view <PR> --repo <REPO> --json mergeCommit --jq .mergeCommit.oid)
   gh run list --repo <REPO> --branch <TARGET_BASE> --commit "$sha"
   ```

6. If the PR has a worktree, close it out (below) right away. Otherwise record
   the integration result and remaining duties without inventing a worktree.

## Close-out

The maintainer's approval to merge covers the close-out. Run it immediately after
a merge whose step 5 passed and report the result; do not ask again. Only the
decisions the steps below hand to the maintainer (ignored files outside
`.project/`, a commit on `<BASE>`) still wait for them. Do not close out, and
report to the maintainer instead, when:

- the PR deliberately only references its Issue (`Refs #N`) and the Issue stays
  open, because the work continues;
- the maintainer said to keep the worktree;
- background acceptance, a pending audit or another promised follow-up still
  needs this worktree or its session. First finish it, or explicitly transfer it
  under authorization to a named owner with acknowledgement and accessible
  state/results. A merged PR and an idle agent do not discharge it;
- a precondition in step 3, 4 or 5 fails: uncommitted changes, unpushed commits,
  a live run in the dev checkout, an agent still working or blocked, a run that
  `<STOP_CMD>` could not stop, a container that mounts the worktree, or state
  that cannot be confirmed.

Removing a worktree closes its workspace panes, so run these steps from another
workspace, normally the dev checkout's.

1. Locate. `herdr worktree list --workspace "$HERDR_WORKSPACE_ID"` gives
   `<dev>` as `.result.source.source_checkout_path` (confirm its listed branch is
   `<BASE>`); the entry whose branch is `<branch>` gives `<worktree>` (`.path`)
   and `<ws>` (`.open_workspace_id`). If `<ws>` is empty, run
   `herdr worktree open --workspace "$HERDR_WORKSPACE_ID" --path <worktree> --no-focus`
   and take `<ws>` from its result. Stop and report if the entry is missing or
   `<ws>` equals `$HERDR_WORKSPACE_ID`.
   Also resolve `<target>` on `<TARGET_BASE>` for this PR. With a parent
   integration branch it differs from `<dev>`; migration still goes to canonical
   `<dev>`, while ancestry and branch deletion use the accepted PR target.
2. Confirm the PR merged and the Issue closed:

   ```bash
   gh pr view <PR> --repo <REPO> --json state,baseRefName,headRefName
   gh issue view <N> --repo <REPO> --json state
   ```

   The PR must be `MERGED` with base `<TARGET_BASE>` and head `<branch>`. Check
   remaining obligations in the Issue, PR and `.project/state/`, including
   background run receipts and promised audit/review follow-ups. Only if this
   Issue's deliverable and acceptance are complete may a missing automatic
   closure (including a child merged into integration) be repaired with
   `gh issue close <N> --repo <REPO> --comment "Resolved by #<PR>."`.
   Never close a parent merely because its last child merged.
3. Confirm the branch reached `<TARGET_BASE>` and the worktree is clean:

   ```bash
   git -C <dev> fetch origin --prune
   git -C <target> merge-base --is-ancestor <branch> origin/<TARGET_BASE>
   git -C <worktree> status --porcelain
   ```

   The second command must exit 0 and the third must print nothing (the ignored
   `.project/` is handled in step 6). Stop and report otherwise. A project that
   squash- or rebase-merges cannot pass the ancestry check; it writes its own
   evidence that the branch's content reached `<TARGET_BASE>` in the
   `## In this repository` section, keyed to this step, uses it instead, and
   records the evidence in the report.
4. Bring the target checkout up to date with its live-run check and
   `git -C <target> pull --ff-only`, confirming `<TARGET_BASE>` contains the
   merged PR (step 8's `branch -d` judges against it). Keep canonical `<dev>`
   synchronized separately; step 6 copies state there even for a child whose
   code has reached only the parent integration branch.
   Run the dev live-run check first, then:

   ```bash
   git -C <dev> pull --ff-only
   ```

   Stop and report if `<dev>` is not on `<BASE>`, local changes block the pull, or
   local `<BASE>` has diverged from `origin/<BASE>`. Do not merge, rebase or reset
   to force it (see the shared dev checkout rules). Conflicts between a PR and
   `<TARGET_BASE>` belong to the coordinator in dev at Merge, not here.
5. Reconcile obligations before stopping what this worktree started. `idle` or
   `done` only describes the foreground agent, not background acceptance or
   unfinished promises. Compare the wait records, Issue/PR commitments, project
   monitor and `.project/runs/`; keep the worktree if acceptance still needs it,
   or complete an authorized, acknowledged transfer first. Do not stop a run
   still responsible for acceptance just to make cleanup pass. Once no duty
   depends on the run or session, stop its remaining processes before migration.
   This step's order is fixed: processes stopped, then state and assets
   migrated, then the worktree removed.

   Save the current/terminal summary defined by agent-communication with the
   event/receipt state before migration. Include final version, covered outcomes,
   completed/transferred duties and successor ACKs, risks, evidence and prior
   user-report disposition. Record and verify the migrated summary's recovery
   path in the coordinator's `.project/state/` before removal. Later backlog
   uses that summary, not the retired session; a transferred risk follows its
   acknowledged owner. A child merged into integration retains parent duties.

   ```bash
   herdr pane list --workspace <ws>
   ```

   The agent must be `idle` or `done`; a `working` or `blocked` agent stops the
   close-out and goes to the maintainer. When `<MONITOR_CMD>` and `<STOP_CMD>`
   are defined, run `<MONITOR_CMD>` in `<worktree>` and stop every run it lists
   through `<STOP_CMD>`, one at a time, then run `<MONITOR_CMD>` again until it
   lists none. This applies only after the obligation check above; a run
   `<STOP_CMD>` cannot stop, or one the maintainer asked to keep, retains the
   worktree and goes to the maintainer. Never use `pkill`,
   `killall`, `fuser -k` or a name pattern: only the project's own `<STOP_CMD>`
   may stop a process, so that a process this worktree did not start is never
   touched.

   Then check what `<MONITOR_CMD>` does not see: host processes, background jobs
   and containers. The run records under `.project/runs/` name each process
   identity; confirm each recorded one is gone (`ps -p <pid>` on the recorded pid,
   never a name pattern). A recorded process that still runs and that
   `<STOP_CMD>` did not stop blocks the close-out. List the containers that mount
   the worktree, running or stopped (a stopped run kept for resume, a background
   job):

   ```bash
   (cd <worktree> && bash .agents/scripts/shared/inspect-state.sh)
   ```

   Its `## containers mounting this worktree` section names every container,
   running or stopped, with a mount whose source is inside `<worktree>`. Exit 3
   means it found one, or an installed runtime could not be queried; each blocks
   the close-out and goes to the maintainer. Do not stop or remove the container.
   With no container runtime installed the section prints `skip` and the check
   passes. Continue only when the agent is idle or done, `<MONITOR_CMD>` lists
   nothing, every recorded process identity is gone and no container mounts the
   worktree; otherwise stop here, keep the worktree and report.
6. Migrate local state and asset links to the dev checkout:

   ```bash
   (cd <worktree> && bash .agents/scripts/shared/teardown-worktree.sh --migrate-to <dev>)
   ```

   The script prints `inspect-state.sh` output (and exits 3 without migrating
   when step 5's container check fails), then `migrate-assets.sh` copies
   `.project/state`, `runs`, `artifacts`, `manifest` and the entries
   `.agents/scripts/project/migrate-project.rules` marks `copy` (by name or by a
   wildcard such as `plan-*.md`) into
   `<dev>/.project/migrations/<worktree-dir>-<UTC-timestamp>/`, and copies
   untracked `assets/` entries (asset links) into `<dev>/assets/`. Tracked files
   arrive through Git, and it refuses to overwrite a different existing destination
   asset. It deletes nothing. On success its last line is
   `ready for managed worktree removal; no source directory was deleted`; note the
   `migration=` path. On a non-zero exit, stop, keep the worktree and report the
   full output.

   Confirm from the output that the `verified:` count covers `.project/state`,
   `runs`, `artifacts`, `manifest` and every `migrate-project.rules` entry marked
   `copy`, and that the `assets/` section shows each asset link as `copy` or
   `same`. A `CONFLICT`, a `DIFFERS` line or a non-zero exit stops the close-out.
   This verified copy is what step 7 relies on before it removes the worktree.

   The script does not copy ignored files outside `.project/`. Read the
   `git status --short --ignored` section of its output and decide each such file
   with the maintainer.

   The migration directory is temporary custody, not storage. Results that cannot
   be rebuilt (run records, outputs, transcripts) must be archived to external
   storage and registered following `asset-lifecycle`: use `<ARCHIVE_CMD>`, ideally
   in the worktree before the merge. If archiving after the merge changes tracked
   files in the dev checkout (for example `assets/MANIFEST.yaml`), commit that change
   on `<BASE>` with the maintainer's confirmation and reference the Issue; do not
   leave the dev checkout dirty. If no command covers a result, do not write glue
   scripts (see `cli-first-operations`): report the gap and where the data lives so
   an Issue can add the command.
7. Confirm no unique copy is left, then remove the worktree. Every result the
   project must keep is in the step 6 migration directory or archived, the asset
   links resolve in `<dev>`, and no file under `.project/` or `assets/` in
   `<worktree>` is its only copy. Then run
   `herdr worktree remove --workspace <ws>`. Confirm the returned path is
   `<worktree>`. Do not add `--force`; if it is refused, report the reason.
8. Delete the branches:

   ```bash
   git -C <target> branch -d <branch>
   git -C <dev> push origin --delete <branch>
   ```

   If `-d` is refused, report the reason and do not use `-D`. Skip the second
   command when the remote branch is already gone.

   When the project follows `docker-objects-prefixed-and-removed` and the merged
   PR changed an image or a test fixture, also remove the image tags that only
   this branch used, under that record's rules.
9. Verify and report each step's output as evidence:
   - `herdr worktree list --workspace "$HERDR_WORKSPACE_ID"` no longer lists
     `<branch>`;
   - `git -C <dev> branch --list <branch>` and
     `git -C <dev> ls-remote --heads origin <branch>` print nothing;
   - `git -C <dev> rev-list --count <BASE>..origin/<BASE>` is 0 (when another
     coordinator merged since step 4, repeat step 4 first);
   - `<dev>/.project/migrations/` holds this run's directory, its `verified:`
     line covered `.project/state`, `runs`, `artifacts`, `manifest`, the `copy`
     rules and every asset link, and no unique copy of a result remains only in
     the retired worktree;
   - non-rebuildable results are archived and registered, or the gap is reported.
10. Confirm the post-delivery dependency re-evaluation from Merge step 5, also
    when close-out was retained. List what this Issue was blocking and start what
    is now free; notify already-started dependents to sync and finish acceptance:

    ```bash
    gh issue view <N> --repo <REPO> --json blocking \
      --jq '.blocking.nodes[] | select(.state=="OPEN") | .number'
    ```

    Also read acceptance-only waits in the parent/child plans and state receipts;
    they are not all represented by implementation blocked-by edges.

    For each `<M>` it prints, read its open blockers and claimant:

    ```bash
    gh issue view <M> --repo <REPO> --json number,blockedBy,parent,body \
      --jq '"#\(.number) open-blockers=\([.blockedBy.nodes[] | select(.state=="OPEN")] | length) parent=\(.parent.number // "none") claimant=\(.body | capture("(?m)^- coordinator: `?(?<c>[^`\n]*)").c // "none")"'
    ```

    - Claimed by you (or a sub-Issue of an Issue you claimed) and
      `open-blockers=0`: start it ([Start](#start)), from its latest declared
      target. For a running dependent, notify and recheck its acceptance wait.
    - Still has open blockers: leave it; report which Issues it still waits for.
    - Claimed by another coordinator: do not touch it; its coordinator starts it
      ([Several coordinators](#several-coordinators)). Report it to the maintainer
      only when that coordinator is gone.
    - Unclaimed and not a sub-Issue of yours: report it to the maintainer.

This skill provides process, not permission: it cannot override the project's
permission configuration or `AGENTS.md`.
