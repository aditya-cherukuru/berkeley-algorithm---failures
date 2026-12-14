"""Synchronization round coordinator tying clocks, network, and failures together (Person 2 - Joel)."""

from __future__ import annotations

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


class Synchronizer:
    """Orchestrates Berkeley synchronization rounds across all cluster nodes.

    TODO (Person 2 - Joel, integrated later with Person 3 & 4):
        - Run `config.algorithm.num_sync_rounds` rounds spaced by `sync_interval_sec`.
        - In each round:
          1. Leader polls peers for their clock times (or reads local clocks in single-process phase).
          2. Leader computes corrections via `BerkeleyAlgorithm.compute_adjustments`.
          3. Corrections are distributed and applied to each `LocalClock`.
        - Leave clean hooks for `NodeFailureManager` (Person 3), `UDPClient`/`UDPServer` (Person 4),
          and `MessageCounter`/`TimeMeasurementTracker` (Person 1).
    """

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

    def run_round(self, round_id: int) -> dict[str, Any]:
        """Execute a single Berkeley synchronization round and return round metrics."""
        raise NotImplementedError("Person 2 (Joel): implement Synchronizer.run_round()")

    def run(self) -> None:
        """Start servers (if wired), execute all sync rounds, and shut down cleanly."""
        raise NotImplementedError("Person 2 (Joel): implement Synchronizer.run()")
