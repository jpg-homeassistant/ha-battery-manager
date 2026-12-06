"""Identify candidates and write compact evidence from native test reports."""

import hashlib
import json
import platform
import re
import subprocess
import time
import xml.etree.ElementTree as ET
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from uuid import uuid4

INPUTS = (
    "scripts",
    "tests",
    "ha_tests",
    "custom_components",
    "frontend",
    "requirements",
    "environments/testing",
    ".github",
    ".gitattributes",
    ".gitignore",
    "pyproject.toml",
    ".python-version",
    "LICENSE",
)
SUITES = {
    "test": "python",
    "coverage-python": "python",
    "core": "core",
    "coverage-core": "core",
    "synthetic": "frontend",
    "e2e": "e2e",
}
OUTCOMES = (("skipped", "skipped"), ("failure", "failed"), ("error", "errors"))
CODE_SUFFIXES = {".py", ".ts", ".js", ".mjs", ".json", ".yaml", ".yml", ".html", ".txt", ".toml"}
PRIVATE_PARTS = {".auth", ".storage", "node_modules", "dist", "__pycache__", "test-results"}


def candidate(root: Path) -> dict[str, Any]:
    """Hash tracked validation inputs and relevant untracked source files."""

    def git(*args: str) -> bytes:
        return subprocess.check_output(("git", *args), cwd=root)

    tracked = git("ls-files", "-z", "--", *INPUTS).split(b"\0")
    untracked = git("ls-files", "-z", "--others", "--exclude-standard", "--", *INPUTS).split(b"\0")
    paths = {Path(raw.decode("utf-8")) for raw in tracked if raw}
    for raw in untracked:
        if not raw:
            continue
        path = Path(raw.decode("utf-8"))
        if (
            path.suffix in CODE_SUFFIXES
            and not PRIVATE_PARTS.intersection(path.parts)
            and not re.search(r"auth|token|secret|credential|storage.state|^\.", path.name, re.I)
        ):
            paths.add(path)
    digest = hashlib.sha256()
    for path in sorted(paths, key=lambda entry: entry.as_posix()):
        file = root / path
        if file.is_symlink():
            content = b"symlink:" + str(file.readlink()).encode()
        elif file.is_file():
            content = b"file:" + hashlib.sha256(file.read_bytes()).digest()
        else:
            content = b"missing"
        digest.update(path.as_posix().encode() + b"\0" + content + b"\0")
    return {
        "sha": git("rev-parse", "HEAD").decode().strip(),
        "dirty": bool(git("status", "--porcelain", "--untracked-files=normal")),
        "fingerprint": digest.hexdigest(),
    }


def compact_diagnostic(output: str, root: Path) -> str:
    """Keep a small diagnostic excerpt without environment dumps or auth data."""
    output = re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", output)
    output = re.sub(r"[^\t\n\r -~\u00a0-\U0010ffff]", "", output)
    for path, replacement in ((root, "."), (Path.home(), "~")):
        for spelling in {str(path), path.as_posix()}:
            output = re.sub(re.escape(spelling), replacement, output, flags=re.I)
    lines = []
    for line in output.splitlines():
        if re.search(
            r"(?i)https?://|password|credential|cookie|secret|token|authorization|^\s*export ",
            line,
        ):
            continue
        if re.match(r"^\s*[A-Z][A-Z_0-9]+=", line):
            continue
        if line.strip():
            lines.append(line if len(line) <= 400 else f"{line[:388]} [truncated]")
    if len(lines) <= 20:
        return "\n".join(lines)
    # Reserve room for locations and causes before showing nearby source snippets.
    priority = [
        index
        for index, line in enumerate(lines)
        if re.search(
            r"^\s*(?:-->|(?:Would reformat|Would format):?\s|\[Diagnostic bytes omitted\])"
            r"|\S+:\d+(?::\d+)?(?:[:\s]|$)|(?:Error|error):",
            line,
        )
    ]
    chosen = set(priority[:19])
    for index in range(len(lines) - 1, -1, -1):
        if len(chosen) == 19:
            break
        chosen.add(index)
    return "\n".join(
        [*(lines[index] for index in sorted(chosen)), f"[{len(lines) - len(chosen)} lines omitted]"]
    )


def write_json(path: Path, value: object) -> None:
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


class Report:
    """An isolated run whose incomplete manifest cannot masquerade as success."""

    def __init__(self, root: Path, scope: str, expected: tuple[str, ...]) -> None:
        self.root = root
        self.scope = scope
        self.expected = expected
        self.identity = candidate(root)
        self.started = time.monotonic()
        self.date = datetime.now(UTC).isoformat()
        self.id = uuid4().hex
        self.path = root / "test-results" / self.id
        self.path.mkdir(parents=True)
        self.steps: dict[str, int] = {}
        self.states: dict[str, str] = {}
        self.reasons: dict[str, str] = {}
        self.versions: dict[str, str] = {}
        self.write("incomplete")

    def note(self, step: str, state: str, detail: str = "", code: int | None = None) -> None:
        self.states[step] = state
        if detail:
            self.reasons[step] = compact_diagnostic(detail, self.root) or "Diagnostic withheld."
        if code is not None:
            self.steps[step] = code

    def _infrastructure_case(self, suite: str, test: ET.Element) -> bool:
        name = test.get("name")
        if suite in {"frontend", "e2e"}:
            return name in {"browser_setup", "isolated_lab"}
        error = test.find("error")
        return error is not None and error.get("message", "").casefold().startswith(
            ("collection failure", "internal error")
        )

    def infrastructure_diagnostic(self, suite: str, test: ET.Element) -> str:
        if suite == "e2e":
            return "Lab infrastructure or readiness check failed. Review the lab locally."
        evidence = test.find("failure")
        if evidence is None:
            evidence = test.find("error")
        message = evidence.get("message", "") if evidence is not None else ""
        return compact_diagnostic(message, self.root)[:400] or "No compact diagnostic available."

    def has_test_failure(self, step: str) -> bool:
        file = self.path / SUITES[step] / "junit.xml"
        try:
            return any(
                not self._infrastructure_case(SUITES[step], test)
                and test.find("failure") is not None
                for test in ET.parse(file).iter("testcase")
            )
        except OSError, ET.ParseError:
            return False

    def verify_step(self, step: str, *, negative: bool = False) -> None:
        if step not in SUITES:
            return
        file = self.path / SUITES[step] / "junit.xml"
        try:
            tests = list(ET.parse(file).iter("testcase"))
        except (OSError, ET.ParseError) as error:
            raise ValueError(f"{step} did not produce readable JUnit evidence.") from error
        if not tests:
            raise ValueError(f"{step} produced no test cases.")
        if step == "synthetic":
            manifest = self.root / "frontend/tests/fixtures.json"
            expected = json.loads(manifest.read_text(encoding="utf-8"))
            actual = {test.get("name"): test.get("assertions") for test in tests}
            if (
                len(tests) != len(expected)
                or actual != {name: str(count) for name, count in expected.items()}
                or any(test.get("classname") != "synthetic" for test in tests)
            ):
                raise ValueError(
                    "Synthetic JUnit does not match the planned fixtures and assertions."
                )
        failed = [
            (test.get("name"), tag, entry.get("message"))
            for test in tests
            for tag, _ in OUTCOMES
            for entry in test.findall(tag)
        ]
        if negative:
            if failed != [("grouping.html", "failure", "Error: DBM_EXPECTED_NEGATIVE_ASSERTION")]:
                raise ValueError("Control did not record exactly the expected grouping assertion.")
        elif len(failed) == len(tests) or any(
            tag != "skipped" or step in {"synthetic", "e2e"} for _, tag, _ in failed
        ):
            raise ValueError(f"{step} did not complete every required test successfully.")

    def write(self, status: str) -> None:
        totals = dict.fromkeys(("passed", "failed", "skipped", "errors", "expected_failure"), 0)
        failures = []
        for step, detail in self.reasons.items():
            failures.append(f"- `{step}` ({self.states[step]}): " + detail.replace("\n", "\n  "))
        suites = {}
        for file in sorted(self.path.glob("*/junit.xml")):
            suite_counts = dict.fromkeys(totals, 0)
            try:
                tests = list(ET.parse(file).iter("testcase"))
            except ET.ParseError:
                failures.append(f"- Malformed JUnit evidence: {file.parent.name}")
                continue
            for test in tests:
                if self._infrastructure_case(file.parent.name, test):
                    message = self.infrastructure_diagnostic(file.parent.name, test)
                    failures.append(f"- Infrastructure ({file.parent.name}): {message}")
                    continue
                outcome = "passed"
                for tag, result in OUTCOMES:
                    if test.find(tag) is not None:
                        outcome = result
                        break
                if (
                    self.scope == "self-test"
                    and self.states.get("negative-control") == "passed"
                    and test.get("name") == "grouping.html"
                    and outcome == "failed"
                ):
                    outcome = "expected_failure"
                suite_counts[outcome] += 1
                if outcome in {"failed", "errors"}:
                    classname = test.get("classname", "")
                    name = test.get("name", "").split("[", 1)[0]
                    safe_id = re.sub(r"[^a-zA-Z0-9_.-]", "_", f"{classname}.{name}")
                    failures.append(f"- `{safe_id}` — {file.relative_to(self.path).as_posix()}")
                    if file.parent.name == "frontend":
                        error = test.find("failure")
                        if error is not None and error.get("message"):
                            failure_lines = error.get("message", "").splitlines()
                            if failure_lines:
                                safe = compact_diagnostic(failure_lines[0][:300], self.root)
                                if safe:
                                    failures.append(f"  {safe}")
            suites[file.parent.name] = suite_counts
            for key, count in suite_counts.items():
                totals[key] += count
        states = {name: self.states.get(name, "not_run") for name in self.expected}
        data = {
            "id": self.id,
            "status": status,
            **self.identity,
            "scope": self.scope,
            "started_utc": self.date,
            "duration_seconds": round(time.monotonic() - self.started, 2),
            "system": platform.system(),
            "python": platform.python_version(),
            "steps": self.steps,
            "blocked_steps": [name for name, state in states.items() if state == "blocked"],
            "step_states": states,
            "step_details": self.reasons,
            "versions": self.versions,
            "test_totals": totals,
            "suites": suites,
        }
        write_json(self.path / "results.json", data)
        state = "modified" if self.identity["dirty"] else "clean"
        counts = ", ".join(f"{key} {count}" for key, count in totals.items())
        lines = [
            f"# Validation — {self.scope}",
            "",
            f"- Status: **{status}**",
            f"- Run: `{self.id}`",
            f"- SHA: `{self.identity['sha']}` ({state})",
            f"- Inputs SHA-256: `{self.identity['fingerprint']}`",
            f"- {self.date} · {data['duration_seconds']} s · "
            f"{data['system']} · Python {data['python']}",
            f"- Observed test cases: {counts}",
        ]
        for name, state in states.items():
            code = f" (exit {self.steps[name]})" if name in self.steps else ""
            detail_lines = self.reasons.get(name, "").splitlines()
            hint = f" — {detail_lines[-1][:160]}" if detail_lines else ""
            if state == "blocked" and name.startswith("core"):
                hint += " See [platform guidance](../../docs/VALIDATION_TOOLING.md)."
            lines.append(f"- {name}: {state}{code}{hint}")
        if self.versions:
            versions = ", ".join(f"{key} {value}" for key, value in self.versions.items())
            lines.append(f"- Tools: {versions}")
        if (self.path / "coverage-summary.json").is_file():
            lines.append("- Coverage: [summary](coverage-summary.json)")
        if self.scope == "self-test" and self.steps.get("negative-control") == 0:
            lines.append("- Expected grouping failure detected; the other fixtures passed.")
        if failures:
            lines.append("- [Step and test diagnostics](errors.md)")
        summary = "\n".join(lines) + "\n"
        (self.path / "summary.md").write_text(summary, encoding="utf-8")
        (self.path / "quality-summary.md").write_text("\n".join(lines[7:]) + "\n", encoding="utf-8")
        (self.path / "errors.md").write_text(
            "# Failures\n\n" + "\n".join(failures) + "\n", encoding="utf-8"
        )
