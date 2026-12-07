"""Register a local custom panel with its server-language sidebar title."""

from pathlib import Path

from homeassistant.components import panel_custom
from homeassistant.components.http import StaticPathConfig
from homeassistant.core import HomeAssistant
from homeassistant.helpers.translation import async_get_translations

from .const import DOMAIN

PANEL_PATH = "device-battery-manager"
MODULE_URL = "/device_battery_manager/panel.js"
_ROOT = Path(__file__).parent


def _catalog_for(language: str) -> str:
    """Choose a shipped locale before Core applies its English resource fallback."""
    paths = (_ROOT / "translations").glob("*.json")
    available = {path.stem.casefold(): path.stem for path in paths}
    tag = language.casefold()
    return available.get(tag) or available.get(tag.partition("-")[0]) or "en"


async def async_setup_asset(hass: HomeAssistant) -> None:
    """Serve the packaged panel assets using Home Assistant's HTTP integration."""
    await hass.http.async_register_static_paths(
        [
            StaticPathConfig(MODULE_URL, str(_ROOT / "www" / "panel.js"), cache_headers=False),
            StaticPathConfig(
                "/device_battery_manager/styles",
                str(_ROOT / "www" / "styles"),
                cache_headers=False,
            ),
            StaticPathConfig(
                "/device_battery_manager/locales",
                str(_ROOT / "www" / "locales"),
                cache_headers=False,
            ),
        ]
    )


async def async_register_entry_panel(hass: HomeAssistant) -> None:
    """Expose the sidebar item at the same route independently of its title."""
    language = await hass.async_add_executor_job(_catalog_for, hass.config.language)
    translations = await async_get_translations(hass, language, "common", {DOMAIN})
    await panel_custom.async_register_panel(
        hass,
        frontend_url_path=PANEL_PATH,
        webcomponent_name="device-battery-manager-panel",
        sidebar_title=translations[f"component.{DOMAIN}.common.sidebar_title"],
        sidebar_icon="mdi:battery-10",
        module_url=MODULE_URL,
    )
