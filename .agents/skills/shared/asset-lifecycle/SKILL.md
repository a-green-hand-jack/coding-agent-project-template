---
name: asset-lifecycle
description: Keep large external assets visible, linked and migratable from a repository, consume external incremental snapshots defensively, and prove source and destination differ before moving, replacing or deleting any directory.
---

# Asset lifecycle

Use this skill for datasets, model checkpoints, caches or other large assets that
should not be committed to Git, and before any move, copy-then-delete,
replacement or symlinking of a directory, by an agent or a script (last section).

1. Create a stable repository-visible entry under `assets/`, normally a symlink to
   managed external storage.
2. Register its id, purpose, source, version, checksum and rebuildability in
   `assets/MANIFEST.yaml`.
3. Keep machine-specific targets out of product code. Setup and diagnosis must
   report a missing or broken link clearly.
4. Before retiring a worktree, migrate the manifest, link and any durable records
   using the repository teardown procedure. Check that no unique copy remains in
   the old worktree.
   Before moving, replacing or re-linking an asset's storage, or deleting a copy,
   follow [Before moving, replacing or deleting a directory](#before-moving-replacing-or-deleting-a-directory):
   a link can make source and destination the same directory.
5. Never put credentials, raw auth files or unregistered personal data in the
   asset directory.
6. Check both byte headroom (`df -h`) and inode headroom (`df -i`) on the
   target filesystem before migrating, archiving or designing durable run
   output layouts. Millions of small files can exhaust fixed inode tables and
   trigger `ENOSPC` even when ample byte space remains. When a single run
   produces thousands of small files, prefer a content-deduplicated single-file
   store (such as SQLite) or chunked compressed archives rather than keeping
   large trees of loose files long term.
7. Treat external or cross-repository result snapshots as append-friendly
   streams rather than static one-shot slices; enforce explicit batch and
   completion filtering plus readable schema and multiplicity diagnostics in
   every consumer
   ([Consuming external or cross-repository incremental snapshots](#consuming-external-or-cross-repository-incremental-snapshots)).

The link and manifest are the project control plane; the external storage is only
the payload location.

## Consuming external or cross-repository incremental snapshots

External result snapshots produced by a companion repository or a long-running
job (such as shared JSON, JSONL or tabular exports linked under `assets/` or
read from a run store) are operational streams rather than static one-shot
slices. As soon as one milestone batch completes, the producer often starts a
follow-up multi-seed wave, retry or extension batch in the same snapshot, so
one primary task key can appear multiple times and in-flight entries can carry
`null` metric fields.

Any downstream aggregation, table-generation, plotting or export command that
reads an external or continuously updated snapshot must declare an explicit
consumption contract and **never** assume *"each primary key has a single
completed non-null record"*:

1. **Pin the target batch, wave or selection rule.** Filter or group explicitly
   by the intended batch/round identifier, frozen manifest or declared
   deduplication policy so follow-up waves or retries do not silently inflate
   or mix denominators.
2. **Filter by terminal completion status and isolate `null` / in-flight rows.**
   Include only records in a declared terminal completed state in final
   aggregates, and explicitly skip—or tally separately—in-flight or
   `null`-metric records so newly appended running rows never crash numeric
   aggregation (for example adding a number and `null`/`None`) or bias means.
3. **Fail with readable diagnostics on schema drift or unexpected multiplicity.**
   Validate required fields and post-filter primary-key cardinality before
   computing summaries. When a required field is missing, a record marked
   completed still carries an unexpected `null` metric, or multiple completed
   records remain for the same primary key without an explicit multi-seed or
   reduction rule, exit non-zero with a human-readable diagnostic naming the
   snapshot path, offending primary key, observed record count/state and
   violated contract rather than raising an opaque runtime type error or
   silently picking an arbitrary row.

## Before moving, replacing or deleting a directory

Before moving a directory, copying it and deleting the source, replacing it, or
turning it into a symlink, prove that source and destination are two different
places holding two different data sets
([`resolve-real-paths-before-moving`](../../../memory/shared/resolve-real-paths-before-moving.md)
records why). Run steps 1 and 2 before the first write, step 3 after the copy,
and steps 4 to 6 before any delete.

1. **Resolve both paths at every level.** `readlink -f` each path, which
   resolves every component, and compare device and inode
   (`stat -L -c '%d:%i'`). List the symlinks inside the source
   (`find -P <src> -type l`) and resolve them too.
2. **Stop on overlap.** When the two resolve to the same directory, when one
   contains the other, or when a link inside one points into the other, stop and
   report. There is nothing to move.
3. **Verify two different data sets.** A file count, a byte total or
   `rsync --checksum` only means something after step 1 showed two different
   directories. The same checks run against one directory twice always agree.
4. **Confirm space will be freed.** Before deleting the source, read what it
   holds on its own filesystem (`du -sx` on the resolved path) and that
   filesystem's free bytes and inodes (`df -P` and `df -Pi`). Deleting a real
   copy frees about that much there; if it would free nothing, the source is
   not a copy.
5. **Copy, verify, then let a person choose.** Prefer copying to moving. After
   the copy is verified, report both resolved paths and the evidence, and let
   the maintainer choose which copy to delete. An agent does not delete the
   source on its own.
   - **Zero-duplication cutover during the source-deletion confirmation window:**
     when offloading a heavy `.project/<name>` subdirectory to a high-capacity
     mount through a single-line absolute pointer file `.project/<name>-dir`
     ([`product-state-root`](../../../memory/shared/product-state-root.md)),
     write `.project/<name>-dir` immediately after the copy is verified in steps
     1 to 4 so new writes land on the target mount at once and stop filling the
     primary disk while awaiting human deletion confirmation. Have product read
     and query commands scan `[external_pointer_dir, local_default_subdir]` in
     priority order (skipping missing directories or directories resolving to the
     same `device:inode`) and deduplicate records by primary identifier so the
     coexistence window produces zero duplicate counts and requires zero
     reconfiguration after the maintainer removes the old local directory.
6. **Back up an unrecoverable asset first.** An asset that cannot be rebuilt
   needs a second verified copy in another place before any copy of it is
   deleted.

Report the resolved paths, the device and inode pair and the space figures with
the result. A script that moves or replaces directories performs steps 1 and 2
itself and refuses on overlap. In worktree teardown, `migrate-assets.sh` copies
state and asset links into the canonical checkout (`cp -a`), verifies the copy
and deletes nothing from the source. Removing the worktree is a separate step,
`issue-workflow` close-out's `herdr worktree remove`, which runs only under the
maintainer's merge approval. Teardown therefore follows step 5: copy, verify,
then delete on a person's decision.
