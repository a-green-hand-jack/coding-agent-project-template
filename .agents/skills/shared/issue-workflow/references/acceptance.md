# Issue workflow — acceptance

### Acceptance write responsibility

Before either the coordinator or worker runs acceptance against a checkout that
another session can change, record the boundary in the existing event/receipt
under `.project/state/`. Identify the checkout, exact HEAD and run ID, acceptance
owner, every relevant writer, commands, protected source and inputs, and allowed
output/log paths. For uncommitted work, save the diff and checksum, including
staged changes and the content/identity of any untracked or ignored inputs the
run consumes. HEAD or a clean tree alone does not identify those inputs.

When a portable aggregate input manifest is useful, agree on the checkout-relative
path base and a deterministic byte representation before hashing. One option is
UTF-8 JSON with escaped control characters, fixed keys, no insignificant spaces,
and entries sorted by the UTF-8 bytes of their relative paths (independent of
locale). Record each entry's path, type, relevant executable mode, and regular
file content digest or exact symlink target; include untracked or ignored inputs
that the run actually consumes. Explicitly reject unsupported filename encodings
or special types unless the parties agree how to represent them. Compare entries
on a mismatch. Reuse an existing shared canonical format, or compare individual
files directly, when no aggregate is needed. A digest identifies inputs; it is
not a lock and cannot establish that no write occurred during acceptance.

1. **Pause and acknowledge.** Request each relevant writer to pause mutations of
   those paths, including edits, formatting, generated inputs, checkout, pull,
   merge and rebase. A writer confirms the boundary/version and that its active
   writers have stopped or are isolated; it then keeps the pause until explicit
   return. The acceptance owner ACKs responsibility and starts only after all
   required pause ACKs are recorded and the version is rechecked. A combined
   ready-for-review message may also be the sender's explicit pause confirmation
   and transfer request. Silence, idle status or successful delivery is not ACK.
2. **Run within the boundary.** The owner also refrains from protected writes.
   Acceptance may write only the agreed outputs/logs; a path consumed as an
   input cannot also be an unrestricted output. Read-only review and unrelated
   work may continue. An independently immutable source snapshot needs no pause
   of the development checkout: record its source HEAD/diff, content digest,
   isolation/read-only mechanism and input/output mapping, and run against that
   snapshot. A copy or before/after checksum alone does not prove immutability.
3. **Reconcile interruption before changing source.** A new authorized edit,
   head/diff/input drift, lost contact, crash or session restart does not release
   the pause. Preserve evidence and notify the other owner promptly. End or mark
   the old acceptance invalid; confirm its processes have stopped or are isolated
   from the paths before explicitly transferring write responsibility. If run
   state is unknown, keep the pause and report the concrete recovery blocker.
   On resume, read the saved boundary, run state and receipts before acting;
   a successor must acknowledge transfer. Recheck the new version and repeat
   affected acceptance after the edit. Never infer permission from elapsed time.
4. **Return explicitly.** On completion or invalidation, the acceptance owner
   records the exact version, result and artifacts, confirms no remaining run
   can read the protected paths, and returns write responsibility to named
   writers. Each recipient ACKs that return before resuming protected edits;
   combine it with the next substantive result where possible, without delaying
   a dependent action. The owner's final message can carry both the result and
   return; an ACK itself needs no ACK. Retain pending duties and their owners.

Both sides enforce their own obligations; the coordinator never sends a vague
"continue" while acceptance still reads the checkout, and the worker never
treats a fresh modification request as an implicit release. Matching HEAD and
clean status before/after cannot rule out a mid-run edit that was restored.
This is a coordination protocol, not a lock: it cannot prevent writes from
nonparticipants. Suspected interference invalidates the affected evidence.
The [scenario review](../../agent-communication/references/acceptance-scenarios.md)
distinguishes rule/fixture coverage from a real authorized handoff.
