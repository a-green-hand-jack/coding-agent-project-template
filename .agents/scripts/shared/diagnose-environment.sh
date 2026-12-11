#!/usr/bin/env bash
set -euo pipefail

root=$(git rev-parse --show-toplevel)
cd "$root"
fail=0
check() {
  if "$@" >/dev/null 2>&1; then printf 'ok   %s\n' "$*"; else printf 'FAIL %s\n' "$*"; fail=1; fi
}

check git --version
check bash --version
# The project's Python: AGENTS_PYTHON first, then a virtual environment at
# .project/venv, then .venv, then python3 on PATH. The same order holds in the
# other inherited commands.
python=${AGENTS_PYTHON:-}
if [[ -z "$python" ]]; then
  if [[ -x "$root/.project/venv/bin/python3" ]]; then
    python=$root/.project/venv/bin/python3
  elif [[ -x "$root/.venv/bin/python3" ]]; then
    python=$root/.venv/bin/python3
  else
    python=python3
  fi
fi
if "$python" -I -c 'import yaml, markdown_it' >/dev/null 2>&1; then
  printf 'ok   %s -I -c "import yaml, markdown_it"\n' "$python"
else
  printf 'FAIL %s -I -c "import yaml, markdown_it": PyYAML or markdown-it-py is missing for this interpreter\n' "$python"
  echo '     The development commands run Python in isolated mode (-I), which ignores user site-packages and PYTHONPATH.'
  echo '     A virtual environment at .project/venv or .venv is used automatically while AGENTS_PYTHON stays unset.'
  echo "     Install both packages into that interpreter (python3 -m pip install 'PyYAML>=6.0,<7' 'markdown-it-py>=3,<5'),"
  echo '     or, where pip refuses an externally managed interpreter, create a virtual environment with them and'
  echo '     export AGENTS_PYTHON=<venv>/bin/python before running the commands.'
  fail=1
fi
[[ -d .agents ]] && printf 'ok   .agents directory\n' || { echo 'FAIL .agents directory'; fail=1; }
[[ -f .env.example ]] && printf 'ok   .env.example\n' || { echo 'FAIL .env.example'; fail=1; }
if [[ -d assets ]]; then
  [[ -f assets/MANIFEST.yaml ]] && printf 'ok   assets manifest\n' || { echo 'FAIL assets manifest'; fail=1; }
else
  echo 'skip assets manifest: this repository keeps no assets/ directory'
fi

# Git must track the two files above and ignore the worktree-local state. An
# existing repository's .gitignore often ignores .env.* or assets/, so the files
# exist locally but never reach a commit, a fresh clone or CI.
for tracked in .env.example assets/MANIFEST.yaml; do
  if [[ -f "$tracked" ]] && git check-ignore -q -- "$tracked"; then
    printf 'FAIL %s is ignored by Git: %s\n' "$tracked" "$(git check-ignore -v -- "$tracked")"
    case "$tracked" in
      .env.example) echo '     Add `!.env.example` after the `.env.*` rule in .gitignore.' ;;
      *) echo '     Replace an `assets/` rule with `assets/*` followed by `!assets/README.md`, `!assets/MANIFEST.yaml` and `!assets/.gitkeep` (a directory rule cannot be undone by an exception).' ;;
    esac
    fail=1
  fi
done
if [[ -f .project/home ]]; then
  if git check-ignore -q -- .project/home; then
    printf 'ok   .project/home is ignored by Git\n'
  else
    echo 'FAIL .project/home is not ignored by Git: worktree state, including the .project/credentials link, would show as untracked and can be committed'
    echo '     Add `.project/` to .gitignore.'
    fail=1
  fi
fi

registry=.agents/content-registry.yaml
template_version=
[[ ! -f "$registry" ]] || template_version=$(sed -n '/^template:/,/^[^[:space:]]/p' "$registry" | sed -n 's/^  version: *//p' | head -n 1)
if [[ -n "$template_version" ]]; then
  printf 'ok   adopted template version: %s\n' "$template_version"
else
  fail=1
  if [[ ! -f "$registry" ]]; then
    printf 'FAIL %s is missing; adopt the template with .agents/skills/shared/template-adoption/\n' "$registry"
  else
    if grep -q '^template:' "$registry"; then
      printf 'FAIL adopted template version is not recorded: `template:` in %s has no `version:` line\n' "$registry"
      echo '     Add `  version: <TAG>` under `template:`, taking <TAG> from the first command below.'
    else
      printf 'FAIL adopted template version is not recorded: %s has no `template:` block\n' "$registry"
      echo '     Repositories adopted before v0.1.5 have none. Backfill it, then rerun this script.'
    fi
    cat <<'HINT'
     1. Read the adopted tag from the release tags this checkout follows or the adoption commit:
          git tag --sort=-v:refname | head -n 20
          git log --reverse --format='%h %s' -- .agents/content-registry.yaml
     2. With no `template:` block, insert one, replacing <TAG> (for example v0.1.1) and <TEMPLATE_URL>,
        the URL of the template repository this one was made from and follows (for a project made
        from a derived template, the derived template, not its upstream; GitHub shows it as
        "generated from", otherwise take it from the adoption commit or those release tags):
          awk -v tag=<TAG> -v url=<TEMPLATE_URL> '/^(default_scope|matching|classes|entries):/ && !done { print "template:"; print "  repository: " url; print "  version: " tag; done = 1 } { print }' .agents/content-registry.yaml > .agents/content-registry.yaml.new && mv .agents/content-registry.yaml.new .agents/content-registry.yaml
     See .agents/skills/shared/template-upgrade/SKILL.md ("Backfill a missing template record").
HINT
  fi
fi

# An adopter writes its adaptations of a shared_with_adaptation skill or memory
# record in a trailing section (template-adoption step 5). The template
# repository itself has none, so only warn in other repositories.
remote_id() { sed -E 's#^[a-z+]+://##; s#^[^@/]*@##; s#^([^/:]+):#\1/#; s#\.git$##; s#/$##' <<<"$1"; }
template_repo=
[[ ! -f "$registry" ]] || template_repo=$(sed -n '/^template:/,/^[^[:space:]]/p' "$registry" | sed -n 's/^  repository: *//p' | head -n 1)
remote=${1:-${BRANCH_MODEL_REMOTE:-origin}}
branch=${BRANCH_MODEL_BRANCH:-dev}
push_url=$(git remote get-url --push --all "$remote" 2>/dev/null) || push_url=
if [[ "$push_url" == *$'\n'* ]]; then
  echo "FAIL ambiguous push destination on '$remote'"
  exit 1
fi
if [[ -z "$template_repo" ]]; then
  :
elif [[ -n "$push_url" && "$(remote_id "$push_url")" == "$(remote_id "$template_repo")" ]]; then
  echo 'skip adaptation sections (template repository)'
else
  while IFS= read -r entry; do
    file=$entry
    [[ "$entry" == */ ]] && file=${entry}SKILL.md
    [[ -f "$file" ]] || continue
    if grep -qxF '## In this repository' "$file"; then
      printf 'ok   adaptation section: %s\n' "$file"
    else
      printf 'warn adaptation section missing: %s (end it with `## In this repository`; see template-adoption step 5)\n' "$file"
    fi
  done < <(awk '/^  - path: / { p = $3 } /^    scope: shared_with_adaptation$/ && (p ~ /^\.agents\/skills\/.+\/$/ || p ~ /^\.agents\/memory\/.+\.md$/) { print p }' "$registry")
fi

# Only a derived template records the template it follows, in template.upstream
# (registry template block; a project made from it records only it).
upstream_block=
[[ ! -f "$registry" ]] || upstream_block=$(sed -n '/^template:/,/^[^[:space:]]/p' "$registry" |
  awk '/^  upstream:/ { u = 1; print; next } u && /^    / { print; next } u && /^  [^ #]/ { exit }')
if [[ -n "$upstream_block" ]]; then
  upstream_repo=$(sed -n 's/^    repository: *//p' <<<"$upstream_block" | head -n 1)
  upstream_version=$(sed -n 's/^    version: *//p' <<<"$upstream_block" | head -n 1)
  if [[ -n "$upstream_repo" && -n "$upstream_version" ]]; then
    printf 'ok   upstream template: %s %s\n' "$upstream_repo" "$upstream_version"
  else
    printf 'FAIL template.upstream in %s needs `repository:` and `version:` lines, indented four spaces\n' "$registry"
    fail=1
  fi
  if [[ -n "$push_url" && -n "$template_repo" && "$(remote_id "$push_url")" != "$(remote_id "$template_repo")" ]]; then
    printf 'warn %s has template.upstream but the selected repository differs from %s: a project made from a derived template records only that template; remove the `upstream:` block\n' "$registry" "$template_repo"
  fi
fi

for product_file in pyproject.toml Dockerfile install.sh .dockerignore; do
  if [[ -f "$product_file" ]]; then
    printf 'ok   optional product file: %s\n' "$product_file"
  else
    printf 'skip optional product file: %s\n' "$product_file"
  fi
done
if [[ -f .dockerignore ]]; then
  for excluded in .agents .project AGENTS.md CLAUDE.md; do
    if grep -Fxq "$excluded" .dockerignore || grep -Fxq "$excluded/" .dockerignore; then
      printf 'ok   docker excludes %s\n' "$excluded"
    else
      printf 'FAIL docker exclusion missing: %s\n' "$excluded"
      fail=1
    fi
  done
fi

local_branch=0
remote_branch=0
git show-ref --verify --quiet "refs/heads/$branch" && local_branch=1
[[ -n "$push_url" ]] && git ls-remote --exit-code --heads "$push_url" "refs/heads/$branch" >/dev/null 2>&1 && remote_branch=1
branch_level=FAIL branch_hint='run .agents/scripts/shared/init-branches.sh'
if [[ $local_branch == 0 && $remote_branch == 0 && "$(git symbolic-ref --quiet --short HEAD || true)" != main ]]; then
  branch_level=warn branch_hint='expected while adopting: the maintainer runs .agents/scripts/shared/init-branches.sh after the adoption merges'
fi
branch_problem() { printf '%-4s %s (%s)\n' "$branch_level" "$1" "$branch_hint"; [[ $branch_level == warn ]] || fail=1; }
if [[ $local_branch == 1 || ( "${GITHUB_ACTIONS:-}" == true && $remote_branch == 1 ) ]]; then
  echo "ok   $branch branch available"
else
  branch_problem "local $branch branch"
fi
if [[ $remote_branch == 1 ]]; then
  echo "ok   $remote/$branch branch"
else
  branch_problem "$remote/$branch branch"
fi

repo=
if [[ -n "$push_url" ]] && command -v gh >/dev/null 2>&1 && repo_view=$(gh repo view "$push_url" --json visibility,url,defaultBranchRef 2>/dev/null); then
  repo=$(jq -er .url <<<"$repo_view")
  visibility=$(jq -r .visibility <<<"$repo_view")
  default_branch=$(jq -r '.defaultBranchRef.name // "unknown"' <<<"$repo_view")
  printf 'ok   repository visibility: %s\n' "$visibility"
  if [[ "$default_branch" == "$branch" ]]; then
    echo "ok   GitHub default branch: $branch"
  else
    branch_problem "GitHub default branch: $default_branch"
  fi
else
  echo 'skip repository visibility/default branch (selected repository unavailable)'
fi

# Hosted CI that cannot start at all (billing, a spending limit, no Actions
# minutes left) leaves a red check on every push while nothing runs. Name that
# state and the command that stops it. CI is a note, never the gate
# (issue-workflow `<CI>`), so nothing here fails.
if [[ -f .github/workflows/template-check.yml ]]; then
  if [[ -z "$repo" ]]; then
    echo 'skip last template-check run: selected repository unavailable'
  elif last=$(gh run list --repo "$repo" --workflow template-check.yml --limit 1 --json databaseId,conclusion,status \
       --jq '.[0] | "\(.databaseId) \(.conclusion // .status)"' 2>/dev/null) && [[ -n "$last" ]]; then
    read -r run_id conclusion <<<"$last"
    jobs=$(gh run view "$run_id" --repo "$repo" --json jobs --jq '.jobs | length' 2>/dev/null || true)
    if [[ "$jobs" == 0 ]]; then
      printf 'warn template-check run %s has no job: hosted CI could not start (billing or a spending limit)\n' "$run_id"
      echo '     Every push keeps leaving that red check while nothing runs: stop the runs with'
      echo "     gh workflow disable template-check.yml --repo $repo (record issue-workflow <CI> as adopted-but-unavailable)"
      echo "     To restore it when Actions can start: gh workflow enable template-check.yml --repo $repo"
    elif [[ "$conclusion" == failure ]]; then
      printf 'warn template-check run %s failed: gh run view %s --log-failed --repo %s\n' "$run_id" "$run_id" "$repo"
    else
      printf 'ok   last template-check run %s: %s\n' "$run_id" "$conclusion"
    fi
  else
    echo 'skip last template-check run: gh is unauthenticated or this workflow has not run yet'
  fi
fi

if [[ -z "$repo" ]]; then
  echo 'skip branch protection required_status_checks: selected repository unavailable'
else
  repo_slug=$(sed -E 's#^[a-z+]+://[^/]+/##; s#\.git$##; s#/$##' <<<"$repo")
  protected_branches=(main)
  [[ "$branch" == main ]] || protected_branches+=("$branch")
  for protected_branch in "${protected_branches[@]}"; do
    prot_checks=
    rules_checks=
    enforce_admins=false
    prot_unreadable=0
    rules_unreadable=0

    prot_rc=0
    prot_out=$(gh api "repos/$repo_slug/branches/$protected_branch/protection" 2>&1) || prot_rc=$?
    if [[ $prot_rc == 0 ]]; then
      if prot_checks=$(jq -r '[(.required_status_checks.checks // [] | .[].context), (.required_status_checks.contexts // [] | .[])] | map(select(type == "string" and length > 0)) | unique[]' <<<"$prot_out" 2>/dev/null); then
        enforce_admins=$(jq -r '.enforce_admins.enabled // false' <<<"$prot_out" 2>/dev/null || echo false)
      else
        prot_checks=
        prot_unreadable=1
      fi
    elif [[ "$prot_out" != *404* && "$prot_out" != *"Branch not protected"* && "$prot_out" != *"Not Found"* ]]; then
      prot_unreadable=1
    fi

    rules_rc=0
    rules_out=$(gh api "repos/$repo_slug/rules/branches/$protected_branch" 2>&1) || rules_rc=$?
    if [[ $rules_rc == 0 ]]; then
      if ! rules_checks=$(jq -r 'if type == "array" then [.[] | select(.type == "required_status_checks") | .parameters.required_status_checks // [] | .[].context] | map(select(type == "string" and length > 0)) | unique[] else error("not array") end' <<<"$rules_out" 2>/dev/null); then
        rules_checks=
        rules_unreadable=1
      fi
    elif [[ "$rules_out" != *404* && "$rules_out" != *"Not Found"* ]]; then
      rules_unreadable=1
    fi

    all_checks=$(printf '%s\n%s\n' "$prot_checks" "$rules_checks" | awk 'NF' | LC_ALL=C sort -u | paste -sd ',' - | sed 's/,/, /g')
    if [[ -n "$all_checks" ]]; then
      admin_note=
      [[ "$enforce_admins" == true ]] && admin_note=' (enforce_admins: true)'
      printf 'warn branch protection on %s requires status checks (%s)%s: verify this matches issue-workflow <CI> (<LOCAL_CHECK> is the merge gate)\n' "$protected_branch" "$all_checks" "$admin_note"
      echo '     Heavy or flaky hosted CI checks in required_status_checks can deadlock merges; review remote branch protection/rulesets manually.'
    elif [[ $prot_unreadable == 1 || $rules_unreadable == 1 ]]; then
      printf 'skip branch protection on %s: unable to read GitHub branch protection or rulesets (requires authenticated gh with read access)\n' "$protected_branch"
    else
      printf 'ok   branch protection on %s: no required_status_checks\n' "$protected_branch"
    fi
  done
fi

if [[ -f .project/home ]]; then
  expected=$(cat .project/home)
  [[ "$expected" == "$root" ]] && printf 'ok   worktree marker\n' || { echo 'FAIL worktree marker'; fail=1; }
else
  echo 'FAIL .project/home (run setup-worktree.sh)'
  fail=1
fi

# One status line per credential credentials.yaml needs, from its read-only
# probe; no value is printed (llm-credentials).
if [[ -f credentials.yaml ]]; then
  probe_status=0
  probe_output=$(bash .agents/scripts/shared/probe-credentials.sh 2>&1) || probe_status=$?
  while IFS= read -r line; do
    case $line in
      'credential '*': ok '*) printf 'ok   %s\n' "$line" ;;
      'credential '*': failed (required'*) printf 'FAIL %s\n' "$line"; fail=1 ;;
      'credential '*': failed '*) printf 'warn %s\n' "$line" ;;
      'credential '*': not-probed '*) printf 'skip %s\n' "$line" ;;
      *) printf '%s %s\n' "$([[ $probe_status == 2 ]] && echo FAIL || echo warn)" "$line" ;;
    esac
  done <<<"$probe_output"
  [[ $probe_status != 2 ]] || fail=1
else
  echo 'skip credentials: no credentials.yaml (llm-credentials)'
fi

[[ -d assets ]] && while IFS= read -r -d '' link; do
  if [[ ! -e "$link" ]]; then
    printf 'FAIL broken asset link: %s\n' "$link"
    fail=1
  fi
done < <(find assets -type l -print0 2>/dev/null)

# A linked worktree also inherits the primary checkout's link mappings, which
# setup-worktree.sh creates.
links_files=(.project/assets.links)
common=$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null || true)
if [[ "$(basename "$common")" == .git && "$(dirname "$common")" != "$root" ]]; then
  links_files+=("$(dirname "$common")/.project/assets.links")
fi
for links_file in "${links_files[@]}"; do
  [[ -f "$links_file" ]] || continue
  while IFS='=' read -r name target; do
    [[ -z "$name" || "$name" == \#* ]] && continue
    if [[ ! -e "assets/$name" ]]; then
      printf 'FAIL missing configured asset link: assets/%s (run setup-worktree.sh)\n' "$name"
      fail=1
    fi
    [[ -e "$target" ]] || { printf 'FAIL missing configured asset target: %s\n' "$target"; fail=1; }
  done < "$links_file"
done

disk_warn_pct=${DISK_WARN_PCT:-90}
if [[ ! "$disk_warn_pct" =~ ^[0-9]+$ ]] || (( disk_warn_pct < 1 || disk_warn_pct > 100 )); then
  printf 'warn invalid DISK_WARN_PCT=%s; using 90\n' "$disk_warn_pct"
  disk_warn_pct=90
fi
df_mount_key() {
  df -Pk "$1" 2>/dev/null | awk 'NR==2 {fs=$1; for (i=1; i<=5; i++) sub(/^[^[:space:]]+[[:space:]]+/, ""); print fs "\t" $0}'
}
df_last_pct() {
  awk 'NR==2 {
    pct = ""
    for (i = 3; i < NF; i++) {
      if ($i ~ /^[0-9]+%$/ && $(i-1) ~ /^-?[0-9]+$/ && $(i-2) ~ /^-?[0-9]+$/) {
        pct = $i
        sub(/%$/, "", pct)
      }
    }
    if (pct != "") print pct
  }'
}
read_pointer_file() {
  local line found=
  while IFS= read -r line || [[ -n "$line" ]]; do
    line=${line%$'\r'}
    [[ -n "$line" ]] || continue
    [[ -z "$found" && "$line" == /* ]] || return 1
    found=$line
  done < "$1"
  [[ -n "$found" ]] && printf '%s\n' "$found"
}
seen_mounts=
check_filesystem_headroom() {
  local label=$1 raw=$2 probe mnt mount_point bytes_pct inodes_pct warned=0
  [[ "$raw" == /* ]] || return 0
  probe=$raw
  while [[ ! -e "$probe" && "$probe" != / ]]; do
    probe=$(dirname "$probe")
  done
  [[ -e "$probe" ]] || return 0
  mnt=$(df_mount_key "$probe" || true)
  [[ -n "$mnt" ]] || return 0
  printf '%s' "$seen_mounts" | grep -qxF -- "$mnt" && return 0
  seen_mounts+="$mnt"$'\n'
  mount_point=${mnt#*$'\t'}
  bytes_pct=$(df -Pk "$probe" 2>/dev/null | df_last_pct || true)
  inodes_pct=$(df -Pi "$probe" 2>/dev/null | df_last_pct || true)
  if [[ -n "$bytes_pct" ]] && (( bytes_pct >= disk_warn_pct )); then
    printf 'warn filesystem %s (%s) bytes at %s%% (threshold %s%%): archive or configure an external data directory; see .agents/skills/shared/asset-lifecycle/\n' "$label" "$mount_point" "$bytes_pct" "$disk_warn_pct"
    warned=1
  fi
  if [[ -n "$inodes_pct" ]] && (( inodes_pct >= disk_warn_pct )); then
    printf 'warn filesystem %s (%s) inodes at %s%% (threshold %s%%): archive or consolidate small files; see .agents/skills/shared/asset-lifecycle/\n' "$label" "$mount_point" "$inodes_pct" "$disk_warn_pct"
    warned=1
  fi
  if [[ $warned == 0 && -n "$bytes_pct" ]]; then
    if [[ -n "$inodes_pct" ]]; then
      printf 'ok   filesystem %s (%s): bytes %s%%, inodes %s%%\n' "$label" "$mount_point" "$bytes_pct" "$inodes_pct"
    else
      printf 'ok   filesystem %s (%s): bytes %s%%\n' "$label" "$mount_point" "$bytes_pct"
    fi
  fi
}
check_filesystem_headroom repository "$root"
if [[ -e .project ]]; then
  check_filesystem_headroom .project "$root/.project"
  for ptr in .project/*-dir; do
    [[ -f "$ptr" && ! -L "$ptr" ]] || continue
    if ptr_target=$(read_pointer_file "$ptr"); then
      check_filesystem_headroom "$ptr" "$ptr_target"
    fi
  done
fi
for links_file in "${links_files[@]}"; do
  [[ -f "$links_file" ]] || continue
  while IFS='=' read -r name target || [[ -n "$name" ]]; do
    [[ -z "$name" || "$name" == \#* ]] && continue
    target=${target%$'\r'}
    [[ "$target" == /* ]] || continue
    check_filesystem_headroom "asset:$name" "$target"
  done < "$links_file"
done
[[ -d assets ]] && for asset_link in assets/*; do
  [[ -L "$asset_link" ]] || continue
  asset_target=$(readlink "$asset_link" 2>/dev/null || true)
  [[ "$asset_target" == /* ]] && check_filesystem_headroom "$asset_link" "$asset_target"
done

exit "$fail"
