---
name: template-upgrade
description: Upgrade a downstream repository from one template release to another.
---

# Upgrade a downstream template user

Use this skill when a repository already follows an earlier template release and
needs changes from a newer tag, such as `v0.1.0` to `v0.1.1`.

## Contract

Treat the downstream repository as an owned product. Preserve its product code,
domain docs, local memory, knowledge, skills, assets, public behavior and local
customizations unless the user explicitly approves a change. Never replace the
downstream repository with the template tree or merge template history into it.

## The upgrade command

The target tag’s `upgrade-template.sh [--check] [--resolved PATH]... TARGET_TAG`
does the mechanical part of steps 1, 2 and 5:

- It reads the followed template from the registry (step 1) and fetches both
  tags into `.project/state/template-upgrade/<name>.git`; once both tags are
  there it works offline.
- For each path changed between the tags it applies step 5 by the target
  release's registry (the source release's for a removed path). It skips
  `scope: template` and project-owned paths, keeps out a path the repository
  recorded in `omitted:`, and prints the release's diff for an
  `upgrade: review` file. When such a file moves with its package, its local
  bytes and executable mode move unchanged. A shared file is replaced above its
  `## In this repository` section after check 1, or whole when unchanged here
  (three-way merged when it has no section); an inserted block the repository
  already holds verbatim is not inserted a second time, so a project that made
  the same change by hand neither grows a duplicate nor differs from the
  release; a new shared path is added, and a
  removed one is removed only when unchanged here. It never touches `assets/`,
  `.project/` or `.env`.
- It merges the registry key by key and entry by entry. It never takes
  `scope: template` entries or the template's `writing:` block, keeps this
  repository's `writing:` block and the repository and version values of its
  `template` block, and sets the followed version to the target only when
  nothing conflicts. An entry whose path or ID is in the `omitted:` records
  stays out while the path is absent (`kept out: <path>`, reason kept, files
  untouched); when the path is present the omission is dropped and the entry
  registered (`adopted: <path>`, or `project-owned: <path>` for a project file
  at a template-only path). A local retired/rejected/superseded entry wins over
  a redundant omission, whose reason the plan prints (`kept <status>: <path>`);
  with the file still present it is a conflict. An active `optional: true` entry
  whose file is missing becomes an omission (`omitted: <path>`). An identity is
  never both omitted and live. A derived template (`template.upstream`) keeps its own
  `scope: template` entries; one that collides with upstream content is a
  conflict.
- A local edit that the release's change overlaps is a conflict: it is never
  overwritten, a `git merge-file` proposal is written under
  `.project/state/template-upgrade/proposals/`, and the command exits 1. A
  section whose slots or keyed steps changed is listed as a manual step.
- It prints what it applied, skipped, refused, left for review and for manual
  steps, the upgrade section of every release it crosses, and
  `Light path: yes|no`. `--check` changes nothing outside
  `.project/state/template-upgrade/`.

Run it again after resolving a conflict: a file that already holds the
target's change counts as applied, and a file resolved by hand in another way
is accepted with `--resolved <path>` (the registry too) once no conflict marker
is left. Never edit the followed version by hand.

### Run the target release command

Use the complete command directory from the requested tag for both preview and
application. From the downstream root set `TEMPLATE_URL` to the followed
repository (for a derived template, `template.upstream.repository`) and
`TARGET_TAG` to its release tag. In Bash:

```bash
(
  set -euo pipefail
  : "${TEMPLATE_URL:?set the followed repository URL}" "${TARGET_TAG:?set the release tag}"
  git check-ref-format "refs/tags/$TARGET_TAG"
  name=${TEMPLATE_URL%/}
  name=${name##*/}
  cache=".project/state/template-upgrade/${name%.git}.git"
  commands=".project/state/template-upgrade/commands/$TARGET_TAG"
  mkdir -p "$commands"
  if [[ ! -f "$cache/HEAD" ]]; then git init -q --bare "$cache"; fi
  if ! git -C "$cache" rev-parse --verify --quiet "refs/tags/$TARGET_TAG^{commit}" >/dev/null; then
    git -C "$cache" fetch --no-tags "$TEMPLATE_URL" "refs/tags/$TARGET_TAG:refs/tags/$TARGET_TAG"
  fi
  git -C "$cache" archive "refs/tags/$TARGET_TAG" .agents/scripts | tar -x -C "$commands"
  bash "$commands/.agents/scripts/upgrade-template.sh" --check "$TARGET_TAG"
)
```

After reviewing a successful preview, run the same extracted command with
`bash ".project/state/template-upgrade/commands/$TARGET_TAG/.agents/scripts/upgrade-template.sh" "$TARGET_TAG"`.
Use the project's Python with the target command's declared dependencies. If
the recorded version predates the target's `minimum_upgrade_source`, use
template-adoption to reconcile the project directly against the target release.

## Light path

A release's own `RELEASE_NOTES.md` — the file at its tag, not an entry kept in a
single growing file — has a `### Upgrading a project from <previous tag>` section
that starts with `**Command only.**` when the command completes the upgrade, or
lists the manual steps that remain. The file at HEAD describes only the current
release; every entry names its predecessor, which is how the command reads each
crossed release from its own tag (`git show <tag>:RELEASE_NOTES.md`) and fetches
that tag when the upgrade cache has only the two ends. When every release
crossed is command only and `--check` reports no conflict and no manual step
(`Light path: yes`; review items do not count), the upgrade is one Issue, one
worktree, the command, the checks of step 6 and a PR. It needs no migration map
and no step 4 presentation, and the Issue
is dispatched in the mechanical tier (`issue-workflow`, "Dispatch by
difficulty"). Otherwise follow the full procedure below; the command's plan is
the start of the step 2 migration map, and in step 5 the command applies the
mechanical part.

## Procedure

1. Identify the template this repository follows from the downstream
   registry (`sed -n '/^template:/,/^[^[:space:]]/p' .agents/content-registry.yaml`):
   `template.upstream` when the block has one (a derived template, whose own
   `template.version` is its own release line and is not changed here),
   otherwise `template.repository` and `template.version`. Below, the template's
   repository and version mean that pair. Record the target release tag,
   branch, worktree, clean/dirty state and current tests. If the registry has
   no `template:` block or no `version:` line (repositories adopted before
   `v0.1.5`), backfill it first as described in "Backfill a missing template
   record"; without it the upgrade has no recorded source version.
2. Fetch the target template tag and inspect its release notes and registry. List
   the path-level differences from current version to target, including every move
   the release notes describe: the registry holds current state only, so a move is
   never replayed from a migration table.
3. Classify each difference as shared addition, required adaptation, local conflict,
   obsolete template behavior or intentionally skipped change. Search local
   Issues, memory and skills before changing an existing rule.
   Treat branch-model and visibility guidance as required shared additions, and
   keep machine-specific asset links out of Git during the migration.
   Keep decisions and facts in `memory/` with distinct registry kinds. Preserve
   existing project-owned paths, update affected callers and keep
   unresolved records readable until classification is complete.
   Treat the product release skeleton as optional: preserve an existing package,
   container or installer contract and adapt only the missing pieces, including
   the development-plane exclusions in `.dockerignore`. Keep the repository's
   declared product tree (`src/` by default) where template wording names
   `src/`.
   Treat the template repository's `RELEASE_NOTES.md` as template-only content;
   it is not copied into the downstream project's release history.
   Keep an omitted path out (an `omitted:` record, for example
   `.github/workflows/template-check.yml` in a project whose `issue-workflow`
   `<CI>` is `no`), and keep the registry's `writing:` block: both are local
   decisions.
4. Present the difference list and acceptance plan before mutating a repository when
   conflicts, public behavior or asset paths are involved.
5. Work on an Issue branch. Apply only approved shared changes, adapt commands and
   paths, update `CLAUDE.md` and `.agents/**/AGENTS.md` consistently, and update
   the version of the followed template in the downstream registry to the target
   tag: `template.upstream.version` in a derived template, otherwise
   `template.version` (creating the block if the backfill has not been done
   yet).

   Upgrade each adopted shared skill and memory record by replacing the template
   text above its `## In this repository` section (the whole file when it has
   no section; see `template-adoption` step 5) and keeping the section. With
   `<template>` a clone of the followed template's repository under `.project/`
   holding both tags, `<SOURCE_TAG>` its version currently in the registry and
   `<path>` the file:

   ```bash
   H='## In this repository'
   above() { awk -v h="$H" '$0 == h { exit } /^$/ { b = b "\n"; next } { printf "%s%s\n", b, $0; b = "" }'; }
   section() { awk -v h="$H" '$0 == h { s = 1 } s'; }
   # 1. The text above the section must still be the source release's.
   git -C <template> show <SOURCE_TAG>:<path> | above | diff - <(above < <path>)
   # 2. Replace it with the target release's and keep the section.
   { git -C <template> show <TARGET_TAG>:<path> | above
     [ -z "$(section < <path>)" ] || { echo; section < <path>; }
   } > <path>.new && mv <path>.new <path>
   ```

   - Check 1 must print nothing. A difference is a local edit above the section
     and therefore a local conflict: move it into the section as an addition
     keyed to its step, or drop it when the target release covers it, then
     rerun the check. A repository adopted before this convention does this
     once, at its first upgrade after it.
   - Reconcile only the section. Read
     `git -C <template> diff <SOURCE_TAG> <TARGET_TAG> -- <path>` for new,
     renamed or removed slots and for steps that moved or changed, and update the
     slot rows and the step keys of the additions. When the followed template
     is a derived template, that diff also shows changes to its own section,
     which this repository's section continues; carry them over in the same
     way.

   Replace adopted scripts whole; the project's
   `.agents/scripts/setup-project.sh`, `.agents/scripts/teardown-project.sh`
   and `.agents/scripts/migrate-project.rules`
   are not template files and stay. A local edit to an adopted script is a local
   conflict: move it into one of those files (`template-adoption` step 5), or
   report it through `template-feedback` when none can hold it. When the
   target `migrate-assets.sh` handles an entry itself, it refuses the project's
   rule for that entry; remove the line.
6. Run setup, diagnostics, public CLI checks, relevant seam tests and any required
   long-running supervision checks. Verify assets and worktree state remain
   visible and no local product files were overwritten.
7. Report the exact source and target versions, the decisions taken, validation
   evidence, skipped changes and remaining risks. Deliver through the downstream
   Issue/PR process.

An upgrade is complete only when the downstream project can explain which template
capabilities it adopted and which it intentionally kept different.

## Review writing templates

Keep project-owned forms, prompts, language and headings. Review new optional
sources together with the matching form diffs. To adopt generated forms follow
development-writing, “Draft a record”; independent local forms are valid.
Select discussion templates only for categories the destination uses.

## Preserve project feedback channels

Review changes to the destination README and Issue chooser with the maintainer's
existing contact links, forms and blank-issue policy in view. Keep local support
URLs and check the target repository's Discussions setting. Add a link to its
own forum only if enabled; keep Issues or the project's chosen channel available
when disabled. An explicitly named upstream template feedback link is for
template questions. Verify the rendered README and New issue chooser after
integration into the destination default branch.

## Backfill a missing template record

A repository adopted before `v0.1.5` records its adopted release only in its
git history and the release tags it follows, and
`.agents/scripts/diagnose-environment.sh` reports a missing registry
`template.version`. On the Issue branch, before the migration map:

1. Read the adopted tag from the evidence:

   ```bash
   git tag --sort=-v:refname | head -n 20
   git log --reverse --format='%h %s' -- .agents/content-registry.yaml
   ```

   The adoption commit and the release tags normally name the tag. If they
   disagree or neither names one, do not guess: compare the repository's
   template-derived files with the candidate release tags, or ask the maintainer.
   Record which evidence the tag came from.
2. Insert the block, replacing `<TAG>` with the adopted tag and `<TEMPLATE_URL>`
   with the repository this one was made from and follows: for a project made
   from a derived template, the derived template, not its upstream. GitHub shows
   it as "generated from"; otherwise take it from the same evidence as the tag.
   The command adds the block before the first top-level key that follows
   `purpose:`. If a `template:` key already exists without `version:`, add the
   `version:` line by hand instead:

   ```bash
   awk -v tag=<TAG> -v url=<TEMPLATE_URL> '/^(default_scope|matching|classes|entries):/ && !done { print "template:"; print "  repository: " url; print "  version: " tag; done = 1 } { print }' .agents/content-registry.yaml > .agents/content-registry.yaml.new && mv .agents/content-registry.yaml.new .agents/content-registry.yaml
   ```

3. Verify with `grep -A2 '^template:' .agents/content-registry.yaml`, and with
   `bash .agents/scripts/diagnose-environment.sh` once the target scripts are
   in place.

The registry's `minimum_upgrade_source` names the oldest release an upgrade still
supports. A repository older than that adopts the target template again. The command refuses such a source instead of leaving content at old paths.

The backfilled value is the release the repository **adopted**. Step 5 of the
procedure later moves it to the target tag; list the backfill in the report with
its evidence.

## Layout migration and path mappings

The registry's optional `path_mappings` list records reviewed upstream-to-local
paths, for example `[{"from":".agents/memory/old.md",
"to":".agents/memory/local.md"}]` as a JSON flow value. Both ends are
repository-relative within `.agents/`; matching trailing slashes denote a
directory prefix. Exact file mappings win over directory mappings; among
directories the longest prefix wins. Sources must exist in a crossed release,
destinations must not overlap or collide with another upstream or local owner,
and symlink parents and unsafe paths are rejected. A mapping declares an
already-reviewed local placement: the command does not move project assets to
create it. A known relocated upstream ID without a mapping stops the upgrade.

For mapped upgrades the command first runs a complete no-write preflight and
only applies if it succeeds. It retains the local ID and mapped path, updates
registry destination paths and generated indexes, and rewrites unambiguous
inline relative Markdown links and images in inherited Markdown. Ambiguous
syntax or repeated matching text stops for manual review. Code, shell strings,
absolute or external URLs and project-owned documents are not rewritten;
review them and any references outside the development plane yourself. A removed
shared file is deleted only if its mapped content still matches the source;
otherwise the command reports a conflict. Repeating an applied target is a
no-op. Check the plan, affected links and project tests: `--resolved` is not a
mapping or permission to overwrite local assets. This opt-in design generalizes
one adopter's need, not evidence that every relocation is safely automatic.

Use the target release command **and its sibling content_registry.py**, not the
older checkout's script. Inspect `--check` first. The target registry maps source paths
before comparing blobs, preserving their merge base and local trailing sections.
Local lifecycle/optional rejection and writing/template identity remain local.
Template commands live directly in `scripts/`. Projects may keep existing hooks
in `scripts/project/` until they move them to `scripts/`. Keep one copy of each hook. Review old paths in
project-owned documents, workflows, links and adaptation sections. A shared unit
that changes path keeps its ID and local adaptations. A local name collision
stops the move before writes. An obsolete directory rule with local text stays
project-owned along with its CLAUDE link.
An unknown identity or a naming conflict needs an explicit reviewed decision.
The version does not advance across an unresolved content conflict. `--resolved` never grants
permission to discard a local record. New optional content still needs adoption.

After upgrading, refresh any opted-in indexes and run the official
check. Verify each old path disposition, independent document registration,
retired history and adaptation section. Repeating the same upgrade must leave
all content and the new layout unchanged. Old compatibility wrappers are absent:
all known template callers move together, and downstream callers must update in
the reviewed release notes. Preserve their old command references as history only.

Preserve an adopter's stable IDs and retarget imported migration destinations and
current replacement edges to those IDs; retain upstream IDs as provenance.
Resolve legacy lifecycle references by ID, repository/record-relative path, or an
unambiguous filename. Reconcile the whole graph before stripping frontmatter or
moving project files. Missing/ambiguous targets, cycles or conflicting metadata
hold all source writes and version advancement. Preserve retired/superseded
memory and knowledge bodies only when the release keeps them current: a
superseded or retired record is deleted with its file, and Git keeps its body, so
a surviving record's replacement reference may name an identity that no longer
exists. Known upstream historical descriptions
stay explicitly recorded as provenance, not fabricated replacement identities.
