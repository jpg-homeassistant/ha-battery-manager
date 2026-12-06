"""Home Assistant response actions for the permission-filtered inventory."""

from functools import partial

import probatio
from homeassistant.auth.permissions.const import POLICY_READ
from homeassistant.core import (
    HomeAssistant,
    ServiceCall,
    ServiceResponse,
    SupportsResponse,
    callback,
)
from homeassistant.exceptions import HomeAssistantError, Unauthorized
from homeassistant.util.json import JsonObjectType

from .const import DOMAIN
from .websocket import ACTIVE_MANAGER, authorized_inventory

_ATTENTION = frozenset({"critical", "low"})
_STATUSES = ("all", "attention", "critical", "low", "normal", "unknown", "unavailable")
_SCHEMA = probatio.Schema(
    {
        probatio.Optional("status", default="all"): probatio.In(_STATUSES),
        probatio.Optional("area"): probatio.All(str, probatio.Length(min=1, max=128)),
    }
)


@callback
def async_setup_actions(hass: HomeAssistant) -> None:
    """Register actions independently of the frontend and entry lifecycle."""
    hass.services.async_register(
        DOMAIN,
        "get_batteries",
        partial(_get_batteries, hass),
        _SCHEMA,
        supports_response=SupportsResponse.ONLY,
    )


async def _get_batteries(hass: HomeAssistant, call: ServiceCall) -> ServiceResponse:
    user_id = call.context.user_id
    user = await hass.auth.async_get_user(user_id) if user_id else None
    if user is None or not user.is_active:
        raise Unauthorized(context=call.context)
    manager = hass.data.get(ACTIVE_MANAGER)
    if manager is None:
        raise HomeAssistantError(translation_domain=DOMAIN, translation_key="inventory_unavailable")
    result = authorized_inventory(
        hass, manager, lambda entity_id: user.permissions.check_entity(entity_id, POLICY_READ)
    )
    status = call.data["status"]
    area = call.data.get("area")
    batteries: list[JsonObjectType] = []
    pending: list[JsonObjectType] = []

    def includes(value: str) -> bool:
        return status == "all" or (
            value in _ATTENTION if status == "attention" else status == value
        )

    for row in result["items"]:
        room = row["area"]
        if area is not None and (room is None or room["id"] != area):
            continue
        attributes = {
            "name": row["name"],
            "original_name": row["original_name"],
            "area": room["name"] if room else None,
            "area_id": room["id"] if room else None,
        }
        unconfirmed = list(row["unassigned"])
        for group in row["sets"]:
            parts = group.get("parts")
            if parts is None:
                unconfirmed.extend(group["sources"])
                continue
            if not includes(group["status"]):
                continue
            assignment = group["assignment_id"]
            batteries.append(
                {
                    **attributes,
                    "id": f"{row['device_id']}:{assignment or ''}",
                    "status": group["status"],
                    "availability": group["availability"],
                    "percentage": min(
                        (
                            source["percent"]
                            for source in group["sources"]
                            if source["percent"] is not None
                        ),
                        default=None,
                    ),
                    **{
                        field: parts["manual"][field]
                        if parts["manual"][field] is not None
                        else parts["automatic"][field]
                        for field in ("battery_type", "battery_quantity")
                    },
                    "sources": group["sources"],
                }
            )
        for source in unconfirmed:
            if includes(source["status"]):
                parts = row.get("orphan_parts", {}).get("manual", {})
                pending.append(
                    {
                        **attributes,
                        "id": source["id"],
                        "status": source["status"],
                        "percentage": source["percent"],
                        "battery_type": parts.get("battery_type"),
                        "battery_quantity": parts.get("battery_quantity"),
                        "source": source,
                    }
                )
    return {
        "count": len(batteries),
        "pending_count": len(pending),
        "attention_required": any(row["status"] in _ATTENTION for row in batteries + pending),
        "batteries": [*batteries],
        "pending": [*pending],
    }
