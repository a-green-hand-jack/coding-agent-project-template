<!--
Macro design / research-blueprint discussion template.
Keep `.github/DISCUSSION_TEMPLATE/ideas.yml` for bounded single-choice decisions.
For papers or large evaluation blueprints, publish Discussion A and Discussion B
as two linked posts (using full clickable URLs). Write in the project's
`writing.language`, keep tone restrained, use native Markdown tables, and label
every pre-experiment table or figure as an illustrative mockup.
-->

# Discussion A — Idea, Story & Framework

## TL;DR
<!-- 3–5 concise bullets: problem gap, proposed approach, key hypotheses, and link to Discussion B. -->
- 

## Problem Background & Research Gap
<!-- Separate observed evidence from hypotheses and open scope. -->

## Core Framework & Research Questions (RQs / Claims)
<!-- State testable RQs or claims; avoid promotional phrasing. -->

## Concise Contributions
- 

## Repository & Ownership Boundaries
<!-- Clarify what belongs in this repository versus sibling repositories or external artifacts, using full clickable URLs. -->

## Section Length & Visual Plan

| Section | Target length | Planned figure / table | Claim / RQ supported |
| --- | --- | --- | --- |
| | | | |

---

# Discussion B — Experimental Design, Expected Visuals & Timeline

## Experimental Principles & Baselines
<!-- List external SOTA baselines and internal mechanism ablations separately. -->

## Experiment Matrix & Visual Mapping

| Experiment | Independent variables | Baselines / ablations | Target table / figure |
| --- | --- | --- | --- |
| | | | |

## Expected Main Table (Illustrative Mockup — Not Measured Data)
<!-- Native Markdown table only; state explicitly that values/trends are pre-experiment expectations. -->

| Method / Variant | Primary metric (expected pattern) | Cost / overhead (expected pattern) | Notes |
| --- | --- | --- | --- |
| | | | |

## Expected Main Figures (Illustrative Mockup — Not Measured Data)
<!--
Generate vector PDFs from scripts (e.g. pdf.fonttype = 42) and render high-DPI
PNG previews from the same PDFs under a dedicated directory such as docs/mockups/.
Visually inspect every PNG for overlaps, clipped axes or occluded legends.
Embed with a commit-pinned GitHub raw URL and link the vector PDF directly below.
Include an in-figure watermark indicating illustrative expected pattern.
-->

![Figure title (Illustrative Mockup)](https://github.com/<owner>/<repo>/blob/<sha>/docs/mockups/<name>.png?raw=true)

- Vector PDF: [`docs/mockups/<name>.pdf`](https://github.com/<owner>/<repo>/blob/<sha>/docs/mockups/<name>.pdf)
- Plotting source: [`docs/mockups/<script>.py`](https://github.com/<owner>/<repo>/blob/<sha>/docs/mockups/<script>.py)
- Composition & key takeaway (pre-experiment expectation, not measured data):

## Backward-Planned Milestone Timeline
<!-- Anchor to real official deadlines and compliance gates (anonymity, artifact packaging, metadata) with full clickable URLs. -->

| Milestone | Target date | Deliverable & compliance requirement | External reference |
| --- | --- | --- | --- |
| | | | |
