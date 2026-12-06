"""Constants and color logic for Light Show (no Home Assistant imports)."""

import random

DOMAIN = "light_show"
CONF_LIGHTS = "lights"
DEFAULT_SECONDS = 5

# Each theme is a list of [R, G, B] colors.
THEMES: dict[str, list[list[int]]] = {
    "Christmas": [[255, 0, 0], [0, 180, 0], [255, 255, 255], [255, 170, 0]],
    "Chinese New Year": [[220, 0, 0], [255, 200, 0], [255, 90, 0]],
    "Spring": [[255, 150, 200], [150, 255, 150], [255, 255, 120], [190, 150, 255]],
    "Halloween": [[255, 90, 0], [130, 0, 200], [0, 200, 0]],
    "Valentines": [[255, 0, 80], [255, 120, 170], [255, 255, 255]],
    "Canada Day": [[255, 0, 0], [255, 255, 255]],
}

# Chase = left to right | Reverse chase = right to left | Mirror = outer bulbs match
# Sync = all same color | Random = random palette color per bulb
PATTERNS = ["Chase", "Reverse chase", "Mirror", "Sync", "Random"]


def color_index(pattern: str, step: int, i: int, count: int, n: int) -> int:
    """Return the palette index for bulb i (0-based, left to right) of count bulbs."""
    if pattern == "Reverse chase":
        k = step - i
    elif pattern == "Mirror":
        k = step + min(i, count - 1 - i)
    elif pattern == "Sync":
        k = step
    elif pattern == "Random":
        return random.randrange(n)
    else:
        k = step + i
    return k % n
