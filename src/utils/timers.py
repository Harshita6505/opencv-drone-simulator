"""Timing utilities."""
from __future__ import annotations

from collections import deque
from time import perf_counter


class FrameTimer:
    """Rolling-window FPS counter."""

    def __init__(self, window: int = 60) -> None:
        self._times: deque[float] = deque(maxlen=window)
        self._last = perf_counter()

    def tick(self) -> float:
        now = perf_counter()
        self._times.append(now - self._last)
        self._last = now
        avg = sum(self._times) / len(self._times) if self._times else 1e-6
        return 1.0 / avg if avg > 0 else 0.0
