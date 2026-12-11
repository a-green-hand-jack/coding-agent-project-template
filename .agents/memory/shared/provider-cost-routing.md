---
name: provider-cost-routing
date: 2026-12-11
source: Issue #101 (maintainer decision on provider cost, agent dispatch and evidence); Issue #137 (maintainer workflow revision); Issue #227 (fail-closed persistence for paused or excluded credentials)
applies_to: repositories whose tests, checks, coding agents or tools call LLM providers
---

# Route provider and model cost first, and keep every cheap run real

## Decision

1. **Cost is a first-class routing constraint.** Ordinary tests, regression
   checks, documentation, mechanical edits and routine development use the
   cheapest token source and the cheapest model that can judge them.
2. **A cheap run is still a real provider-backed run.** The cheapest model may
   replace an expensive one to save money, never to substitute for the
   capability the acceptance must prove.
3. **The expensive provider or model is used only when the change concerns it:**
   its request format, authentication or permissions, model capability, quota
   and error behavior, or other real behavior only it exercises. The plan names
   that reason when a run upgrades.
4. **Keep each provider-backed run reproducible.** Record the selected provider,
   model and effort, what the run proves and why it is needed. Dispatch
   confirmation and re-dispatch belong to `issue-workflow`.
5. **Provider facts belong to the provider record, not to the plan.** Endpoint,
   scope, capability, quota and the date they were probed are kept in the device
   inventory or in a knowledge record and cited by name. Secret values never
   enter the repository, logs, Issues, PRs, command lines or plans.
6. **Persist maintainer-paused or excluded credentials in project configuration
   and enforce fail-closed rejection.** When the maintainer pauses or forbids a
   specific credential or pay-as-you-go fallback channel, never rely on
   conversational context alone and do not delete the variable from the
   device-wide shared credential file (which other projects on the machine may
   use). Mark the credential or channel explicitly as `status: paused` or
   `status: excluded` with a `reason` in the project's tracked configuration
   (such as `credentials.yaml` or `providers.yaml`), make the product's
   credential-resolution entrypoint reject paused or excluded entries fail-closed
   before spawning any subprocess or fallback attempt, and lock that rejection
   down with unit-test assertions.

## Why

A project that calls LLM providers pays for every check it runs. Two failures
follow when cost is not part of routing. Every ordinary test or mechanical edit
is sent to the most expensive provider and model, although a cheap one judges it
just as well. Or the opposite: a cheap model stands in for a capability check the
change actually needs, and the acceptance then records a pass that the expensive
provider's behavior was never exercised for. Issue #101 recorded this decision
after the dispatch records named a model and effort but not the provider, and
after the close-out steps did not say which run evidence had to exist before a
worktree was retired.

An implicit choice cannot be reproduced either: CLIs change their default model
and effort without notice, so a record that says only "the default" cannot be
judged later or repeated by another session. Likewise, an oral instruction in
chat ("do not use that pay-as-you-go backup key") disappears across context
compaction, session handoffs and automated multi-account fallback loops unless
the exclusion is persisted in project configuration and enforced fail-closed at
the credential-loading boundary.

## Apply

Follow Dispatch by difficulty and Start step 4 in
[`../../skills/shared/issue-workflow/SKILL.md`](../../skills/shared/issue-workflow/SKILL.md)
and the Issue session rules it prints: choose the agent first, then the provider
and model, then the effort; check current availability and recommend a concrete
choice, obtain the required confirmation, and record re-dispatch history.

The formats of the device inventory and the project's `credentials.yaml`, and
what a read-only probe checks, are in the optional knowledge record
`credential-inventory` (`.agents/knowledge/shared/credential-inventory.md`) when
this repository adopts it; the credential decisions that keep values out of tracked content are in
the optional memory record `llm-credentials` (`.agents/memory/shared/llm-credentials.md`, when adopted).
