"""Integrate Device Battery Manager with Home Assistant."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.typing import ConfigType

    from .manager import BatteryManager


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Register process-wide commands once."""
    from .actions import async_setup_actions
    from .panel import async_setup_asset
    from .websocket import async_setup_commands

    await async_setup_asset(hass)
    async_setup_commands(hass)
    async_setup_actions(hass)
    return True


type BatteryConfigEntry = ConfigEntry[BatteryManager]


async def async_setup_entry(hass: HomeAssistant, entry: BatteryConfigEntry) -> bool:
    """Discover battery sources and start listening for changes."""
    from functools import partial

    from homeassistant.components.frontend import async_remove_panel
    from homeassistant.helpers.dispatcher import async_dispatcher_send

    from .const import SIGNAL_INVENTORY_CHANGED
    from .manager import BatteryManager
    from .panel import PANEL_PATH, async_register_entry_panel
    from .websocket import ACTIVE_MANAGER

    manager = BatteryManager(hass)
    entry.async_on_unload(manager.async_close)
    await manager.async_load_settings()
    await async_register_entry_panel(hass)
    entry.async_on_unload(partial(async_remove_panel, hass, PANEL_PATH))
    manager.async_start()
    entry.runtime_data = manager
    hass.data[ACTIVE_MANAGER] = manager
    async_dispatcher_send(hass, SIGNAL_INVENTORY_CHANGED)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: BatteryConfigEntry) -> bool:
    """Make the snapshot unavailable while Home Assistant unloads the entry."""
    from homeassistant.helpers.dispatcher import async_dispatcher_send

    from .const import SIGNAL_INVENTORY_CHANGED
    from .websocket import ACTIVE_MANAGER

    hass.data.pop(ACTIVE_MANAGER, None)
    async_dispatcher_send(hass, SIGNAL_INVENTORY_CHANGED)
    await entry.runtime_data.async_stop_settings()
    return True


async def async_remove_entry(hass: HomeAssistant, entry: BatteryConfigEntry) -> None:
    """Remove only this integration's configuration storage."""
    from homeassistant.helpers.storage import Store

    from .const import DOMAIN

    for suffix in ("assignments", "information", "battery_parts", "battery_names"):
        store: Store[dict[str, str]] = Store(hass, 1, f"{DOMAIN}.{suffix}")
        await store.async_remove()
