"""Plan and report exact, read-only Home Assistant compatibility checks."""

import argparse
import hashlib
import json
import os
import re
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

CORE = "home-assistant/core"
VERSION = re.compile(r"(20[0-9]{2})\.(1[0-2]|[1-9])\.(0|[1-9][0-9]*)(?:(b|rc)([1-9][0-9]*))?")
SHA = re.compile(r"[0-9a-f]{40}")
REF = re.compile(r"(?![./-])[A-Za-z0-9_./-]{1,200}")
ROOT = Path(__file__).resolve().parents[1]
SUITE = "Core integration suite"
RUNNER = "ubuntu-24.04"


def request(url: str, *, raw: bool = False) -> Any:
    headers = {"User-Agent": "device-battery-manager-compatibility"}
    if url.startswith("https://api.github.com/"):
        headers["Accept"] = "application/vnd.github+json"
        if token := os.getenv("GH_TOKEN"):
            headers["Authorization"] = f"Bearer {token}"
    try:
        with urlopen(Request(url, headers=headers), timeout=12) as response:
            return response.read().decode("utf-8") if raw else json.load(response)
    except HTTPError as exc:
        if exc.code == 404:
            return None
        raise


def github(path: str, **params: str | int) -> Any:
    url = f"https://api.github.com/repos/{path}"
    return request(f"{url}?{urlencode(params)}" if params else url)


def stable_window(tags: list[str]) -> list[str]:
    """Take the highest published patch from each of the latest three series."""
    monthly: dict[tuple[int, int], str] = {}
    versions = [
        tuple(map(int, match.groups()[:3]))
        for tag in tags
        if (match := VERSION.fullmatch(tag)) and match[4] is None
    ]
    for year, month, patch in sorted(versions, reverse=True):
        monthly.setdefault((year, month), f"{year}.{month}.{patch}")
    return list(monthly.values())[:3]


def versions(mode: str, exact: str) -> list[str]:
    if mode == "exact":
        if not VERSION.fullmatch(exact) or not github(
            f"{CORE}/releases/tags/{quote(exact, safe='')}"
        ):
            raise ValueError(f"No published Home Assistant Core release matches {exact!r}.")
        return [exact]
    tags: list[str] = []
    for page in range(1, 6):
        entries = github(f"{CORE}/releases", per_page=50, page=page)
        tags.extend(row["tag_name"] for row in entries if not row["draft"])
        stable = stable_window(tags)
        if len(stable) == 3 or len(entries) < 50:
            break
    if mode == "stable" and stable:
        return stable[:1]
    if mode not in {"window", "daily", "beta"}:
        raise ValueError(f"Unknown Core selection: {mode!r}")
    if mode in {"window", "daily"} and len(stable) < 3:
        raise ValueError("The releases feed did not contain three stable monthly series.")
    if mode == "window":
        return stable
    # An already superseded beta is not the next compatibility target.
    stable_number = tuple(map(int, stable[0].split("."))) if stable else ()
    betas = sorted(
        (
            (tuple(map(int, match.groups()[:3])), int(match[5]), tag)
            for tag in tags
            if (match := VERSION.fullmatch(tag))
            and match[4] == "b"
            and (mode == "beta" or tuple(map(int, match.groups()[:3])) > stable_number)
        ),
        reverse=True,
    )
    if mode == "beta":
        return [betas[0][2]] if betas else []
    return stable + ([betas[0][2]] if betas else [])


def commit(repo: str, ref: str) -> str:
    if not REF.fullmatch(ref) or ".." in ref or "//" in ref or ref.endswith(("/", ".")):
        raise ValueError(f"Invalid Git reference: {ref!r}")
    response = github(f"{repo}/commits/{quote(ref, safe='')}")
    if not response or not SHA.fullmatch(response["sha"]):
        raise ValueError(f"Git reference not found: {ref!r}")
    return str(response["sha"])


def contents(repo: str, sha: str, path: str) -> Any:
    return github(f"{repo}/contents/{path}", ref=sha)


def environment(version: str) -> dict[str, str] | None:
    core = request(f"https://pypi.org/pypi/homeassistant/{version}/json")
    fixture = request(f"https://pypi.org/pypi/pytest-homeassistant/{version}/json")
    if not core or not fixture:
        return None
    requirements = fixture["info"].get("requires_dist") or []
    if f"homeassistant=={version}" not in requirements:
        return None
    sha = commit(CORE, f"tags/{version}")
    python = request(f"https://raw.githubusercontent.com/{CORE}/{sha}/.python-version", raw=True)
    if not python or not re.fullmatch(r"3\.[0-9]+\.[0-9]+", python.strip()):
        return None
    return {"core_sha": sha, "python": python.strip(), "fixture": fixture["info"]["version"]}


def history(repo: str, identities: set[str]) -> dict[str, str]:
    """Trust successful Core steps from this workflow's scheduled default-branch runs."""
    if not identities:
        return {}
    branch = github(repo)["default_branch"]
    payload = github(
        f"{repo}/actions/workflows/compatibility.yml/runs",
        branch=branch,
        event="schedule",
        status="completed",
        per_page=35,
    )
    found: dict[str, str] = {}
    for run in (payload or {}).get("workflow_runs", []):
        jobs = github(f"{repo}/actions/runs/{run['id']}/jobs", per_page=100)
        for job in jobs["jobs"]:
            key = job["name"].removeprefix("Core ")
            if key in identities and any(
                step["name"] == SUITE and step["conclusion"] == "success"
                for step in job.get("steps", [])
            ):
                found.setdefault(key, job["html_url"])
        if identities <= found.keys():
            break
    return found


def plan(repo: str, target: str, ref: str, mode: str, exact: str, event: str) -> dict[str, Any]:
    refs = ["main", "develop"] if target == "both" else [ref if target == "ref" else target]
    rows: list[dict[str, Any]] = []
    matrix: dict[str, dict[str, str]] = {}
    cache: dict[str, dict[str, str] | None] = {}
    environment_id = hashlib.sha256(
        Path(__file__).read_bytes() + (ROOT / ".github/workflows/compatibility.yml").read_bytes()
    ).hexdigest()
    selections = versions(mode, exact) if mode != "minimum" else []
    for name in refs:
        try:
            sha = commit(repo, name if target == "ref" else f"heads/{name}")
            manifest = contents(repo, sha, "custom_components/device_battery_manager/manifest.json")
            harness = contents(repo, sha, "ha_tests")
        except (URLError, TimeoutError, ValueError) as exc:
            rows.append(dict(ref=name, status="infrastructure_error", reason=str(exc)))
            if target == "ref":
                raise
            continue
        selected = selections
        if mode == "minimum" or event == "pull_request":
            data = request(f"https://raw.githubusercontent.com/{repo}/{sha}/hacs.json", raw=True)
            minimum = json.loads(data).get("homeassistant") if data else None
            if mode == "minimum" and not isinstance(minimum, str):
                rows.append(
                    dict(
                        ref=name,
                        sha=sha,
                        status="not_applicable",
                        reason="No declared HACS minimum",
                    )
                )
                continue
            if isinstance(minimum, str):
                selected = list(dict.fromkeys([*selected, *versions("exact", minimum)]))
        if not selected:
            rows.append(
                dict(
                    ref=name,
                    sha=sha,
                    status="not_applicable",
                    reason="No published beta in requested selection",
                )
            )
        for version in selected:
            row = dict(ref=name, sha=sha, version=version)
            rows.append(row)
            if not manifest or not harness:
                row.update(status="not_applicable", reason="No integration or Core suite at SHA")
                continue
            if version not in cache:
                try:
                    cache[version] = environment(version)
                except (URLError, TimeoutError, ValueError) as exc:
                    row.update(status="infrastructure_error", reason=str(exc))
                    continue
            env = cache[version]
            if env is None:
                row.update(status="pending", reason="Exact Core/fixture environment unavailable")
                continue
            job = dict(sha=sha, version=version, **env)
            key = hashlib.sha256(
                json.dumps([job, RUNNER, SUITE, environment_id], sort_keys=True).encode()
            ).hexdigest()[:32]
            matrix.setdefault(key, dict(key=key, **job))
            row.update(status="planned", key=key, **env)
    if event == "schedule":
        try:
            verified = history(repo, set(matrix))
        except (URLError, TimeoutError) as exc:
            print(f"Compatibility history unavailable: {exc}", file=sys.stderr)
            verified = {}
        for row in rows:
            if row.get("key") in verified:
                row.update(status="reused", evidence=verified[row["key"]])
        for key in verified:
            matrix.pop(key)
    return dict(rows=rows, matrix={"include": list(matrix.values())})


def report(repo: str, run_id: str, rows: list[dict[str, Any]]) -> bool:
    url = f"https://github.com/{repo}/actions/runs/{run_id}"
    jobs = github(f"{repo}/actions/runs/{run_id}/jobs", per_page=100)
    by_name = {job["name"]: job for job in jobs["jobs"]}
    for row in rows:
        if row["status"] != "planned":
            continue
        job = by_name.get(f"Core {row['key']}", {})
        step: dict[str, Any] = next((s for s in job.get("steps", []) if s["name"] == SUITE), {})
        result = step.get("conclusion")
        row["status"] = (
            "passed"
            if result == "success"
            else "test_failure"
            if result == "failure"
            else "infrastructure_error"
        )
        row["evidence"] = job.get("html_url", url)
    data = dict(
        workflow="Home Assistant Compatibility",
        run=url,
        suite=SUITE,
        runner=RUNNER,
        recorded_at=datetime.now(UTC).isoformat(),
        results=rows,
    )
    Path("compatibility-report.json").write_text(json.dumps(data, indent=2) + "\n")
    lines = [
        "| Reference | SHA | Core | Python | Fixture | Result |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for row in rows:
        values = [
            str(row.get(k, "—")).replace("|", "&#124;").replace("\n", " ")
            for k in ("ref", "sha", "version", "python", "fixture", "status")
        ]
        if reason := row.get("reason"):
            values[-1] += " (" + str(reason).replace("|", "&#124;").replace("\n", " ") + ")"
        if evidence := row.get("evidence"):
            values[-1] = f"[{values[-1]}]({evidence})"
        lines.append("| " + " | ".join(values) + " |")
    with Path(os.environ["GITHUB_STEP_SUMMARY"]).open("a") as summary:
        summary.write("\n".join(lines) + "\n")
    return bool(rows) and all(row["status"] == "passed" for row in rows)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["plan", "report"])
    args = parser.parse_args()
    env = os.environ
    try:
        if args.command == "plan":
            data = plan(
                env["GITHUB_REPOSITORY"],
                env["TARGET"],
                env.get("TARGET_REF", ""),
                env["CORE_SELECTION"],
                env.get("CORE_VERSION", ""),
                env["GITHUB_EVENT_NAME"],
            )
            with Path(env["GITHUB_OUTPUT"]).open("a") as output:
                for key, value in data.items():
                    output.write(f"{key}={json.dumps(value, separators=(',', ':'))}\n")
        else:
            passed = report(env["GITHUB_REPOSITORY"], env["GITHUB_RUN_ID"], json.loads(env["ROWS"]))
            if env["GITHUB_EVENT_NAME"] == "pull_request" and not passed:
                return 1
    except (URLError, TimeoutError, ValueError) as exc:
        print(f"Compatibility {args.command} could not finish: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
