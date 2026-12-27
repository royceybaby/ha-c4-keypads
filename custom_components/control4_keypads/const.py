"""Constants for the Control4 Keypads integration."""

from __future__ import annotations

from pathlib import Path

DOMAIN = "control4_keypads"

# The integration's store doubles as the quirk's config source: the quirk in
# ./quirks reads <config>/.storage/control4_keypads directly when ZHA builds a
# keypad, so the layout is known before any entity exists.
STORE_KEY = DOMAIN
STORE_VERSION = 1

QUIRKS_DIR = Path(__file__).parent / "quirks"
QUIRK_MODULE = "zz_c4_local_models"
REQUIRED_QUIRK_VERSION = 11
# Attribute on zigpy.quirks where the current layouts are shared with the quirk
SHARED_LAYOUTS_ATTR = "_control4_keypads_layouts"
# ...the keypad-wide settings ({ieee: {"click_window_ms": n}})
SHARED_SETTINGS_ATTR = "_control4_keypads_settings"
# ...and where the quirk shares firmware / bootloader versions it has read
SHARED_INFO_ATTR = "_control4_keypads_info"

BLUEPRINTS_DIR = Path(__file__).parent / "blueprints"

LEGACY_YAML = "c4_keypads.yaml"

ZHA_DOMAIN = "zha"
SUPPORTED_MODELS = ("C4-SDAPD240",)

# Quirk raw-command cluster (see quirks/zz_c4_local_models.py)
RAW_ENDPOINT = 240
RAW_CLUSTER = 0xFC9A

# ZHA light endpoint -> keypad load number
LOAD_BY_ENDPOINT = {1: 1, 11: 2}

NUM_SLOTS = 6
# Control4 Square caps come as single, double or triple height
MAX_CAP_ROWS = 3
ROCKER_SLOT = 6

KEEP = "keep"
# Button behaviour on the keypad itself (pushed by the quirk)
ACTIONS = [
    KEEP,
    "none",
    "load1_toggle",
    "load1_on",
    "load1_off",
    "load2_toggle",
    "load2_on",
    "load2_off",
]
LED_MODES = [KEEP, "ha", "load1", "load2"]

DEFAULT_FULL_RANGE_MS = 4000

# How long HA waits after a press for another before firing short / double /
# triple press. The keypad's own count comes 1.64 s after the last press; its
# hold starts 0.41 s in, so the window can't be shorter than that. 0 = use the
# keypad's own count. Kept in step with quirks/c4_click_counter.py.
CLICK_WINDOW_DEFAULT_MS = 500
CLICK_WINDOW_KEYPAD = 0
CLICK_WINDOWS_MS = [500, 600, 800, 1000, 1200, CLICK_WINDOW_KEYPAD]

CONF_KEYPADS = "keypads"
CONF_BUTTONS = "buttons"
CONF_LAYOUT = "layout"
CONF_CLICK_WINDOW = "click_window_ms"
CONF_DEVICE = "device"

SERVICE_START_DIMMING = "start_dimming"
SERVICE_STOP_DIMMING = "stop_dimming"
SERVICE_SEND_COMMAND = "send_command"

ATTR_DIRECTION = "direction"
ATTR_FULL_RANGE_MS = "full_range_ms"
ATTR_COMMAND = "command"
ATTR_KIND = "kind"
