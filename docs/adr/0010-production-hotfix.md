# ADR-0010: Production hotfix routing

Status: Accepted (retrospective record, 2026-12-06)

## Context

Production fixes must not require unfinished development features.

## Decision

Authorized hotfix from main, merge commit to main, separate patch release approval and sync from develop; normal development squash into develop.

## Consequences

Prepared routing is not deployed policy; topology alone cannot prove semantic isolation.

## Alternatives considered

No additional historical alternatives are asserted; consult the references for documented comparisons.

## Implementation and verification

- [docs/COMPATIBILITY.md](../../docs/COMPATIBILITY.md)
- [scripts/branch_route.py](../../scripts/branch_route.py)

See [current status](../STATUS.md) for implementation and verification limits. Functional reference: [a1d8b06](https://github.com/jpg-homeassistant/ha-battery-manager/commit/a1d8b06bb4ac916925987c35f0a90eb325884a59).
