"""Test physical battery grouping and native telemetry semantics."""

import json
from dataclasses import replace
from pathlib import Path
from string import Formatter

import pytest

from custom_components.device_battery_manager.discovery import (
    BatteryStatus,
    Source,
    SourceKind,
    group_readings,
    read_source,
)

PERCENT = Source("percent-id", "sensor.level", "device", "native-entry", None, SourceKind.PERCENT)
BINARY = Source("binary-id", "binary_sensor.low", "device", "native-entry", None, SourceKind.BINARY)


@pytest.mark.parametrize(
    ("state", "unit", "percent", "status"),
    [
        ("0", "%", 0.0, BatteryStatus.CRITICAL),
        ("5", "%", 5.0, BatteryStatus.CRITICAL),
        ("20", "%", 20.0, BatteryStatus.LOW),
        ("20.5", "%", 20.5, BatteryStatus.NORMAL),
        ("100", "%", 100.0, BatteryStatus.NORMAL),
        ("107", "%", None, BatteryStatus.UNKNOWN),
        ("-1", "%", None, BatteryStatus.UNKNOWN),
        ("NaN", "%", None, BatteryStatus.UNKNOWN),
        ("inf", "%", None, BatteryStatus.UNKNOWN),
        ("42", "V", None, BatteryStatus.UNKNOWN),
        ("42", None, None, BatteryStatus.UNKNOWN),
        ("unknown", "%", None, BatteryStatus.UNKNOWN),
        ("unavailable", "%", None, BatteryStatus.UNAVAILABLE),
        (None, None, None, BatteryStatus.UNAVAILABLE),
    ],
)
def test_percent_state(
    state: str | None, unit: str | None, percent: float | None, status: BatteryStatus
) -> None:
    reading = read_source(PERCENT, state, unit)
    assert reading.percent == percent
    assert reading.status is status


@pytest.mark.parametrize(
    ("state", "status"),
    [
        ("on", BatteryStatus.LOW),
        ("off", BatteryStatus.NORMAL),
        ("unknown", BatteryStatus.UNKNOWN),
        ("unavailable", BatteryStatus.UNAVAILABLE),
    ],
)
def test_binary_never_invents_percent(state: str, status: BatteryStatus) -> None:
    reading = read_source(BINARY, state)
    assert reading.percent is None
    assert reading.status is status


def test_complementary_sources_form_one_set() -> None:
    inventory = group_readings([read_source(PERCENT, "75", "%"), read_source(BINARY, "on")])
    (battery_set,) = inventory.sets
    assert len(battery_set.readings) == 2
    assert battery_set.status is BatteryStatus.LOW
    assert not inventory.unassigned


def test_ambiguous_sources_and_explicit_sets() -> None:
    other = replace(PERCENT, registry_id="second-percent", entity_id="sensor.other_level")
    readings = [read_source(PERCENT, "75", "%"), read_source(other, "6", "%")]
    inventory = group_readings(readings)
    assert not inventory.sets
    assert len(inventory.unassigned) == 2

    assignments = {PERCENT.registry_id: "main", other.registry_id: "backup"}
    before = group_readings(readings, assignments)
    renamed = replace(other, entity_id="sensor.backup_level")
    after = group_readings([readings[0], read_source(renamed, "6", "%")], assignments)
    assert {item.assignment_id for item in before.sets} == {"main", "backup"}
    assert {item.assignment_id for item in after.sets} == {"main", "backup"}
    assert not after.unassigned


def test_different_origins_and_orphan_are_unassigned() -> None:
    binary = replace(BINARY, config_entry_id="different-entry")
    orphan = replace(PERCENT, registry_id="orphan", device_id=None)
    readings = [
        read_source(PERCENT, "75", "%"),
        read_source(binary, "off"),
        read_source(orphan, "50", "%"),
    ]
    inventory = group_readings(readings)
    assert not inventory.sets
    assert len(inventory.unassigned) == 3


def test_translation_keys_and_placeholders_match() -> None:
    translations = (
        Path(__file__).resolve().parents[1]
        / "custom_components"
        / "device_battery_manager"
        / "translations"
    )

    def leaves(tree: dict[str, object], prefix: str = "") -> dict[str, set[str | None]]:
        result: dict[str, set[str | None]] = {}
        for key, value in tree.items():
            qualified = f"{prefix}.{key}" if prefix else key
            if isinstance(value, dict):
                result.update(leaves(value, qualified))
            else:
                assert isinstance(value, str) and value.strip()
                result[qualified] = {
                    field for _, field, _, _ in Formatter().parse(value) if field is not None
                }
        return result

    english = leaves(json.loads((translations / "en.json").read_text(encoding="utf-8")))
    spanish = leaves(json.loads((translations / "es.json").read_text(encoding="utf-8")))
    assert english.keys() >= {"config.step.user.title", "common.sidebar_title"}
    assert english == spanish
