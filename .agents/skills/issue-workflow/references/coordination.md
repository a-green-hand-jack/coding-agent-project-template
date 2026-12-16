# Issue workflow — coordination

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
  [Shared boundaries](checkout.md#shared-boundaries).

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
   [Dispatch by difficulty](dispatch.md#dispatch-by-difficulty)). Read the body again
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
   [`project-memory-governance`](../../project-memory-governance/SKILL.md#harvesting-client-private-memory)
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
   confirmed dispatch for each; apply [Start](dispatch.md#start), [Merge](merge.md#merge) and
   [Close-out](close-out.md#close-out) only when their worktree/PR exists. A PR says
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
   (check blocked-by as in [Start](dispatch.md#start)); it does not wait in arrival order
   ([Independent Issues run in parallel](dispatch.md#independent-issues-run-in-parallel)).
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

In [Start](dispatch.md#start) and [Merge](merge.md#merge), `<TARGET_BASE>` means the Issue's recorded PR target,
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
   links or summaries ([Shared boundaries](checkout.md#shared-boundaries)), keeping private
   repository names, internal logs and local paths out of any public companion.

### Delivery reporting and coordinator reconciliation

At dispatch, the claimant supplies its name, pane and native session/thread
mapping (or a recorded unresolved-address fallback), the task/role/attempt,
reporting authorization and recovery route in the local handoff. The worker
ACKs that scope before implementation. Public Dispatch keeps only safe task
and claimant names; machine-private routing lives under `.project/state/`.

The worker proactively sends these events to that claimant using
[`agent-communication`](../../agent-communication/SKILL.md#delivery-events-and-recovery):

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

Use the communication skill's [message cadence](../../agent-communication/SKILL.md#message-cadence):
handoffs, blockers and changes affecting the receiver's next action go promptly;
results at the same checkpoint and version can share one message, including a
PR-created event. Routine progress stays local. Combining events must retain
each event's identity, duties and required ACK; it cannot delay a critical handoff.

The claimant reconciles at active checkpoints: resume, received results or user
requests, before ending a coordination turn, before merge and after a head
change. First apply the communication skill's
[receive-time classification](../../agent-communication/SKILL.md#receive-and-reconcile-before-acting)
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
