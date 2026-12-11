---
name: public-showcase-audit
description: Separate an outward-facing public showcase or benchmark dashboard from internal development plumbing, enforce mechanical bilingual prompt pairing and frozen-wave leaderboard denominators, and gate publication with redaction blacklist tests, headless screenshot review and static-hosting checks.
---

# Public showcase and benchmark dashboard audit

Use this optional skill when a project builds, refactors or publishes an
outward-facing **Public Showcase / Presentation Plane**—such as a benchmark
leaderboard, experimental result dashboard, task catalog or interactive run-replay
site—for external readers and peer reviewers. Read
[showcase rewrite and audit cases](references/showcase-cases.md) for project-neutral
`Weaker vs. Rewrite` examples. Repository release notes and tag audits remain in
[`release-doc-audit`](../release-doc-audit/SKILL.md), and Issues, PRs and macro
design discussions remain in [`development-writing`](../development-writing/SKILL.md).
Running an audit or building a preview never authorizes pushing or publishing a
public branch.

## Adaptation slots

Record the project's concrete values in a trailing `## In this repository`
section (`template-adoption` step 5) without editing the shared rules above it:

| Slot | Meaning | Default |
| --- | --- | --- |
| `<SHOWCASE_LOCALES>` | Showcase reader translation suffixes paired with authoritative English runtime `.md` files (for example `zh` for `<stem>.zh.md`). | `zh` |
| `<RUNTIME_BUNDLE_PATHS>` | Directories or packaging steps that copy prompts, skills or task specs into runtime containers or agent bundles and must exclude `*.<locale>.md`. | project fact |
| `<FROZEN_WAVE_MANIFESTS>` | Tracked immutable batch manifests that define each symmetric leaderboard track's denominator. | project fact |
| `<EXPORT_BLACKLIST>` | Regexes and literal tokens forbidden in exported showcase JSON and frontend static assets (local paths, secret prefixes, internal script/lock names, version strings, developer-diary phrases). | project fact |
| `<SHOWCASE_ROUTES>` | Core routes, locales and light/dark views rendered and visually inspected in a headless browser before publication. | project fact |
| `<STATIC_HOSTING>` | Public static-hosting layout—for example `gh-pages` + `data` orphan branches and optional multi-repository replay shards (`<name>-worlds`, `<name>-worlds-2`, ...). | project fact |

## 1. Separate the showcase plane from the development plane

The showcase plane is not an export of `.agents/` or internal runtime logs.
Include an item on the public showcase **if and only if it directly shapes the
evaluated subject's cognition/decisions or determines the objective score**:

| Boundary | Must expose on the showcase plane | Must strip from the showcase plane |
| --- | --- | --- |
| Behavioral & scoring contract | Exact system prompts, role instructions, skills, task specifications, reference baselines/solutions, deterministic verifier source code, and step-by-step run trajectories/replays. | CLI/SDK/adapter version strings, host authoring or review helper-tool/model provenance, internal script paths and function names, receipt or lockfile names, Unix permission mode bits (such as `0444`), `.agents/` skill names, and local developer-only CLI command bars. |
| Editorial & operational framing | Objective protocol definitions, metric formulas, symmetric wave denominators, and empirical behavioral categories (including `0.0%` observed rows). | Developer-diary narration (*"To help readers understand..."*, *"One sentence to see what we test"*, *"Why we dropped obscure abbreviations"*), layout shorthand (such as `2x5`), internal iteration batch codes, smoke-run retry/failure counters, UI self-narration, and defensive anti-tampering engineering explanations (*"How our lockfile and hash check prevent tampering"*). |

Write showcase prose in a direct, restrained specification register; see
[references/showcase-cases.md](references/showcase-cases.md) for concrete rewrites.

## 2. Separate LLM instructions from Zero-LLM verifiers, and pair bilingual sources mechanically

1. **Never disguise deterministic code as a natural-language prompt.**
   - For any role where an LLM participates, expose the exact Prompt, Instruction
     or Skill text delivered to that role, with a reader locale toggle when
     translations are provided.
   - For any admission check, environment rule or scorer executed 100% by
     deterministic code with no LLM involvement, **never** paraphrase the code as
     natural-language Markdown inside a "Prompt / Rule" panel—readers and
     reviewers will mistake it for subjective LLM-as-a-Judge grading. Expose the
     syntax-highlighted deterministic core verifier source code directly and
     label the panel explicitly as `Zero LLM`.
2. **Enforce authoritative English runtime input + 1:1 showcase translation pairing.**
   Do not maintain a second copy of bilingual prompt strings inline inside export
   scripts, where it silently drifts from runtime files, and never let reader
   translations leak into the evaluated agent's container:
   - **Co-located paired source of truth:** store 100% English runtime authority
     in `<stem>.md` and the human-facing reader translation in `<stem>.<locale>.md`
     (for example `<stem>.zh.md`) in the same directory. Have the showcase
     exporter read `(<stem>.md, <stem>.<locale>.md)` directly from disk.
   - **Physical runtime exclusion:** strip `*.<locale>.md` (for example
     `ignore_patterns("*.zh.md")`) whenever packaging or mounting runtime
     container directories, plugin bundles or evaluation toolkits, and verify
     isolation by asserting zero target-locale/CJK characters in the instruction
     receipt actually received inside the container.
   - **Automated four-invariant check:** enforce all four invariants across every
     paired document in unit tests and validation commands:
     1. authoritative `<stem>.md` contains zero CJK (or non-English target-locale)
        characters;
     2. paired `<stem>.<locale>.md` exists, is non-empty and contains target-locale
        characters (Chinese characters for `.zh.md`);
     3. after stripping YAML frontmatter and fenced code blocks (`` ``` ``), the
        Markdown `#` heading-level sequences of `<stem>.md` and
        `<stem>.<locale>.md` (such as `[1, 2, 2]`) match identically;
     4. redaction-blacklist and anti-spoiler scans run symmetrically on both
        `<stem>.md` and `<stem>.<locale>.md` so neither side retains internal mode
        bits, private paths or internal scorer module names.

## 3. Anchor symmetric denominators to frozen wave manifests and make visuals self-evident

1. **Complete-matrix authority and multi-wave expansion decoupling.**
   - Main leaderboards and aggregate distributions include **only** authoritative
     runs that completed the full declared evaluation matrix (or complete
     sub-matrix). Exclude in-flight partial runs, single-task smoke checks and
     aborted infrastructure runs so every ranked model on a board shares an
     identical task denominator.
   - **Bind each leaderboard denominator to an immutable frozen batch manifest**
     (for example `wave1-core`, `wave1-specialized`, `wave2-expansion`), never to
     an open-ended category or suite-prefix wildcard. When a later wave adds new
     tasks—including new tasks inside an existing category—assign them to the new
     frozen wave track without retroactively expanding an earlier completed
     track's denominator or knocking 100%-complete wave-1 models off the board.
   - **Decouple catalog visibility from leaderboard activation:** render the full
     union of admitted tasks on the task catalog page immediately upon admission
     (exposing task topology and deterministic reference baselines with zero
     delay), while activating a new wave's leaderboard panel automatically only
     once the first evaluated model completes that wave's full symmetric
     denominator.
2. **Self-evident cards, coaxial compliance charts and theme harmony.**
   - **Task catalog cards:** combine a task-structure/topology schematic, the
     positive reference solution path, and a compact `model × mode` outcome mini
     grid; reserve raw single-frame local views for the per-run step-by-step
     replay detail page rather than uninformative card thumbnails.
   - **Run list and run card thumbnails:** overlay the run's actual trajectory or
     stage progression onto the reference baseline, visually distinguishing clean
     completion, rule-violating completion and failure abort points.
   - **Comparison bar charts:** coaxially overlay the **strict-compliance primary
     metric (solid bar)** over **surface completion rate (dashed under-bar)** on
     the same axis so shortcutting and rule violations stand out without a
     glossary. Map top-level behavioral categories to domain-standard paradigms,
     place fine-grained project subtypes in a second-level breakdown, and report
     `0.0%` empirical rows faithfully.
   - **Light/dark code surface harmony:** in light theme, style prompt and source
     panels with a soft paper-toned background and high-contrast daylight syntax
     highlighting rather than stark black (`#111`) boxes inside light cards;
     adapt surfaces smoothly across light and dark themes.

## 4. Gate every showcase release on blacklist tests, rendered inspection and platform checks

Before pushing to any public showcase branch or repository:

1. **Automated export blacklist and redaction tests.** Scan all exported JSON
   shards and built static frontend assets against `<EXPORT_BLACKLIST>`: local
   absolute paths, credential prefixes, internal script/function/lock filenames,
   CLI/SDK version strings, Unix permission literals and banned developer-narration
   phrases.
2. **Headless browser rendered inspection.** Build the static site, capture
   headless browser screenshots across `<SHOWCASE_ROUTES>` in both English and
   translated views and across light and dark themes, and inspect the rendered
   images directly ([`look-at-the-artifact-before-concluding`](../../../memory/shared/look-at-the-artifact-before-concluding.md))
   for typography, contrast, filter dropdowns, thumbnail legibility and symmetric
   denominators.
3. **Static-hosting and GitHub Pages platform checks** (when hosting on GitHub
   Pages or decoupled static branches):
   - **Explicit Pages activation on first orphan-branch push:** pushing
     `gh-pages` (frontend shell) and `data` (JSON shards) orphan branches to a
     new repository does not enable GitHub Pages automatically. Check
     `gh api repos/<owner>/<repo>/pages`; when unconfigured, activate it
     explicitly (`gh api repos/<owner>/<repo>/pages -X POST -f build_type=legacy -f 'source[branch]=gh-pages' -f 'source[path]=/'`).
   - **CDN cache-busting on lazy-loaded shards:** `raw.githubusercontent.com`
     applies roughly a five-minute edge cache window. Append a manifest or build
     digest query parameter (such as `?v=<manifest_ui_hash>`) to every lazy-loaded
     JSON request so an updated frontend shell never reads stale shard schemas.
   - **`1,024 MB` (`1 GB`) per-site limit and multi-repository replay sharding:**
     when publishing large static interactive or 3D replay directories, route
     replay URLs through a shard map (`<name>-worlds`, `<name>-worlds-2`, ...)
     well before a single GitHub Pages site approaches its `1 GB` hard limit, and
     run an `HTTP 200` spot-check gate across sampled old and new shard replay
     URLs before publishing so embedded `<iframe>` views never silently `404`.
   - **Custom DOM dropdowns instead of native `<select>`:** OS-rendered native
     `<select>` menus ignore page light/dark CSS variables and cannot be captured
     open by `google-chrome --headless=new` screenshots; use theme-controlled
     custom DOM dropdown components for all showcase filters.
