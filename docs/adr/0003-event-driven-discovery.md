# ADR-0003: Event-driven discovery

Status: Accepted (retrospective record, 2026-12-06)

## Context

Battery telemetry already belongs to HA.

## Decision

Scan registries on setup and subscribe to relevant registry/state events; release listeners on unload. Avoid polling and writes to original entities.

## Consequences

Lifecycle and rename/reload regressions need tests; no duplicate telemetry store.

## Alternatives considered

No additional historical alternatives are asserted; consult the references for documented comparisons.

## Implementation and verification

- [custom_components/device_battery_manager/manager.py](../../custom_components/device_battery_manager/manager.py)
- [ha_tests/test_backend.py](../../ha_tests/test_backend.py)

See [current status](../STATUS.md) for implementation and verification limits. Functional reference: [a1d8b06](https://github.com/jpg-homeassistant/ha-battery-manager/commit/a1d8b06bb4ac916925987c35f0a90eb325884a59).
