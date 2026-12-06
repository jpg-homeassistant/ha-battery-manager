"""Regressions for candidate identity and fail-closed validation reporting."""

import io
import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest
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


def test_synthetic_requires_exact_completed_scope(tmp_path: Path, monkeypatch: MonkeyPatch) -> None:
    identity = {"sha": "a" * 40, "dirty": False, "fingerprint": "b" * 64}
    monkeypatch.setattr("scripts.validation_report.candidate", lambda _: identity)
    manifest = Path(__file__).resolve().parents[1] / "frontend/tests/fixtures.json"
    target = tmp_path / "frontend/tests/fixtures.json"
    target.parent.mkdir(parents=True)
    target.write_bytes(manifest.read_bytes())
    expected = json.loads(target.read_text(encoding="utf-8"))
    report = Report(tmp_path, "synthetic", ("synthetic",))
    junit = report.path / "frontend/junit.xml"
    junit.parent.mkdir()

    def write(names: list[str], *, assertions: bool = True, outcome: str = "") -> None:
        suite = ET.Element("testsuite")
        for name in names:
            test = ET.SubElement(suite, "testcase", classname="synthetic", name=name)
            if assertions:
                test.set("assertions", str(expected[name]))
            if outcome:
                ET.SubElement(test, outcome)
        ET.ElementTree(suite).write(junit)

    names = list(expected)
    for subset in ([], names[:-1], [*names[:-1], names[0]]):
        write(subset)
        with pytest.raises(ValueError):
            report.verify_step("synthetic")
    write(names, assertions=False)
    with pytest.raises(ValueError):
        report.verify_step("synthetic")
    for outcome in ("failure", "error", "skipped"):
        write(names, outcome=outcome)
        with pytest.raises(ValueError):
            report.verify_step("synthetic")
    write(names)
    report.verify_step("synthetic")

    write(names)
    suite = ET.parse(junit)
    grouping = suite.find("testcase[@name='grouping.html']")
    assert grouping is not None
    failure = ET.SubElement(grouping, "failure", message="Error: DBM_EXPECTED_NEGATIVE_ASSERTION")
    suite.write(junit, encoding="utf-8")
    report.verify_step("synthetic", negative=True)
    with pytest.raises(ValueError):
        report.verify_step("synthetic")

    failure.set("message", 'Error: Óptica <x> & "msg"\nsegunda')
    suite.write(junit, encoding="utf-8")
    with pytest.raises(ValueError, match="exactly the expected"):
        report.verify_step("synthetic", negative=True)
    report.write("failed")
    errors = (report.path / "errors.md").read_text(encoding="utf-8")
    assert 'Error: Óptica <x> & "msg"' in errors
    assert "Malformed JUnit" not in errors

    junit.write_bytes(b"<testsuite>\x1b</testsuite>")
    with pytest.raises(ValueError, match="readable JUnit"):
        report.verify_step("synthetic", negative=True)
    report.write("failed")
    assert "Malformed JUnit" in (report.path / "errors.md").read_text(encoding="utf-8")


def test_report_presentation_on_ascii_redirects(tmp_path: Path, monkeypatch: MonkeyPatch) -> None:
    root = tmp_path / "validación 測試"
    root.mkdir()
    identity = {"sha": "a" * 40, "dirty": False, "fingerprint": "b" * 64}
    monkeypatch.setattr("scripts.validation_report.candidate", lambda _: identity)
    monkeypatch.setattr(dev, "candidate", lambda _: identity)
    monkeypatch.setattr(dev, "ROOT", root)
    monkeypatch.setattr(dev, "execute", lambda report, step: None)
    with (
        io.TextIOWrapper(io.BytesIO(), encoding="ascii", write_through=True) as stdout,
        io.TextIOWrapper(io.BytesIO(), encoding="ascii", write_through=True) as stderr,
        monkeypatch.context() as redirect,
    ):
        redirect.setattr(sys, "stdout", stdout)
        redirect.setattr(sys, "stderr", stderr)
        # A directory cannot be opened for appending the optional summary.
        assert dev.validate("lint", ("lint",), summary_file=root) == 0
        stdout.seek(0)
        stderr.seek(0)
        location = stdout.read().strip().removeprefix("Evidence: ")
        assert location.startswith("test-results/") and location.endswith("/summary.md")
        assert "Status: **passed**" in (root / location).read_text(encoding="utf-8")
        diagnostic = stderr.read()
        assert "Could not copy the report summary" in diagnostic
        assert r"validaci\xf3n" in diagnostic
