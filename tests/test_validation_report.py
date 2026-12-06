"""Regressions for candidate identity and fail-closed validation reporting."""

import io
import json
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest
from pytest import MonkeyPatch

from scripts import dev
from scripts.validation_report import Report, candidate, compact_diagnostic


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


def test_full_keeps_independent_steps_after_blockers(
    tmp_path: Path, monkeypatch: MonkeyPatch
) -> None:
    identity = {"sha": "a" * 40, "dirty": False, "fingerprint": "b" * 64}
    monkeypatch.setattr("scripts.validation_report.candidate", lambda _: identity)
    monkeypatch.setattr(dev, "candidate", lambda _: identity)
    monkeypatch.setattr(dev, "ROOT", tmp_path)
    called: list[str] = []

    def execute(report: Report, step: str) -> None:
        called.append(step)
        if step == "lint":
            raise subprocess.CalledProcessError(
                1, ["ruff"], output="scripts/dev.py:20: format error\nTOKEN=hidden"
            )
        if step == "core-doctor":
            raise dev.Blocked("Core requires fcntl")
        if step == "coverage-python":
            pytest_dir = report.path / "python"
            pytest_dir.mkdir()
            (pytest_dir / "junit.xml").write_text(
                '<testsuite><testcase name="example"/></testsuite>', encoding="utf-8"
            )

    monkeypatch.setattr(dev, "execute", execute)
    steps = (
        "lint",
        "core-doctor",
        "coverage-python",
        "coverage-core",
        "coverage-report",
        "build",
        "package",
    )
    assert dev.validate("full", steps) == 1
    assert called == ["lint", "core-doctor", "coverage-python", "build", "package"]
    data_file = next((tmp_path / "test-results").glob("*/results.json"))
    data = json.loads(data_file.read_text(encoding="utf-8"))
    assert data["step_states"]["coverage-core"] == "blocked"
    assert data["step_states"]["coverage-report"] == "not_run"
    assert data["step_states"]["package"] == "passed"
    assert data["test_totals"]["passed"] == 1
    assert "blocked" not in data["test_totals"]
    errors = data_file.with_name("errors.md").read_text(encoding="utf-8")
    assert "scripts/dev.py:20" in errors
    assert "hidden" not in errors


def test_core_readiness_separates_platform_environment_and_runtime(
    tmp_path: Path, monkeypatch: MonkeyPatch
) -> None:
    python = tmp_path / "python"
    monkeypatch.setattr(sys, "platform", "win32")
    with pytest.raises(dev.Blocked, match="WSL2"):
        dev.core_ready(str(python))
    monkeypatch.setattr(sys, "platform", "linux")
    with pytest.raises(dev.Blocked, match="missing"):
        dev.core_ready(str(python))
    python.touch()

    def failed(*args: str) -> str:
        assert "import homeassistant.runner" in args[2]
        raise subprocess.CalledProcessError(1, args, output="ModuleNotFoundError: fcntl")

    monkeypatch.setattr(dev, "run", failed)
    with pytest.raises(dev.Blocked, match="ModuleNotFoundError: fcntl"):
        dev.core_ready(str(python))
    monkeypatch.setattr(dev, "run", lambda *args: "Core probe passed")
    assert dev.core_ready(str(python)) == "Core probe passed"


def test_pytest_startup_error_is_not_an_invented_test_failure(
    tmp_path: Path, monkeypatch: MonkeyPatch
) -> None:
    identity = {"sha": "a" * 40, "dirty": False, "fingerprint": "b" * 64}
    monkeypatch.setattr("scripts.validation_report.candidate", lambda _: identity)
    monkeypatch.setattr(dev, "candidate", lambda _: identity)
    monkeypatch.setattr(dev, "ROOT", tmp_path)

    def execute(report: Report, step: str) -> None:
        raise subprocess.CalledProcessError(3, ["pytest"], output="ModuleNotFoundError: fcntl")

    monkeypatch.setattr(dev, "execute", execute)
    assert dev.validate("core", ("core",)) == 1
    data_file = next((tmp_path / "test-results").glob("*/results.json"))
    data = json.loads(data_file.read_text(encoding="utf-8"))
    assert data["step_states"]["core"] == "infrastructure_error"
    assert data["test_totals"]["failed"] == 0
    assert data["suites"] == {}


def test_failed_build_prevents_stale_package_but_runs_independent_steps(
    tmp_path: Path, monkeypatch: MonkeyPatch
) -> None:
    identity = {"sha": "a" * 40, "dirty": False, "fingerprint": "b" * 64}
    monkeypatch.setattr("scripts.validation_report.candidate", lambda _: identity)
    monkeypatch.setattr(dev, "candidate", lambda _: identity)
    monkeypatch.setattr(dev, "ROOT", tmp_path)
    called: list[str] = []

    def execute(report: Report, step: str) -> None:
        called.append(step)
        if step == "build":
            raise subprocess.CalledProcessError(1, ["npm"], output="Build failed")

    monkeypatch.setattr(dev, "execute", execute)
    assert dev.validate("frontend-ci", ("build", "package", "lint")) == 1
    assert called == ["build", "lint"]
    data_file = next((tmp_path / "test-results").glob("*/results.json"))
    data = json.loads(data_file.read_text(encoding="utf-8"))
    assert data["step_states"]["package"] == "not_run"
    assert "build" in data["step_details"]["package"]


def test_python_setup_reuses_pins_and_repairs_incomplete_environments(
    tmp_path: Path, monkeypatch: MonkeyPatch
) -> None:
    monkeypatch.setattr(dev, "MIN_PYTHON", sys.version_info[:2] + (0,))
    python = tmp_path / "venv" / "bin" / "python"
    python.parent.mkdir(parents=True)
    python.touch()
    (python.parent.parent / "pyvenv.cfg").touch()
    monkeypatch.setattr(dev, "interpreter", lambda core: str(python))
    monkeypatch.setattr(dev, "python_dependencies", lambda core: ("development", ["ruff==1"], "a"))
    ready = True
    commands: list[tuple[str, ...]] = []

    def run(*args: str, live: bool = False) -> str:
        nonlocal ready
        commands.append(args)
        if args[1:4] == ("-m", "pip", "install"):
            ready = True
        return ""

    monkeypatch.setattr(dev, "run", run)
    monkeypatch.setattr(dev, "python_packages_ready", lambda python, pins: ready)
    dev.setup_python(False)
    dev.setup_python(False)
    assert all("install" not in args for args in commands)
    ready = False
    dev.setup_python(False)
    assert sum("install" in args for args in commands) == 1
    monkeypatch.setattr(dev, "python_dependencies", lambda core: ("development", ["ruff==2"], "b"))
    dev.setup_python(False)
    assert sum("install" in args for args in commands) == 2


def test_browser_preflight_never_installs_native_dependencies(monkeypatch: MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.setattr(shutil, "which", lambda name: name)
    calls: list[tuple[str, ...]] = []

    def npm(*args: str, live: bool = False) -> str:
        calls.append(args)
        raise subprocess.CalledProcessError(1, args, output="Missing system dependencies: libnspr4")

    monkeypatch.setattr(dev, "frontend_tool", npm)
    with pytest.raises(dev.Blocked, match="libnspr4"):
        dev.browser_ready(install_missing=True)
    assert calls == [("npx", "--no-install", "playwright", "install-deps", "--dry-run", "chromium")]


def test_browser_preflight_only_downloads_a_missing_browser(
    monkeypatch: MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(dev, "browser_system_ready", lambda: None)
    installs: list[tuple[str, ...]] = []
    detail = "Chromium could not start (browser exit 127)."

    def run(*args: str) -> str:
        if detail and not installs:
            raise subprocess.CalledProcessError(1, args, output=detail)
        return ""

    def npm(*args: str, live: bool = False) -> str:
        installs.append(args)
        return ""

    monkeypatch.setattr(dev, "run", run)
    monkeypatch.setattr(dev, "frontend_tool", npm)
    with pytest.raises(dev.Blocked, match="exit 127"):
        dev.browser_ready(install_missing=True)
    assert installs == []
    detail = "Chromium executable is missing."
    with pytest.raises(dev.Blocked, match="is missing"):
        dev.browser_ready()
    dev.browser_ready(install_missing=True)
    dev.browser_ready(install_missing=True)
    assert installs == [("npx", "--no-install", "playwright", "install", "chromium")]
    output = capsys.readouterr().out
    assert output.count("Installed Chromium and verified startup.") == 1
    assert output.count("Verified startup of existing Chromium; reusing it.") == 1


def test_browser_setup_and_collection_errors_are_not_functional_cases(
    tmp_path: Path, monkeypatch: MonkeyPatch
) -> None:
    identity = {"sha": "a" * 40, "dirty": False, "fingerprint": "b" * 64}
    monkeypatch.setattr("scripts.validation_report.candidate", lambda _: identity)
    report = Report(tmp_path, "full", ("synthetic", "core"))
    for suite, xml in (
        (
            "frontend",
            '<testcase name="browser_setup"><failure message="Chromium: libnspr4.so (exit 127)'
            '&#10;TOKEN=hidden"/></testcase>',
        ),
        (
            "core",
            '<testcase name="collection"><error message="collection failure"/></testcase>'
            '<testcase name="test_fixture"><error message="failed on setup"/></testcase>',
        ),
    ):
        directory = report.path / suite
        directory.mkdir()
        (directory / "junit.xml").write_text(f"<testsuite>{xml}</testsuite>", encoding="utf-8")
    report.write("failed")
    results = json.loads((report.path / "results.json").read_text(encoding="utf-8"))
    assert results["test_totals"]["failed"] == 0
    assert results["test_totals"]["errors"] == 1
    errors = (report.path / "errors.md").read_text(encoding="utf-8")
    assert "libnspr4.so (exit 127)" in errors
    assert "collection failure" in errors
    assert "hidden" not in errors


def test_npm_readiness_requires_package_graph_and_matching_lock(
    tmp_path: Path, monkeypatch: MonkeyPatch
) -> None:
    monkeypatch.setattr(dev, "FRONTEND", tmp_path)
    monkeypatch.setattr(dev, "run", lambda *args, **kwargs: "")
    monkeypatch.setattr(dev, "frontend_tool", lambda *args: "")
    project = {"devDependencies": {"example": "1.0.0"}}
    installed = tmp_path / "node_modules"
    module = installed / "example"
    module.mkdir(parents=True)
    metadata = {"version": "1.0.0", "integrity": "sha512-test"}
    (tmp_path / "package.json").write_text(json.dumps(project), encoding="utf-8")
    (tmp_path / "package-lock.json").write_text(
        json.dumps({"packages": {"": project, "node_modules/example": metadata}}),
        encoding="utf-8",
    )
    (installed / ".package-lock.json").write_text(
        json.dumps({"packages": {"node_modules/example": metadata}}), encoding="utf-8"
    )
    assert not dev.npm_ready()
    manifest = module / "package.json"
    manifest.write_text(json.dumps({"version": "1.0.0"}), encoding="utf-8")
    assert dev.npm_ready()
    manifest.write_text(json.dumps({"version": "2.0.0"}), encoding="utf-8")
    assert not dev.npm_ready()


def test_python_doctor_does_not_consult_frontend(tmp_path: Path, monkeypatch: MonkeyPatch) -> None:
    monkeypatch.setattr(
        "scripts.validation_report.candidate",
        lambda _: {"sha": "a" * 40, "dirty": False, "fingerprint": "b" * 64},
    )
    calls: list[tuple[str, ...]] = []

    def run(*args: str) -> str:
        calls.append(args[1:])
        return "Python 3.14.4" if args[-1] == "--version" else ""

    monkeypatch.setattr(dev, "run", run)
    report = Report(tmp_path, "doctor", ("doctor",))
    dev.execute(report, "doctor")
    assert calls == [("--version",), ("-m", "pip", "check")]
    assert report.versions["doctor Python"] == "3.14.4"


@pytest.mark.parametrize(
    ("active", "foreign"),
    [
        ("linux-x64-gnu", "linux-x64-musl"),
        ("linux-x64-musl", "linux-x64-gnu"),
        ("win32-x64-msvc", "darwin-x64"),
        ("darwin-x64", "win32-x64-msvc"),
    ],
)
def test_npm_readiness_uses_native_loader_for_platform_and_libc(
    tmp_path: Path, monkeypatch: MonkeyPatch, active: str, foreign: str
) -> None:
    real_lock = json.loads((dev.FRONTEND / "package-lock.json").read_text(encoding="utf-8"))
    project = {"devDependencies": {"vite": "8.3.8"}}
    required = "node_modules/vite"
    active_binding = f"node_modules/@rolldown/binding-{active}"
    foreign_binding = f"node_modules/@rolldown/binding-{foreign}"
    entries = {
        name: real_lock["packages"][name] for name in (required, active_binding, foreign_binding)
    }
    monkeypatch.setattr(dev, "FRONTEND", tmp_path)
    (tmp_path / "package.json").write_text(json.dumps(project), encoding="utf-8")
    (tmp_path / "package-lock.json").write_text(
        json.dumps({"packages": {"": project, **entries}}), encoding="utf-8"
    )
    installed = tmp_path / "node_modules/.package-lock.json"

    def record(*names: str) -> None:
        for name in entries.keys() - set(names):
            (tmp_path / name / "package.json").unlink(missing_ok=True)
        for name in names:
            folder = tmp_path / name
            folder.mkdir(parents=True, exist_ok=True)
            (folder / "package.json").write_text(
                json.dumps({"version": entries[name]["version"]}), encoding="utf-8"
            )
        installed.write_text(
            json.dumps({"packages": {name: entries[name] for name in names}}), encoding="utf-8"
        )

    graph_valid = True

    def npm(*args: str) -> str:
        assert args == ("npm", "ls", "--all", "--offline")
        if not graph_valid:
            raise subprocess.CalledProcessError(1, args)
        return ""

    def probe(*args: str, cwd: Path) -> str:
        assert cwd == tmp_path
        assert "rolldown" in args[-1] and "lightningcss" in args[-1]
        if not (tmp_path / active_binding / "package.json").is_file():
            raise subprocess.CalledProcessError(1, args)
        return ""

    monkeypatch.setattr(dev, "frontend_tool", npm)
    monkeypatch.setattr(dev, "run", probe)
    record(required, foreign_binding)
    assert not dev.npm_ready()
    record(required, active_binding, foreign_binding)
    assert dev.npm_ready()
    record(required, active_binding)
    assert dev.npm_ready()
    graph_valid = False
    assert not dev.npm_ready()
    graph_valid = True
    record(active_binding)
    assert not dev.npm_ready()
    record(required, active_binding)
    edited = json.loads(installed.read_text(encoding="utf-8"))
    edited["packages"][active_binding]["integrity"] = "sha512-other"
    installed.write_text(json.dumps(edited), encoding="utf-8")
    assert not dev.npm_ready()


def test_frontend_setup_repairs_once_then_reuses(monkeypatch: MonkeyPatch) -> None:
    commands: list[tuple[str, ...]] = []
    monkeypatch.setattr(dev, "frontend_runtime", lambda: "v24.22.3")
    monkeypatch.setattr(dev, "npm_ready", lambda: bool(commands))
    monkeypatch.setattr(dev, "browser_ready", lambda *, install_missing: None)

    def npm(*args: str, live: bool) -> str:
        assert live
        commands.append(args)
        return ""

    monkeypatch.setattr(dev, "frontend_tool", npm)
    dev.setup_frontend()
    dev.setup_frontend()
    assert commands == [("npm", "ci", "--no-audit", "--no-fund")]


def test_python_setup_completes_missing_venv_config_once(
    tmp_path: Path, monkeypatch: MonkeyPatch
) -> None:
    monkeypatch.setattr(dev, "MIN_PYTHON", sys.version_info[:2] + (0,))
    python = tmp_path / "venv/bin/python"
    python.parent.mkdir(parents=True)
    python.touch()
    config = python.parent.parent / "pyvenv.cfg"
    monkeypatch.setattr(dev, "interpreter", lambda core: str(python))
    monkeypatch.setattr(dev, "python_dependencies", lambda core: ("development", [], "a"))
    monkeypatch.setattr(dev, "python_packages_ready", lambda python, pins: True)
    commands: list[tuple[str, ...]] = []

    def run(*args: str, live: bool = False) -> str:
        if args[1:3] == ("-m", "venv"):
            assert live and "--clear" not in args
            commands.append(args)
            config.touch()
        return ""

    monkeypatch.setattr(dev, "run", run)
    dev.setup_python(False)
    dev.setup_python(False)
    assert len(commands) == 1


def test_compact_diagnostic_prioritizes_locations_and_reports_omissions(tmp_path: Path) -> None:
    paths = ("scripts/dev.py", "scripts/validation_report.py", "tests/test_validation_report.py")
    output = "\n".join(
        line
        for index, path in enumerate(paths)
        for line in [
            f"   --> {tmp_path.as_posix()}/{path}:12:8",
            *(f"  {number} | source fragment from file {index}" for number in range(50)),
        ]
    )
    output += "\nTOKEN=hidden\nscripts/dev.py:20: error: incompatible types [assignment]"
    report = compact_diagnostic(output, tmp_path)
    assert all(f"./{path}:12:8" in report for path in paths)
    assert "incompatible types [assignment]" in report
    assert "lines omitted" in report
    assert "hidden" not in report
    assert len(report.splitlines()) == 20
    assert str(tmp_path) not in report
