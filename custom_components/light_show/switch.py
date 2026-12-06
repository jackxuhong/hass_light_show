"""The show's on/off switch, which runs the color loop."""

import asyncio
import logging

from homeassistant.components.light import (
    ATTR_BRIGHTNESS_PCT,
    ATTR_RGB_COLOR,
    ATTR_TRANSITION,
    DOMAIN as LIGHT_DOMAIN,
)
from homeassistant.components.switch import SwitchEntity
from homeassistant.const import ATTR_ENTITY_ID, SERVICE_TURN_ON
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import LightShowConfigEntry, device_info
from .const import CONF_LIGHTS, THEMES, color_index

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: LightShowConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    async_add_entities([ShowSwitch(entry)])


class ShowSwitch(SwitchEntity):
    """Starts and stops the show. Always off after a restart, like the old helper-driven script."""

    _attr_has_entity_name = True
    _attr_name = None
    _attr_icon = "mdi:string-lights"
    _attr_is_on = False

    def __init__(self, entry: LightShowConfigEntry) -> None:
        self._entry = entry
        self._task: asyncio.Task | None = None
        self._attr_unique_id = f"{entry.entry_id}_switch"
        self._attr_device_info = device_info(entry)

    async def async_turn_on(self, **kwargs) -> None:
        if self._task is None:
            self._task = self._entry.async_create_background_task(
                self.hass, self._run(), f"light_show {self._entry.title}"
            )
        self._attr_is_on = True
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs) -> None:
        self._stop()
        self._attr_is_on = False
        self.async_write_ha_state()

    async def async_will_remove_from_hass(self) -> None:
        self._stop()

    def _stop(self) -> None:
        if self._task is not None:
            self._task.cancel()
            self._task = None

    async def _run(self) -> None:
        lights = self._entry.options[CONF_LIGHTS]
        state = self._entry.runtime_data
        step = 1
        while True:
            # Theme, pattern and speed are re-read each step, so changes apply live.
            palette = THEMES[state.theme]
            pattern, secs = state.pattern, state.seconds
            results = await asyncio.gather(
                *(
                    self.hass.services.async_call(
                        LIGHT_DOMAIN,
                        SERVICE_TURN_ON,
                        {
                            ATTR_ENTITY_ID: light,
                            ATTR_BRIGHTNESS_PCT: 100,
                            ATTR_TRANSITION: max(secs - 1, 1),
                            ATTR_RGB_COLOR: palette[
                                color_index(pattern, step, i, len(lights), len(palette))
                            ],
                        },
                        blocking=True,
                    )
                    for i, light in enumerate(lights)
                ),
                return_exceptions=True,
            )
            # One unreachable bulb must not stop the show.
            for light, result in zip(lights, results):
                if isinstance(result, Exception):
                    _LOGGER.debug("Could not set %s: %s", light, result)
            await asyncio.sleep(secs)
            step += 1
