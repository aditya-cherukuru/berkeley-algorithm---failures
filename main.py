"""Main entry point for the Berkeley Clock Synchronization simulation."""

from __future__ import annotations

import argparse
import logging
import sys
from typing import Sequence

from config import SimulationConfig, build_default_config


def configure_logging(level_name: str) -> None:
    """Configure root logging formatting and log level."""
    numeric_level = getattr(logging, level_name.upper(), logging.INFO)
    logging.basicConfig(
        level=numeric_level,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%H:%M:%S",
    )


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse command-line options for configuring and running the simulation."""
    parser = argparse.ArgumentParser(
        description="Distributed Berkeley Clock Synchronization Simulation with Failures",
    )
    parser.add_argument(
        "--nodes",
        type=int,
        default=5,
        help="Total number of nodes in the cluster (default: 5)",
    )
    parser.add_argument(
        "--rounds",
        type=int,
        default=10,
        help="Number of synchronization rounds to run (default: 10)",
    )
    parser.add_argument(
        "--interval",
        type=float,
        default=2.0,
        help="Seconds between synchronization rounds (default: 2.0)",
    )
    parser.add_argument(
        "--base-port",
        type=int,
        default=5000,
        help="Base UDP port; node i listens on base_port + i (default: 5000)",
    )
    parser.add_argument(
        "--node-failures",
        action="store_true",
        help="Enable random temporary and permanent node failures (Person 3)",
    )
    parser.add_argument(
        "--node-failure-prob",
        type=float,
        default=0.05,
        help="Per-round probability of a node failing when enabled (default: 0.05)",
    )
    parser.add_argument(
        "--message-failures",
        action="store_true",
        help="Enable simulated UDP message loss/delay (Person 4)",
    )
    parser.add_argument(
        "--loss-rate",
        type=float,
        default=0.05,
        help="Probability of dropping an outgoing UDP message when enabled (default: 0.05)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed for reproducible drift, offset, and failures (default: 42)",
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logging verbosity (default: INFO)",
    )
    parser.add_argument(
        "--check-config",
        action="store_true",
        help="Print the generated cluster configuration and exit without running rounds",
    )
    return parser.parse_args(argv)


def print_cluster_summary(cfg: SimulationConfig) -> None:
    """Print a concise summary of the configured cluster and nodes."""
    logger = logging.getLogger("main")
    logger.info(
        "Cluster config: nodes=%d, initial_leader=%d, rounds=%d, interval=%.2fs, seed=%s",
        cfg.num_nodes,
        cfg.initial_leader_id,
        cfg.algorithm.num_sync_rounds,
        cfg.algorithm.sync_interval_sec,
        cfg.random_seed,
    )
    logger.info(
        "Failures config: node_failures=%s (p=%.2f), message_failures=%s (loss=%.2f)",
        cfg.failures.enable_node_failures,
        cfg.failures.node_failure_prob,
        cfg.failures.enable_message_failures,
        cfg.failures.message_loss_prob,
    )
    for node in cfg.nodes:
        role = "LEADER" if node.is_initial_leader else "WORKER"
        logger.info(
            "  Node %d [%s] -> %s:%d | init_offset=%+.3fs | drift=%+.6fs/s",
            node.node_id,
            role,
            node.host,
            node.port,
            node.initial_offset_sec,
            node.drift_rate,
        )


def run_simulation(cfg: SimulationConfig) -> int:
    """Start cluster nodes, execute synchronization rounds, and collect measurements.

    Note:
        Full execution requires implementations from:
        - Person 2 (`algorithm/`): clocks, drift, Berkeley calculation, sync rounds
        - Person 3 (`failures/node_failures.py`): node failures & leader election
        - Person 4 (`network/`, `failures/message_failures.py`): UDP transport & loss
        - Person 1 (`measurements/`): accuracy, recovery time, message overhead
    """
    logger = logging.getLogger("main")
    print_cluster_summary(cfg)

    try:
        from algorithm.clock import LocalClock
        from algorithm.berkeley import BerkeleyAlgorithm
        from algorithm.synchronization import Synchronizer
        from failures.message_failures import MessageFailureSimulator
        from failures.node_failures import NodeFailureManager
        from measurements.message_counter import MessageCounter
        from measurements.time_measurements import TimeMeasurementTracker
        from network.client import UDPClient
        from network.server import UDPServer
    except ImportError as exc:
        logger.error("Failed to import project module: %s", exc)
        return 1

    try:
        clocks = {
            node.node_id: LocalClock(
                node_id=node.node_id,
                initial_offset_sec=node.initial_offset_sec,
                drift_rate=node.drift_rate,
            )
            for node in cfg.nodes
        }
        berkeley = BerkeleyAlgorithm(
            max_acceptable_offset_sec=cfg.algorithm.max_acceptable_offset_sec,
        )
        msg_failure_sim = MessageFailureSimulator(
            loss_prob=cfg.failures.message_loss_prob if cfg.failures.enable_message_failures else 0.0,
            delay_ms_range=cfg.failures.message_delay_ms_range,
            seed=cfg.random_seed,
        )
        node_failure_mgr = NodeFailureManager(cfg)
        msg_counter = MessageCounter()
        time_tracker = TimeMeasurementTracker(cfg.results_dir)
        udp_client = UDPClient(
            failure_simulator=msg_failure_sim,
            timeout_sec=cfg.network.socket_timeout_sec,
            max_retries=cfg.network.max_retries,
        )

        # Placeholder server/synchronizer orchestration until Person 2-4 wire full transport.
        servers = {
            node.node_id: UDPServer(
                host=node.host,
                port=node.port,
                on_message=lambda msg, addr: None,
                buffer_size=cfg.network.recv_buffer_size,
            )
            for node in cfg.nodes
        }
        synchronizer = Synchronizer(
            config=cfg,
            clocks=clocks,
            algorithm=berkeley,
            node_failure_manager=node_failure_mgr,
            udp_client=udp_client,
            servers=servers,
            message_counter=msg_counter,
            time_tracker=time_tracker,
        )
        synchronizer.run()
    except NotImplementedError as exc:
        logger.warning("Simulation paused: %s", exc)
        logger.info(
            "Repository skeleton is ready. Complete modules in order: "
            "Person 2 (algorithm) -> Person 3 (node failures) -> Person 4 (UDP/loss) -> Person 1 (tests & measurements)."
        )
        return 0

    return 0


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point."""
    args = parse_args(argv)
    configure_logging(args.log_level)

    cfg = build_default_config(
        num_nodes=args.nodes,
        num_sync_rounds=args.rounds,
        sync_interval_sec=args.interval,
        base_port=args.base_port,
        enable_node_failures=args.node_failures,
        node_failure_prob=args.node_failure_prob,
        enable_message_failures=args.message_failures,
        message_loss_prob=args.loss_rate,
        random_seed=args.seed,
        log_level=args.log_level,
    )

    if args.check_config:
        print_cluster_summary(cfg)
        return 0

    return run_simulation(cfg)


if __name__ == "__main__":
    sys.exit(main())
