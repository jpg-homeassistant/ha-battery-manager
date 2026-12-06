# ADR-0007: Frontend size budget

Status: Accepted (retrospective record, 2026-12-06)

## Context

Owner authorized a 60,000-byte raw bundle cap.

## Decision

Enforce cap in existing CI; reuse code and simplify before requesting any increase. Do not sacrifice security, accessibility, translations or notices.

## Consequences

At functional baseline only 133 raw bytes remain; increases require owner approval.

## Alternatives considered

No additional historical alternatives are asserted; consult the references for documented comparisons.

## Implementation and verification

- [AGENTS.md](../../AGENTS.md)
- [.github/workflows/ci.yml](../../.github/workflows/ci.yml)
- [docs/STATUS.md](../../docs/STATUS.md)

See [current status](../STATUS.md) for implementation and verification limits. Functional reference: [a1d8b06](https://github.com/jpg-homeassistant/ha-battery-manager/commit/a1d8b06bb4ac916925987c35f0a90eb325884a59).
