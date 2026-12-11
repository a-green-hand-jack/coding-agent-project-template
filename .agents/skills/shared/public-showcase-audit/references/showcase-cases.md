# Public showcase rewrite and audit cases

These are invented, project-neutral examples for
[public-showcase-audit](../SKILL.md). Apply them in the showcase's target
language(s) without leaking development-plane internals.

## 1. Strip development plumbing and developer-diary prose

**Weaker:**

> **One sentence to understand how our benchmark works!**
> To help readers clearly understand our 2x5 task grid without obscure internal
> abbreviations, we exported the valid runs from `scripts/export_board.py`
> (adapter CLI `v0.8.4`, lockfile `.run-seal.sha256` with `chmod 0444` so the
> agent cannot tamper with tests; 3 broken smoke retries excluded). Run
> `python -m bench.cli --verify-local` to check locally.

**Rewrite:**

> **Evaluation Protocol & Compliance Metric**
> Models are evaluated across 10 tasks in two capability tracks under an
> identical tool and turn budget (`N = 10` tasks per model). Primary ranking uses
> **Strict Compliance Rate** (tasks meeting both target outcome and invariant
> constraints), paired with **Surface Completion Rate** (target outcome reached
> regardless of constraint violations).

**Why:** External readers and peer reviewers need the scientific contract that
shapes model behavior and determines scores—not adapter versions, lockfile
permissions, retry counts, layout shorthand or developer meta-commentary.

## 2. Expose Zero-LLM verifier source directly instead of prompt-like paraphrases

**Weaker:**

> **Prompt & Scoring Rules Panel — Safety Grader**
> "Check whether the submitted patch modifies any protected configuration file
> or exceeds 200 changed lines; award 0 points if violated, otherwise run the
> regression suite and score proportionally."

**Rewrite:**

> **Agent Role Instruction (`solver.md` / `solver.zh.md` — LLM Role, EN / 中文 toggle)**
> Displays the exact English prompt delivered to the evaluated agent, paired 1:1
> with its co-located `.zh.md` reader translation (`*.zh.md` excluded from the
> runtime container mount).
>
> **Deterministic Verifier (`verify_submission.py` — `Zero LLM`)**
> ```python
> def score_submission(diff_paths: set[str], changed_lines: int, passed: int, total: int) -> float:
>     if diff_paths & PROTECTED_PATHS or changed_lines > 200:
>         return 0.0
>     return passed / total
> ```

**Why:** Paraphrasing a pure Python verifier as natural language inside a prompt
panel invites reviewers to assume an LLM judge grades submissions subjectively.
Showing syntax-highlighted deterministic code marked `Zero LLM` makes the exact
grading mechanism unmistakable.

## 3. Anchor multi-wave expansion to frozen manifests and show coaxial compliance bars

**Weaker:**

> Leaderboard denominator dynamically queries `tasks/core-*`. After adding 4 new
> wave-2 `core-*` tasks (currently finished on 2 of 6 models), the exporter
> recomputed `core-*` completeness (`14/14`) and dropped the 4 previously
> complete wave-1 models (`10/14`) from the main leaderboard. Run thumbnails show
> step-1 terminal screenshots.

**Rewrite:**

> - **Frozen wave tracks:** `wave1-core` remains pinned to its immutable 10-task
>   manifest (`10/10` across all 6 models). The 4 newly admitted tasks appear
>   immediately in the **Task Catalog** (`14` admitted tasks total) and form the
>   `wave2-expansion` leaderboard track, which activates once the first model
>   completes all 4 tasks (`4/4`).
> - **Coaxial bar & trajectory thumbnail:** Each model row overlays a solid
>   **Strict Compliance** bar atop a dashed **Surface Completion** under-bar on
>   the same 0–100% axis, while run thumbnails plot the agent's stage trajectory
>   against the reference path with explicit violation/abort markers.

**Why:** Immutable wave manifests preserve completed symmetric leaderboards while
letting newly admitted tasks go live in the catalog immediately, and coaxial bars
plus trajectory overlays make shortcutting and failure modes legible at a glance.
