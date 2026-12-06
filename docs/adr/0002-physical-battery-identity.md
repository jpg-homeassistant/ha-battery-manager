# ADR-0002: Physical battery identity

Status: Accepted (retrospective record, 2026-12-06)

## Context

A device can expose multiple independent batteries or complementary readings.

## Decision

Use stable registry identity, conservative grouping, explicit correction and visible ambiguity. Preserve zero and separate binary severity from numeric charge and availability.

## Consequences

Automatic association cannot resolve every source; do not invent readings or merge ambiguous sets.

## Alternatives considered

No additional historical alternatives are asserted; consult the references for documented comparisons.

## Implementation and verification

- [custom_components/device_battery_manager/discovery.py](../../custom_components/device_battery_manager/discovery.py)
- [tests/test_battery_discovery.py](../../tests/test_battery_discovery.py)

See [current status](../STATUS.md) for implementation and verification limits. Functional reference: [a1d8b06](https://github.com/jpg-homeassistant/ha-battery-manager/commit/a1d8b06bb4ac916925987c35f0a90eb325884a59).
