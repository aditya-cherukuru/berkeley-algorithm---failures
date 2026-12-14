"""Failure state definitions and helper configuration (Person 3 - Shreedhar)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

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


__all__ = ["FailureConfig", "NodeFailureState", "NodeStatus"]
