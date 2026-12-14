"""Shared configuration and protocol constants for the Berkeley Clock Synchronization project."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
import random
from typing import Optional

BASE_DIR = Path(__file__).resolve().parent
RESULTS_DIR = BASE_DIR / "measurements" / "results"


class MessageType(str, Enum):
    """Standard UDP message types shared across algorithm, failures, and network layers."""

    # Berkeley synchronization (Person 2)
    TIME_REQUEST = "TIME_REQUEST"
    TIME_RESPONSE = "TIME_RESPONSE"
    TIME_ADJUSTMENT = "TIME_ADJUSTMENT"

    # Liveness & leader election (Person 3)
    HEARTBEAT = "HEARTBEAT"
    HEARTBEAT_ACK = "HEARTBEAT_ACK"
    ELECTION = "ELECTION"
    ELECTION_OK = "ELECTION_OK"
    COORDINATOR = "COORDINATOR"


@dataclass(frozen=True)
class NodeConfig:
    """Configuration for a single distributed node."""

    node_id: int
    host: str
    port: int
    initial_offset_sec: float = 0.0
    drift_rate: float = 0.0
    is_initial_leader: bool = False


@dataclass
class AlgorithmConfig:
    """Configuration for the Berkeley clock synchronization algorithm (Person 2)."""

    sync_interval_sec: float = 2.0
    num_sync_rounds: int = 10
    max_acceptable_offset_sec: float = 5.0
    allow_backward_jump: bool = True
    default_drift_range: tuple[float, float] = (-0.01, 0.01)
    default_initial_offset_range: tuple[float, float] = (-10.0, 10.0)


@dataclass
class FailureConfig:
    """Configuration for node failures (Person 3) and message failures (Person 4)."""

    # Node failure settings (Person 3)
    enable_node_failures: bool = False
    node_failure_prob: float = 0.05
    permanent_failure_ratio: float = 0.2
    temp_failure_min_sec: float = 3.0
    temp_failure_max_sec: float = 8.0
    leader_heartbeat_interval_sec: float = 1.0
    leader_election_timeout_sec: float = 2.5

    # Message failure settings (Person 4)
    enable_message_failures: bool = False
    message_loss_prob: float = 0.05
    message_delay_ms_range: tuple[float, float] = (0.0, 0.0)


@dataclass
class NetworkConfig:
    """Configuration for UDP networking and timeouts (Person 4)."""

    host: str = "127.0.0.1"
    base_port: int = 5000
    socket_timeout_sec: float = 1.0
    recv_buffer_size: int = 4096
    max_retries: int = 2
    encoding: str = "utf-8"


@dataclass
class SimulationConfig:
    """Top-level shared configuration passed across modules and tests."""

    num_nodes: int = 5
    initial_leader_id: int = 5
    random_seed: Optional[int] = 42
    log_level: str = "INFO"
    results_dir: Path = RESULTS_DIR
    nodes: list[NodeConfig] = field(default_factory=list)
    algorithm: AlgorithmConfig = field(default_factory=AlgorithmConfig)
    failures: FailureConfig = field(default_factory=FailureConfig)
    network: NetworkConfig = field(default_factory=NetworkConfig)

    def get_node(self, node_id: int) -> NodeConfig:
        """Return the NodeConfig for a given node_id."""
        for node in self.nodes:
            if node.node_id == node_id:
                return node
        raise KeyError(f"Unknown node_id: {node_id}")

    def peer_nodes(self, node_id: int) -> list[NodeConfig]:
        """Return all NodeConfig entries except the specified node_id."""
        return [node for node in self.nodes if node.node_id != node_id]


def build_default_config(
    num_nodes: int = 5,
    num_sync_rounds: int = 10,
    sync_interval_sec: float = 2.0,
    base_port: int = 5000,
    host: str = "127.0.0.1",
    enable_node_failures: bool = False,
    node_failure_prob: float = 0.05,
    enable_message_failures: bool = False,
    message_loss_prob: float = 0.05,
    random_seed: Optional[int] = 42,
    log_level: str = "INFO",
) -> SimulationConfig:
    """Build a complete SimulationConfig with deterministic per-node skew and drift."""
    if num_nodes < 2:
        raise ValueError("num_nodes must be at least 2 for synchronization.")

    rng = random.Random(random_seed)
    alg_cfg = AlgorithmConfig(
        sync_interval_sec=sync_interval_sec,
        num_sync_rounds=num_sync_rounds,
    )
    fail_cfg = FailureConfig(
        enable_node_failures=enable_node_failures,
        node_failure_prob=node_failure_prob,
        enable_message_failures=enable_message_failures,
        message_loss_prob=message_loss_prob,
    )
    net_cfg = NetworkConfig(host=host, base_port=base_port)

    initial_leader_id = num_nodes
    nodes: list[NodeConfig] = []
    for node_id in range(1, num_nodes + 1):
        is_leader = node_id == initial_leader_id
        initial_offset = 0.0 if is_leader else round(
            rng.uniform(*alg_cfg.default_initial_offset_range), 3
        )
        drift_rate = round(rng.uniform(*alg_cfg.default_drift_range), 6)
        nodes.append(
            NodeConfig(
                node_id=node_id,
                host=host,
                port=base_port + node_id,
                initial_offset_sec=initial_offset,
                drift_rate=drift_rate,
                is_initial_leader=is_leader,
            )
        )

    return SimulationConfig(
        num_nodes=num_nodes,
        initial_leader_id=initial_leader_id,
        random_seed=random_seed,
        log_level=log_level,
        results_dir=RESULTS_DIR,
        nodes=nodes,
        algorithm=alg_cfg,
        failures=fail_cfg,
        network=net_cfg,
    )
