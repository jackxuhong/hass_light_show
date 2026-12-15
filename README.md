# Home Assistant Light Show

Themed, looping color light shows for Home Assistant, set up from the UI.

- Run several independent shows (e.g. front, back) at once
- Themes: Christmas, Chinese New Year, Spring, Halloween, Valentines, Canada Day
- Patterns: Chase, Reverse chase, Mirror, Sync, Random
- Adjustable seconds per color; theme, pattern and speed changes apply live

## Install

Requires Home Assistant 2025.8 or newer.

**HACS:** open HACS, search for **Light Show**, download it and restart Home Assistant. If it isn't listed yet, use HACS → ⋮ → Custom repositories → add `https://github.com/jackxuhong/hass_light_show` as an *Integration*, then install it.

**Manual:** copy `custom_components/light_show` into `/config/custom_components/` and restart Home Assistant.

## Set up a show

Settings → Devices & services → Helpers → **Create helper** → **Light Show**. Give the show a name and pick its lights **in physical order, left to right** (Chase and Mirror follow this order). Repeat for each extra show.

Each show gets a device with four entities:

| Entity | What it does |
|---|---|
| `switch.<name>` | Starts and stops the show (off after a restart) |
| `select.<name>_theme` | Theme |
| `select.<name>_pattern` | Pattern |
| `number.<name>_seconds_per_color` | Seconds each color is held (2–60) |

To change a show's lights, open the integration entry and click **Configure**.

Don't put the same light in two shows that run at the same time; they would fight.

To stop shows at night, make an ordinary automation that turns the show switches off.

## Development

```sh
pip install pytest-homeassistant-custom-component
pytest
```
