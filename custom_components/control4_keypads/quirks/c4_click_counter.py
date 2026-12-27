"""Click counting for keypads that only report presses (C4-SDAPD240).

Measured on hardware (2026-12-27, firmware 5.0.5): the keypad announces each
press-down straight away (`c4.dmx.bp`), sends nothing when a tap is released,
and only sends its own click count (`c4.dmx.cc`) 1.64 s after the LAST press.
A hold is announced 0.41 s into the press (`c4.dmx.hc`), then about once a
second, and no click count follows it.

Counting the presses here, with a shorter window, gives short / double /
triple presses much sooner than waiting for `c4.dmx.cc`. A hold cancels the
count. The window must be longer than the hold threshold: until then a press
could still turn into a hold.

No zigpy imports, so the tests can load this module on its own.
"""

from __future__ import annotations

import asyncio
from collections.abc import Callable

# Kept in step with const.py's CLICK_WINDOW_* (the quirk can't import the
# integration).
DEFAULT_CLICK_WINDOW_MS = 500
# 0 = don't count in HA: use the keypad's own click count (about 1.6 s)
KEYPAD_CLICK_TIMING = 0
# The keypad reports a hold 0.41 s into a press; anything shorter would fire
# a short press for the start of every hold.
MIN_CLICK_WINDOW_MS = 450
MAX_CLICK_WINDOW_MS = 1500


def clean_window_ms(value) -> int:
    """A stored window -> a usable one (0 = keypad's own timing)."""
    try:
        value = int(value)
    except (TypeError, ValueError):
        return DEFAULT_CLICK_WINDOW_MS
    if value == KEYPAD_CLICK_TIMING:
        return value
    return max(MIN_CLICK_WINDOW_MS, min(MAX_CLICK_WINDOW_MS, value))


class ClickCounter:
    """Count presses per button; report (button, count) once they stop.

    Call press() for every press-down and hold() when the keypad reports a
    hold. on_resolved(button, count) runs `window_s` after the last press of
    a run, unless a hold cancelled it. Must be used inside the event loop.
    """

    def __init__(self, window_s: float, on_resolved: Callable[[int, int], None]) -> None:
        self.window_s = window_s
        self._on_resolved = on_resolved
        # button -> (presses so far, timer)
        self._pending: dict[int, tuple[int, asyncio.TimerHandle]] = {}

    def press(self, button: int) -> int:
        """Record a press; return the count so far in this run."""
        count, timer = self._pending.get(button, (0, None))
        if timer is not None:
            timer.cancel()
        count += 1
        timer = asyncio.get_running_loop().call_later(self.window_s, self._resolve, button)
        self._pending[button] = (count, timer)
        return count

    def hold(self, button: int) -> bool:
        """The button is being held: drop its count. True if one was pending."""
        pending = self._pending.pop(button, None)
        if pending is None:
            return False
        pending[1].cancel()
        return True

    def pending(self, button: int) -> int:
        return self._pending.get(button, (0, None))[0]

    def cancel_all(self) -> None:
        for _count, timer in self._pending.values():
            timer.cancel()
        self._pending.clear()

    def _resolve(self, button: int) -> None:
        pending = self._pending.pop(button, None)
        if pending is not None:
            self._on_resolved(button, pending[0])
