"""Synchronization accuracy, execution time, and recovery time tracking (Person 1 - Aditya)."""

from __future__ import annotations

from pathlib import Path


class TimeMeasurementTracker:
    """Collects clock spread, sync execution time, and leader recovery metrics.

    TODO (Person 1 - Aditya, Phase 2):
        - Record pre-sync and post-sync clock spread across alive nodes.
        - Measure per-round synchronization execution time.
        - Measure recovery time after temporary node failures and leader elections.
        - Export measurements to CSV/JSON under `results_dir`.
    """

    def __init__(self, results_dir: Path) -> None:
        self.results_dir = results_dir
        self.records: list[dict] = []

    def record_round(self, round_id: int, data: dict) -> None:
        """Record timing and accuracy metrics for a synchronization round."""
        self.records.append({"round_id": round_id, **data})

    def export(self, filename: str = "time_measurements.json") -> Path:
        """Persist collected measurements to `results_dir`."""
        raise NotImplementedError(
            "Person 1 (Aditya - Phase 2): implement TimeMeasurementTracker.export()"
        )
