"""Config and options flow: a show's name and its lights, in physical order."""

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.const import CONF_NAME
from homeassistant.core import callback
from homeassistant.helpers.selector import EntitySelector, EntitySelectorConfig

from .const import CONF_LIGHTS, DOMAIN

LIGHTS_SCHEMA = {
    vol.Required(CONF_LIGHTS): EntitySelector(
        EntitySelectorConfig(domain="light", multiple=True, reorder=True)
    )
}


class LightShowConfigFlow(ConfigFlow, domain=DOMAIN):
    """Create a show."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors = {}
        if user_input is not None:
            if user_input[CONF_LIGHTS]:
                return self.async_create_entry(
                    title=user_input[CONF_NAME],
                    data={},
                    options={CONF_LIGHTS: user_input[CONF_LIGHTS]},
                )
            errors[CONF_LIGHTS] = "no_lights"
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({vol.Required(CONF_NAME): str, **LIGHTS_SCHEMA}),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return LightShowOptionsFlow()


class LightShowOptionsFlow(OptionsFlow):
    """Change a show's lights."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors = {}
        if user_input is not None:
            if user_input[CONF_LIGHTS]:
                return self.async_create_entry(data=user_input)
            errors[CONF_LIGHTS] = "no_lights"
        return self.async_show_form(
            step_id="init",
            data_schema=self.add_suggested_values_to_schema(
                vol.Schema(LIGHTS_SCHEMA), self.config_entry.options
            ),
            errors=errors,
        )
