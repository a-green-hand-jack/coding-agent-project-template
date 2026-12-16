# Issue workflow — dispatch

Apply [Herdr control](checkout.md#herdr-control) before operating a pane or worktree.

- Herdr syntax in this skill was checked against herdr 0.9.4; the `worktree create`
  result paths in Start step 3 were last checked against 0.9.1. Run
  `herdr worktree --help`, `herdr agent --help` and `herdr pane --help`; the
  installed CLI is authoritative.
  General Herdr control rules: `herdr --skill`.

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

Resolve native naming from the [dated client capability record](../../../../knowledge/shared/agent-session-messaging.md)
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
   For maintainer-authorized read-only diagnosis, use existing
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
   the dated [capability record](../../../../knowledge/shared/agent-session-messaging.md)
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

1. Claim the Issue ([Claim](coordination.md#claim)) and confirm it has settled scope and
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
   integration is handled in dev at [Merge](merge.md#merge).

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
[Phased work](coordination.md#phased-work) for the relations and how they are recorded). This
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
coordinator line is written when the Issue is claimed ([Claim](coordination.md#claim)). A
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

The [handoff generator](../../../../scripts/shared/new-agent-prompt.sh) owns the
worker instructions. Follow the generated prompt for verification, provider
cost, reporting, storage and scope. Keep each instruction in its owning source.
Before implementation verify [caller identity](#codex-caller-identity-and-isolation)
and ACK scope. Use [delivery reporting](coordination.md#delivery-reporting-and-coordinator-reconciliation)
for handoffs and [write responsibility](acceptance.md#acceptance-write-responsibility)
when sharing acceptance inputs. The coordinator owns integration, conflict
resolution and [close-out](close-out.md). Archive irreplaceable results before merge.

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
