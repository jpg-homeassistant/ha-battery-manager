"""Prepare development environments or run shared, non-installing validation."""

import argparse
import gzip
import json
import os
import platform
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if __package__ in (None, ""):
    sys.path.insert(0, str(ROOT))

from scripts.validation_report import Report, candidate, write_json  # noqa: E402

FRONTEND = ROOT / "frontend"
INTEGRATION = "custom_components/device_battery_manager"
MIN_PYTHON = (3, 14, 2)
BUNDLE_LIMIT = 65_000
CORE_WARNINGS = (
    "ignore:Inheritance class HomeAssistantApplication from web.Application "
    "is discouraged:DeprecationWarning",
    "ignore:Setting custom ClientSession.close attribute is discouraged:"
    "DeprecationWarning:homeassistant.helpers.aiohttp_client",
    "ignore:'asyncio.iscoroutinefunction' is deprecated and slated for removal in Python 3.16:"
    "DeprecationWarning:backoff._decorator",
    "ignore:'asyncio.iscoroutinefunction' is deprecated and slated for removal in Python 3.16:"
    "DeprecationWarning:backoff._async",
)
GROUPS = {
    "self-test": ("junit-serialization", "negative-control"),
    "check": ("doctor", "lint", "typing", "test"),
    "ci": ("doctor", "lint", "typing", "test"),
    "core-ci": ("core-doctor", "core-typing", "core"),
    "frontend-ci": ("build", "package", "synthetic"),
    "coverage": ("coverage-python", "coverage-core", "coverage-report"),
    "full": (
        "doctor",
        "lint",
        "typing",
        "core-doctor",
        "core-typing",
        "coverage-python",
        "coverage-core",
        "coverage-report",
        "build",
        "package",
        "synthetic",
    ),
}


def interpreter(core: bool = False) -> str:
    location = ROOT / (".venv-ha" if core else ".venv")
    return str(location / ("Scripts/python.exe" if os.name == "nt" else "bin/python"))


def run(*args: str, cwd: Path = ROOT, env: dict[str, str] | None = None) -> None:
    subprocess.run(args, cwd=cwd, env=env, check=True)


def frontend_tool(name: str, *args: str) -> None:
    executable = shutil.which(f"{name}.cmd" if os.name == "nt" else name)
    if executable is None:
        raise FileNotFoundError("Install the Node.js version declared in frontend/package.json.")
    run(executable, *args, cwd=FRONTEND)


def setup_python(core: bool) -> None:
    if sys.version_info[:2] != MIN_PYTHON[:2] or sys.version_info[:3] < MIN_PYTHON:
        raise SystemExit("Use Python 3.14.2 or newer in the 3.14 series.")
    python = interpreter(core)
    run(sys.executable, "-m", "venv", str(Path(python).parent.parent))
    requirements = "home-assistant-test" if core else "development"
    run(python, "-m", "pip", "install", "-r", f"requirements/{requirements}.txt")


def pytest_suite(report: Report, step: str, core: bool, coverage: bool) -> None:
    directory = report.path / ("core" if core else "python")
    directory.mkdir(exist_ok=True)
    flags = []
    if core:
        flags = [
            "-p",
            "no:respx",
            "-o",
            "asyncio_mode=auto",
            "-o",
            "asyncio_default_fixture_loop_scope=function",
        ]
        for warning in CORE_WARNINGS:
            flags.extend(("-W", warning))
        flags.append("ha_tests")
    command = [interpreter(core), "-m", "pytest", *flags, f"--junitxml={directory / 'junit.xml'}"]
    env = None
    if coverage:
        command.extend(("--cov=scripts", f"--cov={INTEGRATION}", "--cov-branch", "--cov-report="))
        env = {**os.environ, "COVERAGE_FILE": str(report.path / f".coverage.{step}")}
    run(*command, env=env)


def coverage_report(report: Report) -> None:
    files = [report.path / f".coverage.{step}" for step in ("coverage-python", "coverage-core")]
    if not all(path.is_file() for path in files):
        raise ValueError("Both suites must produce coverage data for this run.")
    env = {**os.environ, "COVERAGE_FILE": str(report.path / ".coverage")}
    run(
        interpreter(),
        "-m",
        "coverage",
        "combine",
        "--keep",
        *(str(path) for path in files),
        env=env,
    )
    output = report.path / "coverage.json"
    run(interpreter(), "-m", "coverage", "json", "-o", str(output), env=env)
    data = json.loads(output.read_text(encoding="utf-8"))
    categories: dict[str, list[int]] = {}
    modules = {}
    for path, file in data["files"].items():
        path = path.replace("\\", "/")
        summary = file["summary"]
        counts = [
            summary[key]
            for key in ("covered_lines", "num_statements", "covered_branches", "num_branches")
        ]
        category = "integration" if path.startswith(INTEGRATION + "/") else "scripts"
        totals = categories.setdefault(category, [0, 0, 0, 0])
        for index, value in enumerate(counts):
            totals[index] += value
        if category == "integration":
            modules[path] = counts
    flow = modules.get(f"{INTEGRATION}/config_flow.py")
    if not flow or not categories.get("scripts"):
        raise ValueError("Coverage is missing ConfigFlow or development scripts.")
    write_json(
        report.path / "coverage-summary.json",
        {
            "columns": ["covered_lines", "lines", "covered_branches", "branches"],
            "categories": categories,
            "config_flow": flow,
            "integration_modules": modules,
            "below_module_target": [
                name for name, counts in modules.items() if counts[0] * 100 <= counts[1] * 95
            ],
        },
    )


def verify_package(report: Report) -> None:
    base = ROOT / INTEGRATION
    dist = FRONTEND / "dist"
    www = base / "www"
    for filename in ("panel.js", "panel-licenses.md"):
        if (dist / filename).read_bytes() != (www / filename).read_bytes():
            raise ValueError(f"Built {filename} differs from the distributed file.")
    bundle = (dist / "panel.js").read_bytes()
    compressed = len(gzip.compress(bundle, mtime=0))
    print(f"Bundle raw {len(bundle)} B; gzip {compressed} B")
    if len(bundle) > BUNDLE_LIMIT:
        raise ValueError(f"Bundle exceeds {BUNDLE_LIMIT} raw bytes.")
    directory = report.path / "frontend"
    directory.mkdir(exist_ok=True)
    write_json(
        directory / "bundle.json",
        {"raw": len(bundle), "gzip": compressed, "limit": BUNDLE_LIMIT},
    )
    package = directory / "device-battery-manager.zip"
    tracked = subprocess.check_output(
        ("git", "ls-files", "-z", "--", INTEGRATION), cwd=ROOT
    ).decode().split("\0")
    with zipfile.ZipFile(package, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in ("LICENSE", *(entry for entry in tracked if entry)):
            parts = Path(path).parts
            if (ROOT / path).is_symlink() or any(
                part.startswith(".") or part in {"node_modules", "test-results", "__pycache__"}
                for part in parts
            ) or path.endswith(".storage-state.json"):
                raise ValueError("Local-only or linked file in package inputs.")
            archive.write(ROOT / path, path)
    required = [
        ROOT / "LICENSE",
        www / "panel.js",
        www / "panel-licenses.md",
        www / "mdi-license.md",
        www / "locales/en.json",
        www / "locales/es.json",
        *sorted((www / "locales").glob("*.json")),
        *(
            base / "catalog_data" / name
            for name in ("library.json", "schema.json", "LICENSE", "provenance.json")
        ),
    ]
    with zipfile.ZipFile(package) as archive:
        if archive.testzip() is not None:
            raise ValueError("Distribution damaged.")
        for path in required:
            if archive.read(path.relative_to(ROOT).as_posix()) != path.read_bytes():
                raise ValueError(f"Distribution resource mismatch: {path.name}")


def execute(report: Report, step: str) -> None:
    python = interpreter(step.startswith("core"))
    match step:
        case "doctor" | "core-doctor":
            print(f"Host Python: {platform.python_version()}")
            run(python, "--version")
            run(python, "-m", "pip", "check")
        case "lint":
            run(python, "-m", "ruff", "check", ".")
            run(python, "-m", "ruff", "format", "--check", ".")
        case "typing":
            run(python, "-m", "mypy", "scripts", "tests")
        case "core-typing":
            run(python, "-m", "mypy", "custom_components", "ha_tests")
        case "test" | "core" | "coverage-python" | "coverage-core":
            pytest_suite(report, step, step.endswith("core"), step.startswith("coverage"))
        case "coverage-report":
            coverage_report(report)
        case "build":
            frontend_tool("npm", "run", "check")
            frontend_tool("npm", "run", "build")
        case "package":
            verify_package(report)
        case "junit-serialization":
            run("node", "--test", str(FRONTEND / "tests" / "junit.test.mjs"))
        case "synthetic" | "e2e" | "negative-control":
            mode = "synthetic" if step == "negative-control" else step
            directory = report.path / ("e2e" if mode == "e2e" else "frontend")
            directory.mkdir(exist_ok=True)
            command = ("node", str(FRONTEND / "tests" / "browser.mjs"), mode, str(directory))
            if step == "negative-control":
                try:
                    run(*command, "--negative-control")
                except subprocess.CalledProcessError as error:
                    if error.returncode != 1:
                        raise
                    report.verify_step("synthetic", negative=True)
                else:
                    raise ValueError("The negative control unexpectedly exited successfully.")
            else:
                run(*command)
        case _:
            raise ValueError(f"Unknown validation: {step}")


def diagnostic(message: str) -> None:
    try:
        print(message, file=sys.stderr)
    except UnicodeEncodeError:
        escaped = message.encode("ascii", errors="backslashreplace").decode("ascii")
        print(escaped, file=sys.stderr)


def validate(command: str, steps: tuple[str, ...], summary_file: Path | None = None) -> int:
    report = Report(ROOT, command, steps)
    result = 0
    for step in steps:
        if step in {"coverage-report", "package"} and result:
            continue
        try:
            execute(report, step)
            report.verify_step(step)
        except subprocess.CalledProcessError as error:
            report.steps[step] = error.returncode
            result = 1
        except (OSError, ValueError, KeyError) as error:
            diagnostic(f"{step}: {error}")
            report.steps[step] = 2
            report.blocked.append(step)
            result = 1
        else:
            report.steps[step] = 0
        report.write("incomplete")
    changed = report.identity != candidate(ROOT)
    complete = not result and not changed and set(report.steps) == set(steps)
    report.write("passed" if complete else "stale" if changed else "failed")
    summary = report.path / "summary.md"
    if summary_file is not None:
        try:
            with summary_file.open("a", encoding="utf-8") as destination:
                destination.write(summary.read_text(encoding="utf-8"))
        except OSError as error:
            diagnostic(f"Could not copy the report summary: {error}")
    print(f"Evidence: {summary.relative_to(ROOT).as_posix()}")
    return 0 if complete else 1


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command",
        choices=[
            "setup",
            "setup-core",
            "setup-all",
            "format",
            "doctor",
            "lint",
            "typing",
            "test",
            "core",
            "build",
            "package",
            "synthetic",
            "e2e",
            *GROUPS,
        ],
    )
    parser.add_argument("--append-summary", type=Path)
    args = parser.parse_args()
    command = args.command
    if command == "setup-all":
        setup_python(False)
        setup_python(True)
        frontend_tool("npm", "ci", "--no-audit", "--no-fund")
        frontend_tool("npx", "--no-install", "playwright", "install", "chromium")
    elif command in {"setup", "setup-core"}:
        setup_python(command == "setup-core")
    elif command == "format":
        run(interpreter(), "-m", "ruff", "format", ".")
    else:
        raise SystemExit(validate(command, GROUPS.get(command, (command,)), args.append_summary))


if __name__ == "__main__":
    main()
