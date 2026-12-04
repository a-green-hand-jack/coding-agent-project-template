from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import yaml


ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / ".agents/scripts/shared/writing.py"


class WritingTests(unittest.TestCase):
    def command(self, root, *args, success=True):
        result = subprocess.run([sys.executable, str(SCRIPT), *args], cwd=root,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, success, result.stderr)
        return result.stdout if success else result.stderr

    def test_committed_forms_match_cli_and_have_one_hint_per_section(self):
        self.command(ROOT, "sync")
        families = (("issue", "ISSUE_TEMPLATE", ("bug", "feature", "template-feedback")),
                    ("discussion", "DISCUSSION_TEMPLATE", ("q-a", "ideas")))
        for family, directory, slugs in families:
            for slug in slugs:
                path = ROOT / ".github" / directory / f"{slug}.yml"
                fields = yaml.safe_load(path.read_text())["body"]
                expected = []
                for field in fields:
                    attrs = field["attributes"]
                    self.assertEqual(set(attrs), {"label", "description"})
                    expected.append(f"### {attrs['label']}\n\n<!-- {attrs['description']} -->")
                self.assertEqual(self.command(ROOT, "draft", f"{family}/{path.stem}"),
                                 "\n\n".join(expected) + "\n")

    def test_destination_controls_forms_language_and_order(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / ".agents").mkdir()
            (root / ".github").mkdir()
            (root / ".agents/content-registry.yaml").write_text(
                "writing:\n  language: English\n  issue_sections: Outcome, Scope\n")
            source = root / ".github/issue-writing.yml"
            config = {"prompts": {"Scope": "What is in scope?", "Outcome": "What changes?"},
                      "forms": {"bug": {"name": "Bug", "description": "Report a bug"},
                                "feature": {"name": "Feature", "description": "Suggest a change",
                                            "overrides": {"Scope": "Which users need this?"}}}}
            source.write_text(yaml.safe_dump(config))
            self.command(root, "sync", "--write")
            config["prompts"]["Outcome"] = "What can users do?"
            source.write_text(yaml.safe_dump(config))
            self.command(root, "sync", success=False)
            self.command(root, "sync", "--write")
            self.command(root, "sync")
            for slug in config["forms"]:
                output = self.command(root, "draft", f"issue/{slug}")
                self.assertTrue(output.startswith("### Outcome\n\n<!-- What can users do? -->"))
                self.assertEqual(output.count("<!--"), 2)
            self.assertIn("Which users need this?", self.command(root, "draft", "issue/feature"))
            custom = root / ".github/ISSUE_TEMPLATE/feature.yml"
            custom.write_text("name: Independent form\n")
            self.command(root, "sync", "--write", success=False)
            self.assertEqual(custom.read_text(), "name: Independent form\n")
            self.assertFalse((root / ".github/DISCUSSION_TEMPLATE").exists())

    def test_other_record_types_read_their_owned_templates(self):
        for record, path in {
            "pr": ".github/PULL_REQUEST_TEMPLATE.md",
            "comment": ".agents/skills/shared/development-writing/templates/comment.md",
            "commit": ".agents/skills/shared/development-writing/templates/commit.txt",
            "release": ".agents/skills/shared/release-doc-audit/templates/release.md",
        }.items():
            self.assertEqual(self.command(ROOT, "draft", record), (ROOT / path).read_text())

    def test_macro_discussion_guidance_and_plain_opening_rules_exist(self):
        skill_dir = ROOT / ".agents/skills/shared/development-writing"
        skill = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
        macro = (skill_dir / "references/macro-discussion.md").read_text(encoding="utf-8")
        template = (skill_dir / "templates/research-blueprint.md").read_text(encoding="utf-8")

        flat_skill = " ".join(skill.split())
        for phrase in (
            "plain language without internal key names",
            "## Macro design and research-blueprint discussions",
            "Discussion A (Idea, Story & Framework)",
            "Discussion B (Experimental Design, Expected Visuals & Timeline)",
            "vector PDFs",
            "Visually inspect every generated image",
            "illustrative pre-experiment mockup",
            "full clickable Markdown",
        ):
            self.assertIn(phrase, flat_skill)

        for phrase in ("**Weaker:**", "**Rewrite:**", "Illustrative Mockup", "docs/mockups/", "https://"):
            self.assertIn(phrase, macro)

        for phrase in ("# Discussion A", "# Discussion B", "## TL;DR", "Illustrative Mockup", "Backward-Planned Milestone Timeline"):
            self.assertIn(phrase, template)

        for text in (skill, macro, template):
            self.assertNotIn("\n## In this repository\n", "\n" + text + "\n")
