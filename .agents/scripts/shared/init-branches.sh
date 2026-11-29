#!/usr/bin/env bash
set -euo pipefail

root=$(git rev-parse --show-toplevel)
cd "$root"
remote=${1:-${BRANCH_MODEL_REMOTE:-origin}}
branch=${BRANCH_MODEL_BRANCH:-dev}

push_url=$(git remote get-url --push --all "$remote") || exit 1
if [[ -z "$push_url" || "$push_url" == *$'\n'* ]]; then
  echo "branch initialization requires one push destination on '$remote'" >&2
  exit 1
fi

if git show-ref --verify --quiet "refs/heads/$branch"; then
  echo "local branch exists: $branch"
else
  git branch "$branch" HEAD
  echo "created local branch: $branch from HEAD"
fi

if git ls-remote --exit-code --heads "$push_url" "refs/heads/$branch" >/dev/null; then
  echo "remote branch exists: $remote/$branch"
else
  status=$?
  [[ "$status" == 2 ]] || exit "$status"
  git push "$remote" "refs/heads/$branch:refs/heads/$branch"
  echo "pushed branch: $remote/$branch"
fi

if command -v gh >/dev/null 2>&1; then
  repo=$(gh repo view "$push_url" --json url --jq .url)
  [[ -n "$repo" ]]
  gh repo edit "$repo" --default-branch "$branch"
  echo "GitHub default branch: $branch"
else
  echo "Git branch ready; GitHub default branch pending because gh is unavailable" >&2
  exit 1
fi
