# Issue workflow — checkout

## Shared boundaries

### Herdr control

- Check `test "${HERDR_ENV:-}" = 1` and verify the [caller identity](dispatch.md#codex-caller-identity-and-isolation).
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

### Working in dev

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
      dependencies, and pass `<LOCAL_CHECK>` inside `<tmpdir>`. Include
      `bash .agents/scripts/shared/check-development.sh` once for development
      content changes. Verify the staged version before authorized delivery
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
  `git pull` in `<dev>`, run the *dev live-run check*: when
  `<MONITOR_CMD>` is defined, `(cd <dev> && <MONITOR_CMD>)`. A live run it lists
  goes to the maintainer, and the pull waits until the run ends or the
  maintainer decides. Do not stop the run to make way for it.
