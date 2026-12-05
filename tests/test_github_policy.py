"""Exercise the GitHub policy migration without using the network or gh."""

import json
from copy import deepcopy
from typing import Any

import pytest

from scripts import github_policy


class FakeGitHub:
    def __init__(self) -> None:
        policy = json.loads(github_policy.POLICY_FILE.read_text(encoding="utf-8"))
        self.repository = {"full_name": github_policy.REPOSITORY, **policy["settings"]}
        self.rulesets = {
            str(ruleset_id): {
                "id": ruleset_id,
                "source": github_policy.REPOSITORY,
                "source_type": "Repository",
                **ruleset,
            }
            for ruleset_id, ruleset in enumerate(policy["rulesets"], start=10)
        }
        self.writes: list[str] = []
        self.root = f"repos/{github_policy.REPOSITORY}"

    def api(self, endpoint: str, payload: dict[str, Any] | None = None) -> Any:
        if endpoint == self.root:
            return deepcopy(self.repository)
        if endpoint.startswith(f"{self.root}/rulesets?"):
            return deepcopy(list(self.rulesets.values()))
        ruleset_id = endpoint.removeprefix(f"{self.root}/rulesets/")
        if payload is not None:
            self.rulesets[ruleset_id].update(deepcopy(payload))
            self.writes.append(ruleset_id)
        return deepcopy(self.rulesets[ruleset_id])


@pytest.fixture
def github(monkeypatch: pytest.MonkeyPatch) -> FakeGitHub:
    stub = FakeGitHub()
    monkeypatch.setattr(github_policy, "api", stub.api)
    return stub


def test_loose_migration_is_explicit_and_idempotent(github: FakeGitHub) -> None:
    main = github.rulesets["10"]
    github_policy.set_strict_main(main, True)
    before = deepcopy(github.rulesets)
    assert github_policy.check(None) == 1
    assert github.rulesets == before
    assert github_policy.check("main-loose") == 0
    assert github_policy.check(None) == 0
    assert github_policy.check("main-loose") == 0
    github_policy.set_strict_main(before["10"], False)
    assert github.rulesets == before
    assert github.writes == ["10"]


def test_apply_refuses_to_overwrite_unexpected_rule(github: FakeGitHub) -> None:
    main = github.rulesets["10"]
    github_policy.set_strict_main(main, True)
    main["rules"].append({"type": "required_signatures"})
    assert github_policy.check("main-loose") == 1
    assert github.writes == []


def test_apply_requires_bypass_visibility(github: FakeGitHub) -> None:
    del github.rulesets["11"]["bypass_actors"]
    with pytest.raises(KeyError, match="bypass_actors"):
        github_policy.check("main-loose")
    assert github.writes == []
