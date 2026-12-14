"""Local simulated clock with initial offset and drift (Person 2 - Joel)."""

from __future__ import annotations

import threading
import time


class LocalClock:
    """Represents a node's local clock with simulated skew and linear drift.

    TODO (Person 2 - Joel):
        - Track reference monotonic/wall time and advance local time using `drift_rate`:
          local_elapsed = real_elapsed * (1.0 + drift_rate)
        - Support thread-safe reads (`get_time`) and corrections (`adjust`, `set_time`).
    """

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
        self._current_time = time.time() + initial_offset_sec

    def get_time(self) -> float:
        """Return the current local clock reading in seconds (including drift)."""
        raise NotImplementedError("Person 2 (Joel): implement LocalClock.get_time()")

    def adjust(self, offset_sec: float) -> None:
        """Apply a signed time correction (in seconds) to the local clock."""
        raise NotImplementedError("Person 2 (Joel): implement LocalClock.adjust()")

    def set_time(self, target_time_sec: float) -> None:
        """Reset the local clock to an explicit timestamp in seconds."""
        raise NotImplementedError("Person 2 (Joel): implement LocalClock.set_time()")
