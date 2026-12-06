"""Expose a permission-filtered inventory through Home Assistant WebSocket."""

from collections import Counter
from collections.abc import Callable
from typing import Any

import probatio
from homeassistant.auth import EVENT_USER_UPDATED
from homeassistant.auth.permissions.const import POLICY_READ
from homeassistant.components import websocket_api
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.typing import VolDictType
from homeassistant.util.hass_dict import HassKey

from .battery_catalog import MAX_QUANTITY, Match
from .const import DOMAIN, SIGNAL_INVENTORY_CHANGED
from .discovery import Reading
from .manager import BatteryManager

ACTIVE_MANAGER: HassKey[BatteryManager] = HassKey(DOMAIN)
_SEVERITY = {"critical": 0, "low": 1, "normal": 2, "unknown": 3, "unavailable": 4}
_LEVEL_BOUNDS = (20, 50, 80, 100)
_FACETS = ("states", "availability", "rooms", "kinds", "origins", "assignments")
_SELECTION = probatio.All([probatio.All(str, probatio.Length(max=128))], probatio.Length(max=100))
_PERCENTAGE = probatio.All(probatio.Any(int, float), probatio.Range(min=0, max=100))
_PAGE: VolDictType = {
    probatio.Optional("limit", default=100): probatio.All(int, probatio.Range(min=1, max=200)),
    probatio.Optional("search", default=""): probatio.All(str, probatio.Length(max=128)),
    probatio.Optional("low_only", default=False): bool,
    probatio.Optional("sort", default="asc"): probatio.In(("asc", "desc")),
    probatio.Optional("order_by", default="device"): probatio.In(
        ("device", "room", "level", "status")
    ),
    probatio.Optional("filters", default={}): probatio.Schema(
        {
            **{probatio.Optional(key): _SELECTION for key in _FACETS},
            probatio.Optional("minimum"): _PERCENTAGE,
            probatio.Optional("maximum"): _PERCENTAGE,
        }
    ),
    probatio.Optional("group_by", default="none"): probatio.In(("none", "room", "status", "level")),
    probatio.Optional("summary", default=False): bool,
    probatio.Optional("offset", default=0): probatio.All(int, probatio.Range(min=0, max=1_000_000)),
}


@callback
def async_setup_commands(hass: HomeAssistant) -> None:
    """Register process-wide commands before the config entry is loaded."""
    websocket_api.async_register_command(hass, _get_inventory)
    websocket_api.async_register_command(hass, _subscribe_inventory)
    websocket_api.async_register_command(hass, _assign_source)
    websocket_api.async_register_command(hass, _information_options)
    websocket_api.async_register_command(hass, _save_information)
    websocket_api.async_register_command(hass, _save_battery_parts)
    websocket_api.async_register_command(hass, _save_battery_name)


def _source(manager: BatteryManager, reading: Reading) -> dict[str, Any]:
    source = reading.source
    entry = manager.entities.async_get(source.entity_id)
    return {
        "id": source.registry_id,
        "entity_id": source.entity_id,
        "name": entry.name or entry.original_name if entry is not None else None,
        "origin": entry.platform if entry is not None else None,
        "kind": source.kind.value,
        "status": reading.status.value,
        "percent": reading.percent,
    }


def _snapshot(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, query: dict[str, Any]
) -> dict[str, Any]:
    manager = hass.data.get(ACTIVE_MANAGER)
    if manager is None or not connection.user.is_active:
        return {"available": False, "items": [], "next_offset": None, "total": 0}

    permissions = connection.user.permissions
    return authorized_inventory(
        hass, manager, lambda entity_id: permissions.check_entity(entity_id, POLICY_READ), query
    )


def authorized_inventory(
    hass: HomeAssistant,
    manager: BatteryManager,
    can_read: Callable[[str], bool],
    query: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Project the canonical inventory before producing UI or action results."""
    inventory = manager.visible_inventory(can_read)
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
        item: dict[str, Any] = {
            "device_id": device_id,
            "name": device.name_by_user or device.name if device is not None else None,
            "area": {"id": area.id, "name": area.name} if area is not None else None,
            "manufacturer": device.manufacturer if isinstance(device, dr.DeviceEntry) else None,
            "model": device.model if isinstance(device, dr.DeviceEntry) else None,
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

    rows = [*devices.values(), *orphans]
    for item in rows:
        identity = item["device_id"]
        original = item["name"]
        if identity is None:
            source = item["unassigned"][0]
            identity = f"source:{source['id']}"
            original = source["name"] or source["entity_id"]
            item["orphan_parts"] = {
                "automatic": Match().parts(),
                "manual": manager.manual_parts(identity, None),
                "ambiguous": False,
            }
        item["original_name"] = original
        item["custom_name"] = manager.battery_name(identity)
        item["name"] = item["custom_name"] or original
    if query is not None:
        _identify_duplicate_labels(rows)

    result = _query_rows(rows, query) if query is not None else {"items": rows}
    page_devices = {row["device_id"] for row in result["items"] if row["device_id"] and row["sets"]}
    # A permission-filtered subset cannot establish device-wide set identity.
    physical = manager.battery_sets(page_devices) if page_devices else None
    pending_devices = {row.source.device_id for row in physical.unassigned} if physical else set()
    by_device: dict[str, dict[str | None, set[str]]] = {}
    if physical:
        for group in physical.sets:
            by_device.setdefault(group.device_id, {})[group.assignment_id] = {
                reading.source.registry_id for reading in group.readings
            }
    for item in result["items"]:
        if (device_id := item["device_id"]) is not None:
            groups = by_device.get(device_id, {})
            for row in item["sets"]:
                assignment = row["assignment_id"]
                if {source["id"] for source in row["sources"]} != groups.get(assignment):
                    continue
                auto = (
                    manager.automatic_parts(device_id)
                    if len(groups) == 1
                    and len(item["sets"]) == 1
                    and not item["unassigned"]
                    and device_id not in pending_devices
                    else Match(ambiguous=len(item["sets"]) > 1 or bool(item["unassigned"]))
                )
                row["parts"] = {
                    "automatic": auto.parts(),
                    "manual": manager.manual_parts(device_id, assignment),
                    "ambiguous": auto.ambiguous,
                }
            if query is not None:
                item["information"] = manager.information(device_id, can_read)
    return result


def _identify_duplicate_labels(rows: list[dict[str, Any]]) -> None:
    def identity(item: dict[str, Any]) -> tuple[str, str | None]:
        return (item["name"] or "").casefold(), item["area"]["id"] if item["area"] else None

    names = Counter(identity(item)[0] for item in rows)
    per_area = Counter(identity(item) for item in rows)
    per_original = Counter(
        (*identity(item), (item["original_name"] or "").casefold()) for item in rows
    )
    for item in rows:
        key = identity(item)
        if names[key[0]] <= 1:
            continue
        same_area = per_area[key] > 1
        item["duplicate_area"] = same_area
        if same_area:
            original = item["original_name"]
            if (
                original
                and original.casefold() != key[0]
                and per_original[(*key, original.casefold())] == 1
            ):
                item["name_context"] = original
            else:
                sources = item["unassigned"] or (item["sets"][0]["sources"] if item["sets"] else [])
                item["name_context"] = sources[0]["entity_id"] if sources else None


def _describe_row(item: dict[str, Any]) -> dict[str, set[str]]:
    sets = item["sets"]
    pending = item["unassigned"]
    sources = pending + [source for group in sets for source in group["sources"]]
    statuses = {source["status"] for source in sources}
    known = statuses & {"normal", "low", "critical"}
    kinds = {source["kind"] for source in sources}
    item["level"] = min(
        (source["percent"] for source in sources if source["percent"] is not None), default=None
    )
    item["status"] = min(statuses, key=_SEVERITY.__getitem__, default="unknown")
    if known and statuses - known:
        item["availability"] = "partial"
    elif known:
        item["availability"] = "complete"
    else:
        item["availability"] = "unknown" if "unknown" in statuses else "unavailable"
    item["kind"] = "combined" if len(kinds) > 1 else next(iter(kinds), "percent")
    return {
        "states": statuses,
        "availability": {item["availability"]},
        "rooms": {item["area"]["id"] if item["area"] else ""},
        "kinds": {item["kind"]},
        "origins": {source["origin"] for source in sources if source["origin"]},
        "assignments": ({"assigned"} if sets else set()) | ({"pending"} if pending else set()),
    }


def _query_rows(rows: list[dict[str, Any]], query: dict[str, Any]) -> dict[str, Any]:
    search = query["search"].strip().casefold()
    filters = query["filters"]
    facets: dict[str, set[str]] = {key: set() for key in _FACETS}
    rooms: dict[str, str] = {}
    counts = dict.fromkeys(
        ("low", "critical", "devices", "sets", "pending", "pending_attention"), 0
    )
    attention = dict.fromkeys(("critical", "low", "no_data"), 0)
    items = []
    for item in rows:
        values = _describe_row(item)
        if query["summary"]:
            for key, options in values.items():
                facets[key].update(options)
            if item["area"]:
                rooms[item["area"]["id"]] = item["area"]["name"]
            for status in ("low", "critical"):
                attention[status] += int(status in values["states"])
            attention["no_data"] += int(item["availability"] in {"unknown", "unavailable"})
            counts["devices"] += int(item["device_id"] is not None)
            counts["sets"] += len(item["sets"])
            counts["pending"] += len(item["unassigned"])
            counts["pending_attention"] += sum(
                source["status"] in {"low", "critical"} for source in item["unassigned"]
            )
            for group in item["sets"]:
                if group["status"] in {"low", "critical"}:
                    counts[group["status"]] += 1
        if query["low_only"] and not values["states"] & {"low", "critical"}:
            continue
        if any(filters.get(key) and values[key].isdisjoint(filters[key]) for key in _FACETS):
            continue
        sources = item["unassigned"] + [
            source for group in item["sets"] for source in group["sources"]
        ]
        if ("minimum" in filters or "maximum" in filters) and not any(
            source["percent"] is not None
            and filters.get("minimum", 0) <= source["percent"] <= filters.get("maximum", 100)
            for source in sources
        ):
            continue
        names = [
            item["name"],
            item.get("original_name"),
            item["area"]["name"] if item["area"] else None,
        ]
        names.extend(source["name"] for source in sources)
        names.extend(source["entity_id"] for source in sources)
        if not search or any(name and search in name.casefold() for name in names):
            items.append(item)

    def identity(item: dict[str, Any]) -> tuple[str, str]:
        if item["device_id"] is not None:
            return (item["name"] or "").casefold(), item["device_id"]
        source = item["unassigned"][0]
        return (item["name"] or source["entity_id"]).casefold(), source["id"]

    def sort_key(item: dict[str, Any]) -> str | float:
        match query["order_by"]:
            case "room":
                return item["area"]["name"].casefold() if item["area"] else ""
            case "level":
                return item["level"] if item["level"] is not None else 0
            case "status":
                return _SEVERITY[item["status"]]
            case _:
                return identity(item)[0]

    items.sort(key=identity)
    items.sort(key=sort_key, reverse=query["sort"] == "desc")
    if query["order_by"] == "level":
        items.sort(key=lambda item: item["level"] is None)
    grouping = query.get("group_by", "none")
    groups: dict[str, int] = {}
    if grouping != "none":
        for item in items:
            group_key: str
            match grouping:
                case "room":
                    group_key = item["area"]["id"] if item["area"] else ""
                case "status":
                    group_key = item["status"]
                case _:
                    level = item["level"]
                    group_key = (
                        str(next(bound for bound in _LEVEL_BOUNDS if level <= bound))
                        if level is not None
                        else "noLevel"
                    )
            item["group"] = group_key
            groups[group_key] = groups.get(group_key, 0) + 1
        if grouping == "room":
            area_order = {
                item["group"]: (
                    item["area"] is None,
                    item["area"]["name"].casefold() if item["area"] else "",
                    item["group"],
                )
                for item in items
            }
            items.sort(key=lambda item: area_order[item["group"]])
        elif grouping == "status":
            items.sort(key=lambda item: _SEVERITY[item["group"]])
        else:
            level_order = {"20": 0, "50": 1, "80": 2, "100": 3, "noLevel": 4}
            items.sort(key=lambda item: level_order[item["group"]])
    offset = query["offset"]
    end = offset + query["limit"]
    result = {
        "available": True,
        "items": items[offset:end],
        "next_offset": end if end < len(items) else None,
        "total": len(items),
    }
    if query["summary"]:
        result["summary"] = {
            "inventory": len(rows),
            "counts": counts,
            "attention": attention,
            "groups": groups,
            "options": {key: sorted(options) for key, options in facets.items()},
            "rooms": rooms,
        }
    return result


@websocket_api.websocket_command({"type": f"{DOMAIN}/inventory", **_PAGE})
@callback
def _get_inventory(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    connection.send_result(msg["id"], _snapshot(hass, connection, msg))


@websocket_api.websocket_command({"type": f"{DOMAIN}/subscribe_inventory", **_PAGE})
@callback
def _subscribe_inventory(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    msg_id = msg["id"]
    last: dict[str, Any] | None = None
    active = True

    @callback
    def publish() -> None:
        nonlocal last
        if not active:
            return
        view = _snapshot(hass, connection, msg)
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


@websocket_api.websocket_command(
    {
        "type": f"{DOMAIN}/assign_source",
        probatio.Required("source_id"): probatio.All(str, probatio.Length(min=1, max=64)),
        probatio.Required("assignment"): probatio.Any(
            None, probatio.All(str, str.strip, probatio.Length(max=48))
        ),
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def _assign_source(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    manager = hass.data.get(ACTIVE_MANAGER)
    if manager is None:
        connection.send_error(msg["id"], "unavailable", "Inventory is unavailable")
        return

    def can_edit(entity_id: str) -> bool:
        return (
            connection.user.is_active
            and connection.user.is_admin
            and connection.user.permissions.check_entity(entity_id, POLICY_READ)
        )

    if not await manager.async_assign(msg["source_id"], msg["assignment"], can_edit):
        connection.send_error(msg["id"], "source_unavailable", "Battery source is unavailable")
        return
    connection.send_result(msg["id"])


_DEVICE_ID = probatio.All(str, probatio.Length(min=1, max=64))


@websocket_api.websocket_command(
    {
        "type": f"{DOMAIN}/information_options",
        probatio.Required("device_id"): _DEVICE_ID,
    }
)
@websocket_api.require_admin
@callback
def _information_options(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    manager = hass.data.get(ACTIVE_MANAGER)

    def can_read(entity_id: str) -> bool:
        return connection.user.is_active and connection.user.permissions.check_entity(
            entity_id, POLICY_READ
        )

    device_id = msg["device_id"]
    if manager is None or not manager.has_readable_battery(device_id, can_read):
        connection.send_error(msg["id"], "unavailable", "Device information is unavailable")
        return
    connection.send_result(msg["id"], manager.information(device_id, can_read, candidates=True))


_INFORMATION_FIELDS = probatio.All(
    [
        {
            probatio.Required("id"): _DEVICE_ID,
            probatio.Required("label"): probatio.All(str, str.strip, probatio.Length(max=60)),
        }
    ],
    probatio.Length(max=16),
)


@websocket_api.websocket_command(
    {
        "type": f"{DOMAIN}/save_information",
        probatio.Required("device_id"): _DEVICE_ID,
        probatio.Required("fields"): _INFORMATION_FIELDS,
        probatio.Required("expected"): _INFORMATION_FIELDS,
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def _save_information(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    manager = hass.data.get(ACTIVE_MANAGER)

    def can_edit(entity_id: str) -> bool:
        return (
            connection.user.is_active
            and connection.user.is_admin
            and connection.user.permissions.check_entity(entity_id, POLICY_READ)
        )

    if manager is None or not await manager.async_save_information(
        msg["device_id"], msg["fields"], msg["expected"], can_edit
    ):
        connection.send_error(msg["id"], "unavailable", "Information could not be saved")
        return
    connection.send_result(msg["id"])


def _battery_quantity(value: int) -> int:
    if type(value) is not int:
        raise ValueError("Battery quantity must be an integer")
    return value


def _battery_name(value: str) -> str:
    if not value.isprintable():
        raise ValueError("Battery type must be printable")
    return value


_PARTS = {
    probatio.Required("battery_type"): probatio.Any(
        None, probatio.All(str, str.strip, probatio.Length(min=1, max=48), _battery_name)
    ),
    probatio.Required("battery_quantity"): probatio.Any(
        None, probatio.All(int, _battery_quantity, probatio.Range(min=1, max=MAX_QUANTITY))
    ),
}


def _custom_name(value: str) -> str:
    if value and not value.isprintable():
        raise ValueError("Battery name must be printable")
    return value


@websocket_api.websocket_command(
    {
        "type": f"{DOMAIN}/save_battery_name",
        probatio.Required("key"): _DEVICE_ID,
        probatio.Required("name"): probatio.All(
            str, str.strip, probatio.Length(max=60), _custom_name
        ),
        probatio.Required("expected"): probatio.All(str, probatio.Length(max=60)),
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def _save_battery_name(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    manager = hass.data.get(ACTIVE_MANAGER)
    if (
        manager is None
        or not connection.user.is_active
        or not await manager.async_save_name(
            msg["key"],
            msg["name"],
            msg["expected"],
            lambda entity_id: connection.user.permissions.check_entity(entity_id, POLICY_READ),
        )
    ):
        connection.send_error(msg["id"], "unavailable", "Battery name could not be saved")
        return
    connection.send_result(msg["id"])


@websocket_api.websocket_command(
    {
        "type": f"{DOMAIN}/save_battery_parts",
        probatio.Required("device_id"): _DEVICE_ID,
        probatio.Required("changes"): probatio.All(
            [
                {
                    probatio.Required("id"): probatio.Any(
                        None, probatio.All(str, probatio.Length(min=1, max=48))
                    ),
                    probatio.Required("manual"): _PARTS,
                    probatio.Required("sources"): probatio.All(
                        [_DEVICE_ID], probatio.Length(min=1)
                    ),
                    probatio.Required("expected"): _PARTS,
                }
            ],
            probatio.Length(min=1, max=64),
        ),
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def _save_battery_parts(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    manager = hass.data.get(ACTIVE_MANAGER)

    def can_edit(entity_id: str) -> bool:
        return (
            connection.user.is_active
            and connection.user.is_admin
            and connection.user.permissions.check_entity(entity_id, POLICY_READ)
        )

    if manager is None or not await manager.async_save_parts(
        msg["device_id"], msg["changes"], can_edit
    ):
        connection.send_error(msg["id"], "unavailable", "Battery information could not be saved")
        return
    connection.send_result(msg["id"])
