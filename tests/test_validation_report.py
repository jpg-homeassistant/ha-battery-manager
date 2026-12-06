"""Regressions for candidate identity and fail-closed validation reporting."""

import json
import subprocess
from pathlib import Path

from pytest import MonkeyPatch

from scripts import dev
from scripts.validation_report import Report, candidate


def test_candidate_separates_local_changes_and_ignores_generated_reports(tmp_path: Path) -> None:
    def git(*args: str) -> None:
        subprocess.run(["git", *args], cwd=tmp_path, check=True, capture_output=True)

    git("init")
    (tmp_path / ".gitignore").write_text("/test-results/\n", encoding="utf-8")
    (tmp_path / "scripts").mkdir()
    source = tmp_path / "scripts" / "entry.py"
    source.write_text("pass\n", encoding="utf-8")
    git("add", ".")
    git(
        "-c",
        "user.name=Fixture",
        "-c",
        "user.email=fixture@example.invalid",
        "-c",
        "commit.gpgsign=false",
        "commit",
        "-m",
        "fixture",
    )
    before = candidate(tmp_path)
    assert not before["dirty"]
    report = Report(tmp_path, "test", ("test",))
    second = Report(tmp_path, "lint", ("lint",))
    assert report.path != second.path
    assert candidate(tmp_path) == before
    source.write_text("value = 1\n", encoding="utf-8")
    assert candidate(tmp_path)["fingerprint"] != before["fingerprint"]
    (tmp_path / "scripts/new.py").write_text("pass\n", encoding="utf-8")
    assert candidate(tmp_path)["dirty"]
    assert json.loads((report.path / "results.json").read_text())["status"] == "incomplete"


def test_execution_failure_or_changed_candidate_cannot_pass(
    monkeypatch: MonkeyPatch, tmp_path: Path
) -> None:
    def identity(root: Path) -> dict[str, object]:
        return {"sha": "a" * 40, "dirty": False, "fingerprint": str((root / "edit").exists())}

    def execute(report: Report, step: str) -> None:
        if step == "fail":
            raise subprocess.CalledProcessError(1, ["test"])
        (report.root / "edit").touch()

    monkeypatch.setattr("scripts.validation_report.candidate", identity)
    monkeypatch.setattr(dev, "candidate", identity)
    monkeypatch.setattr(dev, "ROOT", tmp_path)
    monkeypatch.setattr(dev, "execute", execute)
    assert dev.validate("test", ("fail",)) == 1
    assert dev.validate("test", ("edit",)) == 1
    statuses = {
        json.loads(path.read_text())["status"]
        for path in (tmp_path / "test-results").glob("*/results.json")
    }
    assert statuses == {"failed", "stale"}
