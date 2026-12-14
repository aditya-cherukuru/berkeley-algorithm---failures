"""Shared message schema and serialization helpers over UDP (Person 4 - Paavo)."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
import json
import time
from typing import Any


@dataclass
class Message:
    """Standard JSON-serializable envelope exchanged between nodes over UDP."""

    msg_type: str
    sender_id: int
    target_id: int
    payload: dict[str, Any] = field(default_factory=dict)
    timestamp: float = field(default_factory=time.time)
    round_id: int | None = None

    def to_bytes(self, encoding: str = "utf-8") -> bytes:
        """Serialize the message to JSON bytes for UDP transmission."""
        return json.dumps(asdict(self)).encode(encoding)

    @classmethod
    def from_bytes(cls, data: bytes, encoding: str = "utf-8") -> Message:
        """Deserialize JSON bytes received from UDP into a Message instance."""
        raw = json.loads(data.decode(encoding))
        return cls(
            msg_type=raw["msg_type"],
            sender_id=int(raw["sender_id"]),
            target_id=int(raw["target_id"]),
            payload=dict(raw.get("payload", {})),
            timestamp=float(raw.get("timestamp", 0.0)),
            round_id=raw.get("round_id"),
        )
