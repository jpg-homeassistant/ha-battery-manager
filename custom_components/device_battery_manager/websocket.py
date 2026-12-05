"""Expose a permission-filtered inventory through Home Assistant WebSocket."""

from collections.abc import Callable
from typing import Any

import probatio

from homeassistant.auth import EVENT_USER_UPDATED
from homeassistant.auth.permissions.const import POLICY_READ
from homeassistant.components import websocket_api
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.util.hass_dict import HassKey

from .const import DOMAIN, SIGNAL_INVENTORY_CHANGED
from .discovery import Reading
from .manager import BatteryManager

ACTIVE_MANAGER: HassKey[BatteryManager] = HassKey(DOMAIN)
_PAGE = {
    probatio.Optional("limit", default=100): probatio.All(int, probatio.Range(min=1, max=200)),
    probatio.Optional("offset", default=0): probatio.All(int, probatio.Range(min=0, max=1_000_000)),
}


@callback
def async_setup_commands(hass: HomeAssistant) -> None:
    """Register process-wide commands before the config entry is loaded."""
    websocket_api.async_register_command(hass, _get_inventory)
    websocket_api.async_register_command(hass, _subscribe_inventory)


def _source(manager: BatteryManager, reading: Reading) -> dict[str, Any]:
    source = reading.source
    entry = manager.entities.async_get(source.entity_id)
    return {
        "id": source.registry_id,
        "entity_id": source.entity_id,
        "name": entry.name or entry.original_name if entry is not None else None,
        "kind": source.kind.value,
        "status": reading.status.value,
        "percent": reading.percent,
    }


def _snapshot(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, offset: int, limit: int
) -> dict[str, Any]:
    manager = hass.data.get(ACTIVE_MANAGER)
    if manager is None or not connection.user.is_active:
        return {"available": False, "items": [], "next_offset": None}

    permissions = connection.user.permissions
    inventory = manager.visible_inventory(
        lambda entity_id: permissions.check_entity(entity_id, POLICY_READ)
    )
    devices: dict[str, dict[str, Any]] = {}

    def device_item(device_id: str) -> dict[str, Any]:
        if (existing := devices.get(device_id)) is not None:
            return existing
        device = manager.devices.async_get(device_id)
        area = (
            ar.async_get(hass).async_get_area(device.area_id)
            if device is not None and device.area_id is not None
            else None
        )
        item = {
            "device_id": device_id,
            "name": device.name_by_user or device.name if device is not None else None,
            "area": {"id": area.id, "name": area.name} if area is not None else None,
            "sets": [],
            "unassigned": [],
        }
        devices[device_id] = item
        return item

    for battery_set in inventory.sets:
        device_item(battery_set.device_id)["sets"].append(
            {
                "assignment_id": battery_set.assignment_id,
                "status": battery_set.status.value,
                "availability": battery_set.availability.value,
                "sources": [_source(manager, reading) for reading in battery_set.readings],
            }
        )
    orphans: list[dict[str, Any]] = []
    for reading in inventory.unassigned:
        if (device_id := reading.source.device_id) is not None:
            device_item(device_id)["unassigned"].append(_source(manager, reading))
        else:
            orphans.append(
                {
                    "device_id": None,
                    "name": None,
                    "area": None,
                    "sets": [],
                    "unassigned": [_source(manager, reading)],
                }
            )

    items = [devices[key] for key in sorted(devices)] + orphans
    end = offset + limit
    return {
        "available": True,
        "items": items[offset:end],
        "next_offset": end if end < len(items) else None,
    }


@websocket_api.websocket_command({"type": f"{DOMAIN}/inventory", **_PAGE})
@callback
def _get_inventory(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    connection.send_result(msg["id"], _snapshot(hass, connection, msg["offset"], msg["limit"]))


@websocket_api.websocket_command({"type": f"{DOMAIN}/subscribe_inventory", **_PAGE})
@callback
def _subscribe_inventory(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    msg_id = msg["id"]
    offset, limit = msg["offset"], msg["limit"]
    last: dict[str, Any] | None = None
    active = True

    @callback
    def publish() -> None:
        nonlocal last
        if not active:
            return
        view = _snapshot(hass, connection, offset, limit)
        if view != last:
            last = view
            connection.send_event(msg_id, view)

    @callback
    def user_updated(event: Event[dict[str, Any]]) -> None:
        if event.data.get("user_id") == connection.user.id:
            publish()

    unsubscribe: tuple[Callable[[], None], ...] = (
        async_dispatcher_connect(hass, SIGNAL_INVENTORY_CHANGED, publish),
        hass.bus.async_listen(EVENT_USER_UPDATED, user_updated),
    )

    @callback
    def close() -> None:
        nonlocal active
        active = False
        for detach in unsubscribe:
            detach()

    connection.subscriptions[msg_id] = close
    connection.send_result(msg_id)
    publish()
