"""Observe native Home Assistant battery sources for one config entry."""

from collections.abc import Callable

from homeassistant.components.binary_sensor import BinarySensorDeviceClass
from homeassistant.components.sensor import SensorDeviceClass
from homeassistant.const import ATTR_UNIT_OF_MEASUREMENT
from homeassistant.core import Event, EventStateChangedData, HomeAssistant, State, callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.event import async_track_state_change_event

from .discovery import Inventory, Reading, Source, SourceKind, group_readings, read_source

BATTERY_CLASSES = {
    "sensor": SensorDeviceClass.BATTERY,
    "binary_sensor": BinarySensorDeviceClass.BATTERY,
}


def _source_kind(entry: er.RegistryEntry) -> SourceKind | None:
    if entry.disabled or (expected := BATTERY_CLASSES.get(entry.domain)) is None:
        return None
    if (entry.device_class or entry.original_device_class) != expected:
        return None
    return SourceKind.PERCENT if entry.domain == "sensor" else SourceKind.BINARY


def _reading(source: Source, state: State | None) -> Reading:
    if state is None:
        return read_source(source, None)
    unit = state.attributes.get(ATTR_UNIT_OF_MEASUREMENT)
    return read_source(source, state.state, unit if isinstance(unit, str) else None)


class BatteryManager:
    """Track only compatible registered battery entities."""

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass
        self.entities = er.async_get(hass)
        self.devices = dr.async_get(hass)
        self._readings: dict[str, Reading] = {}
        self._registry_unsubscribers: list[Callable[[], None]] = []
        self._state_unsubscribe: Callable[[], None] | None = None

    @property
    def inventory(self) -> Inventory:
        """Build the current device-centric projection from tracked readings."""
        return group_readings(self._readings.values())

    @callback
    def async_start(self) -> None:
        """Start tracking registry changes and seed the inventory."""
        self._registry_unsubscribers.append(
            self.hass.bus.async_listen(er.EVENT_ENTITY_REGISTRY_UPDATED, self._entity_changed)
        )
        self._registry_unsubscribers.append(
            self.hass.bus.async_listen(dr.EVENT_DEVICE_REGISTRY_UPDATED, self._device_changed)
        )
        self._rebuild()

    @callback
    def async_close(self) -> None:
        """Release all listeners and discard the current telemetry."""
        for unsubscribe in self._registry_unsubscribers:
            unsubscribe()
        self._registry_unsubscribers.clear()
        if self._state_unsubscribe is not None:
            self._state_unsubscribe()
            self._state_unsubscribe = None
        self._readings.clear()

    @callback
    def _entity_changed(self, event: Event[er.EventEntityRegistryUpdatedData]) -> None:
        entity_id = event.data["entity_id"]
        data = event.data
        old_entity_id = data.get("old_entity_id") if data["action"] == "update" else None
        entry = self.entities.async_get(entity_id)
        if (
            entity_id in self._readings
            or (old_entity_id is not None and old_entity_id in self._readings)
            or (entry is not None and _source_kind(entry) is not None)
        ):
            self._rebuild()

    @callback
    def _device_changed(self, event: Event[dr.EventDeviceRegistryUpdatedData]) -> None:
        if event.data["action"] != "update":
            self._rebuild()

    @callback
    def _rebuild(self) -> None:
        if not self._registry_unsubscribers:
            return

        readings: dict[str, Reading] = {}
        for entry in self.entities.entities.values():
            if (kind := _source_kind(entry)) is None:
                continue
            device_id = entry.device_id
            if device_id is not None and self.devices.async_get(device_id) is None:
                device_id = None
            source = Source(
                entry.id,
                entry.entity_id,
                device_id,
                entry.config_entry_id,
                entry.config_subentry_id,
                kind,
            )
            readings[source.entity_id] = _reading(source, self.hass.states.get(source.entity_id))

        if readings.keys() != self._readings.keys():
            if self._state_unsubscribe is not None:
                self._state_unsubscribe()
            self._state_unsubscribe = (
                async_track_state_change_event(self.hass, readings, self._state_changed)
                if readings
                else None
            )
        self._readings = readings

    @callback
    def _state_changed(self, event: Event[EventStateChangedData]) -> None:
        entity_id = event.data["entity_id"]
        if (previous := self._readings.get(entity_id)) is not None:
            self._readings[entity_id] = _reading(previous.source, event.data["new_state"])
