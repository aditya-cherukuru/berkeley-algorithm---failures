"""Node failure simulation and leader election (Person 3 - Shreedhar)."""

from __future__ import annotations

import random

from config import SimulationConfig
from failures.failure_config import NodeFailureState, NodeStatus


class NodeFailureManager:
    """Simulates temporary/permanent node crashes, recovery, and leader election.

    TODO (Person 3 - Shreedhar):
        - Simulate random temporary and permanent node failures using `config.failures`.
        - Track when temporarily failed nodes come back online (`recover_due_nodes`).
        - Detect when the active time server (leader) has failed.
        - Implement leader election (e.g., Bully algorithm) to replace a failed time server.
    """

    def __init__(self, config: SimulationConfig) -> None:
        self.config = config
        self._rng = random.Random(config.random_seed)
        self.states: dict[int, NodeFailureState] = {
            node.node_id: NodeFailureState(node_id=node.node_id)
            for node in config.nodes
        }
        self.leader_id: int = config.initial_leader_id

    def is_node_alive(self, node_id: int) -> bool:
        """Return True if the node is currently ALIVE."""
        return self.states[node_id].status == NodeStatus.ALIVE

    def alive_node_ids(self) -> list[int]:
        """Return sorted list of currently ALIVE node IDs."""
        return sorted(
            node_id
            for node_id, state in self.states.items()
            if state.status == NodeStatus.ALIVE
        )

    def maybe_fail_nodes(self) -> list[int]:
        """Randomly trigger temporary or permanent failures; return newly failed node IDs."""
        raise NotImplementedError(
            "Person 3 (Shreedhar): implement NodeFailureManager.maybe_fail_nodes()"
        )

    def recover_due_nodes(self) -> list[int]:
        """Bring nodes back online once their temporary failure duration expires."""
        raise NotImplementedError(
            "Person 3 (Shreedhar): implement NodeFailureManager.recover_due_nodes()"
        )

    def elect_new_leader(self) -> int:
        """Run leader election among alive nodes and return the new leader's node_id."""
        raise NotImplementedError(
            "Person 3 (Shreedhar): implement NodeFailureManager.elect_new_leader()"
        )
