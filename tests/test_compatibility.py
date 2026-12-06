"""Exercise compatibility planning without running Home Assistant."""

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import URLError

from scripts import branch_route
from scripts import compatibility as compat

REPO = "example/repository"
FIRST, SECOND = "a" * 40, "b" * 40
ENV = {"core_sha": FIRST, "python": "3.14.10", "fixture": "2027.1.1"}
TAGS = ["2027.2.0b1", "2027.2.0b10", "2027.1.0", "2026.11.4", "2027.1.1", "2026.12.2", "2026.12.0"]


class CompatibilityTests(unittest.TestCase):
    def test_versions(self) -> None:
        releases = [{"tag_name": tag, "draft": False} for tag in TAGS]
        with patch.object(compat, "github", return_value=releases):
            self.assertEqual(compat.versions("window", ""), ["2027.1.1", "2026.12.2", "2026.11.4"])
            self.assertEqual(compat.versions("stable", ""), ["2027.1.1"])
            self.assertEqual(compat.versions("beta", ""), ["2027.2.0b10"])
            self.assertEqual(compat.versions("exact", "2026.12.0"), ["2026.12.0"])
            with self.assertRaises(ValueError):
                compat.versions("exact", "2026.12.0; echo invalid")
        with patch.object(compat, "github", return_value=None):
            with self.assertRaises(ValueError):
                compat.versions("exact", "2026.12.0")

    def test_reference_resolution(self) -> None:
        with patch.object(compat, "github", return_value={"sha": FIRST}) as github:
            self.assertEqual(compat.commit(REPO, "feature/safe"), FIRST)
            github.assert_called_once_with(f"{REPO}/commits/feature%2Fsafe")
        with patch.object(compat, "github", return_value=None):
            for ref in ("missing", "../main", "main;echo"):
                with self.assertRaises(ValueError):
                    compat.commit(REPO, ref)

    def test_deduplicate_and_repeat(self) -> None:
        with (
            patch.object(compat, "versions", return_value=["2027.1.1"]),
            patch.object(compat, "commit", return_value=FIRST),
            patch.object(compat, "contents", return_value={1: True}),
            patch.object(compat, "environment", return_value=ENV),
        ):
            initial = compat.plan(REPO, "both", "", "daily", "", "workflow_dispatch")
            (job,) = initial["matrix"]["include"]
            self.assertEqual([row["ref"] for row in initial["rows"]], ["main", "develop"])
            with patch.object(compat, "history", return_value={job["key"]: "job-url"}):
                result = compat.plan(REPO, "both", "", "daily", "", "schedule")
                self.assertEqual(result["matrix"]["include"], [])
                self.assertEqual([row["status"] for row in result["rows"]], ["reused", "reused"])
                repeated = compat.plan(REPO, "both", "", "daily", "", "workflow_dispatch")
                self.assertEqual(len(repeated["matrix"]["include"]), 1)

    def test_independent_refs_and_dependency_failure(self) -> None:
        with (
            patch.object(compat, "versions", return_value=["2027.1.1"]),
            patch.object(compat, "commit", side_effect=[FIRST, SECOND]),
            patch.object(compat, "contents", side_effect=[None, None, True, True]),
            patch.object(compat, "environment", return_value=None),
        ):
            result = compat.plan(REPO, "both", "", "daily", "", "workflow_dispatch")
            self.assertEqual(
                [row["status"] for row in result["rows"]], ["not_applicable", "pending"]
            )
        with (
            patch.object(compat, "versions", return_value=["2027.1.1"]),
            patch.object(compat, "commit", return_value=FIRST),
            patch.object(compat, "contents", return_value=True),
            patch.object(compat, "environment", side_effect=URLError("timeout")),
        ):
            result = compat.plan(REPO, "main", "", "daily", "", "workflow_dispatch")
            self.assertEqual(result["rows"][0]["status"], "infrastructure_error")

    def test_environment_and_history_are_exact(self) -> None:
        fixtures = {"info": {"version": "2027.1.1", "requires_dist": ["homeassistant==2027.1.1"]}}
        with (
            patch.object(compat, "request", side_effect=[True, fixtures, "3.14.10\n"]),
            patch.object(compat, "commit", return_value=FIRST),
        ):
            self.assertEqual(compat.environment("2027.1.1"), ENV)
        with patch.object(compat, "request", side_effect=[True, None]):
            self.assertIsNone(compat.environment("2027.1.1b1"))
        jobs = {
            "jobs": [
                {
                    "name": "Core a",
                    "html_url": "a",
                    "steps": [{"name": compat.SUITE, "conclusion": "success"}],
                },
                {
                    "name": "Core b",
                    "html_url": "b",
                    "steps": [{"name": compat.SUITE, "conclusion": "skipped"}],
                },
            ]
        }
        with patch.object(
            compat,
            "github",
            side_effect=[
                {"default_branch": "main"},
                {"workflow_runs": [{"id": 12}]},
                jobs,
            ],
        ):
            self.assertEqual(compat.history(REPO, {"a", "b"}), {"a": "a"})

    def test_report_classifies_native_job_results(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            report = Path(tmp) / "compatibility-report.json"
            summary = Path(tmp) / "summary"
            original = Path.cwd()
            try:
                os.chdir(tmp)
                results = ["success", "failure", "skipped"]
                jobs = {
                    "jobs": [
                        {
                            "name": f"Core {i}",
                            "steps": [{"name": compat.SUITE, "conclusion": result}],
                        }
                        for i, result in enumerate(results)
                    ]
                }
                rows = [{"ref": "main", "status": "planned", "key": str(i)} for i in range(3)]
                rows.extend(
                    [
                        {"ref": "main", "status": "pending", "version": "2026.10.4"},
                        {"ref": "develop", "status": "not_applicable"},
                    ]
                )
                with (
                    patch.object(compat, "github", return_value=jobs),
                    patch.dict(os.environ, {"GITHUB_STEP_SUMMARY": str(summary)}),
                ):
                    self.assertFalse(compat.report(REPO, "42", rows))
                data = json.loads(report.read_text())
                self.assertEqual(
                    [x["status"] for x in data["results"]],
                    ["passed", "test_failure", "infrastructure_error", "pending", "not_applicable"],
                )
                self.assertIn("| main |", summary.read_text())
            finally:
                os.chdir(original)


class HotfixTests(unittest.TestCase):
    def test_protected_routes(self) -> None:
        for base, head in (
            ("main", "develop"),
            ("main", "hotfix/core"),
            ("develop", "feature/demo"),
            ("develop", "fix/demo"),
            ("develop", "sync/core"),
        ):
            self.assertTrue(branch_route.allowed_route(base, head, REPO, REPO))
            self.assertFalse(branch_route.allowed_route(base, head, "someone/fork", REPO))
        self.assertFalse(branch_route.allowed_route("main", "feature/demo", REPO, REPO))

    def test_hotfix_topology(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:

            def git(*args: str) -> str:
                return subprocess.check_output(["git", "-C", tmp, *args], text=True).strip()

            git("init", "-q")
            git("config", "user.name", "Test")
            git("config", "user.email", "test@example.com")
            git("commit", "--allow-empty", "-qm", "stable")
            base = git("rev-parse", "HEAD")
            git("commit", "--allow-empty", "-qm", "development")
            develop = git("rev-parse", "HEAD")
            git("checkout", "--detach", base)
            git("commit", "--allow-empty", "-qm", "hotfix")
            hotfix = git("rev-parse", "HEAD")
            with patch.dict(os.environ, {"GIT_DIR": str(Path(tmp) / ".git")}):
                self.assertTrue(branch_route.valid_hotfix(base, hotfix, develop))
                self.assertFalse(branch_route.valid_hotfix(base, develop, develop))
                self.assertFalse(branch_route.valid_hotfix(hotfix, develop, develop))
                self.assertFalse(branch_route.valid_hotfix(base, base, develop))
