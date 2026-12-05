"""Exercise the integration with the official in-memory Home Assistant fixtures."""

from typing import cast

from homeassistant import config_entries
from homeassistant.components.binary_sensor import BinarySensorDeviceClass
from homeassistant.components.sensor import SensorDeviceClass
from homeassistant.const import ATTR_UNIT_OF_MEASUREMENT
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.translation import async_get_translations

from custom_components.device_battery_manager import BatteryConfigEntry
from custom_components.device_battery_manager.const import DOMAIN
from custom_components.device_battery_manager.discovery import BatteryStatus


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
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id, identifiers={(DOMAIN, "fixture-device")}
    )
    percent = entity_registry.async_get_or_create(
        "sensor",
        DOMAIN,
        "fixture-percent",
        config_entry=entry,
        device_id=device.id,
        original_device_class=SensorDeviceClass.BATTERY,
        suggested_object_id="fixture_percent",
    )
    binary = entity_registry.async_get_or_create(
        "binary_sensor",
        DOMAIN,
        "fixture-binary",
        config_entry=entry,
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

    hass.states.async_set(percent.entity_id, "75", {ATTR_UNIT_OF_MEASUREMENT: "%"})
    hass.states.async_set(binary.entity_id, "on")
    await hass.async_block_till_done()
    assert original_manager.inventory.sets[0].status is BatteryStatus.LOW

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
