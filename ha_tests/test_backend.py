"""Exercise the integration with the official in-memory Home Assistant fixtures."""

from collections.abc import Awaitable, Callable
from typing import Any, cast

import pytest
from aiohttp import ClientWebSocketResponse
from homeassistant import config_entries
from homeassistant.auth import EVENT_USER_UPDATED
from homeassistant.components.binary_sensor import BinarySensorDeviceClass
from homeassistant.components.frontend import async_panel_exists
from homeassistant.components.sensor import SensorDeviceClass
from homeassistant.const import ATTR_UNIT_OF_MEASUREMENT
from homeassistant.core import Context, HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.exceptions import HomeAssistantError, Unauthorized
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.storage import Store
from homeassistant.helpers.translation import async_get_translations
from pytest_homeassistant.common import MockConfigEntry, MockGroup, MockUser  # type: ignore[import-untyped]

from custom_components.device_battery_manager import BatteryConfigEntry
from custom_components.device_battery_manager.const import DOMAIN
from custom_components.device_battery_manager.discovery import BatteryAvailability, BatteryStatus
from custom_components.device_battery_manager.panel import PANEL_PATH
from custom_components.device_battery_manager.websocket import _query_rows


async def _configure(hass: HomeAssistant) -> BatteryConfigEntry:
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "user"
    result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input={})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    entry = cast("BatteryConfigEntry", result["result"])
    assert entry.state is config_entries.ConfigEntryState.LOADED
    return entry


async def test_singleton_config_flow(hass: HomeAssistant) -> None:
    await _configure(hass)
    duplicate = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert duplicate["type"] is FlowResultType.ABORT
    assert duplicate["reason"] == "already_configured"


async def test_core_loads_both_sidebar_catalogs(hass: HomeAssistant) -> None:
    await _configure(hass)
    key = f"component.{DOMAIN}.common.sidebar_title"
    english = await async_get_translations(hass, "en", "common", {DOMAIN})
    spanish = await async_get_translations(hass, "es", "common", {DOMAIN})
    assert english[key] == "Batteries"
    assert spanish[key] == "Baterías"


async def test_discovery_rename_removal_and_reload(hass: HomeAssistant) -> None:
    entry = await _configure(hass)
    entity_registry = er.async_get(hass)
    origin = MockConfigEntry(domain="mqtt")
    origin.add_to_hass(hass)
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=origin.entry_id, identifiers={("mqtt", "fixture-device")}
    )
    percent = entity_registry.async_get_or_create(
        "sensor",
        origin.domain,
        "fixture-percent",
        config_entry=origin,
        device_id=device.id,
        original_device_class=SensorDeviceClass.BATTERY,
        suggested_object_id="fixture_percent",
    )
    binary = entity_registry.async_get_or_create(
        "binary_sensor",
        origin.domain,
        "fixture-binary",
        config_entry=origin,
        device_id=device.id,
        original_device_class=BinarySensorDeviceClass.BATTERY,
        suggested_object_id="fixture_binary",
    )
    hass.states.async_set(percent.entity_id, "0", {ATTR_UNIT_OF_MEASUREMENT: "%"})
    hass.states.async_set(binary.entity_id, "off")
    await hass.async_block_till_done()

    original_manager = entry.runtime_data
    (battery_set,) = original_manager.inventory.sets
    assert battery_set.device_id == device.id
    assert battery_set.status is BatteryStatus.CRITICAL
    assert {reading.percent for reading in battery_set.readings} == {0.0, None}

    for level, signal, status, availability in (
        ("90", "off", BatteryStatus.NORMAL, BatteryAvailability.COMPLETE),
        ("90", "on", BatteryStatus.LOW, BatteryAvailability.COMPLETE),
        ("12", "off", BatteryStatus.LOW, BatteryAvailability.COMPLETE),
        ("4", "off", BatteryStatus.CRITICAL, BatteryAvailability.COMPLETE),
        ("0", "on", BatteryStatus.CRITICAL, BatteryAvailability.COMPLETE),
        ("80", "unavailable", BatteryStatus.NORMAL, BatteryAvailability.PARTIAL),
        ("unknown", "on", BatteryStatus.LOW, BatteryAvailability.PARTIAL),
    ):
        hass.states.async_set(percent.entity_id, level, {ATTR_UNIT_OF_MEASUREMENT: "%"})
        hass.states.async_set(binary.entity_id, signal)
        await hass.async_block_till_done()
        (battery_set,) = original_manager.inventory.sets
        assert battery_set.status is status
        assert battery_set.availability is availability
        expected_levels = {None} if level == "unknown" else {float(level), None}
        assert {reading.percent for reading in battery_set.readings} == expected_levels

    new_id = "sensor.fixture_renamed"
    entity_registry.async_update_entity(percent.entity_id, new_entity_id=new_id)
    hass.states.async_remove(percent.entity_id)
    hass.states.async_set(new_id, "unknown", {ATTR_UNIT_OF_MEASUREMENT: "%"})
    await hass.async_block_till_done()
    (renamed,) = [
        reading
        for reading in original_manager.inventory.sets[0].readings
        if reading.source.entity_id == new_id
    ]
    assert renamed.source.registry_id == percent.id
    assert renamed.status is BatteryStatus.UNKNOWN

    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.runtime_data is not original_manager
    assert not original_manager.inventory.sets
    assert entry.runtime_data.inventory.sets[0].status is BatteryStatus.LOW

    entity_registry.async_remove(binary.entity_id)
    await hass.async_block_till_done()
    (remaining,) = entry.runtime_data.inventory.sets[0].readings
    assert remaining.source.entity_id == new_id

    current_manager = entry.runtime_data
    assert await hass.config_entries.async_unload(entry.entry_id)
    hass.states.async_set(new_id, "10", {ATTR_UNIT_OF_MEASUREMENT: "%"})
    await hass.async_block_till_done()
    assert not current_manager.inventory.sets
    assert entity_registry.async_get(new_id) is not None
    assert hass.states.get(new_id) is not None


async def test_websocket_permissions_reload_and_disconnect(
    hass: HomeAssistant, hass_ws_client: Callable[..., Awaitable[ClientWebSocketResponse]]
) -> None:
    entry = await _configure(hass)
    registry = er.async_get(hass)
    devices = dr.async_get(hass)
    origin = MockConfigEntry(domain="mqtt")
    origin.add_to_hass(hass)
    other = MockConfigEntry(domain="zha")
    other.add_to_hass(hass)
    visible_device = devices.async_get_or_create(
        config_entry_id=origin.entry_id, identifiers={("mqtt", "shared")}, name="Visible device"
    )
    hidden_device = devices.async_get_or_create(
        config_entry_id=other.entry_id, identifiers={("zha", "secret")}, name="Secret device"
    )
    percent = registry.async_get_or_create(
        "sensor",
        origin.domain,
        "visible",
        config_entry=origin,
        device_id=visible_device.id,
        original_device_class=SensorDeviceClass.BATTERY,
    )
    binary = registry.async_get_or_create(
        "binary_sensor",
        origin.domain,
        "hidden_source",
        config_entry=origin,
        device_id=visible_device.id,
        original_device_class=BinarySensorDeviceClass.BATTERY,
    )
    orphan = registry.async_get_or_create(
        "sensor",
        other.domain,
        "unassigned",
        config_entry=other,
        original_device_class=SensorDeviceClass.BATTERY,
    )
    secret = registry.async_get_or_create(
        "sensor",
        other.domain,
        "secret",
        config_entry=other,
        device_id=hidden_device.id,
        original_device_class=SensorDeviceClass.BATTERY,
    )
    hass.states.async_set(percent.entity_id, "70", {ATTR_UNIT_OF_MEASUREMENT: "%"})
    hass.states.async_set(binary.entity_id, "on")
    hass.states.async_set(secret.entity_id, "0", {ATTR_UNIT_OF_MEASUREMENT: "%"})
    await hass.async_block_till_done()

    group = MockGroup().add_to_hass(hass)
    group.policy = {"entities": {"entity_ids": {percent.entity_id: {"read": True}}}}
    restricted = MockUser(groups=[group]).add_to_hass(hass)
    refresh_token = await hass.auth.async_create_refresh_token(
        restricted, client_id="https://example.com/"
    )
    token = hass.auth.async_create_access_token(refresh_token)
    client = await hass_ws_client(access_token=token)
    admin = await hass_ws_client()

    await admin.send_json({"id": 1, "type": f"{DOMAIN}/inventory"})
    result = (await admin.receive_json())["result"]
    by_device = {item["device_id"]: item for item in result["items"]}
    assert by_device[visible_device.id]["sets"][0]["status"] == "low"
    assert by_device[None]["unassigned"][0]["id"] == orphan.id
    assert hidden_device.id in by_device
    assert by_device[None]["status"] == "unavailable"
    assert by_device[None]["level"] is None

    listener_count = hass.bus.async_listeners().get(EVENT_USER_UPDATED, 0)
    await client.send_json({"id": 1, "type": f"{DOMAIN}/subscribe_inventory", "limit": 1})
    assert (await client.receive_json())["success"]
    event = (await client.receive_json())["event"]
    assert event["next_offset"] is None
    (item,) = event["items"]
    assert item["device_id"] == visible_device.id
    assert item["unassigned"] == []
    (battery_set,) = item["sets"]
    assert battery_set["status"] == "normal"
    assert battery_set["availability"] == "complete"
    assert [source["id"] for source in battery_set["sources"]] == [percent.id]

    areas = ar.async_get(hass)
    room = areas.async_create("Office")
    devices.async_update_device(visible_device.id, area_id=room.id)
    assert (await client.receive_json())["event"]["items"][0]["area"]["name"] == "Office"
    areas.async_update(room.id, name="Study")
    assert (await client.receive_json())["event"]["items"][0]["area"]["name"] == "Study"

    hass.states.async_set(binary.entity_id, "off")
    await hass.async_block_till_done()
    await client.send_json({"id": 2, "type": "ping"})
    assert (await client.receive_json())["type"] == "pong"

    await client.send_json({"id": 3, "type": f"{DOMAIN}/inventory", "limit": 201})
    assert not (await client.receive_json())["success"]
    await client.send_json({"id": 4, "type": f"{DOMAIN}/inventory", "user_id": "someone_else"})
    assert not (await client.receive_json())["success"]
    await client.send_json(
        {
            "id": 5,
            "type": f"{DOMAIN}/assign_source",
            "source_id": percent.id,
            "assignment": "Remote battery",
        }
    )
    assert not (await client.receive_json())["success"]
    await admin.send_json(
        {
            "id": 2,
            "type": f"{DOMAIN}/assign_source",
            "source_id": binary.id,
            "assignment": "Backup battery",
        }
    )
    assert (await admin.receive_json())["success"]

    # The visible set now has a complete identity, independent of the hidden source.
    event = (await client.receive_json())["event"]
    (visible_set,) = event["items"][0]["sets"]
    assert [source["id"] for source in visible_set["sources"]] == [percent.id]
    assert visible_set["parts"]["automatic"] == {"battery_type": None, "battery_quantity": None}

    assert await hass.config_entries.async_reload(entry.entry_id)
    assert not (await client.receive_json())["event"]["available"]
    assert (await client.receive_json())["event"]["available"]
    await admin.send_json({"id": 3, "type": f"{DOMAIN}/inventory"})
    result = (await admin.receive_json())["result"]
    by_device = {item["device_id"]: item for item in result["items"]}
    assert {item["assignment_id"] for item in by_device[visible_device.id]["sets"]} == {
        None,
        "Backup battery",
    }

    await admin.send_json(
        {
            "id": 4,
            "type": f"{DOMAIN}/assign_source",
            "source_id": binary.id,
            "assignment": "",
        }
    )
    assert (await admin.receive_json())["success"]
    await admin.send_json({"id": 5, "type": f"{DOMAIN}/inventory"})
    result = (await admin.receive_json())["result"]
    by_device = {item["device_id"]: item for item in result["items"]}
    assert by_device[visible_device.id]["unassigned"][0]["id"] == binary.id
    assert by_device[visible_device.id]["unassigned"][0]["status"] == "normal"

    await hass.auth.async_update_user(restricted, group_ids=[])
    event = (await client.receive_json())["event"]
    assert event == {"available": True, "items": [], "next_offset": None, "total": 0}

    await client.close()
    await hass.async_block_till_done()
    assert hass.bus.async_listeners().get(EVENT_USER_UPDATED, 0) == listener_count


async def test_registry_changes_update_association_and_availability(hass: HomeAssistant) -> None:
    entry = await _configure(hass)
    devices = dr.async_get(hass)
    registry = er.async_get(hass)
    areas = ar.async_get(hass)
    origin = MockConfigEntry(domain="mqtt")
    origin.add_to_hass(hass)
    other = MockConfigEntry(domain="zha")
    other.add_to_hass(hass)
    first = devices.async_get_or_create(
        config_entry_id=origin.entry_id, identifiers={("mqtt", "first")}
    )
    second = devices.async_get_or_create(
        config_entry_id=other.entry_id, identifiers={("zha", "second")}
    )
    room = areas.async_create("Living Room")
    devices.async_update_device(first.id, area_id=room.id)

    level = registry.async_get_or_create(
        "sensor",
        origin.domain,
        "a",
        config_entry=origin,
        device_id=first.id,
        original_device_class=SensorDeviceClass.BATTERY,
    )
    binary = registry.async_get_or_create(
        "binary_sensor",
        origin.domain,
        "b",
        config_entry=origin,
        device_id=first.id,
        original_device_class=BinarySensorDeviceClass.BATTERY,
    )
    other_level = registry.async_get_or_create(
        "sensor",
        other.domain,
        "c",
        config_entry=other,
        device_id=first.id,
        original_device_class=SensorDeviceClass.BATTERY,
    )
    hass.states.async_set(level.entity_id, "50", {ATTR_UNIT_OF_MEASUREMENT: "%"})
    await hass.async_block_till_done()
    assert len(entry.runtime_data.inventory.unassigned) == 3

    registry.async_update_entity(other_level.entity_id, device_id=second.id)
    await hass.async_block_till_done()
    sets = {battery_set.device_id: battery_set for battery_set in entry.runtime_data.inventory.sets}
    assert sets[first.id].status is BatteryStatus.NORMAL
    assert sets[first.id].availability is BatteryAvailability.PARTIAL
    assert sets[second.id].availability is BatteryAvailability.NO_DATA

    registry.async_update_entity(binary.entity_id, disabled_by=er.RegistryEntryDisabler.USER)
    await hass.async_block_till_done()
    sets = {battery_set.device_id: battery_set for battery_set in entry.runtime_data.inventory.sets}
    assert sets[first.id].availability is BatteryAvailability.COMPLETE

    registry.async_update_entity(binary.entity_id, disabled_by=None, device_class="door")
    await hass.async_block_till_done()
    assert len(entry.runtime_data.inventory.sets[0].readings) == 1
    registry.async_update_entity(binary.entity_id, device_class=None)
    await hass.async_block_till_done()
    sets = {battery_set.device_id: battery_set for battery_set in entry.runtime_data.inventory.sets}
    assert sets[first.id].availability is BatteryAvailability.PARTIAL


async def test_panel_registration_and_removal(hass: HomeAssistant) -> None:
    entry = await _configure(hass)
    assert async_panel_exists(hass, PANEL_PATH)
    await hass.config.async_update(language="es-MX")
    assert await hass.config_entries.async_reload(entry.entry_id)
    assert async_panel_exists(hass, PANEL_PATH)
    assert await hass.config_entries.async_unload(entry.entry_id)
    assert not async_panel_exists(hass, PANEL_PATH)


async def test_inventory_query_precedes_pagination_and_excludes_hidden_sources(
    hass: HomeAssistant, hass_ws_client: Callable[..., Awaitable[ClientWebSocketResponse]]
) -> None:
    await _configure(hass)
    registry = er.async_get(hass)
    devices = dr.async_get(hass)
    origin = MockConfigEntry(domain="mqtt")
    origin.add_to_hass(hass)
    allowed: dict[str, dict[str, bool]] = {}
    alpha_entity_id = ""
    for name, level, grant in (
        ("Zulu", "0", True),
        ("Secret", "1", False),
        ("Alpha", "60", True),
        ("Bravo", "80", True),
    ):
        device = devices.async_get_or_create(
            config_entry_id=origin.entry_id, identifiers={("mqtt", name)}, name=name
        )
        source = registry.async_get_or_create(
            "sensor",
            origin.domain,
            name,
            config_entry=origin,
            device_id=device.id,
            original_device_class=SensorDeviceClass.BATTERY,
        )
        hass.states.async_set(source.entity_id, level, {ATTR_UNIT_OF_MEASUREMENT: "%"})
        if grant:
            allowed[source.entity_id] = {"read": True}
        if name == "Alpha":
            alpha_entity_id = source.entity_id
    await hass.async_block_till_done()

    group = MockGroup().add_to_hass(hass)
    group.policy = {"entities": {"entity_ids": allowed}}
    user = MockUser(groups=[group]).add_to_hass(hass)
    token = await hass.auth.async_create_refresh_token(user, client_id="https://example.com/")
    client = await hass_ws_client(access_token=hass.auth.async_create_access_token(token))
    command = {"type": f"{DOMAIN}/inventory", "limit": 2}

    await client.send_json({"id": 1, **command})
    page = (await client.receive_json())["result"]
    assert [item["name"] for item in page["items"]] == ["Alpha", "Bravo"]
    assert page["total"] == 3
    assert page["next_offset"] == 2

    await client.send_json({"id": 2, **command, "offset": 2})
    page = (await client.receive_json())["result"]
    assert [item["name"] for item in page["items"]] == ["Zulu"]
    assert page["next_offset"] is None

    await client.send_json({"id": 3, **command, "sort": "desc"})
    page = (await client.receive_json())["result"]
    assert [item["name"] for item in page["items"]] == ["Zulu", "Bravo"]

    await client.send_json(
        {
            "id": 4,
            **command,
            "sort": "asc",
            "order_by": "level",
            "filters": {"states": ["critical", "normal"], "maximum": 70},
            "summary": True,
        }
    )
    page = (await client.receive_json())["result"]
    assert [item["name"] for item in page["items"]] == ["Zulu", "Alpha"]
    assert page["items"][0]["level"] == 0
    assert page["summary"]["inventory"] == 3
    assert page["summary"]["counts"]["critical"] == 1
    assert page["summary"]["counts"]["pending_attention"] == 0

    await client.send_json({"id": 5, **command, "order_by": "status", "offset": 1, "limit": 1})
    page = (await client.receive_json())["result"]
    assert [item["name"] for item in page["items"]] == ["Alpha"]

    await client.send_json({"id": 6, **command, "search": "SECRET", "low_only": True})
    page = (await client.receive_json())["result"]
    assert page["items"] == []
    assert page["total"] == 0
    assert page["next_offset"] is None

    await client.send_json({"id": 7, **command, "search": "zULu"})
    page = (await client.receive_json())["result"]
    assert [item["name"] for item in page["items"]] == ["Zulu"]

    await client.send_json(
        {
            "id": 8,
            **command,
            "group_by": "level",
            "limit": 1,
            "summary": True,
            "filters": {"maximum": 80.5},
        }
    )
    page = (await client.receive_json())["result"]
    assert [item["name"] for item in page["items"]] == ["Zulu"]
    assert page["items"][0]["group"] == "20"
    assert page["summary"]["groups"] == {"20": 1, "80": 2}
    assert page["summary"]["attention"] == {
        "critical": 1,
        "low": 0,
        "normal": 2,
        "unknown": 0,
        "unavailable": 0,
        "no_data": 0,
    }

    await client.send_json(
        {"id": 9, "type": f"{DOMAIN}/subscribe_inventory", "limit": 1, "low_only": True}
    )
    assert (await client.receive_json())["success"]
    page = (await client.receive_json())["event"]
    assert [item["name"] for item in page["items"]] == ["Zulu"]
    assert page["total"] == 1
    hass.states.async_set(alpha_entity_id, "10", {ATTR_UNIT_OF_MEASUREMENT: "%"})
    page = (await client.receive_json())["event"]
    assert [item["name"] for item in page["items"]] == ["Alpha"]
    assert page["total"] == 2
    assert page["next_offset"] == 1


async def test_pending_attention_is_separate_from_confirmed_sets(
    hass: HomeAssistant, hass_ws_client: Callable[..., Awaitable[ClientWebSocketResponse]]
) -> None:
    await _configure(hass)
    origin = MockConfigEntry(domain="template")
    origin.add_to_hass(hass)
    source = er.async_get(hass).async_get_or_create(
        "sensor",
        origin.domain,
        "pending-zero",
        config_entry=origin,
        original_device_class=SensorDeviceClass.BATTERY,
    )
    hass.states.async_set(source.entity_id, "0", {ATTR_UNIT_OF_MEASUREMENT: "%"})
    await hass.async_block_till_done()

    admin = await hass_ws_client()
    await admin.send_json({"id": 1, "type": f"{DOMAIN}/inventory", "summary": True})
    result = (await admin.receive_json())["result"]
    (item,) = result["items"]
    assert item["level"] == 0
    assert item["status"] == "critical"
    assert item["sets"] == []
    counts = result["summary"]["counts"]
    assert counts["critical"] == counts["sets"] == 0
    assert counts["pending_attention"] == 1


async def test_information_links_remain_read_only_and_permission_filtered(
    hass: HomeAssistant, hass_ws_client: Callable[..., Awaitable[ClientWebSocketResponse]]
) -> None:
    entry = await _configure(hass)
    registry = er.async_get(hass)
    origin = MockConfigEntry(domain="mqtt")
    origin.add_to_hass(hass)
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=origin.entry_id, identifiers={("mqtt", "backup-power")}
    )
    battery = registry.async_get_or_create(
        "sensor",
        origin.domain,
        "battery",
        config_entry=origin,
        device_id=device.id,
        original_device_class=SensorDeviceClass.BATTERY,
    )
    runtime = registry.async_get_or_create(
        "sensor",
        origin.domain,
        "runtime",
        config_entry=origin,
        device_id=device.id,
    )
    hass.states.async_set(battery.entity_id, "90", {ATTR_UNIT_OF_MEASUREMENT: "%"})
    hass.states.async_set(runtime.entity_id, "24", {ATTR_UNIT_OF_MEASUREMENT: "min"})
    await hass.async_block_till_done()

    admin = await hass_ws_client()
    options = {"type": f"{DOMAIN}/information_options", "device_id": device.id}
    save = {"type": f"{DOMAIN}/save_information", "device_id": device.id, "expected": []}
    fields = [{"id": runtime.id, "label": "Autonomy"}]
    await admin.send_json({"id": 1, **options})
    (row,) = (await admin.receive_json())["result"]
    assert row["id"] == runtime.id
    assert row["value"] == "24"
    await admin.send_json({"id": 2, **save, "fields": fields})
    assert (await admin.receive_json())["success"]
    await admin.send_json({"id": 3, **save, "fields": []})
    assert not (await admin.receive_json())["success"]

    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    await admin.send_json({"id": 4, "type": f"{DOMAIN}/inventory"})
    (item,) = (await admin.receive_json())["result"]["items"]
    assert item["level"] == 90
    assert item["status"] == "normal"
    assert item["information"][0]["label"] == "Autonomy"
    assert item["information"][0]["unit"] == "min"

    group = MockGroup().add_to_hass(hass)
    group.policy = {"entities": {"entity_ids": {battery.entity_id: {"read": True}}}}
    restricted = MockUser(groups=[group]).add_to_hass(hass)
    token = await hass.auth.async_create_refresh_token(restricted, client_id="https://example.com/")
    client = await hass_ws_client(access_token=hass.auth.async_create_access_token(token))
    await client.send_json({"id": 1, "type": f"{DOMAIN}/inventory"})
    (item,) = (await client.receive_json())["result"]["items"]
    assert item["information"] == []
    await client.send_json({"id": 2, **options})
    assert not (await client.receive_json())["success"]
    await client.send_json({"id": 3, **save, "fields": []})
    assert not (await client.receive_json())["success"]


def test_availability_facets_for_projected_battery_readings() -> None:
    readings: dict[str, list[tuple[str, int | None, str]]] = {
        "complete": [("normal", 90, "percent"), ("low", None, "binary")],
        "partial": [("unknown", None, "percent"), ("normal", None, "binary")],
        "unknown": [("unknown", None, "percent")],
        "unavailable": [("unavailable", None, "binary")],
    }
    rows = [
        {
            "device_id": name,
            "name": name,
            "area": None,
            "sets": [],
            "unassigned": [
                {
                    "status": status,
                    "percent": level,
                    "kind": kind,
                    "origin": None,
                    "name": name,
                    "entity_id": f"sensor.{name}",
                }
                for status, level, kind in sources
            ],
        }
        for name, sources in readings.items()
    ]
    query = {
        "search": "",
        "filters": {},
        "order_by": "device",
        "sort": "asc",
        "summary": True,
        "offset": 0,
        "limit": 1,
        "low_only": False,
    }
    summary = _query_rows(rows, query)["summary"]
    assert summary["options"]["availability"] == sorted(readings)
    for availability in readings:
        result = _query_rows(rows, {**query, "filters": {"availability": [availability]}})
        (row,) = result["items"]
        assert row["name"] == row["availability"] == availability
        assert result["total"] == 1
        if availability == "complete":
            assert row["level"] == 90
            assert row["status"] == "low"
        else:
            assert row["level"] is None


async def test_catalog_override_exact_values_survive_reload(
    hass: HomeAssistant, hass_ws_client: Callable[..., Awaitable[ClientWebSocketResponse]]
) -> None:
    entry = await _configure(hass)
    registry = er.async_get(hass)
    devices = dr.async_get(hass)
    origin = MockConfigEntry(domain="mqtt")
    origin.add_to_hass(hass)
    device = devices.async_get_or_create(
        config_entry_id=origin.entry_id,
        identifiers={("mqtt", "catalog-window")},
        manufacturer="0x117c",
        model="IKEA of Sweden PARASOLL Door/Wi",
    )
    battery = registry.async_get_or_create(
        "sensor",
        origin.domain,
        "catalog-battery",
        config_entry=origin,
        device_id=device.id,
        original_device_class=SensorDeviceClass.BATTERY,
    )
    hass.states.async_set(battery.entity_id, "90", {ATTR_UNIT_OF_MEASUREMENT: "%"})
    await hass.async_block_till_done()
    admin = await hass_ws_client()
    missing = {"battery_type": None, "battery_quantity": None}
    fixed = {"battery_type": "AAA", "battery_quantity": 1}

    async def inventory(request_id: int) -> dict[str, object]:
        await admin.send_json({"id": request_id, "type": f"{DOMAIN}/inventory"})
        (item,) = (await admin.receive_json())["result"]["items"]
        (battery_set,) = item["sets"]
        return cast(dict[str, object], battery_set["parts"])

    save = {"type": f"{DOMAIN}/save_battery_parts", "device_id": device.id}
    assert (await inventory(1))["automatic"] == {"battery_type": "AAA", "battery_quantity": 1}
    await admin.send_json(
        {
            "id": 2,
            **save,
            "changes": [
                {"id": None, "sources": [battery.id], "manual": fixed, "expected": missing},
            ],
        }
    )
    assert (await admin.receive_json())["success"]
    await admin.send_json(
        {
            "id": 3,
            **save,
            "changes": [
                {"id": None, "sources": [battery.id], "manual": missing, "expected": missing},
            ],
        }
    )
    assert not (await admin.receive_json())["success"]
    assert await hass.config_entries.async_reload(entry.entry_id)
    devices.async_update_device(device.id, manufacturer="_TYST11_jeaxp72v", model="eaxp72v")
    await hass.async_block_till_done()
    parts = await inventory(4)
    assert parts["automatic"] == {"battery_type": "AA", "battery_quantity": 2}
    assert parts["manual"] == fixed

    group = MockGroup().add_to_hass(hass)
    group.policy = {"entities": {"entity_ids": {battery.entity_id: {"read": True}}}}
    restricted = MockUser(groups=[group]).add_to_hass(hass)
    token = await hass.auth.async_create_refresh_token(restricted, client_id="https://example.com/")
    client = await hass_ws_client(access_token=hass.auth.async_create_access_token(token))
    await client.send_json(
        {
            "id": 1,
            **save,
            "changes": [
                {"id": None, "sources": [battery.id], "manual": missing, "expected": fixed},
            ],
        }
    )
    assert not (await client.receive_json())["success"]

    await admin.send_json(
        {
            "id": 5,
            **save,
            "changes": [
                {"id": None, "sources": [battery.id], "manual": missing, "expected": fixed},
            ],
        }
    )
    assert (await admin.receive_json())["success"]
    assert (await inventory(6))["manual"] == missing

    second = registry.async_get_or_create(
        "sensor",
        origin.domain,
        "catalog-second",
        config_entry=origin,
        device_id=device.id,
        original_device_class=SensorDeviceClass.BATTERY,
    )
    hass.states.async_set(second.entity_id, "45", {ATTR_UNIT_OF_MEASUREMENT: "%"})
    await hass.async_block_till_done()
    await admin.send_json({"id": 7, "type": f"{DOMAIN}/inventory"})
    (ambiguous,) = (await admin.receive_json())["result"]["items"]
    assert ambiguous["sets"] == []
    assert len(ambiguous["unassigned"]) == 2

    for request_id, source_id, name in ((8, battery.id, "Front"), (9, second.id, "Rear")):
        await admin.send_json(
            {
                "id": request_id,
                "type": f"{DOMAIN}/assign_source",
                "source_id": source_id,
                "assignment": name,
            }
        )
        assert (await admin.receive_json())["success"]
    await admin.send_json(
        {
            "id": 10,
            **save,
            "changes": [
                {"id": "Front", "sources": [second.id], "manual": fixed, "expected": missing},
            ],
        }
    )
    assert not (await admin.receive_json())["success"]
    await admin.send_json(
        {
            "id": 11,
            **save,
            "changes": [
                {"id": "Front", "sources": [battery.id], "manual": fixed, "expected": missing},
            ],
        }
    )
    assert (await admin.receive_json())["success"]
    await admin.send_json({"id": 12, "type": f"{DOMAIN}/inventory"})
    (item,) = (await admin.receive_json())["result"]["items"]
    mapped = {row["assignment_id"]: row["parts"] for row in item["sets"]}
    assert mapped["Front"]["automatic"] == mapped["Rear"]["automatic"] == missing
    assert mapped["Front"]["manual"] == fixed
    assert mapped["Rear"]["manual"] == missing

    # Simulate the v1 partial payload accepted before the joint mode.
    assert await hass.config_entries.async_unload(entry.entry_id)
    legacy: dict[str, str | int | None] = {"battery_type": None, "battery_quantity": 2}
    store: Store[dict[str, dict[str, dict[str, str | int | None]]]] = Store(
        hass, 1, f"{DOMAIN}.battery_parts", atomic_writes=True
    )
    await store.async_save({device.id: {"Front": legacy}})
    assert await hass.config_entries.async_setup(entry.entry_id)
    await admin.send_json({"id": 13, "type": f"{DOMAIN}/inventory"})
    (item,) = (await admin.receive_json())["result"]["items"]
    mapped = {row["assignment_id"]: row["parts"] for row in item["sets"]}
    assert mapped["Front"]["manual"] == legacy
    await admin.send_json(
        {
            "id": 14,
            **save,
            "changes": [
                {"id": "Front", "sources": [battery.id], "manual": legacy, "expected": legacy},
            ],
        }
    )
    assert not (await admin.receive_json())["success"]
    await admin.send_json(
        {
            "id": 15,
            **save,
            "changes": [
                {"id": "Front", "sources": [battery.id], "manual": fixed, "expected": legacy},
            ],
        }
    )
    assert (await admin.receive_json())["success"]


async def test_orphan_customization_and_authenticated_action(
    hass: HomeAssistant, hass_ws_client: Callable[..., Awaitable[ClientWebSocketResponse]]
) -> None:
    entry = await _configure(hass)
    origin = MockConfigEntry(domain="sensor")
    origin.add_to_hass(hass)
    registry = er.async_get(hass)
    sensor = registry.async_get_or_create(
        "sensor",
        origin.domain,
        "orphan-identity",
        config_entry=origin,
        original_device_class=SensorDeviceClass.BATTERY,
        original_name="Original sensor",
    )
    hass.states.async_set(sensor.entity_id, "2", {ATTR_UNIT_OF_MEASUREMENT: "%"})
    await hass.async_block_till_done()
    client = await hass_ws_client()
    missing = {"battery_type": None, "battery_quantity": None}
    fixed = {"battery_type": "AA", "battery_quantity": 2}
    identity = f"source:{sensor.id}"
    await client.send_json(
        {
            "id": 1,
            "type": f"{DOMAIN}/save_battery_parts",
            "device_id": identity,
            "changes": [
                {"id": None, "sources": [sensor.id], "manual": fixed, "expected": missing},
            ],
        }
    )
    assert (await client.receive_json())["success"]
    await client.send_json(
        {
            "id": 2,
            "type": f"{DOMAIN}/save_battery_name",
            "key": identity,
            "name": "Window",
            "expected": "",
        }
    )
    assert (await client.receive_json())["success"]
    renamed = registry.async_update_entity(sensor.entity_id, new_entity_id="sensor.renamed")
    hass.states.async_set(renamed.entity_id, "2", {ATTR_UNIT_OF_MEASUREMENT: "%"})
    await hass.async_block_till_done()
    assert await hass.config_entries.async_reload(entry.entry_id)

    group = MockGroup().add_to_hass(hass)
    group.policy = {"entities": {"entity_ids": {renamed.entity_id: {"read": True}}}}
    reader = MockUser(groups=[group]).add_to_hass(hass)
    denied = MockUser(groups=[]).add_to_hass(hass)

    async def get_batteries(
        context: Context | None = None, status: str = "attention"
    ) -> dict[str, Any]:
        result = await hass.services.async_call(
            DOMAIN,
            "get_batteries",
            {"status": status},
            blocking=True,
            context=context,
            return_response=True,
        )
        assert result is not None
        return result

    result = await get_batteries(Context(user_id=reader.id))
    assert result["count"] == 0
    assert result["pending_count"] == 1
    assert result["attention_required"]
    (reading,) = result["pending"]
    assert reading["id"] == sensor.id
    assert reading["name"] == "Window"
    assert reading["original_name"] == "Original sensor"
    assert reading["battery_quantity"] == 2
    assert reading["source"]["entity_id"] == renamed.entity_id
    assert (await get_batteries(Context(user_id=denied.id)))["pending_count"] == 0
    assert (await get_batteries(Context(user_id=reader.id), "normal"))["pending_count"] == 0
    with pytest.raises(Unauthorized):
        await get_batteries()
    assert await hass.config_entries.async_unload(entry.entry_id)
    with pytest.raises(HomeAssistantError) as error:
        await get_batteries(Context(user_id=reader.id))
    assert error.value.translation_key == "inventory_unavailable"
