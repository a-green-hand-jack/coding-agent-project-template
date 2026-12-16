---
name: engineering-change
description: Design, implement, debug and refactor code with evidence proportional to the change.
---

# Engineering change

Use this skill when implementing a code change, investigating a defect or
refactoring behavior. Adapt the checks to the affected behavior and risk; finish
the full authorized outcome rather than treating a smaller edit as the goal.

1. Identify the observable outcome, affected interfaces, data and state owners.
   Understand the existing design before choosing a change. Remove unnecessary
   complexity where doing so helps the requested outcome; do not redesign unrelated
   code or add tooling solely because a task is difficult.
2. For a defect, reproduce the failure when feasible and establish why it occurs.
   Preserve useful failure evidence, fix the cause and verify the original
   scenario. If reproduction is impractical, state the evidence and limitation.
3. Model important state and validate external inputs at their boundaries. Where
   retries or interruption are possible, consider idempotence and recovery; where
   concurrent writers matter, isolate state or enforce ownership. Apply these
   choices to the actual operation, not as universal architecture mandates.
4. During development, run existing checks that exercise the affected behavior
   through the interface users rely on. If a useful test is impractical, report
   other evidence and its limits. When the evidence covers the risk and agreed
   requirements, the product change can stand alone. Keep all required Issue,
   merge and release checks.

   - Add an assertion for a specific regression worth preventing that existing
     checks miss. If a check blocks a valid change, first verify the promise
     it protects. Preserve valid coverage and explain why you replace or retire
     an obsolete assertion. Avoid tests that merely mirror implementation.
   - Update usage docs when public usage changes, project memory when a lasting
     decision changes, and registry entries when the managed content they
     describe changes. Running a check alone requires none of these edits.

   For example, if a directory automatically discovers a new valid entry and
   usage stays the same, verify discovery and stop. If the total was never a
   requirement, drop a stale count assertion instead of bumping it. Leave rules
   and usage docs alone. If discovery accepts an invalid entry, reproduce it
   with that input and verify rejection after the fix. When existing checks
   miss this requirement, keep the input as a focused regression case.

   When claiming that a skill or instruction changed agent behavior, name the
   target task and the expected action. For example, a skill may be installed
   and listed in a session. To check whether it reached the agent on that task,
   look for a read or invocation in the task trace. For automatic injection,
   check the actual input for that turn. If delivery is unobservable, record it
   as unknown. Then inspect the action or artifact against the task criterion.
   A claim of improvement needs a comparable earlier result.
5. For refactoring, establish the behavior that must remain, change the structure,
   and verify that behavior still holds. Work in verifiable units while retaining
   responsibility for the complete requested scope.
6. Select existing complexity, duplication or mutation tools when they answer a
   concrete question and are available; do not impose fixed scores, introduce new
   dependencies or require exhaustive mutation testing by default. Report what
   was actually checked and leave unrelated findings outside the claimed result.

## Removing or relocating tracked directories

When a change deletes or relocates a Git-tracked directory for the first time,
inspect the old path in the same change rather than relying on a clean
`git status` or a fresh checkout. Ignored build caches (such as `__pycache__/`)
can remain on disk after `git rm` leaves zero tracked files behind.

1. Identify each old directory path vacated by the change and verify no tracked
   files remain in the Git index: `git ls-files -- <old-path>` must print
   nothing.
2. Inspect the actual entries on disk at `<old-path>`, including hidden and
   Git-ignored entries (for example `ls -la <old-path>` or
   `find <old-path> -mindepth 1`). `.gitignore` describes tracking behavior
   only; judge whether each entry is rebuildable independently.
3. Remove only verified rebuildable caches item by item, then remove the
   now-empty directory with a command that deletes only empty directories (such
   as `rmdir`). If you find unknown content, user-created files, symlinks or
   durable state, leave the path intact and explain why in your report.
4. Confirm the expected old paths are gone (or their retained items are
   explained) and recheck `git status` and the diff scope to ensure no
   unrelated path was touched.
5. When other existing checkouts must clean the same vacated paths after
   pulling, list the old paths and this check in the accompanying migration or
   upgrade notes. Existing checkouts can run the check as needed; fresh
   checkouts need no historical cleanup.

This procedure applies only to the specific tracked directory paths removed or
relocated by the current change. Do not run repository-wide cleanup sweeps,
install automatic deletion hooks, or apply this procedure to run records
(`.project/`), external assets (`assets/`) or credentials.

Inspired by [ub-mode](https://github.com/unclebob/ub-mode); this procedure is
independently written and selectively adapted to the template's workflow.
