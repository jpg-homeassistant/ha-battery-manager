"""Observe native Home Assistant battery sources for one config entry."""

import logging
from asyncio import Handle, Lock
from collections.abc import Callable
from functools import lru_cache, partial
from typing import TypedDict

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

from .battery_catalog import Catalog, Match, Parts, load_catalog, lookup, unknown_parts
from .const import DOMAIN, SIGNAL_INVENTORY_CHANGED
from .discovery import (
    Inventory,
    Reading,
    Source,
    SourceKind,
    group_readings,
    read_source,
)


class InformationField(TypedDict):
    """A read-only registry link and its optional user label."""

    id: str
    label: str


class PartsChange(TypedDict):
    """Compare-and-set update to one physical set."""

    id: str | None
    manual: Parts
    expected: Parts
    sources: list[str]


_LOGGER = logging.getLogger(__name__)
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
        self._information: dict[str, list[InformationField]] = {}
        self._information_store: Store[dict[str, list[InformationField]]] = Store(
            hass, 1, f"{DOMAIN}.information", atomic_writes=True
        )
        self._information_ids: set[str] = set()
        self._information_unsubscribe: Callable[[], None] | None = None
        self._catalog: Catalog = {}
        self._catalog_match = lru_cache(maxsize=1024)(partial(lookup, self._catalog))
        self._parts: dict[str, dict[str, Parts]] = {}
        self._parts_store: Store[dict[str, dict[str, Parts]]] = Store(
            hass, 1, f"{DOMAIN}.battery_parts", atomic_writes=True
        )
        self._names: dict[str, str] = {}
        self._names_store: Store[dict[str, str]] = Store(
            hass, 1, f"{DOMAIN}.battery_names", atomic_writes=True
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
        self._information = await self._information_store.async_load() or {}
        self._parts = await self._parts_store.async_load() or {}
        self._names = await self._names_store.async_load() or {}
        try:
            catalog = await self.hass.async_add_executor_job(load_catalog)
            self._catalog_match = lru_cache(maxsize=1024)(partial(lookup, catalog))
        except (OSError, ValueError, RecursionError) as err:
            _LOGGER.warning("Automatic battery catalog unavailable: %s", err)

    def battery_sets(self, device_ids: set[str]) -> Inventory:
        """Resolve physical identity using all sources, limited to requested devices."""
        return group_readings(
            (
                reading
                for reading in self._readings.values()
                if reading.source.device_id in device_ids
            ),
            self._assignments,
        )

    def manual_parts(self, device_id: str, assignment: str | None) -> Parts:
        """Read a set override without substituting catalog values."""
        return self._parts.get(device_id, {}).get(assignment or "", unknown_parts())

    def automatic_parts(self, device_id: str) -> Match:
        """Resolve the current device metadata through the in-memory catalog index."""
        device = self.devices.async_get(device_id)
        if not isinstance(device, dr.DeviceEntry):
            return Match()
        return self._catalog_match(
            device.manufacturer, device.model, device.model_id, device.hw_version
        )

    def _orphan(self, registry_id: str) -> Reading | None:
        return next(
            (
                reading
                for reading in self._readings.values()
                if reading.source.registry_id == registry_id and reading.source.device_id is None
            ),
            None,
        )

    def battery_name(self, key: str) -> str:
        """Return the shared label for an inventory item."""
        return self._names.get(key, "")

    async def async_save_name(
        self, key: str, name: str, expected: str, can_edit: Callable[[str], bool]
    ) -> bool:
        """Save a label only when the complete current item is writable."""
        async with self._settings_lock:
            if not self._accept_updates or expected != self.battery_name(key):
                return False
            if key.startswith("source:"):
                orphan = self._orphan(key.removeprefix("source:"))
                sources = [orphan.source.entity_id] if orphan is not None else []
            else:
                sources = [
                    reading.source.entity_id
                    for reading in self._readings.values()
                    if reading.source.device_id == key
                ]
            if not sources or not all(can_edit(entity_id) for entity_id in sources):
                return False
            updated = self._names.copy()
            if name:
                updated[key] = name
            else:
                updated.pop(key, None)
            if updated != self._names:
                await self._names_store.async_save(updated)
                if await self._names_store.async_load() != updated:
                    return False
                self._names = updated
                self._notify()
            return True

    async def async_save_parts(
        self, device_id: str, changes: list[PartsChange], can_edit: Callable[[str], bool]
    ) -> bool:
        """Save complete overrides for authorized sets or an unassociated reading."""
        async with self._settings_lock:
            if not self._accept_updates:
                return False
            eligible: dict[str | None, list[str]] = {}
            if device_id.startswith("source:"):
                orphan = self._orphan(device_id.removeprefix("source:"))
                if orphan is not None and can_edit(orphan.source.entity_id):
                    eligible[None] = [orphan.source.registry_id]
            else:
                eligible = {
                    row.assignment_id: sorted(
                        reading.source.registry_id for reading in row.readings
                    )
                    for row in self.battery_sets({device_id}).sets
                    if all(can_edit(reading.source.entity_id) for reading in row.readings)
                }
            ids = {change["id"] for change in changes}
            if len(ids) != len(changes) or not ids <= eligible.keys():
                return False
            updated = self._parts.copy()
            sets = updated.get(device_id, {}).copy()
            for change in changes:
                assignment = change["id"]
                current_sources = eligible[assignment]
                if current_sources != sorted(change["sources"]) or (
                    self.manual_parts(device_id, assignment) != change["expected"]
                ):
                    return False
                manual = change["manual"]
                specified = sum(value is not None for value in manual.values())
                if specified == 1:
                    return False
                if specified == 2:
                    sets[assignment or ""] = manual
                else:
                    sets.pop(assignment or "", None)
            if sets:
                updated[device_id] = sets
            else:
                updated.pop(device_id, None)
            if updated != self._parts:
                await self._parts_store.async_save(updated)
                if await self._parts_store.async_load() != updated:
                    return False
                self._parts = updated
                self._notify()
            return True

    def has_readable_battery(self, device_id: str, can_read: Callable[[str], bool]) -> bool:
        """Check access to the battery-bearing device via its visible sources."""
        return any(
            row.source.device_id == device_id and can_read(row.source.entity_id)
            for row in self._readings.values()
        )

    def information(
        self, device_id: str, can_read: Callable[[str], bool], *, candidates: bool = False
    ) -> list[dict[str, str]]:
        """Project only eligible registered entities on this battery-bearing device."""
        saved = self._information.get(device_id, [])
        entries: list[tuple[er.RegistryEntry | None, str]]
        if candidates:
            labels = {row["id"]: row["label"] for row in saved}
            entries = [
                (entry, labels.get(entry.id, ""))
                for entry in er.async_entries_for_device(self.entities, device_id)
            ]
        else:
            entries = [(self.entities.async_get(row["id"]), row["label"]) for row in saved]
        result = []
        for entry, label in entries:
            if (
                entry is None
                or entry.device_id != device_id
                or entry.disabled
                or entry.domain not in {"sensor", "binary_sensor"}
                or _source_kind(entry) is not None
                or not can_read(entry.entity_id)
            ):
                continue
            state = self.hass.states.get(entry.entity_id)
            unit = state.attributes.get(ATTR_UNIT_OF_MEASUREMENT) if state else None
            result.append(
                {
                    "id": entry.id,
                    "entity_id": entry.entity_id,
                    "label": label,
                    "name": (
                        entry.name or entry.original_name or state and state.name or entry.entity_id
                    ),
                    "value": state.state if state else "unavailable",
                    "unit": unit if isinstance(unit, str) else "",
                }
            )
        return result

    async def async_save_information(
        self,
        device_id: str,
        fields: list[InformationField],
        expected: list[InformationField],
        can_edit: Callable[[str], bool],
    ) -> bool:
        """Replace the visible set of links, keeping links outside the caller's access."""
        async with self._settings_lock:
            if not self._accept_updates or not self.has_readable_battery(device_id, can_edit):
                return False
            options = self.information(device_id, can_edit, candidates=True)
            available = {row["id"] for row in options}
            current = [
                row for row in self._information.get(device_id, []) if row["id"] in available
            ]
            if current != expected:
                return False
            ids = {row["id"] for row in fields}
            if len(ids) != len(fields) or not ids <= available:
                return False
            hidden = [
                row
                for row in self._information.get(device_id, [])
                if (entry := self.entities.async_get(row["id"])) is not None
                and entry.device_id == device_id
                and not can_edit(entry.entity_id)
            ]
            if len(fields) + len(hidden) > 16:
                return False
            updated = self._information.copy()
            if fields or hidden:
                updated[device_id] = [*fields, *hidden]
            else:
                updated.pop(device_id, None)
            if updated != self._information:
                await self._information_store.async_save(updated)
                if await self._information_store.async_load() != updated:
                    return False
                self._information = updated
                self._sync_information()
                self._notify()
            return True

    @callback
    def _sync_information(self) -> None:
        if self._information_unsubscribe:
            self._information_unsubscribe()
            self._information_unsubscribe = None
        self._information_ids = {
            row["id"] for fields in self._information.values() for row in fields
        }
        entity_ids = {
            entry.entity_id
            for registry_id in self._information_ids
            if (entry := self.entities.async_get(registry_id)) is not None and not entry.disabled
        }
        if entity_ids:
            self._information_unsubscribe = async_track_state_change_event(
                self.hass, entity_ids, self._information_changed
            )

    @callback
    def _information_changed(self, event: Event[EventStateChangedData]) -> None:
        self._notify()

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
        self._sync_information()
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
        if self._information_unsubscribe:
            self._information_unsubscribe()
            self._information_unsubscribe = None
        if self._pending_update is not None:
            self._pending_update.cancel()
            self._pending_update = None
        self._readings.clear()
        self._catalog_match.cache_clear()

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
        entry = self.entities.async_get(entity_id)
        if self._information_ids and (
            data["action"] == "remove" or entry is not None and entry.id in self._information_ids
        ):
            self._sync_information()
            self._notify()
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
