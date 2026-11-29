#!/usr/bin/env python3
import argparse
from pathlib import Path
import re
import sys
from tempfile import NamedTemporaryFile

try:
    import yaml
except ModuleNotFoundError:
    sys.exit("writing: use the project Python environment with PyYAML installed.")


GITHUB = Path(".github")
ISSUES = GITHUB / "ISSUE_TEMPLATE"
SKILLS = Path(".agents/skills/shared")
TEMPLATES = {
    "pr": GITHUB / "PULL_REQUEST_TEMPLATE.md",
    "comment": SKILLS / "development-writing/templates/comment.md",
    "commit": SKILLS / "development-writing/templates/commit.txt",
    "release": SKILLS / "release-doc-audit/templates/release.md",
}
GENERATED = "# Generated from .github/issue-writing.yml and writing.issue_sections.\n"


def read_yaml(path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def form_path(directory, slug):
    if not re.fullmatch(r"[\w-]+", slug) or slug == "config":
        raise ValueError(f"Invalid form name: {slug}")
    return directory / f"{slug}.yml"


def issue_outputs():
    source = read_yaml(GITHUB / "issue-writing.yml")
    registry = read_yaml(Path(".agents/content-registry.yaml"))
    declared = registry.get("writing", {}).get("issue_sections")
    sections = [s.strip() for s in declared.split(",")] if declared else list(source["prompts"])
    if not all(sections) or len(sections) != len(set(sections)) or set(sections) != set(source["prompts"]):
        raise ValueError("Match the prompt keys to writing.issue_sections before generating forms.")
    outputs = {}
    for slug, spec in source["forms"].items():
        overrides = spec.get("overrides", {})
        if overrides.keys() - set(sections):
            raise ValueError(f"{slug}: override for an unknown section")
        body = []
        for index, label in enumerate(sections, start=1):
            hint = overrides.get(label, source["prompts"][label])
            if not isinstance(hint, str) or not hint.strip():
                raise ValueError(f"{slug}: missing prompt for {label}")
            body.append({"type": "textarea", "id": f"section-{index}",
                         "attributes": {"label": label, "description": hint},
                         "validations": {"required": True}})
        form = {k: v for k, v in spec.items() if k != "overrides"}
        form["body"] = body
        outputs[form_path(ISSUES, slug)] = GENERATED + yaml.safe_dump(
            form, allow_unicode=True, sort_keys=False)
    return outputs


def sync(write):
    changed = {}
    outputs = issue_outputs()
    for path in ISSUES.glob("*.yml"):
        if path not in outputs and path.read_text(encoding="utf-8").startswith(GENERATED):
            raise ValueError(f"{path}: obsolete generated form; remove it or restore its source.")
    for path, expected in outputs.items():
        current = path.read_text(encoding="utf-8") if path.exists() else None
        if current == expected:
            continue
        if current is not None and not current.startswith(GENERATED):
            raise ValueError(f"{path}: project-owned form; review it before opting in.")
        changed[path] = expected
    if changed and not write:
        raise ValueError("Regenerate changed forms with sync --write: " + ", ".join(map(str, changed)))
    for path, content in changed.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile("w", dir=path.parent, encoding="utf-8", delete=False) as output:
            output.write(content)
        temp = Path(output.name)
        temp.chmod(0o644)
        temp.replace(path)


def form_draft(path):
    sections = []
    for field in read_yaml(path)["body"]:
        kind = field["type"]
        attrs = field["attributes"]
        if kind == "markdown":
            continue
        if kind not in ("textarea", "input", "dropdown", "checkboxes"):
            raise ValueError(f"{path}: unsupported field type {kind}")
        hint = attrs.get("description") or attrs.get("placeholder")
        section = [f"### {attrs['label']}"]
        if hint:
            section.append(f"<!-- {hint} -->")
        if kind == "checkboxes":
            section.append("\n".join(f"- [ ] {o['label']}" for o in attrs["options"]))
        elif kind == "dropdown":
            section.append("<!-- " + " / ".join(map(str, attrs["options"])) + " -->")
        elif attrs.get("value"):
            section.append(str(attrs["value"]))
        sections.append("\n\n".join(section))
    return "\n\n".join(sections) + "\n"


def draft(record):
    if record in TEMPLATES:
        return TEMPLATES[record].read_text(encoding="utf-8")
    family, _, slug = record.partition("/")
    directories = {"issue": ISSUES, "discussion": GITHUB / "DISCUSSION_TEMPLATE"}
    if family not in directories or not slug:
        raise ValueError("Choose issue/NAME, discussion/CATEGORY, pr, comment, commit or release.")
    return form_draft(form_path(directories[family], slug))


def main():
    parser = argparse.ArgumentParser(description="Prepare writing drafts from the current repository root.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("draft", help="Print an editable local draft.").add_argument(
        "record", help="issue/NAME, discussion/CATEGORY, pr, comment, commit or release")
    commands.add_parser("sync", help="Check generated Issue forms.").add_argument(
        "--write", action="store_true", help="Regenerate the configured Issue forms.")
    args = parser.parse_args()
    try:
        if args.command == "sync":
            sync(args.write)
        else:
            sys.stdout.write(draft(args.record))
    except (OSError, ValueError, KeyError, yaml.YAMLError) as error:
        parser.exit(1, f"writing: {error}\n")


if __name__ == "__main__":
    main()
