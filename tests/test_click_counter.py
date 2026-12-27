"""Click counting for the SDAPD240 (quirks/c4_click_counter.py).

The module has no zigpy imports, so it is loaded straight from its file.
"""

import asyncio
import importlib.util
from pathlib import Path

import pytest

from custom_components.control4_keypads import const

_PATH = (
    Path(__file__).parents[1]
    / "custom_components"
    / "control4_keypads"
    / "quirks"
    / "c4_click_counter.py"
)
_spec = importlib.util.spec_from_file_location("c4_click_counter", _PATH)
cc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cc)

WINDOW = 0.05


@pytest.fixture
def counter():
    resolved: list[tuple[int, int]] = []
    c = cc.ClickCounter(WINDOW, lambda button, count: resolved.append((button, count)))
    c.resolved = resolved
    yield c
    c.cancel_all()


async def _wait(windows: float) -> None:
    await asyncio.sleep(WINDOW * windows)


async def test_single_press(counter):
    counter.press(0)
    await _wait(0.5)
    assert counter.resolved == []
    await _wait(1.5)
    assert counter.resolved == [(0, 1)]


@pytest.mark.parametrize("presses", [2, 3, 4])
async def test_quick_presses_count_together(counter, presses):
    for _ in range(presses):
        counter.press(0)
        await _wait(0.4)
    await _wait(2)
    assert counter.resolved == [(0, presses)]


async def test_window_restarts_on_each_press(counter):
    counter.press(0)
    await _wait(0.7)
    counter.press(0)
    await _wait(0.7)
    # 1.4 windows after the first press, but only 0.7 after the second
    assert counter.resolved == []
    assert counter.pending(0) == 2
    await _wait(1)
    assert counter.resolved == [(0, 2)]


async def test_slow_presses_count_separately(counter):
    counter.press(0)
    await _wait(2)
    counter.press(0)
    await _wait(2)
    assert counter.resolved == [(0, 1), (0, 1)]


async def test_hold_cancels_the_count(counter):
    counter.press(0)
    assert counter.hold(0) is True
    await _wait(2)
    assert counter.resolved == []
    assert counter.hold(0) is False


async def test_buttons_are_independent(counter):
    counter.press(0)
    counter.press(5)
    counter.press(5)
    counter.hold(6)
    await _wait(2)
    assert sorted(counter.resolved) == [(0, 1), (5, 2)]


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (500, 500),
        ("800", 800),
        (0, 0),
        (100, cc.MIN_CLICK_WINDOW_MS),
        (5000, cc.MAX_CLICK_WINDOW_MS),
        (None, cc.DEFAULT_CLICK_WINDOW_MS),
        ("soon", cc.DEFAULT_CLICK_WINDOW_MS),
    ],
)
def test_clean_window_ms(value, expected):
    assert cc.clean_window_ms(value) == expected


def test_constants_match_the_integration():
    assert const.CLICK_WINDOW_DEFAULT_MS == cc.DEFAULT_CLICK_WINDOW_MS
    assert const.CLICK_WINDOW_KEYPAD == cc.KEYPAD_CLICK_TIMING
    # every choice in the editor reaches the quirk unchanged
    for ms in const.CLICK_WINDOWS_MS:
        assert cc.clean_window_ms(ms) == ms


def test_quirk_version_matches():
    quirk = (_PATH.parent / "zz_c4_local_models.py").read_text(encoding="utf-8")
    assert f"\nQUIRK_VERSION = {const.REQUIRED_QUIRK_VERSION}\n" in quirk
