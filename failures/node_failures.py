"""Node failure simulation and leader election (Person 3 - Shreedhar)."""

from __future__ import annotations

import logging
import random
import threading
import time
from typing import Any

from config import MessageType, SimulationConfig
from failures.failure_config import FailureEvent, NodeFailureState, NodeStatus

logger = logging.getLogger(__name__)


class NodeFailureManager:
    """Simulates temporary/permanent node crashes, recovery, and leader election.

    Uses `config.failures` parameters:
        - `enable_node_failures`: master switch for random failures in `maybe_fail_nodes()`.
        - `node_failure_prob`: per-call probability that each ALIVE node fails.
        - `permanent_failure_ratio`: fraction of failures that are permanent vs temporary.
        - `temp_failure_min_sec` / `temp_failure_max_sec`: outage duration range (seconds).

    Leader replacement implements the Bully algorithm: the highest-ID ALIVE node
    wins and broadcasts `COORDINATOR` to all other ALIVE nodes.
    """

    def __init__(self, config: SimulationConfig) -> None:
        self._validate_failure_config(config)
        self.config = config
        self._rng = random.Random(config.random_seed)
        self._lock = threading.RLock()
        self.states: dict[int, NodeFailureState] = {
            node.node_id: NodeFailureState(node_id=node.node_id)
            for node in config.nodes
        }
        self.leader_id: int = config.initial_leader_id
        self.event_history: list[FailureEvent] = []
        self.election_count: int = 0
        self.last_leader_failure_monotonic: float | None = None
        self.last_election_duration_sec: float | None = None
        self.last_election_messages: list[dict[str, Any]] = []

    @staticmethod
    def _validate_failure_config(config: SimulationConfig) -> None:
        fail_cfg = config.failures
        if not 0.0 <= fail_cfg.node_failure_prob <= 1.0:
            raise ValueError(
                f"node_failure_prob must be between 0.0 and 1.0, got {fail_cfg.node_failure_prob}"
            )
        if not 0.0 <= fail_cfg.permanent_failure_ratio <= 1.0:
            raise ValueError(
                "permanent_failure_ratio must be between 0.0 and 1.0, "
                f"got {fail_cfg.permanent_failure_ratio}"
            )
        if fail_cfg.temp_failure_min_sec < 0.0 or fail_cfg.temp_failure_max_sec < 0.0:
            raise ValueError("Temporary failure durations must be non-negative.")
        if fail_cfg.temp_failure_min_sec > fail_cfg.temp_failure_max_sec:
            raise ValueError(
                "temp_failure_min_sec cannot exceed temp_failure_max_sec: "
                f"{fail_cfg.temp_failure_min_sec} > {fail_cfg.temp_failure_max_sec}"
            )

    def _record_event(
        self,
        event_type: str,
        node_id: int,
        timestamp_monotonic: float,
        details: dict[str, Any] | None = None,
    ) -> None:
        self.event_history.append(
            FailureEvent(
                event_type=event_type,
                node_id=node_id,
                timestamp_monotonic=timestamp_monotonic,
                details=dict(details) if details else {},
            )
        )

    def is_node_alive(self, node_id: int) -> bool:
        """Return True if the node is currently ALIVE."""
        with self._lock:
            return self.states[node_id].status == NodeStatus.ALIVE

    def is_leader_alive(self) -> bool:
        """Return True if the current leader exists and is ALIVE."""
        with self._lock:
            return (
                self.leader_id in self.states
                and self.states[self.leader_id].status == NodeStatus.ALIVE
            )

    def alive_node_ids(self) -> list[int]:
        """Return sorted list of currently ALIVE node IDs."""
        with self._lock:
            return sorted(
                node_id
                for node_id, state in self.states.items()
                if state.status == NodeStatus.ALIVE
            )

    def failed_node_ids(self, permanent_only: bool = False) -> list[int]:
        """Return sorted list of currently failed node IDs."""
        with self._lock:
            if permanent_only:
                return sorted(
                    node_id
                    for node_id, state in self.states.items()
                    if state.status == NodeStatus.PERM_FAILED
                )
            return sorted(
                node_id
                for node_id, state in self.states.items()
                if state.status != NodeStatus.ALIVE
            )

    def _apply_failure(
        self,
        node_id: int,
        permanent: bool,
        now: float,
        duration_sec: float | None = None,
    ) -> NodeFailureState:
        """Transition an ALIVE node into TEMP_FAILED or PERM_FAILED state."""
        state = self.states[node_id]
        if state.status == NodeStatus.PERM_FAILED:
            logger.debug("Node %d is already permanently failed; ignoring failure trigger.", node_id)
            return state
        if state.status == NodeStatus.TEMP_FAILED and not permanent:
            logger.debug("Node %d is already temporarily failed; ignoring failure trigger.", node_id)
            return state

        fail_cfg = self.config.failures
        state.failed_at_monotonic = now
        state.failure_count += 1

        if permanent:
            state.status = NodeStatus.PERM_FAILED
            state.recover_at_monotonic = None
            self._record_event("NODE_PERM_FAILED", node_id, now)
            logger.warning("Node %d permanently failed.", node_id)
        else:
            if duration_sec is None:
                duration = self._rng.uniform(
                    fail_cfg.temp_failure_min_sec,
                    fail_cfg.temp_failure_max_sec,
                )
            else:
                if duration_sec < 0.0:
                    raise ValueError(f"duration_sec must be non-negative, got {duration_sec}")
                duration = duration_sec
            state.status = NodeStatus.TEMP_FAILED
            state.recover_at_monotonic = now + duration
            self._record_event(
                "NODE_TEMP_FAILED",
                node_id,
                now,
                details={
                    "duration_sec": duration,
                    "recover_at_monotonic": state.recover_at_monotonic,
                },
            )
            logger.warning(
                "Node %d temporarily failed (expected recovery in %.2fs).",
                node_id,
                duration,
            )

        if node_id == self.leader_id:
            self.last_leader_failure_monotonic = now
            self._record_event(
                "LEADER_FAILED",
                node_id,
                now,
                details={"permanent": permanent},
            )
            logger.warning(
                "Active leader (node %d) has failed; leader election required.",
                node_id,
            )

        return state

    def fail_node(
        self,
        node_id: int,
        permanent: bool = False,
        duration_sec: float | None = None,
        now: float | None = None,
    ) -> NodeFailureState:
        """Manually fail a specific node (temporary or permanent)."""
        current_time = time.monotonic() if now is None else now
        with self._lock:
            return self._apply_failure(
                node_id=node_id,
                permanent=permanent,
                now=current_time,
                duration_sec=duration_sec,
            )

    def maybe_fail_nodes(self, now: float | None = None) -> list[int]:
        """Randomly trigger temporary or permanent failures; return newly failed node IDs."""
        if not self.config.failures.enable_node_failures:
            return []

        fail_cfg = self.config.failures
        current_time = time.monotonic() if now is None else now
        newly_failed: list[int] = []

        with self._lock:
            for node_id in sorted(self.states):
                if self.states[node_id].status != NodeStatus.ALIVE:
                    continue
                if self._rng.random() < fail_cfg.node_failure_prob:
                    is_permanent = self._rng.random() < fail_cfg.permanent_failure_ratio
                    self._apply_failure(
                        node_id=node_id,
                        permanent=is_permanent,
                        now=current_time,
                    )
                    newly_failed.append(node_id)

        return newly_failed

    def recover_due_nodes(self, now: float | None = None) -> list[int]:
        """Bring nodes back online once their temporary failure duration expires."""
        current_time = time.monotonic() if now is None else now
        recovered: list[int] = []

        with self._lock:
            for node_id in sorted(self.states):
                state = self.states[node_id]
                if state.status != NodeStatus.TEMP_FAILED:
                    continue
                if (
                    state.recover_at_monotonic is not None
                    and current_time >= state.recover_at_monotonic
                ):
                    outage_sec = (
                        current_time - state.failed_at_monotonic
                        if state.failed_at_monotonic is not None
                        else None
                    )
                    state.status = NodeStatus.ALIVE
                    state.recover_at_monotonic = None
                    state.failed_at_monotonic = None
                    state.recovery_count += 1
                    recovered.append(node_id)
                    self._record_event(
                        "NODE_RECOVERED",
                        node_id,
                        current_time,
                        details={"outage_sec": outage_sec},
                    )
                    logger.info(
                        "Node %d recovered from temporary failure (outage=%.2fs).",
                        node_id,
                        outage_sec if outage_sec is not None else 0.0,
                    )

        return recovered

    def check_heartbeat(self, target_id: int, sender_id: int | None = None) -> bool:
        """Simulate a HEARTBEAT/HEARTBEAT_ACK check against a target node."""
        now = time.monotonic()
        with self._lock:
            alive = self.states[target_id].status == NodeStatus.ALIVE
            self._record_event(
                MessageType.HEARTBEAT_ACK.value if alive else MessageType.HEARTBEAT.value,
                target_id,
                now,
                details={
                    "sender_id": sender_id,
                    "target_id": target_id,
                    "ack_received": alive,
                },
            )
            return alive

    def elect_new_leader(self, initiator_id: int | None = None) -> int:
        """Run Bully leader election among ALIVE nodes and return the new leader's node_id."""
        election_start = time.monotonic()
        with self._lock:
            alive = sorted(
                node_id
                for node_id, state in self.states.items()
                if state.status == NodeStatus.ALIVE
            )
            if not alive:
                raise RuntimeError("No alive nodes available for leader election.")

            if initiator_id is None:
                initiator = alive[0]
            else:
                if initiator_id not in self.states:
                    raise KeyError(f"Unknown initiator_id: {initiator_id}")
                if self.states[initiator_id].status != NodeStatus.ALIVE:
                    raise ValueError(f"Initiator node {initiator_id} is not ALIVE.")
                initiator = initiator_id

            election_messages: list[dict[str, Any]] = []
            active_candidates = [initiator]
            visited_candidates: set[int] = set()
            all_node_ids = sorted(self.states)
            winner = max(alive)

            while active_candidates:
                candidate = min(active_candidates)
                active_candidates.remove(candidate)
                if candidate in visited_candidates:
                    continue
                visited_candidates.add(candidate)

                higher_nodes = [node_id for node_id in all_node_ids if node_id > candidate]
                got_ok = False
                for target_id in higher_nodes:
                    election_messages.append(
                        {
                            "msg_type": MessageType.ELECTION.value,
                            "sender_id": candidate,
                            "target_id": target_id,
                        }
                    )
                    if self.states[target_id].status == NodeStatus.ALIVE:
                        got_ok = True
                        election_messages.append(
                            {
                                "msg_type": MessageType.ELECTION_OK.value,
                                "sender_id": target_id,
                                "target_id": candidate,
                            }
                        )
                        if (
                            target_id not in visited_candidates
                            and target_id not in active_candidates
                        ):
                            active_candidates.append(target_id)

                if not got_ok:
                    winner = candidate
                    break

            for target_id in alive:
                if target_id == winner:
                    continue
                election_messages.append(
                    {
                        "msg_type": MessageType.COORDINATOR.value,
                        "sender_id": winner,
                        "target_id": target_id,
                    }
                )

            previous_leader = self.leader_id
            self.leader_id = winner
            self.election_count += 1
            election_end = time.monotonic()
            self.last_election_duration_sec = election_end - election_start
            self.last_election_messages = election_messages

            recovery_time_sec = (
                election_end - self.last_leader_failure_monotonic
                if self.last_leader_failure_monotonic is not None
                else None
            )
            self._record_event(
                MessageType.COORDINATOR.value,
                winner,
                election_end,
                details={
                    "previous_leader_id": previous_leader,
                    "initiator_id": initiator,
                    "alive_nodes": alive,
                    "message_count": len(election_messages),
                    "election_duration_sec": self.last_election_duration_sec,
                    "recovery_time_sec": recovery_time_sec,
                },
            )
            logger.info(
                "Leader election #%d complete (initiator=%d): node %d -> node %d "
                "(alive=%s, msgs=%d).",
                self.election_count,
                initiator,
                previous_leader,
                winner,
                alive,
                len(election_messages),
            )
            return winner

    def ensure_leader(self, initiator_id: int | None = None) -> int:
        """Return the current leader if ALIVE; otherwise elect and return a new leader."""
        with self._lock:
            if self.is_leader_alive():
                return self.leader_id
            return self.elect_new_leader(initiator_id=initiator_id)
