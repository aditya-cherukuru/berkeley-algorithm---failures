"""Core Berkeley clock difference and correction calculation (Person 2 - Joel)."""

from __future__ import annotations

import math
from statistics import mean


def _valid_time(value: object) -> bool:
    """Only finite numeric timestamps can contribute to a round."""
    if type(value) not in (int, float):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


class BerkeleyAlgorithm:
    """Compute signed clock corrections relative to a trusted leader."""

    def __init__(self, max_acceptable_offset_sec: float = 5.0) -> None:
        self.max_acceptable_offset_sec = max_acceptable_offset_sec

    def compute_adjustments(
        self,
        leader_id: int,
        leader_time: float,
        peer_times: dict[int, float],
    ) -> dict[int, float]:
        """Return corrections in seconds. Use math.inf to disable filtering.

        Valid outliers receive corrections but cannot influence the target.
        Ignore missing or invalid readings. An invalid leader leaves the
        round without a reference, so no adjustments are returned.
        """
        if not _valid_time(leader_time):
            return {}

        offsets = {leader_id: 0.0}
        accepted = [0.0]  # The leader always contributes exactly once.
        for node_id, reading in peer_times.items():
            if node_id == leader_id or not _valid_time(reading):
                continue
            difference = float(reading) - leader_time
            if math.isfinite(difference):
                offsets[node_id] = difference
                if abs(difference) <= self.max_acceptable_offset_sec:
                    accepted.append(difference)

        average = mean(accepted)
        adjustments = {}
        for node_id, difference in offsets.items():
            correction = average - difference
            if math.isfinite(correction):
                adjustments[node_id] = correction
        return adjustments
