"""diagnose-environment.sh's branch-model checks while a repository with only
`main` adopts the template, against an offline bare origin and a stand-in `gh`."""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[2]
IDENTITY = ["-c", "user.name=Test", "-c", "user.email=test@example.invalid"]
GH = """#!/bin/sh
case "$1 $2" in
  "repo view")
    echo '{"visibility":"PRIVATE","url":"https://github.com/owner/project","defaultBranchRef":{"name":"main"}}' ;;
  "run list")
    touch actions-requested
    echo "${RUN_RESULT:-7 completed failure}" ;;
  "run view")
    touch jobs-requested
    echo "$RUN_JOBS" ;;
  *) exit 1 ;;
esac
"""
NEVER_STARTED = "0"
STEP_FAILED = "1"
BRANCH_LINES = ("local dev branch", "origin/dev branch", "GitHub default branch: main")


def git(*args: str, cwd: Path) -> str:
    return subprocess.run(["git", *IDENTITY, *args], cwd=cwd, check=True, capture_output=True, text=True).stdout


class BranchModelWhileAdoptingTests(unittest.TestCase):
    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory(prefix="diagnose-branches-")
        self.addCleanup(directory.cleanup)
        base = Path(directory.name)
        origin = base / "origin.git"
        git("init", "-q", "--bare", "-b", "main", str(origin), cwd=base)
        self.root = base / "project"
        self.root.mkdir()
        git("init", "-q", "-b", "main", cwd=self.root)
        (self.root / "app.py").write_text("print('product')\n", encoding="utf-8")
        git("add", "-A", cwd=self.root)
        git("commit", "-qm", "product", cwd=self.root)
        git("remote", "add", "origin", str(origin), cwd=self.root)
        git("push", "-q", "origin", "main", cwd=self.root)

        # Adopt the template on a branch from main: copy its tracked tree.
        git("switch", "-q", "-c", "feat/adopt-template", cwd=self.root)
        listed = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                                cwd=REPOSITORY, check=True, capture_output=True, text=True).stdout
        for name in filter(None, listed.split("\0")):
            source, destination = REPOSITORY / name, self.root / name
            if source.is_symlink():
                destination.parent.mkdir(parents=True, exist_ok=True)
                os.symlink(os.readlink(source), destination)
            elif source.is_file():
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, destination)
        git("add", "-A", cwd=self.root)
        git("commit", "-qm", "adopt the template", cwd=self.root)

        bin_dir = base / "bin"
        bin_dir.mkdir()
        self.bin_dir = bin_dir
        self.env = {key: value for key, value in os.environ.items()
                    if key not in ("CI", "GITHUB_ACTIONS", "AGENTS_PYTHON")}
        self.env["PATH"] = f"{bin_dir}{os.pathsep}{self.env['PATH']}"
        self.set_gh_runs(STEP_FAILED)
        setup = self.run_script("setup-worktree.sh")
        self.assertEqual(setup.returncode, 0, setup.stdout + setup.stderr)

    def set_gh_runs(self, jobs: str) -> None:
        (self.bin_dir / "gh").write_text(GH, encoding="utf-8")
        (self.bin_dir / "gh").chmod(0o755)
        self.env["RUN_JOBS"] = jobs

    def run_script(self, name: str, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(["bash", f".agents/scripts/{name}", *args], cwd=self.root, env=self.env,
                              capture_output=True, text=True, check=False)

    def test_custom_branch_initializes_only_the_selected_push_repository(self):
        target = self.root.parent / "fork.git"
        git("init", "--bare", str(target), cwd=self.root)
        git("remote", "add", "fork", git("remote", "get-url", "origin", cwd=self.root).strip(), cwd=self.root)
        git("remote", "set-url", "--push", "fork", str(target), cwd=self.root)
        self.env.update(BRANCH_MODEL_BRANCH="integration", BRANCH_MODEL_REMOTE="fork",
                        EXPECTED_PUSH_URL=str(target))
        gh = self.bin_dir / "gh"
        gh.write_text("""#!/bin/sh
case "$1 $2" in
  'repo view')
    test "$3" = "$EXPECTED_PUSH_URL" || exit 1
    case "$*" in
      *--jq*) echo https://github.com/test/fork ;;
      *) echo '{"url":"https://github.com/test/fork","visibility":"PRIVATE","defaultBranchRef":{"name":"integration"}}' ;;
    esac ;;
  'repo edit') test "$3 $4 $5" = 'https://github.com/test/fork --default-branch integration' ;;
  *) exit 1 ;;
esac
""")
        for _ in range(2):
            result = self.run_script("init-branches.sh")
            self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("refs/heads/integration", git("ls-remote", str(target), cwd=self.root))
        self.assertNotIn("refs/heads/integration", git("ls-remote", "origin", cwd=self.root))
        result = self.run_script("diagnose-environment.sh")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("ok   fork/integration branch", result.stdout)
        self.assertIn("ok   GitHub default branch: integration", result.stdout)

    def test_ambiguous_push_destinations_are_refused_before_creation(self):
        origin = git("remote", "get-url", "origin", cwd=self.root).strip()
        git("config", "--add", "remote.origin.pushurl", origin, cwd=self.root)
        git("config", "--add", "remote.origin.pushurl", origin + ".other", cwd=self.root)
        for script in ("init-branches.sh", "diagnose-environment.sh"):
            result = self.run_script(script)
            self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("refs/heads/dev", git("show-ref", cwd=self.root))
        self.assertNotIn("refs/heads/dev", git("ls-remote", origin, cwd=self.root))

    def test_setup_leaves_optional_state_to_its_writers(self):
        state = self.root / ".project"
        self.assertEqual((state / "home").read_text().strip(), str(self.root.resolve()))
        self.assertTrue((state / "state").is_dir())
        for name in ("runs", "artifacts", "manifest", "worktree.env"):
            self.assertFalse((state / name).exists(), name)

        receipt = state / "runs/example/receipt"
        receipt.parent.mkdir(parents=True)
        receipt.write_text("keep")
        legacy = state / "worktree.env"
        legacy.write_text("PROJECT_COMMIT=old\n")
        result = self.run_script("setup-worktree.sh")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(receipt.read_text(), "keep")
        self.assertIn("PROJECT_COMMIT=" + git("rev-parse", "HEAD", cwd=self.root).strip(), legacy.read_text())
        self.assertFalse((state / "manifest").exists())

    def test_setup_on_main_leaves_branches_and_github_untouched(self):
        git("switch", "main", cwd=self.root)
        git("merge", "--ff-only", "feat/adopt-template", cwd=self.root)
        self.env.pop("SKIP_BRANCH_INIT", None)
        (self.bin_dir / "gh").write_text("#!/bin/sh\ntouch gh-called\nexit 1\n")
        before = git("show-ref", cwd=self.root)
        remote = git("ls-remote", "origin", cwd=self.root)
        result = self.run_script("setup-worktree.sh")
        self.assertEqual(git("ls-remote", "origin", cwd=self.root), remote)
        self.assertEqual(git("show-ref", cwd=self.root), before)
        self.assertFalse((self.root / "gh-called").exists())
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.root / ".project/home").is_file())

    def test_branch_checks_warn_before_dev_exists(self) -> None:
        result = self.run_script("diagnose-environment.sh")
        self.assertEqual(result.returncode, 0, result.stdout)
        for line in BRANCH_LINES:
            self.assertIn(f"warn {line} (expected while adopting: the maintainer runs"
                          " .agents/scripts/init-branches.sh after the adoption merges)", result.stdout)
        self.assertNotIn("FAIL", result.stdout)

    def test_branch_checks_fail_once_dev_exists_without_origin_dev(self) -> None:
        git("branch", "dev", cwd=self.root)
        result = self.run_script("diagnose-environment.sh")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("ok   dev branch available", result.stdout)
        self.assertIn("FAIL origin/dev branch (run .agents/scripts/init-branches.sh)", result.stdout)
        self.assertIn("FAIL GitHub default branch: main (run .agents/scripts/init-branches.sh)", result.stdout)

    def test_branch_checks_fail_on_main_without_dev(self) -> None:
        git("switch", "-q", "main", cwd=self.root)
        git("merge", "-q", "--ff-only", "feat/adopt-template", cwd=self.root)
        self.assertEqual(self.run_script("setup-worktree.sh").returncode, 0)
        result = self.run_script("diagnose-environment.sh")
        self.assertEqual(result.returncode, 1, result.stdout)
        for line in BRANCH_LINES:
            self.assertIn(f"FAIL {line} (run .agents/scripts/init-branches.sh)", result.stdout)

    def test_actions_are_optional_and_pending_is_not_failure(self):
        self.assertFalse((self.root / "actions-requested").exists())
        self.env["RUN_RESULT"] = "7 queued"
        result = self.run_script("diagnose-environment.sh")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertFalse((self.root / "actions-requested").exists())
        result = self.run_script("diagnose-environment.sh", "--hosted-ci")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("queued", result.stdout)
        self.assertFalse((self.root / "jobs-requested").exists())
        self.assertNotIn("workflow disable", result.stdout)

    def test_a_run_that_never_started_names_the_disable_command(self) -> None:
        # Billing or a spending limit: GitHub records a failed run with no job,
        # so the hint names the command that stops the red checks instead of
        # reading it as a code failure.
        self.set_gh_runs(NEVER_STARTED)
        result = self.run_script("diagnose-environment.sh", "--hosted-ci")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("warn template-check run 7 has no job: hosted CI could not start", result.stdout)
        self.assertIn("gh workflow disable template-check.yml --repo https://github.com/owner/project", result.stdout)
        self.assertIn("adopted-but-unavailable", result.stdout)

    def test_a_failed_job_points_at_the_log(self) -> None:
        self.set_gh_runs(STEP_FAILED)
        result = self.run_script("diagnose-environment.sh", "--hosted-ci")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("warn template-check run 7 failed: gh run view 7 --log-failed", result.stdout)

    def test_branch_protection_required_status_checks_warns_without_failing(self) -> None:
        gh = self.bin_dir / "gh"
        gh.write_text("""#!/bin/sh
case "$1 $2" in
  'repo view')
    echo '{"visibility":"PRIVATE","url":"https://github.com/owner/project","defaultBranchRef":{"name":"main"}}' ;;
  'run list')
    echo '7 success' ;;
  'run view')
    echo '1' ;;
  'api repos/owner/project/branches/main/protection')
    echo '{"required_status_checks":{"checks":[{"context":"latex-build"}]},"enforce_admins":{"enabled":true}}' ;;
  'api repos/owner/project/rules/branches/main')
    echo '[]' ;;
  'api repos/owner/project/branches/dev/protection')
    echo '{"message":"Branch not protected","status":"404"}' >&2
    exit 1 ;;
  'api repos/owner/project/rules/branches/dev')
    echo '[{"type":"required_status_checks","parameters":{"required_status_checks":[{"context":"heavy-ci"}]}}]' ;;
  *) exit 1 ;;
esac
""", encoding="utf-8")
        gh.chmod(0o755)
        result = self.run_script("diagnose-environment.sh")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(
            "warn branch protection on main requires status checks (latex-build) (enforce_admins: true): "
            "verify this matches issue-workflow <CI> (<LOCAL_CHECK> is the merge gate)",
            result.stdout,
        )
        self.assertIn(
            "warn branch protection on dev requires status checks (heavy-ci): "
            "verify this matches issue-workflow <CI> (<LOCAL_CHECK> is the merge gate)",
            result.stdout,
        )
        self.assertNotIn("FAIL", result.stdout)

    def test_branch_protection_reports_ok_when_no_required_checks_and_skips_when_unreadable(self) -> None:
        gh = self.bin_dir / "gh"
        gh.write_text("""#!/bin/sh
case "$1 $2" in
  'repo view')
    echo '{"visibility":"PRIVATE","url":"https://github.com/owner/project","defaultBranchRef":{"name":"main"}}' ;;
  'run list')
    echo '7 success' ;;
  'run view')
    echo '1' ;;
  'api repos/owner/project/branches/main/protection')
    echo '{"message":"Branch not protected","status":"404"}' >&2
    exit 1 ;;
  'api repos/owner/project/rules/branches/main')
    echo '[]' ;;
  'api repos/owner/project/branches/dev/protection')
    echo 'gh: Must have admin rights to Repository. (HTTP 403)' >&2
    exit 1 ;;
  'api repos/owner/project/rules/branches/dev')
    echo '[]' ;;
  *) exit 1 ;;
esac
""", encoding="utf-8")
        gh.chmod(0o755)
        result = self.run_script("diagnose-environment.sh")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("ok   branch protection on main: no required_status_checks", result.stdout)
        self.assertIn(
            "skip branch protection on dev: unable to read GitHub branch protection or rulesets",
            result.stdout,
        )

    def test_branch_protection_skips_when_repository_is_unavailable(self) -> None:
        gh = self.bin_dir / "gh"
        gh.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
        gh.chmod(0o755)
        result = self.run_script("diagnose-environment.sh")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("skip branch protection required_status_checks: selected repository unavailable", result.stdout)

    def test_python_dependencies_are_checked_for_the_selected_interpreter(self) -> None:
        bare = self.root.parent / "bin" / "bare-python"
        bare.write_text(f"#!/bin/sh\nexec {shutil.which('python3', path=self.env['PATH'])} -S \"$@\"\n", encoding="utf-8")
        bare.chmod(0o755)
        self.env["AGENTS_PYTHON"] = str(bare)
        missing = self.run_script("diagnose-environment.sh")
        self.assertEqual(missing.returncode, 1, missing.stdout)
        self.assertIn(f'FAIL {bare} -I -c "import yaml, markdown_it": PyYAML or markdown-it-py is missing', missing.stdout)
        self.assertIn("export AGENTS_PYTHON=<venv>/bin/python", missing.stdout)
        self.env["AGENTS_PYTHON"] = shutil.which("python3", path=self.env["PATH"])
        present = self.run_script("diagnose-environment.sh")
        self.assertIn(f'ok   {self.env["AGENTS_PYTHON"]} -I -c "import yaml, markdown_it"', present.stdout)

    def test_backfill_hint_needs_no_root_dev_document(self) -> None:
        registry = self.root / ".agents/content-registry.yaml"
        text = registry.read_text(encoding="utf-8")
        registry.write_text(re.sub(r"^template:\n(?:  .*\n)+", "", text, count=1, flags=re.M), encoding="utf-8")
        (self.root / "DEV.md").unlink()
        result = self.run_script("diagnose-environment.sh")
        self.assertIn("has no `template:` block", result.stdout)
        self.assertNotIn("DEV.md", result.stdout)
        commands = [line.strip() for line in result.stdout.splitlines()
                    if line.strip().startswith(("git tag", "git log"))]
        self.assertEqual(commands, ["git tag --sort=-v:refname | head -n 20",
                                    "git log --reverse --format='%h %s' -- .agents/content-registry.yaml"])

    def test_template_backfill_hint_names_no_fixed_repository(self) -> None:
        registry = self.root / ".agents/content-registry.yaml"
        text = registry.read_text(encoding="utf-8")
        registry.write_text(re.sub(r"^template:\n(?:  .*\n)+", "", text, count=1, flags=re.M), encoding="utf-8")
        result = self.run_script("diagnose-environment.sh")
        self.assertIn("has no `template:` block", result.stdout)
        self.assertNotIn("coding-agent-project-template", result.stdout)
        command = next(line.strip() for line in result.stdout.splitlines() if line.strip().startswith("awk "))
        command = command.replace("<TAG>", "v9.9.9").replace("<TEMPLATE_URL>", "https://example.invalid/derived-template")
        subprocess.run(["bash", "-c", command], cwd=self.root, check=True)
        block = re.search(r"^template:\n((?:  .*\n)+)", registry.read_text(encoding="utf-8"), re.M).group(1)
        self.assertEqual(block, "  repository: https://example.invalid/derived-template\n  version: v9.9.9\n")

    def test_filesystem_high_water_warns_without_failing_on_linux_and_macos_df(self) -> None:
        ext_runs = self.root.parent / "mnt-external-runs"
        ext_assets = self.root.parent / "mnt-macos-assets"
        ext_runs.mkdir()
        ext_assets.mkdir()
        (self.root / ".project/runs-data-dir").write_text(f"{ext_runs}/nested/runs\n", encoding="utf-8")
        (self.root / ".project/assets.links").write_text(f"corpus={ext_assets}\n", encoding="utf-8")
        (self.root / "assets").mkdir(exist_ok=True)
        if not (self.root / "assets/corpus").exists():
            (self.root / "assets/corpus").symlink_to(ext_assets)

        df_stub = self.bin_dir / "df"
        df_stub.write_text(
            "#!/bin/sh\n"
            "mode=$1\n"
            "target=$2\n"
            "case \"$target\" in\n"
            f"  \"{ext_runs}\"*) fs=/dev/sdb1; mnt=/mnt/external-runs; b=93%; li=40%; mi=40% ;;\n"
            f"  \"{ext_assets}\"*) fs=/dev/disk3s1; mnt=/Volumes/Corpus; b=45%; li=94%; mi=94% ;;\n"
            "  *) fs=/dev/sda1; mnt=/; b=72%; li=25%; mi=25% ;;\n"
            "esac\n"
            "if [ \"$mode\" = \"-Pk\" ]; then\n"
            "  printf 'Filesystem 1024-blocks Used Available Capacity Mounted on\\n'\n"
            "  printf '%s 100000 50000 50000 %s %s\\n' \"$fs\" \"$b\" \"$mnt\"\n"
            "elif [ \"$mode\" = \"-Pi\" ]; then\n"
            "  if [ \"$fs\" = \"/dev/disk3s1\" ]; then\n"
            "    printf 'Filesystem 512-blocks Used Available Capacity iused ifree %%iused Mounted on\\n'\n"
            "    printf '%s 200000 90000 110000 %s 9400 600 %s %s\\n' \"$fs\" \"$b\" \"$mi\" \"$mnt\"\n"
            "  else\n"
            "    printf 'Filesystem Inodes IUsed IFree IUse%% Mounted on\\n'\n"
            "    printf '%s 10000 4000 6000 %s %s\\n' \"$fs\" \"$li\" \"$mnt\"\n"
            "  fi\n"
            "fi\n",
            encoding="utf-8",
        )
        df_stub.chmod(0o755)

        result = self.run_script("diagnose-environment.sh")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("ok   filesystem repository (/): bytes 72%, inodes 25%", result.stdout)
        self.assertIn(
            "warn filesystem .project/runs-data-dir (/mnt/external-runs) bytes at 93% (threshold 90%):",
            result.stdout,
        )
        self.assertIn(
            "warn filesystem asset:corpus (/Volumes/Corpus) inodes at 94% (threshold 90%):",
            result.stdout,
        )
        self.assertNotIn("FAIL", result.stdout)

        self.env["DISK_WARN_PCT"] = "95"
        relaxed = self.run_script("diagnose-environment.sh")
        self.assertEqual(relaxed.returncode, 0, relaxed.stdout + relaxed.stderr)
        self.assertIn("ok   filesystem .project/runs-data-dir (/mnt/external-runs): bytes 93%, inodes 40%", relaxed.stdout)
        self.assertIn("ok   filesystem asset:corpus (/Volumes/Corpus): bytes 45%, inodes 94%", relaxed.stdout)


class ProjectPythonSelectionTests(unittest.TestCase):
    """The inherited commands run with AGENTS_PYTHON when it is set, otherwise
    with .project/venv, otherwise with .venv, otherwise with python3 on PATH."""

    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory(prefix="project-python-")
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name) / "project"
        shutil.copytree(REPOSITORY / ".agents/scripts", self.root / ".agents/scripts", symlinks=True)
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        self.trace = Path(directory.name) / "python-trace.log"
        self.env = {key: value for key, value in os.environ.items()
                    if key not in ("CI", "GITHUB_ACTIONS", "AGENTS_PYTHON")}
        self.env["PYTHON_TRACE_LOG"] = str(self.trace)

    def stub(self, relative: str) -> Path:
        """A stand-in interpreter that records which path ran it."""
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            '#!/bin/sh\nprintf "%s\\n" "$0" >> "$PYTHON_TRACE_LOG"\nprintf "ran %s\\n" "$0"\n',
            encoding="utf-8",
        )
        path.chmod(0o755)
        return path

    def run_script(self, name: str, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(["bash", f".agents/scripts/{name}", *args], cwd=self.root, env=self.env,
                              capture_output=True, text=True, check=False)

    def assert_all_scripts_use(self, expected: Path) -> None:
        diagnose = self.run_script("diagnose-environment.sh")
        self.assertIn(f'ok   {expected} -I -c "import yaml, markdown_it"', diagnose.stdout)
        for name, args in (
            ("check-development.sh", ()),
            ("probe-credentials.sh", ("--check",)),
            ("upgrade-template.sh", ("--check", "v0.1.0")),
        ):
            with self.subTest(script=name):
                self.trace.write_text("", encoding="utf-8")
                result = self.run_script(name, *args)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertIn(str(expected), self.trace.read_text(encoding="utf-8").splitlines())
        dest = self.root.parent / "dest"
        dest.mkdir(exist_ok=True)
        self.trace.write_text("", encoding="utf-8")
        self.run_script("migrate-assets.sh", "--to", str(dest))
        self.assertIn(str(expected), self.trace.read_text(encoding="utf-8").splitlines())

    def test_project_venv_python_is_used_when_agents_python_is_unset(self) -> None:
        venv = self.stub(".project/venv/bin/python3")
        self.assert_all_scripts_use(venv)

    def test_root_venv_python_is_used_when_project_venv_and_agents_python_are_absent(self) -> None:
        root_venv = self.stub(".venv/bin/python3")
        self.assert_all_scripts_use(root_venv)

    def test_project_venv_wins_over_root_venv(self) -> None:
        project_venv = self.stub(".project/venv/bin/python3")
        root_venv = self.stub(".venv/bin/python3")
        self.assert_all_scripts_use(project_venv)
        diagnose = self.run_script("diagnose-environment.sh")
        self.assertNotIn(f"ok   {root_venv} ", diagnose.stdout)

    def test_agents_python_still_wins_over_both_venvs(self) -> None:
        project_venv = self.stub(".project/venv/bin/python3")
        root_venv = self.stub(".venv/bin/python3")
        chosen = self.stub("bin/chosen-python")
        self.env["AGENTS_PYTHON"] = str(chosen)
        self.assert_all_scripts_use(chosen)
        diagnose = self.run_script("diagnose-environment.sh")
        self.assertNotIn(f"ok   {project_venv} ", diagnose.stdout)
        self.assertNotIn(f"ok   {root_venv} ", diagnose.stdout)

    def test_diagnose_missing_deps_hint_mentions_both_venvs(self) -> None:
        failing = self.root / "bin/failing-python"
        failing.parent.mkdir(parents=True, exist_ok=True)
        failing.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
        failing.chmod(0o755)
        self.env["AGENTS_PYTHON"] = str(failing)
        result = self.run_script("diagnose-environment.sh")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn(
            "A virtual environment at .project/venv or .venv is used automatically while AGENTS_PYTHON stays unset.",
            result.stdout,
        )


if __name__ == "__main__":
    unittest.main()
