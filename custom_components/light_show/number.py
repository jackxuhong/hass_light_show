"""The show's seconds-per-color slider."""

from homeassistant.components.number import NumberMode, RestoreNumber
from homeassistant.const import UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import LightShowConfigEntry, device_info


async def async_setup_entry(
    hass: HomeAssistant,
    entry: LightShowConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    async_add_entities([ShowSeconds(entry)])


class ShowSeconds(RestoreNumber):
    """Seconds each color is held; survives restarts."""

    _attr_has_entity_name = True
    _attr_translation_key = "seconds"
    _attr_icon = "mdi:timer-outline"
    _attr_native_min_value = 2
    _attr_native_max_value = 60
    _attr_native_step = 1
    _attr_mode = NumberMode.SLIDER
    _attr_native_unit_of_measurement = UnitOfTime.SECONDS

    def __init__(self, entry: LightShowConfigEntry) -> None:
        self._state = entry.runtime_data
        self._attr_unique_id = f"{entry.entry_id}_seconds"
        self._attr_device_info = device_info(entry)

    @property
    def native_value(self) -> float:
        return self._state.seconds

    async def async_set_native_value(self, value: float) -> None:
        self._state.seconds = value
        self.async_write_ha_state()

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        if (last := await self.async_get_last_number_data()) and last.native_value is not None:
            self._state.seconds = last.native_value
