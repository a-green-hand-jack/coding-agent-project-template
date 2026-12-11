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

    def test_public_showcase_audit_optional_skill_and_omission_safe_routing(self):
        import shutil
        import sys
        sys.path.insert(0, str(ROOT / ".agents/scripts/shared"))
        import content_registry as catalog

        registry = catalog.loads((ROOT / ".agents/content-registry.yaml").read_text(encoding="utf-8"))
        entries = {entry["path"]: entry for entry in registry["entries"]}
        self.assertIn(".agents/skills/shared/public-showcase-audit/", entries)
        entry = entries[".agents/skills/shared/public-showcase-audit/"]
        self.assertEqual(entry["kind"], "skill")
        self.assertEqual(entry["scope"], "shared_with_adaptation")
        self.assertTrue(entry.get("optional"))

        showcase_dir = ROOT / ".agents/skills/shared/public-showcase-audit"
        skill = (showcase_dir / "SKILL.md").read_text(encoding="utf-8")
        cases = (showcase_dir / "references/showcase-cases.md").read_text(encoding="utf-8")
        for text in (skill, cases):
            self.assertNotIn("\n## In this repository\n", "\n" + text + "\n")

        flat_skill = " ".join(skill.split())
        for phrase in (
            "Zero LLM",
            "<stem>.md",
            "<stem>.<locale>.md",
            "ignore_patterns(\"*.zh.md\")",
            "immutable frozen batch manifest",
            "wave1-core",
            "strict-compliance primary metric (solid bar)",
            "surface completion rate (dashed under-bar)",
            "gh api repos/<owner>/<repo>/pages",
            "raw.githubusercontent.com",
            "1,024 MB",
            "<select>",
        ):
            self.assertIn(phrase, flat_skill)

        for phrase in ("**Weaker:**", "**Rewrite:**", "Zero LLM", "wave1-core", "wave2-expansion"):
            self.assertIn(phrase, cases)

        dev_writing = (ROOT / ".agents/skills/shared/development-writing/SKILL.md").read_text(encoding="utf-8")
        rel_audit = (ROOT / ".agents/skills/shared/release-doc-audit/SKILL.md").read_text(encoding="utf-8")
        for text in (dev_writing, rel_audit):
            self.assertIn("`public-showcase-audit`", text)
            self.assertNotIn("](../public-showcase-audit/", text)

        with tempfile.TemporaryDirectory(prefix="omit-showcase-") as directory:
            copy_root = Path(directory) / "repo"
            copy_root.mkdir()
            subprocess.run(["git", "init", "-q", str(copy_root)], check=True)
            listed = subprocess.run(
                ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                cwd=ROOT, check=True, capture_output=True, text=True,
            ).stdout
            for rel in filter(None, listed.split("\0")):
                if rel.startswith(".agents/skills/shared/public-showcase-audit/"):
                    continue
                src, dst = ROOT / rel, copy_root / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                if src.is_symlink():
                    dst.symlink_to(src.readlink())
                elif src.is_file():
                    shutil.copy2(src, dst)
            subprocess.run(["git", "add", "-A"], cwd=copy_root, check=True)
            env = {**dict(subprocess.os.environ), "AGENTS_PYTHON": sys.executable}
            subprocess.run(
                ["bash", ".agents/scripts/shared/check-development.sh", "--write-indexes"],
                cwd=copy_root, env=env, capture_output=True, text=True, check=False,
            )
            checked = subprocess.run(
                ["bash", ".agents/scripts/shared/check-development.sh"],
                cwd=copy_root, env=env, capture_output=True, text=True, check=False,
            )
            self.assertEqual(checked.returncode, 0, checked.stdout + checked.stderr)
