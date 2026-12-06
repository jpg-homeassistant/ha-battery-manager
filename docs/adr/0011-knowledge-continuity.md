# ADR-0011: Documentation and agent continuity

Status: Accepted (retrospective record, 2026-12-06)

## Context

Temporary agent records are removed before squash merge.

## Decision

Maintain permanent docs, ADRs, traceability and status; reconcile changes and cold-read affected docs; transfer lasting knowledge before authorized .agent removal. Require independent context-free review before initial merge.

## Consequences

Self-review is not independent; keep review proportional and no new workflow solely for documentation.

## Alternatives considered

No additional historical alternatives are asserted; consult the references for documented comparisons.

## Implementation and verification

- [AGENTS.md](../../AGENTS.md)
- [docs/DEVELOPMENT.md](../../docs/DEVELOPMENT.md)

See [current status](../STATUS.md) for implementation and verification limits. Functional reference: [a1d8b06](https://github.com/jpg-homeassistant/ha-battery-manager/commit/a1d8b06bb4ac916925987c35f0a90eb325884a59).
