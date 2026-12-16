---
name: development-writing
description: Write or revise Issues, PRs, discussions, comments, commits and releases using the repository writing templates.
---

# Development writing

Use this skill for development records. Read the relevant example in
[four writing cases](references/four-cases.md) when drafting or reviewing Issues,
PRs, comments or commits, and see
[Macro design and research-blueprint discussions](#macro-design-and-research-blueprint-discussions)
for macro design or paper-positioning blueprints. Release preparation and its rendered-page/version checks remain
in [release-doc-audit](../release-doc-audit/SKILL.md), which uses the common
principles below; outward-facing public benchmark dashboards, result showcases
and interactive replay sites follow the optional skill `public-showcase-audit`
(`.agents/skills/shared/public-showcase-audit/`, when adopted). Writing or reviewing never authorizes a commit, send, push,
PR, merge or publication.

## Draft a record

From the repository root, use Python with PyYAML installed (activate the project
environment if needed). Choose the record you intend to publish.

| Record | Argument to `writing.py draft` | Edit the guidance here |
| --- | --- | --- |
| Issue | `issue/bug`, `issue/feature`, `issue/template-feedback` | For generated forms, the registry's `writing.issue_sections` orders the headings and `.github/issue-writing.yml` defines their prompts. Independently owned forms remain editable in `.github/ISSUE_TEMPLATE/`. |
| PR | `pr` | `.github/PULL_REQUEST_TEMPLATE.md` |
| Discussion | `discussion/q-a`, `discussion/ideas` (lightweight Q&A or single engineering choice); for macro design / research blueprints see [Macro design and research-blueprint discussions](#macro-design-and-research-blueprint-discussions) | The matching category slug in `.github/DISCUSSION_TEMPLATE/`, or this skill's `templates/research-blueprint.md` for macro blueprints. |
| Comment | `comment` | This skill's `templates/comment.md`; a short reply can be one sentence. |
| Commit | `commit` | This skill's `templates/commit.txt`; a short change can use the title alone. |
| Release | `release` | The release-doc-audit skill's `templates/release.md`; apply its version checks. |

GitHub opens its native forms and PR template in the browser. For a terminal
draft, for example:

```bash
python3 .agents/scripts/shared/writing.py draft issue/bug > .project/state/issue-body.md
```

Fill in the draft, remove the guidance comments and pass the edited file to
the appropriate `gh` command with `--body-file` (Releases use `--notes-file`).
For commits use `git commit --cleanup=strip -F FILE`. Preserve closing Issue
references where the PR resolves work. For a template release, replace the
previous-tag placeholder and retain the numbered upgrade steps or command-only
marker described in release-doc-audit.

Maintainers change a common Issue question once under `prompts`. When the project omits `writing.issue_sections`, the order of
the prompt keys determines generated field order. A form's
`overrides` replaces only the named question. Run
`python3 .agents/scripts/shared/writing.py sync --write` and review the generated
diff; `sync` without flags checks for drift. Keep independently maintained forms
out of the source's `forms` mapping. The generator refuses to replace unmarked
files. To opt in, first reconcile local fields, metadata and language, then move
the reviewed old form aside and generate its replacement. Projects using only
their own forms can use `draft` without adopting the generator.

## Common principles

- Organize around the judgment the reader must make: lead with the problem,
  changed behavior or new conclusion, then explain cause, consequence and
  evidence. For bug/improvement Issues, PRs and result reports, open the very
  first sentence in plain language without internal key names, function names
  or flag names—state what operation was performed, what failed or changed,
  and why it matters; follow with background mechanics and numbered reproduction
  steps, and place internal keys, state IDs, symbol names and log paths at the
  end as supporting evidence. Keep useful technical detail where it supports
  that judgment.
- Make the body understandable without opening its links. Keep applicable
  Issue, PR, fixed code/version, result and comparison references for tracing
  claims; temporarily hide links to review comprehension, then restore them.
- Match each claim to evidence actually inspected. Give the relevant head or
  version, command/method, conditions, result and limits. Historical tests stay
  historical; fixture, live run, build and publication establish different
  things. A previous head's pass does not validate a new head. A historical
  client observation is not a rule for every version.
- Preserve unresolved facts and acceptance requirements. Identify conflicting
  records and what evidence/owner can resolve them; do not guess execution
  provenance or turn an ambiguous real-run requirement into an exemption.
  Resolve a genuine scope decision with its owner; already clear scope needs
  no additional approval. Never polish a pending decision into a completed one.
- Scale to the task: a small change may need only a sentence and a check.
  Use a table, diagram or image when it explains a comparison, relationship or
  result; no visual, fixed length or large form is required for every record.
  Label schematics and historical excerpts; retain the strengths of a source
  rather than judging a whole record by a weak excerpt.
- Keep secrets, private data, machine paths and raw private logs out of public
  prose and artifacts. Preserve existing authorization, redaction and
  acceptance rules; writing quality cannot replace them.

Current bodies and chronological comments serve different purposes: update an
Issue's agreed scope and a PR's final behavior, while recording significant
changes and reasons in comments. Do not silently erase a disputed claim or
retrospectively assign a later outcome to an earlier check. If evidence is
unavailable, state the conflict and concrete next action instead of claiming
resolution. A comment that only repeats status is useful only when an explicit
reporting obligation calls for it.

## Macro design and research-blueprint discussions

Keep `.github/DISCUSSION_TEMPLATE/ideas.yml` for bounded single-choice
engineering decisions. For macro discussions—such as a paper's core idea and
story, a benchmark evaluation blueprint or a multi-month architecture roadmap—use
[templates/research-blueprint.md](templates/research-blueprint.md) and review
[references/macro-discussion.md](references/macro-discussion.md).

- **Recommended two-post split for papers and large evaluation blueprints:**
  - **Discussion A (Idea, Story & Framework):** top `TL;DR` (3–5 bullets) →
    problem background and research gap → core framework and research questions
    (RQs / claims) → concise contributions → repository ownership boundaries →
    a section-by-section length budget and main figure/table mapping table.
  - **Discussion B (Experimental Design, Expected Visuals & Timeline):**
    experimental principles and evaluated baselines (external SOTA plus internal
    mechanism ablations) → experiment matrix and visual mapping → native
    Markdown expected main table → expected main figures as vector PDF with
    same-source inline PNG preview, composition notes and key takeaway →
    backward-planned milestone timeline anchored to real external deadlines and
    compliance requirements (such as double-blind anonymity, executable artifact
    submission windows and metadata rules).
- **Tables and expected visuals:**
  - Write every table in native Markdown; never draw ASCII diagrams or
    character-art tables in code blocks.
  - Generate expected figures from scripts as **vector PDFs** (for example
    setting `pdf.fonttype = 42` when using Matplotlib; no specific plotting
    library or converter is required) and render high-DPI PNG previews from the
    same PDF source. Commit both the plotting source and generated artifacts to
    a dedicated repository mockup directory (for example `docs/mockups/`) so
    real data can replace mock inputs directly later.
  - Visually inspect every generated image before committing to verify there is
    no text overlap, clipped axis or occluded legend.
  - Embed the PNG inline in the discussion using a commit-pinned GitHub raw URL
    (`![...](https://github.com/<owner>/<repo>/blob/<sha>/docs/mockups/<name>.png?raw=true)`)
    and place a direct link to the commit-pinned vector PDF immediately below
    the image.
  - Label every expected table, curve and figure explicitly as an **illustrative
    pre-experiment mockup / expected pattern (not measured data)** in its table
    note, caption and in-figure watermark.
- **Scientifically restrained tone:**
  - Avoid promotional, hype or emotional phrasing; write in plain, objective,
    hypothesis-driven prose.
  - Explicitly separate **observed evidence**, **hypotheses to test** and
    **open scope**.
- **Clickable link discipline:**
  - Write every cross-discussion, cross-issue, cross-repository and external
    official-documentation or deadline reference as a full clickable Markdown
    URL (`[description](https://...)`), never a bare `#123` or `Discussion #2`,
    while keeping the prose self-contained without opening links.

## Language and adaptation

Use the project's `writing.language` and `writing.issue_sections` through
[issue-workflow](../issue-workflow/references/writing.md#writing-conventions). Commit messages
also use that working language by default. A project that needs a different
commit language or title convention declares it in this skill's trailing
adaptation section; without a language declaration keep the existing language.
Do not impose Conventional Commits unless the project chooses it. Shared skill
text and its illustrative examples stay in the template's language; they do
not determine the language of records written using them.

Projects put slot values or step additions only in a trailing adaptation
section as described by [template-adoption](../template-adoption/SKILL.md).
Keep concrete historical examples outside this shared package and classify
them separately in the registry; they are not downstream rules.
