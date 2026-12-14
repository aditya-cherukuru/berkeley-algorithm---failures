"""Failure simulation package: node failures (Person 3) and message failures (Person 4)."""

from failures.failure_config import NodeStatus
from failures.message_failures import MessageFailureSimulator
from failures.node_failures import NodeFailureManager

__all__ = ["MessageFailureSimulator", "NodeFailureManager", "NodeStatus"]
