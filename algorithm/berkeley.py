"""Core Berkeley clock difference and correction calculation (Person 2 - Joel)."""

from __future__ import annotations


class BerkeleyAlgorithm:
    """Computes fault-tolerant average clock offsets for the Berkeley algorithm.

    TODO (Person 2 - Joel):
        - Compute differences relative to `leader_time` for each responding node.
        - Optionally discard outlier offsets exceeding `max_acceptable_offset_sec`.
        - Compute the average difference (including leader's 0.0 difference).
        - Return per-node signed adjustments `{node_id: adjustment_sec}`.
    """

    def __init__(self, max_acceptable_offset_sec: float = 5.0) -> None:
        self.max_acceptable_offset_sec = max_acceptable_offset_sec

    def compute_adjustments(
        self,
        leader_id: int,
        leader_time: float,
        peer_times: dict[int, float],
    ) -> dict[int, float]:
        """Calculate clock adjustment deltas (in seconds) for leader and peers.

        Args:
            leader_id: ID of the active time server (coordinator).
            leader_time: Leader's local clock reading at the start of the round.
            peer_times: Mapping of `{peer_node_id: peer_local_time}` for peers that replied.

        Returns:
            Mapping of `{node_id: delta_sec}` where positive delta advances the clock
            and negative delta slows/steps it back. Must include `leader_id`.
        """
        raise NotImplementedError(
            "Person 2 (Joel): implement BerkeleyAlgorithm.compute_adjustments()"
        )
