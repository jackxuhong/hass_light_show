"""Tests for Light Show."""

import asyncio

from homeassistant.config_entries import SOURCE_USER
from homeassistant.const import ATTR_ENTITY_ID
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_mock_service,
)

from custom_components.light_show.const import CONF_LIGHTS, DOMAIN, color_index

LIGHTS = ["light.a", "light.b", "light.c"]


def test_color_index() -> None:
    def row(pattern: str, step: int = 1) -> list[int]:
        return [color_index(pattern, step, i, 3, 4) for i in range(3)]

    assert row("Chase") == [1, 2, 3]
    assert row("Reverse chase") == [1, 0, 3]  # negative wraps around
    assert row("Mirror") == [1, 2, 1]
    assert row("Sync", 5) == [1, 1, 1]
    assert all(0 <= k < 4 for k in row("Random"))


async def test_config_flow(hass: HomeAssistant) -> None:
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"name": "Front", CONF_LIGHTS: []}
    )
    assert result["errors"] == {CONF_LIGHTS: "no_lights"}

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"name": "Front", CONF_LIGHTS: LIGHTS}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Front"
    assert result["options"] == {CONF_LIGHTS: LIGHTS}


async def test_show_runs_and_stops(hass: HomeAssistant) -> None:
    calls = async_mock_service(hass, "light", "turn_on")
    entry = MockConfigEntry(domain=DOMAIN, title="Front", options={CONF_LIGHTS: LIGHTS})
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    assert hass.states.get("switch.front").state == "off"
    assert hass.states.get("select.front_theme").state == "Christmas"
    assert hass.states.get("number.front_seconds_per_color").state == "5"

    await hass.services.async_call(
        "select",
        "select_option",
        {ATTR_ENTITY_ID: "select.front_pattern", "option": "Mirror"},
        blocking=True,
    )
    await hass.services.async_call(
        "switch", "turn_on", {ATTR_ENTITY_ID: "switch.front"}, blocking=True
    )
    for _ in range(10):  # let the loop's first step run
        await asyncio.sleep(0)

    assert hass.states.get("switch.front").state == "on"
    # Christmas, Mirror, step 1: outer bulbs match (green), middle is white.
    assert [(c.data[ATTR_ENTITY_ID], c.data["rgb_color"]) for c in calls] == [
        ("light.a", [0, 180, 0]),
        ("light.b", [255, 255, 255]),
        ("light.c", [0, 180, 0]),
    ]

    await hass.services.async_call(
        "switch", "turn_off", {ATTR_ENTITY_ID: "switch.front"}, blocking=True
    )
    assert hass.states.get("switch.front").state == "off"
    assert await hass.config_entries.async_unload(entry.entry_id)
