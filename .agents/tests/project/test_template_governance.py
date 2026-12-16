"""Provider-free fixtures for hook, delivery-gate and Herdr close-out rules."""
from __future__ import annotations

import unittest
import hashlib
import json
import locale
import re
import os
import subprocess
import sys
import tempfile
from unittest.mock import patch
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[3]
ENTRY = REPOSITORY / ".agents/skills/shared/issue-workflow/SKILL.md"
ROUTES = sorted(set(re.findall(r"\]\((references/[-a-z]+\.md)", ENTRY.read_text(encoding="utf-8"))))
WORKFLOW = "\n".join((ENTRY.parent / route).read_text(encoding="utf-8") for route in ROUTES)
LIFECYCLE = (REPOSITORY / ".agents/skills/shared/worktree-lifecycle/SKILL.md").read_text(encoding="utf-8")
PROMPT = (REPOSITORY / ".agents/scripts/shared/new-agent-prompt.sh").read_text(encoding="utf-8")


def hook_decision(*, source_known: bool, necessary: bool, inspectable: bool) -> str:
    """Pure review fixture; it never invokes Herdr or a provider."""
    if not inspectable or not source_known or not necessary:
        return "stop-maintainer"
    return "approve"


class GovernanceProtocol(unittest.TestCase):
    def test_fake_guard_records_even_when_product_catches_exception(self):
        attempts = []
        def guard(command):
            attempts.append(command)
            raise RuntimeError('unexpected boundary')
        def product():
            try:
                subprocess.run(['unexpected'])
            except RuntimeError:
                pass
        fake_calls = []
        with patch('subprocess.run', side_effect=lambda command: fake_calls.append(command)):
            product()
        self.assertEqual(fake_calls, [['unexpected']])
        with patch('subprocess.run', side_effect=guard):
            product()
        self.assertEqual(attempts, [['unexpected']])
        # An explicitly selected harmless real subprocess is a separate path.
        self.assertEqual(subprocess.run([sys.executable, '-c', 'pass']).returncode, 0)

    def test_canonical_manifest_is_order_and_locale_independent(self):
        def manifest(root, paths):
            rows=[]
            for name in paths:
                path=root/name
                if path.is_symlink():
                    rows.append({'path':name,'type':'symlink','target':os.readlink(path)})
                else:
                    rows.append({'path':name,'type':'file','executable':bool(path.stat().st_mode & 0o111),
                                 'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
            rows.sort(key=lambda row: row['path'].encode('utf-8'))
            return json.dumps(rows, ensure_ascii=False, sort_keys=True, separators=(',',':')).encode('utf-8')
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            names=['space name','line\nbreak','é.txt']
            for name in names:(root/name).write_text(name,encoding='utf-8')
            (root/'link').symlink_to('é.txt');names.append('link')
            previous=locale.setlocale(locale.LC_COLLATE)
            try:
                locale.setlocale(locale.LC_COLLATE, 'C'); first=manifest(root,names)
                for candidate in ('en_US.UTF-8', 'C.UTF-8', 'UTF-8'):
                    try:
                        locale.setlocale(locale.LC_COLLATE, candidate)
                        break
                    except locale.Error:
                        continue
                else:
                    self.skipTest('no second UTF-8 locale available')
                second=manifest(root,list(reversed(names)))
            finally:
                locale.setlocale(locale.LC_COLLATE, previous)
            self.assertEqual(first,second)
            (root/'space name').write_text('changed')
            self.assertNotEqual(first,manifest(root,names))
            self.assertNotEqual(first,manifest(root,names[:-1]))
    def test_hook_review_is_per_hook_and_unknown_hooks_stop(self) -> None:
        self.assertEqual(hook_decision(source_known=True, necessary=True, inspectable=True), "approve")
        self.assertEqual(hook_decision(source_known=False, necessary=True, inspectable=True), "stop-maintainer")
        self.assertEqual(hook_decision(source_known=True, necessary=False, inspectable=True), "stop-maintainer")
        self.assertEqual(hook_decision(source_known=True, necessary=True, inspectable=False), "stop-maintainer")
        for text in (WORKFLOW, PROMPT):
            self.assertIn("SessionStart", text)
            self.assertIn("blanket", text)
            self.assertIn(".project/state/", text)
        self.assertIn("unknown", WORKFLOW)
        self.assertIn("inspection command/output", WORKFLOW)

    def test_implementation_and_delivery_are_distinct(self) -> None:
        self.assertIn("Separate implementation from delivery", WORKFLOW)
        for evidence in ("named commit", "pushed", "remote head", "PR targets", "review approval", "close-out"):
            self.assertIn(evidence, WORKFLOW)
        self.assertIn("PR readiness gate", WORKFLOW)
        self.assertIn("stale check", WORKFLOW)

    def test_closed_workspace_recovery_keeps_herdr_as_the_manager(self) -> None:
        self.assertIn("empty `open_workspace_id`", LIFECYCLE)
        self.assertIn("herdr worktree open", LIFECYCLE)
        self.assertIn("herdr worktree remove --workspace <reopened-workspace>", LIFECYCLE)
        self.assertIn("git worktree prune", LIFECYCLE)
        self.assertIn("no unique copy remains", LIFECYCLE)
        self.assertIn("stop and preserve the exact Herdr/Git output", LIFECYCLE)

    def test_removed_tracked_directory_residual_cleanup_preserves_unknown_and_symlinks(self) -> None:
        engineering = (REPOSITORY / ".agents/skills/shared/engineering-change/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("## Removing or relocating tracked directories", engineering)
        self.assertIn("git ls-files -- <old-path>", engineering)
        self.assertIn("rmdir", engineering)

        git_identity = ["-c", "user.name=Test", "-c", "user.email=test@example.invalid"]
        with tempfile.TemporaryDirectory(prefix="dir-residual-") as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            (root / ".gitignore").write_text("__pycache__/\n*.local\n", encoding="utf-8")
            (root / "keep.txt").write_text("keep\n", encoding="utf-8")
            for name in ("old_clean", "old_keep"):
                pkg = root / name
                pkg.mkdir()
                (pkg / "mod.py").write_text("VALUE = 1\n", encoding="utf-8")
            subprocess.run(["git", *git_identity, "add", "-A"], cwd=root, check=True)
            subprocess.run(["git", *git_identity, "commit", "-qm", "initial"], cwd=root, check=True)

            env = {k: v for k, v in os.environ.items() if k != "PYTHONDONTWRITEBYTECODE"}
            subprocess.run(
                [sys.executable, "-c", "import old_clean.mod, old_keep.mod"],
                cwd=root, env=env, check=True,
            )
            self.assertTrue((root / "old_clean/__pycache__").is_dir())
            self.assertTrue((root / "old_keep/__pycache__").is_dir())

            (root / "old_keep/notes.local").write_text("user note\n", encoding="utf-8")
            (root / "old_keep/link.local").symlink_to(root / "keep.txt")

            subprocess.run(["git", "rm", "-q", "old_clean/mod.py", "old_keep/mod.py"], cwd=root, check=True)
            subprocess.run(["git", *git_identity, "commit", "-qm", "remove old packages"], cwd=root, check=True)

            for name in ("old_clean", "old_keep"):
                tracked = subprocess.run(
                    ["git", "ls-files", "--", name], cwd=root, capture_output=True, text=True, check=True
                ).stdout.strip()
                self.assertEqual(tracked, "")
                self.assertTrue((root / name).is_dir())

            for path in (root / "old_clean", root / "old_keep"):
                cache = path / "__pycache__"
                if cache.is_dir() and not cache.is_symlink():
                    for child in list(cache.iterdir()):
                        if child.is_file() and child.suffix == ".pyc":
                            child.unlink()
                    cache.rmdir()
                if not any(path.iterdir()):
                    path.rmdir()

            self.assertFalse((root / "old_clean").exists())
            self.assertTrue((root / "old_keep").is_dir())
            self.assertTrue((root / "old_keep/notes.local").is_file())
            self.assertTrue((root / "old_keep/link.local").is_symlink())
            self.assertEqual((root / "keep.txt").read_text(encoding="utf-8"), "keep\n")
            status = subprocess.run(
                ["git", "status", "--porcelain"], cwd=root, capture_output=True, text=True, check=True
            ).stdout.strip()
            self.assertEqual(status, "")

    def test_shared_governance_skills_and_memory_additions_remain_project_neutral(self) -> None:
        files = {
            "memory_gov": REPOSITORY / ".agents/skills/shared/project-memory-governance/SKILL.md",
            "comm": REPOSITORY / ".agents/skills/shared/agent-communication/SKILL.md",
            "workflow": ENTRY,
            "supervision": REPOSITORY / ".agents/skills/shared/long-running-supervision/SKILL.md",
            "asset": REPOSITORY / ".agents/skills/shared/asset-lifecycle/SKILL.md",
            "fakes": REPOSITORY / ".agents/memory/shared/screen-with-scriptable-fakes.md",
            "cred": REPOSITORY / ".agents/skills/shared/credential-setup/SKILL.md",
            "cost": REPOSITORY / ".agents/memory/shared/provider-cost-routing.md",
            "llm_cred": REPOSITORY / ".agents/memory/shared/llm-credentials.md",
            "state_root": REPOSITORY / ".agents/memory/shared/product-state-root.md",
        }
        texts = {key: path.read_text(encoding="utf-8") for key, path in files.items()}
        texts["workflow"] += "\n" + WORKFLOW
        for key, text in texts.items():
            with self.subTest(file=key):
                self.assertNotIn("\n## In this repository\n", "\n" + text + "\n")

        self.assertIn("## Harvesting client-private memory", texts["memory_gov"])
        self.assertIn("**No-FYI**", texts["comm"])
        self.assertIn("`blocked` state", texts["comm"])
        self.assertIn("### Coordinator handoff", texts["workflow"])
        self.assertIn("### Reusing an existing worktree for a related Issue", texts["workflow"])
        self.assertIn("git rev-list --count HEAD..origin/<TARGET_BASE> > 0", texts["workflow"])
        self.assertIn("git hash-object -w --stdin", texts["workflow"])
        self.assertIn("git update-index --cacheinfo", texts["workflow"])
        self.assertIn("git checkout-index --prefix=", texts["workflow"])
        self.assertIn("### Optional cross-repository milestone convergence", texts["workflow"])
        self.assertIn("before-<date>", texts["workflow"])
        self.assertIn("after-<date>", texts["workflow"])
        self.assertIn("bidirectionally", texts["workflow"])
        self.assertIn("two-stage non-polluting idle gate", texts["supervision"])
        self.assertIn("/proc/pressure/io", texts["supervision"])
        self.assertIn("docker pause", texts["supervision"])
        self.assertIn("tmpfs", texts["supervision"])
        self.assertIn("01777", texts["supervision"])
        self.assertIn("BrokenPipeError", texts["supervision"])
        self.assertIn("quota-window exhaustion", " ".join(texts["supervision"].split()))
        self.assertIn(".agents/knowledge/project/", texts["supervision"])
        self.assertIn("status: paused", texts["cost"])
        self.assertIn("status: excluded", texts["cost"])
        self.assertIn("fail-closed", texts["cost"])
        self.assertIn("status: paused", texts["llm_cred"])
        self.assertIn(".project/<name>-dir", texts["state_root"])
        self.assertIn("df -i", texts["asset"])
        self.assertIn("Zero-duplication cutover", texts["asset"])
        self.assertIn("## Consuming external or cross-repository incremental snapshots", texts["asset"])
        self.assertIn("each primary key has a single completed non-null record", " ".join(texts["asset"].split()))
        self.assertIn("fake-not-a-secret-token", texts["fakes"])
        self.assertIn("[redacted]", texts["fakes"])
        self.assertIn("screen-with-scriptable-fakes", texts["cred"])

    def test_zero_disk_perturbation_index_staging_and_isolated_snapshot_check(self) -> None:
        git_identity = ["-c", "user.name=Test", "-c", "user.email=test@example.invalid"]
        with tempfile.TemporaryDirectory(prefix="interleaved-stage-") as directory:
            base = Path(directory)
            repo = base / "repo"
            (repo / "pkg").mkdir(parents=True)
            (repo / "tests").mkdir()
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            (repo / "pkg/__init__.py").write_text("", encoding="utf-8")
            (repo / "pkg/lib.py").write_text("def helper_a():\n    return 1\n", encoding="utf-8")
            subprocess.run(["git", *git_identity, "add", "-A"], cwd=repo, check=True)
            subprocess.run(["git", *git_identity, "commit", "-qm", "baseline"], cwd=repo, check=True)

            interleaved = (
                "def helper_a():\n    return 2\n\n"
                "def helper_b():\n    return 99\n"
            )
            lib_file = repo / "pkg/lib.py"
            lib_file.write_text(interleaved, encoding="utf-8")
            test_file = repo / "tests/test_lib.py"
            test_file.write_text(
                "import unittest\nfrom pkg import lib\n"
                "class T(unittest.TestCase):\n"
                "    def test_coupled(self):\n"
                "        self.assertEqual(lib.helper_a() + lib.helper_b(), 101)\n",
                encoding="utf-8",
            )
            disk_before = lib_file.read_bytes()
            stat_before = (lib_file.stat().st_ino, lib_file.stat().st_mtime_ns)

            synthesized = "def helper_a():\n    return 2\n"
            sha = subprocess.run(
                ["git", "hash-object", "-w", "--stdin"],
                cwd=repo, input=synthesized, text=True, capture_output=True, check=True,
            ).stdout.strip()
            mode = subprocess.run(
                ["git", "ls-files", "-s", "--", "pkg/lib.py"],
                cwd=repo, text=True, capture_output=True, check=True,
            ).stdout.split()[0]
            subprocess.run(
                ["git", "update-index", "--cacheinfo", f"{mode},{sha},pkg/lib.py"],
                cwd=repo, check=True,
            )
            subprocess.run(["git", "add", "tests/test_lib.py"], cwd=repo, check=True)

            self.assertEqual(lib_file.read_bytes(), disk_before)
            self.assertEqual((lib_file.stat().st_ino, lib_file.stat().st_mtime_ns), stat_before)

            in_place = subprocess.run(
                [sys.executable, "-m", "unittest", "discover", "-s", "tests"],
                cwd=repo, capture_output=True, text=True, check=False,
            )
            self.assertEqual(in_place.returncode, 0, in_place.stdout + in_place.stderr)

            snapshot = base / "snapshot"
            subprocess.run(
                ["git", "checkout-index", f"--prefix={snapshot}/", "-a"],
                cwd=repo, check=True,
            )
            isolated = subprocess.run(
                [sys.executable, "-m", "unittest", "discover", "-s", "tests"],
                cwd=snapshot, capture_output=True, text=True, check=False,
            )
            self.assertNotEqual(isolated.returncode, 0)
            self.assertIn("AttributeError", isolated.stderr)

    def test_incremental_snapshot_consumer_filters_wave_and_reports_readable_diagnostics(self) -> None:
        def summarize_snapshot(
            snapshot_path: str,
            rows: list[dict[str, object]],
            *,
            target_batch: int,
            key_field: str = "id",
            batch_field: str = "batch",
            status_field: str = "state",
            metric_field: str = "value",
        ) -> tuple[float, int]:
            selected: dict[str, float] = {}
            in_flight = 0
            required = (key_field, batch_field, status_field, metric_field)
            for index, row in enumerate(rows):
                missing = [field for field in required if field not in row]
                if missing:
                    raise ValueError(f"{snapshot_path}: row {index} missing required fields {missing}")
                key = str(row[key_field])
                state = row[status_field]
                metric = row[metric_field]
                if state in ("running", "pending"):
                    if row[batch_field] == target_batch or metric is None:
                        in_flight += 1
                    continue
                if row[batch_field] != target_batch:
                    continue
                if state != "completed":
                    raise ValueError(f"{snapshot_path}: key={key} has unexpected terminal state={state!r}")
                if not isinstance(metric, (int, float)) or isinstance(metric, bool):
                    raise ValueError(f"{snapshot_path}: key={key} marked completed with non-numeric {metric_field}={metric!r}")
                if key in selected:
                    raise ValueError(f"{snapshot_path}: key={key} has multiple completed records (count>=2) in batch={target_batch}")
                selected[key] = float(metric)
            if not selected:
                raise ValueError(f"{snapshot_path}: no completed records matched batch={target_batch}")
            return sum(selected.values()) / len(selected), in_flight

        stream = [
            {"id": "item-1", "batch": 1, "state": "completed", "value": 0.80},
            {"id": "item-2", "batch": 1, "state": "completed", "value": 0.60},
            {"id": "item-1", "batch": 2, "state": "running", "value": None},
            {"id": "item-2", "batch": 2, "state": "completed", "value": 0.95},
        ]
        mean_value, skipped = summarize_snapshot("assets/results/snapshot.json", stream, target_batch=1)
        self.assertAlmostEqual(mean_value, 0.70)
        self.assertEqual(skipped, 1)

        with self.assertRaisesRegex(ValueError, r"assets/results/snapshot\.json.*key=item-1.*multiple completed records"):
            summarize_snapshot(
                "assets/results/snapshot.json",
                [*stream, {"id": "item-1", "batch": 1, "state": "completed", "value": 0.85}],
                target_batch=1,
            )

        with self.assertRaisesRegex(ValueError, r"assets/results/snapshot\.json.*key=item-3.*non-numeric value=None"):
            summarize_snapshot(
                "assets/results/snapshot.json",
                [*stream, {"id": "item-3", "batch": 1, "state": "completed", "value": None}],
                target_batch=1,
            )

        with self.assertRaisesRegex(ValueError, r"assets/results/snapshot\.json.*missing required fields"):
            summarize_snapshot(
                "assets/results/snapshot.json",
                [{"id": "item-1", "batch": 1, "state": "completed"}],
                target_batch=1,
            )


if __name__ == "__main__":
    unittest.main()
