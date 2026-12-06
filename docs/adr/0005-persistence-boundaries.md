# ADR-0005: Persistence boundaries

Status: Accepted (retrospective record, 2026-12-06)

## Context

Shared corrections and personal presentation have different ownership.

## Decision

Use versioned HA Stores for shared assignments and information links; rebuild telemetry from HA. Store presentation in origin/user-scoped browser localStorage.

## Consequences

Personal settings are browser-local, not synchronized; preserve stable IDs and existing data. Both current Stores use format v1 and explicit awaited saves; inter-version migrations are not implemented or demonstrated. Future format changes require migration and recovery evidence.

## Alternatives considered

No additional historical alternatives are asserted; consult the references for documented comparisons.

## Implementation and verification

- [custom_components/device_battery_manager/manager.py](../../custom_components/device_battery_manager/manager.py)
- [frontend/src/panel.ts](../../frontend/src/panel.ts)

See [current status](../STATUS.md) for implementation and verification limits. Functional reference: [a1d8b06](https://github.com/jpg-homeassistant/ha-battery-manager/commit/a1d8b06bb4ac916925987c35f0a90eb325884a59).
