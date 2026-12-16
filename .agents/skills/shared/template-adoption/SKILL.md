---
name: template-adoption
description: Adapt an existing repository to this coding-agent project template.
---

# Adopt the template in an existing repository

Use this skill when a repository already has product code, history, users and
development practices, and should gain this template's project control plane.

## Contract

Preserve the existing product, public behavior, history, credentials boundary and
working assets. This is a migration, not a replacement with a fresh template
copy. Do not copy the template's issue history, `.project/` state, release notes,
example assets or project-specific memory and knowledge.

## Procedure

1. Record the target repository, current branch, clean/dirty state, remotes,
   default entrypoints, runtime state locations and asset locations.
2. Establish who the project serves, what it delivers, its core concepts and
   non-goals before choosing directories. Read the implementation and user and
   contributor docs, not only the root README. Read the AGENTS.md chain and
   registry entries for every affected directory, including paths being moved
   and their destinations. Compare these contracts with the requested template
   release. Follow the shared `project-positioning-before-layout` decision.
3. Produce a migration map before editing:
   - map each existing path to its proposed destination, purpose and owner:
     product, development, human documentation, runtime state or assets;
   - organize product paths by its stable concepts, not experiment batches;
     retain existing tests and domain layout unless an approved change needs
     them moved; this template prescribes no domain directory taxonomy;
   - adopt unchanged: neutral rules and shared skills;
   - adapt: paths, commands, product docs, environment and evidence;
   - preserve: existing product code, domain docs, tests and project memory;
   - reject: content that would duplicate or hide an existing source of truth.
   Include repository visibility and the `dev`/`main` branch model in the map;
   confirm the target visibility before writing public Issues, PRs or releases.
   Map legacy `memory/AGENTS.md` and `knowledge/AGENTS.md` records into one
   topic per file under `shared/` or `project/`, preserving the old text until
   each record has a destination and front matter.
   If the repository calls LLM providers, from its own code, agent CLIs or
   third-party tools it runs, map the shared `llm-credentials` and
   `third-party-llm-compat-patches` memory records, the `credential-setup`
   skill and the `credential-inventory` and `gpt5-strict-backend-requests`
   knowledge records together: adapt the credential parameters, locate any
   local edits to third-party tools and move them into the repository as
   patches, and keep the knowledge records' dates and refresh conditions. Map the credentials the project uses into a
   `credentials.yaml` (names only; a first draft can list the variable names in
   `.env.example`) and the device's inventory rows they need. Skip them when
   the project calls no LLM.
   Map the optional content the registry marks `optional: true` as adopted or
   rejected. A rejected path is left out and recorded as an `omitted:` record
   with its upstream ID, path and reason (`.agents/AGENTS.md`, "Registry
   authority"), never as an active entry without a file; `template-upgrade`
   keeps it out.
   Decide `.github/workflows/template-check.yml` with the `issue-workflow`
   `<CI>` slot: adopted when it is `yes`, rejected when it is `no`. A repository
   whose Actions cannot start (billing, a spending limit, no minutes left) keeps
   the file and records `adopted-but-unavailable`: `gh workflow disable
   template-check.yml` stops the red runs that never began, and `gh workflow
   enable` restores them later without touching the file. Either way fill
   `<LOCAL_CHECK>` with the project's required local merge checks. CI only marks
   the PR. Keep existing acceptance and release requirements. During development,
   follow `engineering-change` to choose checks by risk. Adopting this guidance
   requires no bulk rewrite of tests, docs or registry entries.
   Map the writing conventions (`issue-workflow`, "Writing conventions"): write
   the maintainer's working language and Issue opening sections in the
   registry's `writing:` block, or leave the block out when nothing is
   declared.
   Keep existing GitHub forms or adopt the writing sources as one reviewed
   set (development-writing, “Draft a record”). Map prompts to local headings and
   language. With Discussions disabled omit its category forms; otherwise match
   the destination's category slugs. Keep the existing contact links.
   Map the optional product release skeleton (`pyproject.toml`, `Dockerfile`,
   `install.sh`, `.dockerignore`) as adopted, adapted, preserved or a local
   conflict; never overwrite an existing product build entrypoint.
   Record the adopted template repository and tag in the registry's `template`
   field; keep the downstream project's own `RELEASE_NOTES.md` separate.
   When the target repository is itself a template that other projects will be
   made from (a derived template), `template` names the target repository and
   its own release instead, and the adopted repository and tag go in
   `template.upstream` (`repository` and `version`, block style). Map the
   `scope: template` content of the adopted template as not adopted
   (`omitted:` records); the derived
   template writes its own release notes. When the adopted template is itself a
   derived template (its registry has `template.upstream`), record only that
   template and never copy its `upstream` block.
   Map the target's product tree: `src/` by default, or the tree the repository
   already has (for example `paper/`), declared in `AGENTS.md` and `README.md`.
   A product tree is self-contained, never reads `.agents/`, and builds into
   `.project/`. Treat existing output elsewhere as a conflict to resolve in the
   map, not as permission to keep a contradictory layout through adaptation.
   Map README to positioning and navigation, USER to usage, DEV to extension
   and maintenance, and memory to decisions and reasons. Link these authorities
   instead of copying their content into memory or product code.
   If the repository already carries an earlier adoption whose registry has no
   `template:` block, read the adopted tag from its developer docs or git history
   and backfill the block first, following `template-upgrade`
   ("Backfill a missing template record").
4. Show the map and wait for the user's approval when the repository's local
   rules or public behavior would change. Identify conflicting contracts and
   the authority that can resolve them; stop the affected change until resolved.
   An adaptation section cannot grant an exception to a governing contract.
   Do not silently overwrite files.
5. On an Issue branch, add or adapt the three planes, `CLAUDE.md -> AGENTS.md`,
   uniform `.agents/**/AGENTS.md` guidance, content registry, worktree setup,
   visible `.project/` state, asset manifest and GitHub templates as applicable.
   Keep the root guide focused on the normal edit, verification and stopping
   point. Link to special procedures by trigger. Keep package references with
   their skill and local settings in SKILL.md. Do not turn the reference list
   into required reading or require a record of each product change.
   Merge the template's `.gitignore` entries into the existing `.gitignore`
   rather than replacing it: `.project/`; `assets/*` with the exceptions
   `!assets/README.md`, `!assets/MANIFEST.yaml` and `!assets/.gitkeep`; and
   `!.env.example` after any `.env.*` rule. A rule already in the repository
   (`.env.*`, `assets/`) can hide `.env.example` or `assets/MANIFEST.yaml`, so
   they exist locally but never reach a commit or CI;
   `diagnose-environment.sh` fails with the fix when that happens.
   If the product resolves a state root of its own, follow the shared
   `product-state-root` memory record next to the setup hook
   (`.agents/scripts/project/setup-project.sh`) so every command started in a worktree
   finds that worktree's `.project/`.

   Copy shared skills and memory records registered `shared_with_adaptation`
   verbatim and adapt them only in one trailing section, so that
   `template-upgrade` can replace the template text without conflicts:
   - End the file with the heading `## In this repository`. Everything from that
     heading to the end of the file belongs to this repository; the text above
     it is the template's and is never edited.
   - Write slot values as a table with the columns Slot and Value, one row per
     slot the file defines (for example the `issue-workflow` adaptation slots).
     A slot left out takes its default. A value that does not fit a table cell
     (a pattern or command containing `|`) is written as a code block under the
     section, naming its slot.
   - Write every other adaptation as an addition keyed to the step it extends,
     naming the step and its first words so that a renumbered step is noticed
     at upgrade, for example "Start step 4 (Start the agent): also pass ...".
     A local rule that has to replace a template step is keyed the same way,
     says "instead", cites the explicit contract resolution that authorizes it,
     and is reported through `template-feedback`. Writing the section itself
     never authorizes replacing a rule.
   - When nothing needs adapting, the section says so in one line.
   - A derived template adapts the files it inherits the same way. A project
     made from a derived template copies such a file with the derived
     template's section and continues that section with its own rows and
     additions.

   Setup provides `.project/home` and `.project/state/`. Let writers create
   optional output directories when needed. The migration rules already cover
   `state`, `runs`, `artifacts` and `manifest` when present.
   Adopt scripts unchanged and put project-specific setup in the
   `.agents/scripts/project/setup-project.sh` hook, and project-specific
   preconditions for retiring a worktree in
   `.agents/scripts/project/teardown-project.sh` (it runs before the teardown
   inspects or copies anything; a non-zero exit stops it). When the setup hook
   creates additional top-level entries in
   `.project/`, say in `.agents/scripts/project/migrate-project.rules` how teardown
   migrates each one, one `NAME|ACTION|WHY` line per entry: `copy`, `drop` with
   the reason it may be left behind, or `login` for a link to the canonical
   checkout's login directory (`llm-credentials`; the link is dropped and a real
   copy blocks). `NAME` may be a shell wildcard for a class of entries, such as
   `plan-*.md|copy|`; it cannot contain `/`, be a `login`, or match an entry the
   template handles, and an exact name beats a wildcard. The template ships neither file, so `template-upgrade` keeps
   both. Rewrite the other
   `shared_with_adaptation` files (`AGENTS.md`, the registry, product skeletons)
   for the repository.
6. Run the target repository's setup, diagnostics, CLI entrypoints and relevant
   seam checks. Until the map drops the template's `scope: template` content, its
   own tests still run: where the template's release tags are absent, as in a
   repository copied from the template, the comparisons that need them skip
   instead of failing, so a first push reports real results. Confirm that product payloads do not include `.agents/`, secrets
   or worktree-local state. In a repository that had only `main`, `dev` is
   created by the maintainer with `init-branches.sh` after the adoption merges;
   until then `diagnose-environment.sh` reports the three branch-model checks
   (local integration branch, selected push destination and GitHub default branch) as expected warnings,
   and they do not fail the adoption.
7. Report adopted files, adapted files, preserved files, validation evidence and
   unresolved decisions. Leave commit and PR publication to the user's workflow.

The destination repository remains the authority for its product and project
history; this template supplies a development control plane, not a new product.

## Choose feedback channels

Read the destination README and existing issue chooser. Check the target with
`gh repo view OWNER/REPO --json url,hasDiscussionsEnabled`. Preserve its
support links, forms and blank-issue policy. With Discussions enabled, link
the destination's own Discussions URL from the README and, if desired, add it
to `contact_links` in `.github/ISSUE_TEMPLATE/config.yml`. Use a concrete
absolute URL for the chooser. With Discussions off, keep Issues or the local
support channel discoverable. A fresh copy's upstream template link is named
for the template; remove or relabel it when adapting. Open the destination
README and New issue chooser and check where each link goes.

## Development catalog adoption

Adopt the six shared/project category skeletons and their real relative CLAUDE
links, but never template-only payloads. Register independent local documents or
packages with stable IDs and explicit unknown history. Use the naming, metadata
and many-to-many migration contract in `.agents/AGENTS.md`; preserve adoption or
rejection decisions in the same registry. Regenerate group indexes after excluding
template-only packages, then run check-development and recursive check-shells.
The development checker needs Python 3, PyYAML 6 and markdown-it-py 3 or 4;
install them in the project's chosen virtual or system development environment
before invoking it; isolated Python does not load user site-packages.
Its skill and relative-link checks are static, not evidence of agent loading or
external network availability.
