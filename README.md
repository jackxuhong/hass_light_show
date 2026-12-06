# Home Assistant Light Show

Themed, looping color light shows for Home Assistant, packaged as a single [package](https://www.home-assistant.io/docs/configuration/packages/) file.

- Several independent shows (e.g. front, back) running at once
- Themes: Christmas, Chinese New Year, Spring, Halloween, Valentines, Canada Day
- Patterns: Chase, Reverse chase, Mirror, Sync, Random
- Adjustable seconds per color; theme/pattern/speed changes apply live
- Optional auto-stop at 11 pm

## Install

Requires Home Assistant 2024.10 or newer.

1. In `configuration.yaml`:
   ```yaml
   homeassistant:
     packages: !include_dir_named packages
   ```
2. Copy `packages/light_show.yaml` to `/config/packages/light_show.yaml`.
3. Edit the `shows:` section of the script to list your own bulbs, in physical order.
4. Restart Home Assistant, then turn on `input_boolean.light_show_front`.

See the comments at the top of `light_show.yaml` for adding shows and themes.
