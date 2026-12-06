"""Validate the Git topology of a same-repository hotfix."""

import re
import subprocess
import sys


def commits(revision: str, *options: str) -> set[str]:
    return set(
        subprocess.check_output(
            ["git", "rev-list", *options, revision], text=True, encoding="utf-8"
        ).splitlines()
    )


def valid_hotfix(base: str, head: str, develop: str) -> bool:
    """Require a nonempty linear correction from the current stable base."""
    if subprocess.run(["git", "merge-base", "--is-ancestor", base, head], check=False).returncode:
        return False
    changes = commits(f"{base}..{head}")
    return (
        bool(changes)
        and not commits(f"{base}..{head}", "--merges")
        and not changes & commits(f"{base}..{develop}")
    )


def allowed_route(base_name: str, head_name: str, head_repo: str, repo: str) -> bool:
    """Restrict protected branches to the existing and approved new routes."""
    if head_repo != repo:
        return False
    if base_name == "main":
        return head_name == "develop" or bool(re.fullmatch(r"hotfix/.+", head_name))
    return base_name == "develop" and bool(
        re.fullmatch(r"(feature|fix|refactor|docs|test|perf|chore|sync)/.+", head_name)
    )


if __name__ == "__main__":
    base_name, head_name, head_repo, repo, base, head, develop = sys.argv[1:]
    if not allowed_route(base_name, head_name, head_repo, repo):
        sys.exit("This branch and repository cannot target the selected protected branch.")
    if base_name == "main" and head_name != "develop" and not valid_hotfix(base, head, develop):
        sys.exit("Hotfix must be linear from the current main base without develop commits.")
