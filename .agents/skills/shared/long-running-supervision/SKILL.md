---
name: long-running-supervision
description: Observe and recover a product that runs longer than one interactive session.
---

# Long-running supervision

Use this skill when a product run can last minutes or hours, use background
workers, or create durable artifacts.

1. Start the run through the public CLI and record its worktree, state root,
   configuration, image or environment version, output directory and process
   identity in `.project/runs/`.
2. Run the long-lived command in a dedicated terminal, Herdr pane, tmux session or
   service. Do not block the human-facing coding session waiting for completion.
3. Provide one read-only status or monitor entrypoint. It should expose current
   state, progress, last activity, errors, artifacts and recovery hints without
   mutating the run or reading secrets.
4. Persist structured receipts and logs under the worktree state root. A terminal
   message or process exit code alone is not completion evidence. Neither is a
   pass against a scriptable fake of the upstream or agent executor: that is a
   cheap screen run before the real run, not completion evidence (memory
   `screen-with-scriptable-fakes`).
5. Define checkpoint, stop, resume, retry and terminal-failure behavior. On
   restart, replay or reconcile durable results before starting duplicate work.
   Distinguish an infrastructure failure before the agent starts from a failure
   after task execution begins; retain the phase, cause and evidence. Whether a
   failed start consumes an attempt, time or budget is defined by the product's
   actual accounting, not inferred from the failure label.
6. Report implementation, runtime acceptance and final artifact acceptance as
   separate verdicts.
7. Judge health by progress, not by liveness. A driver that retries with backoff
   keeps its process alive while no work advances, for example when the upstream
   rejects every unit of work for quota, so neither "the process is alive" nor a
   status summary that says "nothing to do" is progress evidence. Each report:
   - compares the progress counters (completed units of work, budget consumed)
     with the previous report;
   - reads each unit's latest result and failure reason from its receipt, not
     only the aggregate summary;
   - states what was not checked.

   When waiting for a process to end, bind the wait to its exit or a change of
   its state, never to "the process still exists": a watcher on a process that
   already ended runs until its timeout.
   For a short wait, use an existing verified, interruptible wait for the
   relevant completion or obligation change when available. If only a longer
   wait remains, yield the session and resume at an actual event or active
   checkpoint. Do not substitute repeated sleep/status polling or invent a
   tool capability; record what the wait can and cannot observe.

   For a self-checking background batch job (one with its own idle gate,
   verification and fail-fast exit), rely on exit or failure events rather than
   periodic status polling. If the coding-agent runtime periodically wakes an
   idle session while the background job runs and requires a non-empty visible
   reply, emit only a minimal placeholder—aligned with the forced-turn minimal
   disposition in [`agent-communication`](../agent-communication/SKILL.md#receive-and-reconcile-before-acting)—and
   report substantive updates only on completion, error or a maintainer-agreed
   checkpoint.

   **Separate quota-window exhaustion from transient faults and anchor low-frequency
   checks to reset windows.** Do not treat rolling-window or multi-day periodic
   quota exhaustion (for example a 5-hour rolling cap or a 7-day weekly quota) as
   a transient network error:
   - Once receipts or provider responses confirm deterministic quota-window
     exhaustion on a channel, stop short-interval backoff retries and frequent
     (15–45 minute) supervisory wakeup timers against that channel immediately so
     multi-day waits do not burn coordinator turns with zero progress.
   - Record or update a cross-session runnable-coverage and quota-reset ledger in
     `.agents/knowledge/project/` (registered in `.agents/content-registry.yaml`
     with an explicit `refresh_after` condition, and free of secret values or raw
     local paths; per-run operational receipts remain under `.project/runs/`),
     separating:
     1. runnable scope already completed on the current host;
     2. quota-blocked tail units per channel together with the observed server
        reset timestamp (or the probe timestamp plus window-duration estimate when
        the upstream omits an exact reset timestamp);
     3. scope gated on external hardware or dedicated accelerator endpoints.
   - Lower supervisory check frequency to align with the earliest quota-reset
     window (for example a one-shot timer scheduled after the earliest observed
     reset timestamp, or low-frequency ~12-hour checks when only an estimated
     window is known), and resume batch execution only after observing that quota
     on the target channel has recovered.
8. Schedule and size the concurrency (`speed-and-parallelism-by-measurement`).
   - Run independent work units concurrently; queue only a real dependency.
   - Start a downstream step (review, the next stage) when its upstream unit
     delivers its receipt, not when the whole batch ends. Keep a rolling queue:
     a freed slot takes the next ready unit.
   - Decide the concurrency from measured CPU, memory, disk and the provider's
     observed error rate, not from a container limit, a configured cap or the
     session count. Raise it while the measurements stay healthy, lower it when
     they degrade, and never exceed a declared spending or quota limit.
   - Report the concurrency level, the wall-clock time and the cost separately.
   - Remove repeated work before adding concurrency: preinstalled images, shared
     toolchains and caches per scope, snapshots of finished builds, and the
     receipt reconciliation of step 5.
   - **Use a two-stage non-polluting idle gate on shared hosts.** When a
     background batch yields to online workloads on the same machine, poll only
     zero-disk-cost kernel metrics inside the wait loop—for example Linux
     `/proc/pressure/io` (note that its `avg10`/`avg60`/`avg300` values are
     percentages of I/O stall time in `0–100`, not queue depths; set concrete
     thresholds in the local adaptation section from measured host baselines).
     Run a single runtime probe only after the kernel metric clears and
     immediately before dispatching work. Never spin up or remove probe
     containers or write to disk inside a wait loop, because that probe traffic
     can inflate slow-disk pressure and deadlock the gate. To pause heavy
     container I/O temporarily, use `docker pause` / `docker unpause` (or the
     equivalent container runtime pause command) rather than sending `SIGSTOP`
     to background child processes, which risks terminating orphaned process
     groups with `SIGHUP`.
   - **Reuse containers and mount `tmpfs` for batch work on slow storage.**
     When container storage or cold archives reside on slow disks while host
     RAM is plentiful, reuse one helper container per storage batch instead of
     creating short-lived containers per item, and mount temporary unpack
     directories and tool caches on memory-backed `tmpfs`. Account for three
     common pitfalls: reset the `tmpfs` mountpoint mode/ownership (Docker
     mounts `tmpfs` as `01777` with the sticky bit) before extraction (for
     example `0:0` and `0755`); drain trailing zero-padding blocks before
     closing streaming tar consumers (such as Python's `tarfile`) so upstream
     writers do not fail with `BrokenPipeError`; and restore host bind-mount
     ownership once in a `finally` block rather than per-item or risking
     unreadable root-owned directories on failure. Check CPU affinity
     differences between the host client process and the container so heavy
     work is not pinned to a single host core, and bound in-container
     concurrency explicitly (for example `GOMAXPROCS` or an explicit worker
     cap).
9. Do not change code under a live run. A run that loads code from its checkout
   whenever it (re)starts a step fails on a half-merged or half-edited file, and
   bash reads a running script by byte offset, so editing that script in place
   corrupts the run. Make code changes and merges for a live run in another
   worktree. When a script in the running checkout must change, write the new
   version to a new file in the same directory and rename it over the old one
   (`mv new old`); never edit it in place. Before pulling or merging into a
   checkout, check it with the monitor entrypoint, and wait while a run is live.

Adapt the command names and receipt schema to the concrete product, but preserve
the read-only observation and recoverability boundaries.
