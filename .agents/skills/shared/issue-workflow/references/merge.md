# Issue workflow — merge

## Merge

### PR readiness gate

Before requesting review, reconcile any [delivery events](coordination.md#delivery-reporting-and-coordinator-reconciliation).
Check status and diff against the Issue, the closing reference, pushed commit
and parent, PR base and latest remote head. Verify the acceptance evidence
for that head. Report missing evidence to the implementer.
Record approval, merge, integrated checks and any applicable close-out as
they happen. Reuse the PR evidence without copying it into another ledger.

The coordinator merges the PRs of the Issue it claimed into `<TARGET_BASE>`. PRs of
several coordinators may be open at once and conflict, for example when each
appends to the same index. The responsible coordinator integrates PRs and resolves conflicts in the dev
checkout, protecting concurrent work and live runs.

Handle one PR at a time and re-check the next one after each merge. Another
coordinator may merge in between: when `gh pr merge` refuses or `<TARGET_BASE>` has
moved, go back to step 2.

1. Resolve `<target>` and the recorded `<TARGET_BASE>` (default `<dev>` and
   `<BASE>`). Run the [target live-run check](checkout.md#working-in-dev) first; with a live run, stop here
   and report before pulling. Otherwise `git -C <target> pull --ff-only`.
2. Inspect the PR:

   ```bash
   gh pr view <PR> --repo <REPO> --json state,baseRefName,headRefName,mergeable,mergeStateStatus
   ```

   `state` must be `OPEN` and the base `<TARGET_BASE>`. Maintainer approval must be
   visible on the PR or the Issue; without it, do not merge and report.
   `mergeable` `UNKNOWN` means GitHub is still computing it; query again.

   Require the full `<LOCAL_CHECK>` on the exact latest PR head. Focused
   development checks and hosted CI cannot replace it. Require test or
   documentation edits only for a specific gap or project requirement.

   Inspect existing local results first. Credit a passing command only when
   the recorded SHA matches GitHub's head, the command, protected inputs and
   relevant environment match, and the result is inspectable and still valid.
   A matching SHA alone cannot prove this. Rerun any missing, failed, uncertain,
   stale or explicitly independent check. A new head requires the full gate.
   Integration, pre-merge and release checks keep their own requirements.

   For any run, locate the verified worktree as in [Close-out](close-out.md)
   or use an authorized checkout or immutable snapshot of the PR head.
   Confirm HEAD against `gh pr view <PR> --repo <REPO> --json headRefOid`.
   If behind, fast-forward only after prior acceptance ends and write
   responsibility returns. Protect [acceptance inputs](acceptance.md) and
   explicitly return shared write responsibility even on failure.
   Leave one PR comment linking existing evidence and identifying:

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
3. Run `<PRE_MERGE_GATE>` when defined against the protected PR head or
   its immutable snapshot, even if all local check results were reusable.
   Apply the same input protection as in step 2 for the duration of this run.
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

6. If the PR has a worktree, [close it out](close-out.md) right away. Otherwise record
   the integration result and remaining duties without inventing a worktree.

## CI settings

Record the choice and reason in the project's `<CI>` slot.

- `yes` adopts the optional workflow. Read the result once and note it on
  the PR. The merge gate remains `<LOCAL_CHECK>`.
- `no` omits it at adoption.
- `adopted-but-unavailable` keeps it when billing or quota prevents startup.
  Follow the first-push instructions. Once GitHub recognizes the workflow,
  `gh workflow disable template-check.yml --repo <REPO>` stops unstarted runs.
  Use `gh workflow enable template-check.yml --repo <REPO>` when available.

Align branch protection with the gate. A required job that depends on a flaky
mirror can deadlock merges, particularly with `enforce_admins`. If the project
requires heavy jobs, cache dependencies and consolidate jobs sharing the same
environment. `diagnose-environment.sh` warns about `required_status_checks`
on main and the integration branch.
