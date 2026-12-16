"""A repository copied from the template has no template release history.

Its first push must pass: the template's own tests compare releases, and in a
copy they skip instead of failing. The copy is made the way a maintainer makes
one: the tracked tree, a fresh repository, and its own `origin`.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
IDENTITY = ["-c", "user.name=Test", "-c", "user.email=test@example.invalid"]
SKIPPED = "the template's own tests need the template's release history"


class CopiedRepositoryTests(unittest.TestCase):
    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory(prefix="template-copy-")
        self.addCleanup(directory.cleanup)
        self.copy = Path(directory.name) / "project"
        self.copy.mkdir()
        listed = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                                cwd=ROOT, check=True, capture_output=True, text=True).stdout
        for name in filter(None, listed.split("\0")):
            source, destination = ROOT / name, self.copy / name
            if not (source.exists() or source.is_symlink()):
                continue
            destination.parent.mkdir(parents=True, exist_ok=True)
            if source.is_symlink():
                os.symlink(os.readlink(source), destination)
            else:
                shutil.copy2(source, destination)
        for command in (["git", "init", "-q", "-b", "dev"],
                        ["git", "add", "-A"],
                        ["git", *IDENTITY, "commit", "-qm", "a repository copied from the template"],
                        ["git", "remote", "add", "origin", "https://example.invalid/owner/project.git"]):
            subprocess.run(command, cwd=self.copy, check=True, capture_output=True)

    def run_tests(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        environment = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1",
                       "PYTHONPATH": str(self.copy / ".agents/tests/project")}
        return subprocess.run([sys.executable, "-m", "unittest", *arguments], cwd=self.copy,
                              env=environment, text=True, capture_output=True, check=False)

    def test_new_copy_can_check_and_draft_its_forms(self) -> None:
        command = [sys.executable, ".agents/scripts/shared/writing.py"]
        subprocess.run(command + ["sync"], cwd=self.copy, check=True)
        result = subprocess.run(command + ["draft", "discussion/q-a"], cwd=self.copy,
                                check=True, capture_output=True, text=True)
        self.assertEqual(result.stdout.count("### "), 3)

    def test_writing_checks_pass_after_removing_the_optional_declaration(self):
        registry = self.copy / ".agents/content-registry.yaml"
        text = registry.read_text()
        registry.write_text(text[:text.index("writing:")] + text[text.index("default_scope:"):])
        result = self.run_tests("test_template_writing")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_the_release_comparisons_skip_instead_of_failing(self) -> None:
        result = self.run_tests("discover", "-v", "-s", ".agents/tests/project",
                                "-p", "test_template_upgrade_release.py")
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode, 0, output)
        self.assertIn(SKIPPED, output)
        self.assertIn("skipped=", output)
        self.assertNotIn("FAILED", output)
        self.assertNotIn("the release tags are missing", output)

    def test_discovery_detects_a_case_lost_in_a_non_package(self) -> None:
        test = "test_template_development.DevelopmentContractTests.test_current_template_cases_are_discoverable"
        directory = self.copy / ".agents/tests/project/nested"
        directory.mkdir()
        (directory / "test_template_example.py").write_text(
            "import unittest\nclass Example(unittest.TestCase):\n    def test_example(self): pass\n")
        result = self.run_tests(test)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("nested.test_template_example.Example.test_example", result.stderr)
        (directory / "__init__.py").touch()
        result = self.run_tests(test)
        self.assertEqual(result.returncode, 0, result.stderr)
