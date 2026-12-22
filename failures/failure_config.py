"""Failure state definitions and helper configuration (Person 3 - Shreedhar)."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from config import FailureConfig


class NodeStatus(str, Enum):
    """Operational state of a cluster node."""

    ALIVE = "ALIVE"
    TEMP_FAILED = "TEMP_FAILED"
    PERM_FAILED = "PERM_FAILED"


@dataclass
class NodeFailureState:
    """Tracks failure status and scheduled recovery time for a single node."""

    node_id: int
    status: NodeStatus = NodeStatus.ALIVE
    recover_at_monotonic: float | None = None
    failed_at_monotonic: float | None = None
    failure_count: int = 0
    recovery_count: int = 0


@dataclass(frozen=True)
class FailureEvent:
    """Structured record of a failure, recovery, liveness, or election event."""

    event_type: str
    node_id: int
    timestamp_monotonic: float
    details: dict[str, Any] = field(default_factory=dict)


__all__ = ["FailureConfig", "FailureEvent", "NodeFailureState", "NodeStatus"]
