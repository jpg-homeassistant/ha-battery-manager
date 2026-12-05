"""Check repository policy with gh and optionally change main's strict check flag."""

import argparse
import difflib
import json
import subprocess
from copy import deepcopy
from pathlib import Path
from typing import Any

POLICY_FILE = Path(__file__).resolve().parents[1] / ".github" / "repository-policy.json"
REPOSITORY = "jpg-homeassistant/ha-battery-manager"
API_VERSION = "2026-03-10"


def api(endpoint: str, payload: dict[str, Any] | None = None) -> Any:
    command = [
        "gh",
        "api",
        "--hostname",
        "github.com",
        "-H",
        f"X-GitHub-Api-Version: {API_VERSION}",
        endpoint,
    ]
    if payload is None:
        return json.loads(subprocess.check_output(command, text=True, encoding="utf-8"))
    return json.loads(
        subprocess.run(
            [*command, "--method", "PUT", "--input", "-"],
            input=json.dumps(payload),
            stdout=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            check=True,
        ).stdout
    )


def canonical(value: Any) -> str:
    return json.dumps(value, indent=2, sort_keys=True) + "\n"


def compare(label: str, current: Any, expected: Any) -> bool:
    if current == expected:
        print(f"{label}: matches")
        return True
    print(
        "".join(
            difflib.unified_diff(
                canonical(current).splitlines(keepends=True),
                canonical(expected).splitlines(keepends=True),
                fromfile=f"{label} (current)",
                tofile=f"{label} (expected)",
            )
        ),
        end="",
    )
    return False


def managed_fields(details: dict[str, Any], expected: dict[str, Any]) -> dict[str, Any]:
    """Require visibility of all managed fields and normalize rule ordering."""
    state = {key: details[key] for key in expected}
    state["rules"] = sorted(state["rules"], key=canonical)
    return state


def strict_main(state: dict[str, Any]) -> bool:
    (rule,) = [item for item in state["rules"] if item["type"] == "required_status_checks"]
    strict = rule["parameters"]["strict_required_status_checks_policy"]
    if not isinstance(strict, bool):
        raise ValueError("Unexpected strict check value")
    return strict


def set_strict_main(state: dict[str, Any], strict: bool) -> None:
    for rule in state["rules"]:
        if rule["type"] == "required_status_checks":
            rule["parameters"]["strict_required_status_checks_policy"] = strict


def check(mode: str | None) -> int:
    policy = json.loads(POLICY_FILE.read_text(encoding="utf-8"))
    root = f"repos/{REPOSITORY}"
    repo = api(root)
    if repo["full_name"] != REPOSITORY:
        raise ValueError("Unexpected repository identity")
    settings = {key: repo[key] for key in policy["settings"]}
    matches = compare("Repository settings", settings, policy["settings"])

    summaries = api(f"{root}/rulesets?includes_parents=true&per_page=100")
    if len(summaries) >= 100:
        raise ValueError("Ruleset list may be incomplete")
    managed_names = {item["name"] for item in policy["rulesets"]}
    unrelated = [
        item["name"]
        for item in summaries
        if item["name"] not in managed_names or item["source"] != REPOSITORY
    ]
    if unrelated:
        print(f"Additional repository or inherited rulesets require review: {unrelated}")
        matches = False

    pending = None
    for desired in policy["rulesets"]:
        name = desired["name"]
        (summary,) = [
            item
            for item in summaries
            if (
                item["name"] == name
                and item["source"] == REPOSITORY
                and item["source_type"] == "Repository"
            )
        ]
        endpoint = f"{root}/rulesets/{summary['id']}"
        details = api(endpoint)
        if details["id"] != summary["id"] or details["source"] != REPOSITORY:
            raise ValueError(f"{name}: unexpected repository or ruleset identity")
        current = managed_fields(details, desired)
        expected = managed_fields(desired, desired)
        if mode and name == "main-protection":
            set_strict_main(expected, mode == "main-strict")
            allowed_current = managed_fields(deepcopy(details), desired)
            set_strict_main(allowed_current, strict_main(expected))
            if allowed_current != expected:
                compare(name, current, expected)
                matches = False
            elif not compare(name, current, expected):
                pending = (endpoint, details, expected)
        else:
            matches = compare(name, current, expected) and matches

    if not matches:
        print("Policy drift detected. No changes applied.")
        return 1
    if pending is None:
        return 0
    endpoint, original, expected = pending
    if api(endpoint) != original:
        raise ValueError("Main Ruleset changed during review. Run verification again.")
    # GitHub requires a complete rule list when updating a Ruleset.
    payload = {key: deepcopy(original[key]) for key in expected}
    set_strict_main(payload, mode == "main-strict")
    api(endpoint, payload)
    if not compare("Updated main Ruleset", managed_fields(api(endpoint), expected), expected):
        return 1
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", choices=("main-loose", "main-strict"))
    args = parser.parse_args()
    try:
        raise SystemExit(check(args.apply))
    except (OSError, KeyError, TypeError, ValueError, subprocess.CalledProcessError) as error:
        raise SystemExit(f"Policy check stopped: {error}") from error


if __name__ == "__main__":
    main()
