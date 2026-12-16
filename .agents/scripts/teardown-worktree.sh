#!/usr/bin/env bash
set -euo pipefail

[[ "${1:-}" == '--migrate-to' && -n "${2:-}" ]] || {
  echo "usage: $0 --migrate-to CANONICAL_PROJECT [--also NAME]... [--skip NAME=REASON]..." >&2
  exit 2
}
root=$(git rev-parse --show-toplevel)
cd "$root"
destination=$2
shift 2
# The project's own preconditions (a stopped service, a released checkout) run
# before anything is inspected or copied; a non-zero exit stops the teardown
# with nothing migrated. The template never stops a process itself.
hook=.agents/scripts/teardown-project.sh
if [[ -e .agents/scripts/project/teardown-project.sh ]]; then
  [[ ! -e "$hook" ]] || { echo 'conflicting teardown-project.sh in scripts/ and scripts/project/' >&2; exit 2; }
  hook=.agents/scripts/project/teardown-project.sh
fi
if [[ -x "$hook" ]]; then
  "$hook" || {
    printf 'teardown-project.sh stopped the teardown; nothing was migrated\n' >&2
    exit 1
  }
fi
bash .agents/scripts/inspect-state.sh
bash .agents/scripts/migrate-assets.sh --to "$destination" "$@"
printf '\nready for managed worktree removal; no source directory was deleted\n'
