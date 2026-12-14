"""Message loss and delay simulation for outgoing UDP packets (Person 4 - Paavo)."""

from __future__ import annotations

import random


class MessageFailureSimulator:
    """Simulates unreliable UDP channels (packet loss and optional network delay).

    TODO (Person 4 - Paavo):
        - Ensure EVERY outgoing UDP message passes through this simulator before `sendto`.
        - Drop packets with probability `loss_prob` (e.g., 5% = 0.05).
        - Optionally apply random delay in `delay_ms_range`.
        - Track dropped/delayed message counts if useful for verification.
    """

    def __init__(
        self,
        loss_prob: float = 0.05,
        delay_ms_range: tuple[float, float] = (0.0, 0.0),
        seed: int | None = None,
    ) -> None:
        self.loss_prob = loss_prob
        self.delay_ms_range = delay_ms_range
        self._rng = random.Random(seed)
        self.dropped_count: int = 0
        self.sent_count: int = 0

    def should_drop(self) -> bool:
        """Return True if the outgoing message should be dropped."""
        raise NotImplementedError(
            "Person 4 (Paavo): implement MessageFailureSimulator.should_drop()"
        )

    def apply(self, payload: bytes) -> bytes | None:
        """Process an outgoing serialized payload, returning None if dropped."""
        raise NotImplementedError(
            "Person 4 (Paavo): implement MessageFailureSimulator.apply()"
        )
