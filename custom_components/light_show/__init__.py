"""Light Show: themed, looping color shows across a set of lights."""

from dataclasses import dataclass, field

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo

from .const import DEFAULT_SECONDS, DOMAIN, PATTERNS, THEMES

PLATFORMS = [Platform.NUMBER, Platform.SELECT, Platform.SWITCH]


@dataclass
class ShowState:
    """Settings shared by one show's entities; the running loop re-reads them each step."""

    theme: str = field(default_factory=lambda: next(iter(THEMES)))
    pattern: str = PATTERNS[0]
    seconds: float = DEFAULT_SECONDS


type LightShowConfigEntry = ConfigEntry[ShowState]


def device_info(entry: LightShowConfigEntry) -> DeviceInfo:
    """Group a show's entities under one device named after the show."""
    return DeviceInfo(
        identifiers={(DOMAIN, entry.entry_id)},
        name=entry.title,
        entry_type=DeviceEntryType.SERVICE,
    )


async def async_setup_entry(hass: HomeAssistant, entry: LightShowConfigEntry) -> bool:
    """Set up one show."""
    entry.runtime_data = ShowState()
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_reload))
    return True


async def _async_reload(hass: HomeAssistant, entry: LightShowConfigEntry) -> None:
    """Reload when the light list is changed in the options."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: LightShowConfigEntry) -> bool:
    """Unload one show (stops its loop)."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
