#!/usr/bin/env bash
# Print a read-only summary of this worktree's Git, .project/ and asset state, and
# the containers that mount a path inside it.
#
# Exit 3: a container (running or stopped) has a mount whose source is inside this
# worktree, or an installed container runtime cannot be queried. Either is a live
# task for close-out: removing the worktree would remove data a container still
# refers to. The check is skipped when no container runtime is installed.
set -euo pipefail

root=$(git rev-parse --show-toplevel)
cd "$root"
echo '## repository'
printf 'root: %s\n' "$root"
printf 'branch: %s\n' "$(git symbolic-ref --quiet --short HEAD || echo detached)"
echo
echo '## git status (including ignored state)'
git status --short --ignored
echo
echo '## filesystem'
df_mount() {
  df -Pk "$1" 2>/dev/null | awk 'NR==2 {fs=$1; for (i=1; i<=5; i++) sub(/^[^[:space:]]+[[:space:]]+/, ""); print fs "\t" $0}'
}
df_report() {
  local label=$1 target=$2 probe=${3:-$2}
  printf 'path: %s (%s)\n' "$target" "$label"
  df -Ph "$probe" 2>/dev/null || true
  df -Pi "$probe" 2>/dev/null || true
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
root_mount=$(df_mount "$root" || true)
[[ -z "$root_mount" ]] || seen_mounts+="$root_mount"$'\n'
df_report repository "$root"
report_external_mount() {
  local label=$1 raw=$2 probe mnt
  [[ "$raw" == /* ]] || return 0
  probe=$raw
  while [[ ! -e "$probe" && "$probe" != / ]]; do
    probe=$(dirname "$probe")
  done
  [[ -e "$probe" ]] || return 0
  mnt=$(df_mount "$probe" || true)
  [[ -n "$mnt" ]] || return 0
  printf '%s' "$seen_mounts" | grep -qxF -- "$mnt" && return 0
  seen_mounts+="$mnt"$'\n'
  df_report "$label" "$raw" "$probe"
}
if [[ -e .project ]]; then
  report_external_mount .project "$root/.project"
  for ptr in .project/*-dir; do
    [[ -f "$ptr" && ! -L "$ptr" ]] || continue
    if ptr_target=$(read_pointer_file "$ptr"); then
      report_external_mount "$ptr" "$ptr_target"
    fi
  done
fi
inspect_links=(.project/assets.links)
common_git=$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null || true)
if [[ "$(basename "$common_git")" == .git && "$(dirname "$common_git")" != "$root" ]]; then
  inspect_links+=("$(dirname "$common_git")/.project/assets.links")
fi
for links_file in "${inspect_links[@]}"; do
  [[ -f "$links_file" ]] || continue
  while IFS='=' read -r name target || [[ -n "$name" ]]; do
    [[ -z "$name" || "$name" == \#* ]] && continue
    target=${target%$'\r'}
    [[ "$target" == /* ]] || continue
    report_external_mount "asset:$name" "$target"
  done < "$links_file"
done
for asset_link in assets/*; do
  [[ -L "$asset_link" ]] || continue
  asset_target=$(readlink "$asset_link" 2>/dev/null || true)
  [[ "$asset_target" == /* ]] && report_external_mount "$asset_link" "$asset_target"
done
echo
echo '## project state'
if [[ -d .project ]]; then
  du -sh .project 2>/dev/null || true
  project_files=$(find -P .project -xdev -type f 2>/dev/null | wc -l | tr -d '[:space:]')
  printf 'files (.project local tree): %s\n' "${project_files:-0}"
  find .project -maxdepth 2 -type f -print | sort
else
  echo '.project does not exist; run setup-worktree.sh'
fi
echo
echo '## assets'
find assets -maxdepth 1 -type l -printf '%f -> %l\n' 2>/dev/null || true
echo
echo '## containers mounting this worktree'
live=0
runtimes=0
inside() { [[ "$1" == "$root" || "$1" == "$root"/* ]]; }
report_container_mount() {
  local runtime=$1 name=$2 status=$3 source=$4 destination=$5 resolved missing_note=
  [[ -n "$source" ]] || return 1
  resolved=$(realpath -m -- "$source" 2>/dev/null || printf '%s' "$source")
  if inside "$source" || inside "$resolved"; then
    [[ -e "$source" || -L "$source" ]] || missing_note=' (source path missing on host)'
    printf '%s: LIVE %s (%s) mounts %s at %s%s\n' "$runtime" "${name#/}" "$status" "$source" "$destination" "$missing_note"
    return 0
  fi
  return 1
}
for runtime in docker podman; do
  command -v "$runtime" >/dev/null 2>&1 || continue
  runtimes=1
  if ! ids=$("$runtime" ps -aq 2>&1); then
    printf '%s: FAIL cannot list containers: %s\n' "$runtime" "$(head -n 1 <<<"$ids")"
    live=1
    continue
  fi
  if [[ -z "$ids" ]]; then printf '%s: none\n' "$runtime"; continue; fi
  format='{{$n := .Name}}{{$s := .State.Status}}{{range .Mounts}}{{$n}}{{"\t"}}{{$s}}{{"\t"}}{{.Source}}{{"\t"}}{{.Destination}}{{"\n"}}{{end}}'
  found=0
  # Inspect all containers in one request; keep the per-container fallback for
  # races or errors so that an uninspectable live container still blocks removal.
  if mounts=$("$runtime" inspect --type container --format "$format" $ids 2>/dev/null); then
    ids=''
    while IFS=$'\t' read -r name status source destination; do
      if report_container_mount "$runtime" "$name" "$status" "$source" "$destination"; then
        found=1
        live=1
      fi
    done <<<"$mounts"
  fi
  for id in $ids; do
    # A container removed since `ps` is skipped; any other failure cannot be judged.
    if ! mounts=$("$runtime" inspect --type container --format "$format" "$id" 2>/dev/null); then
      if still=$("$runtime" ps -aq --filter "id=$id" 2>/dev/null) && [[ -z "$still" ]]; then continue; fi
      printf '%s: FAIL cannot inspect container %s\n' "$runtime" "$id"
      live=1
      continue
    fi
    while IFS=$'\t' read -r name status source destination; do
      if report_container_mount "$runtime" "$name" "$status" "$source" "$destination"; then
        found=1
        live=1
      fi
    done <<<"$mounts"
  done
  [[ $found -eq 1 ]] || printf '%s: none\n' "$runtime"
done
[[ $runtimes -eq 1 ]] || echo 'skip: no container runtime (docker, podman) installed'
if [[ $live -ne 0 ]]; then
  echo 'live task: a container mounts this worktree or cannot be checked; report to the maintainer before removing it' >&2
  exit 3
fi
