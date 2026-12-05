"""Integrate Device Battery Manager with Home Assistant."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant

    from .manager import BatteryManager


type BatteryConfigEntry = ConfigEntry[BatteryManager]


async def async_setup_entry(hass: HomeAssistant, entry: BatteryConfigEntry) -> bool:
    """Discover battery sources and start listening for changes."""
    from .manager import BatteryManager

    manager = BatteryManager(hass)
    entry.async_on_unload(manager.async_close)
    manager.async_start()
    entry.runtime_data = manager
    return True


async def async_unload_entry(hass: HomeAssistant, entry: BatteryConfigEntry) -> bool:
    """Unload the entry; Home Assistant runs its registered cleanup callback."""
    return True
