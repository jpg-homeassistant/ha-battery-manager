# ADR-0006: Self-contained panel

Status: Accepted (retrospective record, 2026-12-06)

## Context

Custom panel must run without a separate frontend runtime service.

## Decision

Build TypeScript/Lit into distributed assets; use supported panel registration, authenticated WebSocket and HA themes. Keep runtime external dependencies minimal.

## Consequences

Build tools are development-only; tagged HA conventions and real browser validation remain necessary.

## Alternatives considered

No additional historical alternatives are asserted; consult the references for documented comparisons.

## Implementation and verification

- [frontend/package.json](../../frontend/package.json)
- [docs/ARCHITECTURE.md](../../docs/ARCHITECTURE.md)

See [current status](../STATUS.md) for implementation and verification limits. Functional reference: [a1d8b06](https://github.com/jpg-homeassistant/ha-battery-manager/commit/a1d8b06bb4ac916925987c35f0a90eb325884a59).
