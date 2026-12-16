# Issue workflow — close-out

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

Apply [Herdr control](checkout.md#herdr-control) before operating the worktree.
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
      `open-blockers=0`: start it ([Start](dispatch.md#start)), from its latest declared
      target. For a running dependent, notify and recheck its acceptance wait.
    - Still has open blockers: leave it; report which Issues it still waits for.
    - Claimed by another coordinator: do not touch it; its coordinator starts it
      ([Several coordinators](coordination.md#several-coordinators)). Report it to the maintainer
      only when that coordinator is gone.
    - Unclaimed and not a sub-Issue of yours: report it to the maintainer.

This skill provides process, not permission: it cannot override the project's
permission configuration or `AGENTS.md`.
