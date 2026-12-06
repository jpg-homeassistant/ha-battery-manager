# ADR-0001: Native Home Assistant first

Status: Accepted (retrospective record, 2026-12-06)

## Context

The integration must feel native and avoid fragile private APIs.

## Decision

Use supported HA contracts, theme variables and accessible native controls when upstream components lack a verified public contract. Do not recreate general device management.

## Consequences

Private frontend imports risk compatibility; native controls require explicit accessibility and visual validation.

## Alternatives considered

No additional historical alternatives are asserted; consult the references for documented comparisons.

## Implementation and verification

- [AGENTS.md](../../AGENTS.md)
- [docs/ARCHITECTURE.md](../../docs/ARCHITECTURE.md)

See [current status](../STATUS.md) for implementation and verification limits. Functional reference: [a1d8b06](https://github.com/jpg-homeassistant/ha-battery-manager/commit/a1d8b06bb4ac916925987c35f0a90eb325884a59).
