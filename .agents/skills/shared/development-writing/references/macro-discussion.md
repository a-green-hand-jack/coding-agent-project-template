# Macro discussion writing cases

These are invented, project-neutral examples for macro design and
research-blueprint discussions. Apply
[Macro design and research-blueprint discussions](../SKILL.md#macro-design-and-research-blueprint-discussions)
and the [common principles](../SKILL.md#common-principles) in the project's
working language.

## Narrative framing: replace flat bullet outlines with TL;DR and story flow

**Weaker:** “Pillar 1: build a new dataset. Pillar 2: add a scheduler. Pillar 3:
run ablations. Pillar 4: write the paper. Details TBD.”

**Rewrite:**

> **TL;DR**
> - Existing multi-turn benchmarks isolate syntax checks from state recovery,
>   leaving failure-handling regressions unmeasured.
> - We propose a two-layer evaluation harness (task specification + deterministic
>   fault injection) to test three explicit research questions (RQ1–RQ3).
> - This post fixes the narrative scope, repository boundaries and section
>   page/figure budget; full experimental matrices and timelines live in
>   [Discussion B: Experimental Design & Timeline](https://github.com/example-org/example-repo/discussions/12).
>
> **Section & Visual Budget**
>
> | Section | Target length | Main figure / table | Key claim supported |
> | --- | --- | --- | --- |
> | 1. Introduction | 1.5 pages | Fig. 1 (overview) | Why state-recovery faults diverge from static scores |
> | 3. Method & Harness | 2.0 pages | Fig. 2 (architecture) | Deterministic fault-injection boundary |
> | 4. Evaluation | 3.0 pages | Table 1, Fig. 3–4 | RQ1–RQ3 under external baselines and ablations |

**Why:** Readers can judge the core claim in thirty seconds from the TL;DR,
follow a coherent problem-to-method arc, and review how claims map to planned
sections and visuals.

## Tables and expected visuals: replace ASCII art with native Markdown and vector PDF + PNG

**Weaker:**

```text
+----------+--------+--------+
| Method   | Score  | Lat(s) |
+----------+--------+--------+
| Base     |  61.2  |  12.4  |
| Ours     |  89.5  |   4.1  |
+----------+--------+--------+

Score
100 |        * Ours
 50 |   * Base
  0 +----------------> Cost
```

**Rewrite:**

> **Table 1 (Illustrative Pre-Experiment Expected Pattern — not measured data):**
>
> | Baseline / Variant | Primary metric (expected trend) | Wall-clock cost (expected trend) | Role in comparison |
> | --- | --- | --- | --- |
> | External SOTA A | High on clean runs, degrades under faults | Medium | External upper reference |
> | Internal ablation (no checkpoint) | Drops sharply after mid-run interruption | Low | Isolates checkpoint contribution |
> | Proposed method | Hypothesis: retains recovery accuracy within overhead budget | Medium | Full design under test |
>
> ![Expected accuracy-vs-overhead pattern (Illustrative Mockup)](https://github.com/example-org/example-repo/blob/0123456789abcdef0123456789abcdef01234567/docs/mockups/fig3-tradeoff.png?raw=true)
>
> Vector PDF: [`docs/mockups/fig3-tradeoff.pdf`](https://github.com/example-org/example-repo/blob/0123456789abcdef0123456789abcdef01234567/docs/mockups/fig3-tradeoff.pdf) · Plotting script: [`docs/mockups/plot_fig3.py`](https://github.com/example-org/example-repo/blob/0123456789abcdef0123456789abcdef01234567/docs/mockups/plot_fig3.py)
>
> *Caption (Illustrative Mockup / Expected Pattern — not measured data):* Shows
> the hypothesized frontier across fault rates; the figure carries an in-plot
> `MOCKUP — EXPECTED PATTERN` watermark and was visually checked after rendering
> from the vector PDF to confirm no overlapping labels or clipped axes.

**Why:** Native Markdown tables render cleanly on the web; commit-pinned
same-source PNG previews and vector PDF links remain reproducible and reusable
for the final manuscript without confusing mock patterns with measured results.

## Scientific restraint: separate observations, hypotheses and open scope

**Weaker:** “Our method completely crushes every existing baseline, delivers a
game-changing breakthrough, and solves reliability once and for all.”

**Rewrite:** “Observed in preliminary smoke runs on 20 synthetic tasks, the
baseline retries indefinitely on partial writes. We hypothesize (RQ2) that
explicit checkpoint reconciliation reduces wasted retries without lowering
completion rate on clean tasks; whether this holds under multi-host contention
remains open scope for Phase 2.”

**Why:** Removes promotional adjectives and makes explicit which statement is
already observed, which is a testable hypothesis and which is not yet decided.

## Clickable links and external deadline alignment

**Weaker:** “See Discussion #2 and Issue #14. M1: build harness. M2: run
experiments. M3: submit paper.”

**Rewrite:** “Builds on the scope agreed in
[Discussion #2: Problem Framing](https://github.com/example-org/example-repo/discussions/2)
and tracks harness delivery in
[Issue #14: Deterministic fault injector](https://github.com/example-org/example-repo/issues/14).
Milestones work backward from the official submission calendar in the
[Venue Call for Papers](https://example.invalid/venue-cfp):

| Milestone | Target date | Deliverable & compliance gate |
| --- | --- | --- |
| Freeze harness & baselines | 2026-08-15 | Reproducible baseline table; double-blind identifiers stripped |
| Complete full experiment matrix | 2026-09-05 | Replace all `docs/mockups/` inputs with measured runs |
| Artifact & camera-ready package check | 2026-09-18 | Executable artifact passes anonymous packaging and metadata checks |
| Full paper submission | 2026-09-25 | Official venue submission deadline |"

**Why:** Full clickable URLs work across repositories and web views, while
backward-planned dates anchored to real venue deadlines and compliance gates
prevent schedule drift.
