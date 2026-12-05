"""Observe native Home Assistant battery sources for one config entry."""

from asyncio import Handle, Lock
from collections.abc import Callable

from homeassistant.components.binary_sensor import BinarySensorDeviceClass
from homeassistant.components.sensor import SensorDeviceClass
from homeassistant.const import ATTR_UNIT_OF_MEASUREMENT
from homeassistant.core import Event, EventStateChangedData, HomeAssistant, State, callback
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.helpers.storage import Store

from .const import DOMAIN, SIGNAL_INVENTORY_CHANGED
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
        self._state_unsubscribers: dict[str, Callable[[], None]] = {}
        self._pending_update: Handle | None = None
        self._assignments: dict[str, str] = {}
        self._store: Store[dict[str, str]] = Store(
            hass, 1, f"{DOMAIN}.assignments", atomic_writes=True
        )
        self._settings_lock = Lock()
        self._accept_updates = True

    @property
    def inventory(self) -> Inventory:
        """Build the unfiltered projection for trusted internal consumers."""
        return group_readings(self._readings.values(), self._assignments)

    def visible_inventory(self, can_read: Callable[[str], bool]) -> Inventory:
        """Group only readings the calling user may see."""
        return group_readings(
            (reading for entity_id, reading in self._readings.items() if can_read(entity_id)),
            self._assignments,
        )

    async def async_load_settings(self) -> None:
        """Load the user-provided physical set assignments."""
        self._assignments = await self._store.async_load() or {}

    async def async_assign(
        self, source_id: str, assignment: str | None, can_edit: Callable[[str], bool]
    ) -> bool:
        """Write one authorized assignment atomically."""
        async with self._settings_lock:
            entry = self.entities.async_get(source_id)
            if (
                not self._accept_updates
                or entry is None
                or (reading := self._readings.get(entry.entity_id)) is None
                or reading.source.device_id is None
                or not can_edit(entry.entity_id)
            ):
                return False
            updated = self._assignments.copy()
            if assignment is None:
                updated.pop(source_id, None)
            else:
                updated[source_id] = assignment
            if updated != self._assignments:
                await self._store.async_save(updated)
                if await self._store.async_load() != updated:
                    return False
                self._assignments = updated
                self._notify()
            return True

    async def async_stop_settings(self) -> None:
        """Wait for an active settings write and reject new writes."""
        self._accept_updates = False
        async with self._settings_lock:
            pass

    @callback
    def async_start(self) -> None:
        """Start tracking registry changes and seed the inventory."""
        self._registry_unsubscribers = [
            self.hass.bus.async_listen(er.EVENT_ENTITY_REGISTRY_UPDATED, self._entity_changed),
            self.hass.bus.async_listen(dr.EVENT_DEVICE_REGISTRY_UPDATED, self._device_changed),
            self.hass.bus.async_listen(ar.EVENT_AREA_REGISTRY_UPDATED, self._area_changed),
        ]
        for entry in self.entities.entities.values():
            self._sync_source(entry.entity_id)

    @callback
    def async_close(self) -> None:
        """Release all listeners and discard the current telemetry."""
        for unsubscribe in self._registry_unsubscribers:
            unsubscribe()
        self._registry_unsubscribers.clear()
        for unsubscribe in self._state_unsubscribers.values():
            unsubscribe()
        self._state_unsubscribers.clear()
        if self._pending_update is not None:
            self._pending_update.cancel()
            self._pending_update = None
        self._readings.clear()

    @callback
    def _notify(self) -> None:
        """Coalesce device and entity events in the same event-loop turn."""
        if self._pending_update is None and self._registry_unsubscribers:
            self._pending_update = self.hass.loop.call_soon(self._publish)

    @callback
    def _publish(self) -> None:
        self._pending_update = None
        async_dispatcher_send(self.hass, SIGNAL_INVENTORY_CHANGED)

    @callback
    def _entity_changed(self, event: Event[er.EventEntityRegistryUpdatedData]) -> None:
        if not self._registry_unsubscribers:
            return
        data = event.data
        entity_id = data["entity_id"]
        old_entity_id = data.get("old_entity_id") if data["action"] == "update" else None
        was_tracked = entity_id in self._readings
        if old_entity_id is not None:
            was_tracked |= old_entity_id in self._readings
            self._sync_source(old_entity_id)
        self._sync_source(entity_id)
        if was_tracked or entity_id in self._readings:
            self._notify()

    @callback
    def _device_changed(self, event: Event[dr.EventDeviceRegistryUpdatedData]) -> None:
        if not self._registry_unsubscribers:
            return
        device_id = event.data["device_id"]
        previously_attached = {
            reading.source.entity_id
            for reading in self._readings.values()
            if reading.source.device_id == device_id
        }
        if event.data["action"] == "update":
            if previously_attached:
                self._notify()
            return
        candidates = previously_attached | {
            entry.entity_id
            for entry in er.async_entries_for_device(self.entities, device_id)
            if _source_kind(entry) is not None
        }
        for entity_id in candidates:
            self._sync_source(entity_id)
        if candidates:
            self._notify()

    @callback
    def _area_changed(self, event: Event[ar.EventAreaRegistryUpdatedData]) -> None:
        if self._readings:
            self._notify()

    @callback
    def _sync_source(self, entity_id: str) -> None:
        entry = self.entities.async_get(entity_id)
        if entry is None or (kind := _source_kind(entry)) is None:
            self._readings.pop(entity_id, None)
            if (unsubscribe := self._state_unsubscribers.pop(entity_id, None)) is not None:
                unsubscribe()
            return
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
        self._readings[entity_id] = _reading(source, self.hass.states.get(entity_id))
        if entity_id not in self._state_unsubscribers:
            self._state_unsubscribers[entity_id] = async_track_state_change_event(
                self.hass, entity_id, self._state_changed
            )

    @callback
    def _state_changed(self, event: Event[EventStateChangedData]) -> None:
        entity_id = event.data["entity_id"]
        if (previous := self._readings.get(entity_id)) is not None:
            reading = _reading(previous.source, event.data["new_state"])
            if reading != previous:
                self._readings[entity_id] = reading
                self._notify()
