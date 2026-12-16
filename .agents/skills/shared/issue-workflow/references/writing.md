# Issue workflow — writing

## From a discussion to an Issue

Use the destination project's published channel. On GitHub, Q&A suits a usage
question and Ideas suits an open design choice. A reproducible bug or a bounded
feature can go straight to the repository's Issue form. With Discussions off,
use the project's existing support channel or Issues.

The maintainer following a design discussion summarizes the decision, reason
and remaining questions there. Search existing Issues first. If implementation
is agreed, link an existing Issue or create one with scope, acceptance and the
discussion URL. Reply to the discussion with the Issue link. For a resolved
usage question, mark the helpful answer when permitted. Record enduring changes
in the project document that owns the behavior.

## Writing conventions

Use [development-writing](../../development-writing/SKILL.md) for the common
reader/evidence principles and the Issue, PR, comment and commit guidance.
Its [examples](../../development-writing/references/four-cases.md) illustrate
ambiguous acceptance, conflicting records and head-specific evidence without
changing this workflow's acceptance or authorization gates.

A project declares how it writes in one place, the `writing:` block of
`.agents/content-registry.yaml`:

```yaml
writing:
  language: <working language>
  issue_sections: <first section>, <second section>, ...
```

- `language`: the working language of Issues, PRs, review and Issue comments,
  the Issue-specific section of a handoff prompt, and the human documents
  (the project's developer guide and release notes, whatever they are named).
  Commit messages use it too unless the project's `development-writing`
  adaptation explicitly chooses a different commit language or convention.
- `issue_sections`: the authority for the opening headings and their order.
  Use the local forms or the development-writing draft command. The template's
  GitHub forms are project-owned and reach downstream users as review diffs.
- Text the template ships keeps the template's language and is never
  translated: the text of shared skills and memory records above their
  `## In this repository` section, script output, and the fixed markers other
  tools read (such as the release notes' upgrade-section marker). Slot values
  and additions in that section may use the working language.
- Without the block, or without a field, nothing is declared for it: each file
  keeps the language it has, and Issues follow the forms' fields.

`new-agent-prompt.sh` prints the declaration into every handoff,
`template-adoption` writes the block, and `template-upgrade` never changes it.
