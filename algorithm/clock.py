"""Local simulated clock with initial offset and drift (Person 2 - Joel)."""

from __future__ import annotations

import threading
import time


class LocalClock:
    """A clock in simulated seconds, independent of the computer's date and time."""

    # Start halfway through a simulated day so signed offsets stay easy to read.
    START_SEC = 43_200.0

    def __init__(
        self,
        node_id: int,
        initial_offset_sec: float = 0.0,
        drift_rate: float = 0.0,
    ) -> None:
        self.node_id = node_id
        self.initial_offset_sec = initial_offset_sec
        self.drift_rate = drift_rate
        self._lock = threading.Lock()
        self._last_real_time = time.monotonic()
        self._current_time = self.START_SEC + initial_offset_sec

    def _time_at(self, now: float) -> float:
        """Evaluate the clock at a monotonic instant while holding the lock."""
        elapsed = now - self._last_real_time
        return self._current_time + elapsed * (1.0 + self.drift_rate)

    def get_time(self) -> float:
        """Read the simulated time without rounding away drift on repeated reads."""
        with self._lock:
            return self._time_at(time.monotonic())

    def adjust(self, offset_sec: float) -> None:
        """Shift the clock's baseline, preserving all elapsed time and drift."""
        with self._lock:
            self._current_time += offset_sec

    def set_time(self, target_time_sec: float) -> None:
        """Set an absolute time and continue drifting from this instant."""
        with self._lock:
            self._last_real_time = time.monotonic()
            self._current_time = target_time_sec
