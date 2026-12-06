# ADR-0004: Authorization before projection

Status: Accepted (retrospective record, 2026-12-06)

## Context

Aggregates and metadata can disclose unreadable sources.

## Decision

Project readable sources before constructing rows, counts, filters, grouping and paging; recheck on updates. Shared mutations require administrator and source read access.

## Consequences

Client-side filtering alone cannot enforce security; hidden changes must not leak via events.

## Alternatives considered

No additional historical alternatives are asserted; consult the references for documented comparisons.

## Implementation and verification

- [custom_components/device_battery_manager/websocket.py](../../custom_components/device_battery_manager/websocket.py)
- [ha_tests/test_backend.py](../../ha_tests/test_backend.py)

See [current status](../STATUS.md) for implementation and verification limits. Functional reference: [a1d8b06](https://github.com/jpg-homeassistant/ha-battery-manager/commit/a1d8b06bb4ac916925987c35f0a90eb325884a59).
