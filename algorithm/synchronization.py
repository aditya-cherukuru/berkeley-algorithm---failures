"""Synchronization round coordinator tying clocks, network, and failures together (Person 2 - Joel)."""

from __future__ import annotations

import logging
import time
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from algorithm.berkeley import BerkeleyAlgorithm
    from algorithm.clock import LocalClock
    from config import SimulationConfig
    from failures.node_failures import NodeFailureManager
    from measurements.message_counter import MessageCounter
    from measurements.time_measurements import TimeMeasurementTracker
    from network.client import UDPClient
    from network.server import UDPServer


logger = logging.getLogger(__name__)


class Synchronizer:
    """Coordinate in-process rounds until UDP callbacks are wired in main."""

    def __init__(
        self,
        config: SimulationConfig,
        clocks: dict[int, LocalClock],
        algorithm: BerkeleyAlgorithm,
        node_failure_manager: NodeFailureManager | None = None,
        udp_client: UDPClient | None = None,
        servers: dict[int, UDPServer] | None = None,
        message_counter: MessageCounter | None = None,
        time_tracker: TimeMeasurementTracker | None = None,
    ) -> None:
        self.config = config
        self.clocks = clocks
        self.algorithm = algorithm
        self.node_failure_manager = node_failure_manager
        self.udp_client = udp_client
        self.servers = servers or {}
        self.message_counter = message_counter
        self.time_tracker = time_tracker
        self.current_leader_id: int = config.initial_leader_id

    def _available_nodes(self) -> list[int]:
        """Let the failure manager own recovery, failures and leader selection."""
        manager = self.node_failure_manager
        if manager is None:
            return sorted(self.clocks)

        if self.config.failures.enable_node_failures:
            manager.recover_due_nodes()
            manager.maybe_fail_nodes()

        alive = manager.alive_node_ids()
        if self.config.failures.enable_node_failures and alive and manager.leader_id not in alive:
            manager.leader_id = manager.elect_new_leader()
        self.current_leader_id = manager.leader_id
        return [node_id for node_id in alive if node_id in self.clocks]

    def _poll_peer(self, node_id: int, round_id: int) -> float | None:
        """UDPClient.send_and_wait will supply the reading or None on timeout."""
        return self.clocks[node_id].get_time()

    def _adjust_peer(self, node_id: int, delta: float, round_id: int) -> None:
        """With UDP, send TIME_ADJUSTMENT and let the peer handler apply it."""
        self.clocks[node_id].adjust(delta)

    def run_round(self, round_id: int) -> dict[str, Any]:
        """Collect readings and record the before/after snapshots even for skipped rounds."""
        if self.config.failures.enable_message_failures:
            raise NotImplementedError("Message failures require UDP transport and server callbacks.")

        available = self._available_nodes()
        leader = self.current_leader_id
        before = {}
        adjustments = {}
        if leader in available:
            before[leader] = self.clocks[leader].get_time()
            peers = {}
            for node_id in available:
                if node_id == leader:
                    continue
                reading = self._poll_peer(node_id, round_id)
                if reading is not None:
                    peers[node_id] = reading
            before.update(peers)
            adjustments = self.algorithm.compute_adjustments(leader, before[leader], peers)

        if adjustments and not self.config.algorithm.allow_backward_jump:
            # Leave fast clocks alone so a far-ahead outlier cannot advance the group.
            adjustments = {node: max(0.0, delta) for node, delta in adjustments.items()}

        for node_id, delta in adjustments.items():
            if node_id == leader:
                self.clocks[leader].adjust(delta)
            else:
                self._adjust_peer(node_id, delta, round_id)

        data = {
            "round_id": round_id,
            "leader_id": leader,
            "skipped": not adjustments,
            "times_before": before,
            "adjustments": adjustments,
            "times_after": {node: self.clocks[node].get_time() for node in before},
        }
        if self.time_tracker is not None:
            self.time_tracker.record_round(round_id, data)
        logger.info("Round %d | leader=%s | adjustments (s)=%s", round_id, leader, adjustments)
        return data

    def run(self) -> None:
        """Space rounds by the configured interval, leaving placeholder servers idle."""
        settings = self.config.algorithm
        for round_id in range(1, settings.num_sync_rounds + 1):
            if round_id > 1:
                time.sleep(settings.sync_interval_sec)
            self.run_round(round_id)
