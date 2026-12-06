# ADR-0009: Continuous compatibility

Status: Accepted (retrospective record, 2026-12-06)

## Context

HA releases can break integration independently of feature development.

## Decision

Validate latest patches of three stable monthly series and beta preventively using exact SHA/version evidence; distinguish declared floor from validation window. No false green.

## Consequences

Prepared not activated; missing exact fixture remains pending, beta nonblocking, floor changes need approval.

## Alternatives considered

No additional historical alternatives are asserted; consult the references for documented comparisons.

## Implementation and verification

- [docs/COMPATIBILITY.md](../../docs/COMPATIBILITY.md)
- [tests/test_compatibility.py](../../tests/test_compatibility.py)

See [current status](../STATUS.md) for implementation and verification limits. Functional reference: [a1d8b06](https://github.com/jpg-homeassistant/ha-battery-manager/commit/a1d8b06bb4ac916925987c35f0a90eb325884a59).
