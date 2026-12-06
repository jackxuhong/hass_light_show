"""The show's theme and pattern pickers."""

from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from . import LightShowConfigEntry, device_info
from .const import PATTERNS, THEMES


async def async_setup_entry(
    hass: HomeAssistant,
    entry: LightShowConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    async_add_entities(
        [
            ShowSelect(entry, "theme", list(THEMES), "mdi:palette"),
            ShowSelect(entry, "pattern", PATTERNS, "mdi:shape-outline"),
        ]
    )


class ShowSelect(SelectEntity, RestoreEntity):
    """Picks one ShowState field (theme or pattern); survives restarts."""

    _attr_has_entity_name = True

    def __init__(
        self, entry: LightShowConfigEntry, key: str, options: list[str], icon: str
    ) -> None:
        self._state = entry.runtime_data
        self._key = key
        self._attr_options = options
        self._attr_icon = icon
        self._attr_translation_key = key
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_device_info = device_info(entry)

    @property
    def current_option(self) -> str:
        return getattr(self._state, self._key)

    async def async_select_option(self, option: str) -> None:
        setattr(self._state, self._key, option)
        self.async_write_ha_state()

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        if (last := await self.async_get_last_state()) and last.state in self.options:
            setattr(self._state, self._key, last.state)
