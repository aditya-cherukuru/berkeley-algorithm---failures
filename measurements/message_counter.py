"""Message overhead counter across synchronization and election rounds (Person 1 - Aditya)."""

from __future__ import annotations

from collections import Counter


class MessageCounter:
    """Tracks sent, received, dropped, and retried messages by message type.

    TODO (Person 1 - Aditya, Phase 2):
        - Increment counters on every send, receive, drop, and timeout/retry.
        - Compute total message overhead per sync round and per failure recovery.
    """

    def __init__(self) -> None:
        self.sent: Counter[str] = Counter()
        self.received: Counter[str] = Counter()
        self.dropped: Counter[str] = Counter()

    def record_sent(self, msg_type: str) -> None:
        """Increment sent count for `msg_type`."""
        self.sent[msg_type] += 1

    def record_received(self, msg_type: str) -> None:
        """Increment received count for `msg_type`."""
        self.received[msg_type] += 1

    def record_dropped(self, msg_type: str) -> None:
        """Increment dropped count for `msg_type`."""
        self.dropped[msg_type] += 1

    def summary(self) -> dict[str, dict[str, int]]:
        """Return a summary dictionary of message counts."""
        return {
            "sent": dict(self.sent),
            "received": dict(self.received),
            "dropped": dict(self.dropped),
        }
