"""Prepare development environments or run shared, non-installing validation."""

import argparse
import gzip
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if __package__ in (None, ""):
    sys.path.insert(0, str(ROOT))

from scripts.validation_report import (  # noqa: E402
    SUITES,
    Report,
    candidate,
    compact_diagnostic,
    write_json,
)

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

PREREQUISITES = {
    "core-typing": ("core-doctor",),
    "core": ("core-doctor",),
    "coverage-core": ("core-doctor",),
    "coverage-report": ("coverage-python", "coverage-core"),
    "package": ("build",),
}


class Blocked(ValueError):
    """A missing prerequisite prevented execution."""


class Failed(ValueError):
    """A check ran and rejected an observed result."""


CORE_PROBE = """
from importlib.metadata import version
import sys
pins = dict(item.split("==") for item in sys.argv[1:])
for package, expected in pins.items():
    installed = version(package)
    if installed != expected:
        raise SystemExit(f"{package}: expected {expected}, found {installed}")
import fcntl
import homeassistant.runner
import pytest_homeassistant
print("Core " + pins["homeassistant"] + " / fixture " + pins["pytest-homeassistant"])
"""


def require_core_platform() -> None:
    if sys.platform == "win32":
        raise Blocked("Core requires fcntl; use native Linux or Ubuntu on WSL2.")


def core_ready(python: str) -> str:
    require_core_platform()
    if not Path(python).is_file():
        raise Blocked("Core environment is missing; run setup-core on a compatible platform.")
    pins = [
        line
        for line in (ROOT / "requirements/home-assistant-test.txt")
        .read_text(encoding="utf-8")
        .splitlines()
        if line.startswith(("homeassistant==", "pytest-homeassistant=="))
    ]
    try:
        details = run(python, "-c", CORE_PROBE, *pins).splitlines()
        if details:
            return details[-1]
        raise Blocked("Core runtime probe produced no version evidence.")
    except (OSError, subprocess.CalledProcessError) as error:
        detail = error.output if isinstance(error, subprocess.CalledProcessError) else str(error)
        raise Blocked(
            f"Core environment cannot load its pinned runtime and fixtures. {detail}"
        ) from error


def interpreter(core: bool = False) -> str:
    location = ROOT / (".venv-ha" if core else ".venv")
    return str(location / ("Scripts/python.exe" if os.name == "nt" else "bin/python"))


def run(*args: str, cwd: Path = ROOT, env: dict[str, str] | None = None, live: bool = False) -> str:
    if live:
        subprocess.run(args, cwd=cwd, env=env, check=True)
        return ""
    with tempfile.TemporaryFile() as output:
        process = subprocess.run(args, cwd=cwd, env=env, stdout=output, stderr=subprocess.STDOUT)
        size = output.tell()
        output.seek(0)
        if size <= 16_384:
            captured = output.read()
        else:
            head = output.read(8192)
            output.seek(size - 8192)
            captured = head + b"\n[Diagnostic bytes omitted]\n" + output.read()
        detail = compact_diagnostic(captured.decode("utf-8", errors="replace"), ROOT)
    if process.returncode:
        raise subprocess.CalledProcessError(process.returncode, args, output=detail)
    return detail


def frontend_tool(name: str, *args: str, live: bool = False) -> str:
    executable = shutil.which(f"{name}.cmd" if os.name == "nt" else name)
    if executable is None:
        raise FileNotFoundError("Install the Node.js version declared in frontend/package.json.")
    return run(executable, *args, cwd=FRONTEND, live=live)


def python_dependencies(core: bool) -> tuple[str, list[str], str]:
    name = "home-assistant-test" if core else "development"
    files = [ROOT / "requirements/development.txt"]
    if core:
        files.append(ROOT / f"requirements/{name}.txt")
    data = b"\0".join(path.read_bytes() for path in files)
    pins = [
        line
        for line in data.decode("utf-8").replace("\0", "\n").splitlines()
        if "==" in line and not line.startswith(("#", "-"))
    ]
    return name, pins, hashlib.sha256(data).hexdigest()


def python_packages_ready(python: str, pins: list[str]) -> bool:
    probe = (
        "from importlib.metadata import version; import sys; "
        "sys.exit(any(version(name) != expected "
        "for name, expected in (pin.split('==', 1) for pin in sys.argv[1:])))"
    )
    try:
        run(python, "-c", probe, *pins)
        run(python, "-m", "pip", "check")
    except subprocess.CalledProcessError:
        return False
    return True


def setup_python(core: bool) -> None:
    if core:
        require_core_platform()
    if sys.version_info[:2] != MIN_PYTHON[:2] or sys.version_info[:3] < MIN_PYTHON:
        raise Blocked("Use Python 3.14.2 or newer in the 3.14 series.")
    python = interpreter(core)
    environment = Path(python).parent.parent
    launcher = Path(python)
    config = environment / "pyvenv.cfg"
    if not launcher.is_file() or not config.is_file():
        other_launcher = environment / ("bin/python" if os.name == "nt" else "Scripts/python.exe")
        if other_launcher.exists() or (launcher.is_symlink() and not launcher.exists()):
            raise Blocked(
                f"Incompatible Python environment: {environment.name}. Move it aside first."
            )
        # venv can complete a partial directory without removing its contents.
        run(sys.executable, "-m", "venv", str(environment), live=True)
    probe = (
        "import os, sys; minimum = tuple(map(int, sys.argv[3:])); "
        "sys.exit(sys.platform != sys.argv[1] or sys.version_info[:2] != minimum[:2] "
        "or sys.version_info[:3] < minimum or not os.path.samefile(sys.prefix, sys.argv[2]))"
    )
    try:
        run(python, "-c", probe, sys.platform, str(environment), *map(str, MIN_PYTHON))
    except (OSError, subprocess.CalledProcessError) as error:
        raise Blocked(
            f"Incompatible Python environment: {environment.name}. Move it aside first."
        ) from error
    try:
        run(python, "-m", "pip", "--version")
    except subprocess.CalledProcessError:
        run(python, "-m", "ensurepip", "--upgrade", live=True)
    name, pins, fingerprint = python_dependencies(core)
    stamp = environment / ".dbm-requirements"
    current = stamp.read_text(encoding="utf-8").strip() if stamp.is_file() else ""
    needs_requirements = current != fingerprint and (bool(current) or core)
    if not python_packages_ready(python, pins) or needs_requirements:
        print(f"Checking and completing pinned dependencies in {environment.name}.")
        run(python, "-m", "pip", "install", "-r", f"requirements/{name}.txt", live=True)
        if not python_packages_ready(python, pins):
            raise Blocked(f"Pinned dependency verification failed in {environment.name}.")
    else:
        print(f"Reusing {environment.name}.")
    if core:
        core_ready(python)
    if current != fingerprint:
        stamp.write_text(fingerprint + "\n", encoding="utf-8")


def frontend_runtime() -> str:
    engines = json.loads((FRONTEND / "package.json").read_text(encoding="utf-8"))["engines"]
    version = run("node", "--version")
    native = {"win32": "win32", "darwin": "darwin", "linux": "linux"}.get(sys.platform)
    if version != f"v{engines['node']}" or run("node", "-p", "process.platform") != native:
        raise Blocked(f"Use native Node.js {engines['node']} for this platform.")
    return version


def npm_ready() -> bool:
    try:
        lock = json.loads((FRONTEND / "package-lock.json").read_text(encoding="utf-8"))
        installed = json.loads(
            (FRONTEND / "node_modules/.package-lock.json").read_text(encoding="utf-8")
        )["packages"]
        packages = lock["packages"]
        project = json.loads((FRONTEND / "package.json").read_text(encoding="utf-8"))
        if any(
            project.get(key) != packages[""].get(key) for key in ("dependencies", "devDependencies")
        ):
            return False
        for path, entry in packages.items():
            if not path:
                continue
            if path not in installed:
                if entry.get("optional"):
                    continue
                return False
            metadata = json.loads((FRONTEND / path / "package.json").read_text(encoding="utf-8"))
            if metadata["version"] != entry["version"] or any(
                installed[path].get(key) != entry.get(key)
                for key in ("version", "resolved", "integrity")
            ):
                return False
        if installed.keys() - (packages.keys() - {""}):
            return False
        frontend_tool("npm", "ls", "--all", "--offline")
        # npm allows absent optional packages. Let Vite's native dependencies
        # select and load their working bindings (including libc) themselves.
        run(
            "node",
            "--input-type=module",
            "-e",
            "import { createRequire } from 'node:module';"
            "import { pathToFileURL } from 'node:url';"
            "const fromVite = createRequire("
            "import.meta.resolve('vite/package.json'));"
            "await import(pathToFileURL(fromVite.resolve('rolldown')).href);"
            "fromVite('lightningcss');",
            cwd=FRONTEND,
        )
    except OSError, ValueError, KeyError, subprocess.CalledProcessError:
        return False
    return True


def browser_system_ready() -> None:
    if sys.platform != "linux" or shutil.which("apt-get") is None:
        return
    try:
        frontend_tool("npx", "--no-install", "playwright", "install-deps", "--dry-run", "chromium")
    except subprocess.CalledProcessError as error:
        detail = error.output or "Playwright did not confirm the native dependencies."
        recovery = (
            "From frontend, run npx --no-install playwright install-deps --dry-run chromium. "
            "Install native libraries separately only if needed."
        )
        raise Blocked(f"{detail}\n{recovery}") from error


def browser_ready(*, install_missing: bool = False) -> None:
    browser_system_ready()
    command = ("node", str(FRONTEND / "tests/browser-readiness.mjs"), "--probe")
    try:
        run(*command)
    except subprocess.CalledProcessError as error:
        detail = error.output or "Chromium readiness probe failed."
        if install_missing and detail.startswith("Chromium executable is missing."):
            frontend_tool("npx", "--no-install", "playwright", "install", "chromium", live=True)
            run(*command)
            print("Installed Chromium and verified startup.")
        else:
            raise Blocked(detail) from error
    else:
        print("Verified startup of existing Chromium; reusing it.")


def setup_frontend() -> None:
    frontend_runtime()
    if not npm_ready():
        print("npm installation could not be verified; running npm ci.")
        frontend_tool("npm", "ci", "--no-audit", "--no-fund", live=True)
        if not npm_ready():
            raise Blocked("Installed npm packages could not be verified against the lockfile.")
    else:
        print("Reusing locked npm packages.")
    browser_ready(install_missing=True)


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
    styles = sorted(path.relative_to(dist) for path in (dist / "styles").glob("panel-*.css"))
    packaged_styles = sorted(path.relative_to(www) for path in (www / "styles").glob("panel-*.css"))
    if len(styles) != 1 or styles != packaged_styles:
        raise Failed("Build and distribution must carry the same single versioned stylesheet.")
    stylesheet = styles[0]
    for filename in ("panel.js", stylesheet, "panel-licenses.md"):
        if (dist / filename).read_bytes() != (www / filename).read_bytes():
            raise Failed(f"Built {filename} differs from the distributed file.")
    bundle = (dist / "panel.js").read_bytes()
    if stylesheet.as_posix().encode() not in bundle:
        raise Failed("Built JavaScript does not reference the packaged stylesheet.")
    compressed = len(gzip.compress(bundle, mtime=0))
    print(f"Bundle raw {len(bundle)} B; gzip {compressed} B")
    if len(bundle) > BUNDLE_LIMIT:
        raise Failed(f"Bundle exceeds {BUNDLE_LIMIT} raw bytes.")
    directory = report.path / "frontend"
    directory.mkdir(exist_ok=True)
    write_json(
        directory / "bundle.json",
        {"raw": len(bundle), "gzip": compressed, "limit": BUNDLE_LIMIT},
    )
    package = directory / "device-battery-manager.zip"
    tracked = (
        subprocess.check_output(("git", "ls-files", "-z", "--", INTEGRATION), cwd=ROOT)
        .decode()
        .split("\0")
    )
    with zipfile.ZipFile(package, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in ("LICENSE", *(entry for entry in tracked if entry)):
            parts = Path(path).parts
            if (
                (ROOT / path).is_symlink()
                or any(
                    part.startswith(".") or part in {"node_modules", "test-results", "__pycache__"}
                    for part in parts
                )
                or path.endswith(".storage-state.json")
            ):
                raise Failed("Local-only or linked file in package inputs.")
            archive.write(ROOT / path, path)
    required = [
        ROOT / "LICENSE",
        www / "panel.js",
        www / stylesheet,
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
            raise Failed("Distribution damaged.")
        for resource in required:
            if archive.read(resource.relative_to(ROOT).as_posix()) != resource.read_bytes():
                raise Failed(f"Distribution resource mismatch: {resource.name}")


def execute(report: Report, step: str) -> None:
    python = interpreter(step.startswith("core"))
    if step in {"core-doctor", "core", "coverage-core", "core-typing"}:
        if report.states.get("core-doctor") != "passed":
            report.versions["core"] = core_ready(python)
    match step:
        case "doctor" | "core-doctor":
            print(f"Host Python: {platform.python_version()}")
            report.versions[f"{step} Python"] = run(python, "--version").removeprefix("Python ")
            run(python, "-m", "pip", "check")
        case "frontend-doctor":
            report.versions["Node"] = frontend_runtime()
            report.versions["npm"] = frontend_tool("npm", "--version")
            if not npm_ready():
                raise Blocked(
                    "npm installation is missing or inconsistent; run npm ci in frontend."
                )
            browser_ready()
        case "lint":
            run(python, "-m", "ruff", "check", ".")
            run(python, "-m", "ruff", "format", "--check", "--output-format", "concise", ".")
        case "typing":
            run(python, "-m", "mypy", "scripts", "tests")
        case "core-typing":
            run(python, "-m", "mypy", "custom_components", "ha_tests")
        case "test" | "core" | "coverage-python" | "coverage-core":
            pytest_suite(report, step, step.endswith("core"), step.startswith("coverage"))
        case "coverage-report":
            coverage_report(report)
        case "build":
            report.versions["Node"] = run("node", "--version")
            report.versions["npm"] = frontend_tool("npm", "--version")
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
    for step in steps:
        missing = [
            prerequisite
            for prerequisite in PREREQUISITES.get(step, ())
            if prerequisite in steps and report.states.get(prerequisite) != "passed"
        ]
        if missing:
            state = "blocked" if "core-doctor" in missing else "not_run"
            report.note(step, state, f"Requires successful {', '.join(missing)} in this run.")
            continue
        try:
            execute(report, step)
            report.verify_step(step)
        except Blocked as error:
            report.note(step, "blocked", str(error))
        except Failed as error:
            report.note(step, "failed", str(error))
        except subprocess.CalledProcessError as error:
            if step in SUITES:
                state = (
                    "failed"
                    if error.returncode == 1 and report.has_test_failure(step)
                    else "infrastructure_error"
                )
            else:
                state = "infrastructure_error" if error.returncode < 0 else "failed"
            detail = error.output if step != "e2e" else ""
            report.note(
                step, state, detail or f"Tool exited with {error.returncode}.", error.returncode
            )
        except (OSError, ValueError, KeyError) as error:
            report.note(step, "infrastructure_error", str(error))
        else:
            report.note(step, "passed", code=0)
        report.write("incomplete")
    changed = report.identity != candidate(ROOT)
    complete = not changed and all(report.states.get(step) == "passed" for step in steps)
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
            "core-doctor",
            "frontend-doctor",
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
    if command in {"setup", "setup-core", "setup-all"}:
        try:
            if command == "setup-all":
                require_core_platform()
                setup_python(False)
                setup_python(True)
                setup_frontend()
                print("Complete development environment is ready.")
            else:
                setup_python(command == "setup-core")
        except (Blocked, OSError, subprocess.CalledProcessError) as error:
            detail = (
                error.output if isinstance(error, subprocess.CalledProcessError) else str(error)
            )
            diagnostic(detail or str(error))
            parser.exit(2, "Setup stopped. See docs/VALIDATION_TOOLING.md.\n")
    elif command == "format":
        run(interpreter(), "-m", "ruff", "format", ".", live=True)
    else:
        raise SystemExit(validate(command, GROUPS.get(command, (command,)), args.append_summary))


if __name__ == "__main__":
    main()
