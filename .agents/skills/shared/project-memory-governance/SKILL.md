---
name: project-memory-governance
description: Classify, register, update and clean shared project development knowledge.
---

# Project memory governance

Use this skill when maintaining development records. First ask what a future
maintainer would need that the existing code, tests or docs cannot tell them.
If nothing is missing, stop. Keep task results in the existing response or
Issue. Update the owning record in place when a durable decision, fact or
procedure changes. Avoid parallel accounts of the same change.

For an edit inside a registered package, use its existing entry. Check only
affected metadata, including the update date. Regenerate indexes only if the
displayed paths, membership or summaries change. Use the steps below for new
records or structural changes.

1. Read `.agents/AGENTS.md`, the registry and relevant inbound links before
   choosing a destination. Its six-category contract covers execution, tests,
   memory, knowledge, skills and scripts, each with shared/project governance
   and relative CLAUDE links. Keep product/human/state/asset boundaries intact.
2. Give each piece one authority: memory for decisions/reasons/history, knowledge
   for current sourced facts, skills for procedures, AGENTS for routing/boundaries.
   Retain unique evidence; filename similarity is never a deletion criterion.
3. Choose physical shared/project separately from reuse scope. Template-only
   maintenance remains `scope: template` even inside project/. Empty shared
   groups are valid. Use the contract's kebab-case/Python snake_case/test_ naming;
   date only evidence and preserve month-only dates. Register required standard,
   lockfile or vendor names with reasons rather than silently exempting them.
4. Register each independent document or package once, with a stable ID, path,
   kind, scope, owner, summary, status, source and updated date (or explicit
   unknown). Keep lifecycle/ownership/replacement IDs in registry; body
   frontmatter owns content-specific sources/dates/applicability. Knowledge adds
   refresh_after; adapted content adds adaptation guidance and keeps its trailing
   local section. Never infer historical metadata without evidence.
5. Before moving, merging, extracting or retiring content, record the reviewed
   move in the release's own notes (its `### Upgrading a project from <previous
   tag>` section) and leave the old path in Git history; the registry records
   current state only, with no migration table. A superseded or retired record is
   deleted with its file instead of being kept as history; delete it from the
   registry and the tree in the same change. A surviving record keeps its
   `supersedes`/`superseded_by` reference to the deleted identity as provenance.
   Preserve rejection (an explicit `rejected` decision) and adaptation
   decisions. Stable IDs survive rename; a merge or extraction is reconciled by
   review, never by automatic concatenation. No competing ledger. When a move
   or deletion empties a tracked directory, check and clean local residuals on
   the old path using [engineering-change](../engineering-change/SKILL.md#removing-or-relocating-tracked-directories).
6. Update callers/imports/CI/discovery and adoption/upgrade together. Generate
   group indexes with `bash .agents/scripts/shared/check-development.sh
   --write-indexes`; do not hand-maintain duplicate summaries. Check normalized
   test discovery and all nested Shell scripts when paths change.
7. Run the official check without write flags. It must reject unregistered or
   ambiguously owned content, dangling entries, bad CLAUDE links/Git modes,
   unjustified names, stale indexes, obsolete history fields or superseded
   records, and replacement cycles.
   Validate actual old-release upgrade and repeat-upgrade behavior for schema
   changes, within the registry's `minimum_upgrade_source`. Keep original historical sources and report exact command exits.

## Migrating legacy single-file records

For a downstream repository whose `memory/AGENTS.md` or `knowledge/AGENTS.md`
contains dated records, preserve the original text in Git history, split each
topic into a file under `shared/` or `project/`, add the required front matter,
and replace the old body with rules plus a short index. Classify each record
independently; do not infer `shared` merely because the old file was copied
from this template.

## Harvesting client-private memory

Client-private memory outside the repository may hold only temporary in-session
progress; it never counts as project memory until the repository entry exists.
Before closing a milestone, cutting a release or handing off the main
coordinator role (especially across coding-agent clients), review the active
client's private memory for durable maintainer decisions, boundary corrections
and recurring workflow agreements. Consolidate each still-valid item into the
appropriate topic under `.agents/memory/`, `.agents/knowledge/` or
`.agents/skills/` instead of creating per-Issue logs. Do not write scripts that
automatically scan or delete client-private directories outside the repository.
