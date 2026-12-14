"""End-to-end integration tests for the full distributed simulation (Person 1 - Phase 2)."""

import unittest

from config import build_default_config
import main as app_main


class TestFullSystem(unittest.TestCase):
    """Smoke and integration tests for `config.py`, `main.py`, and full system."""

    def test_build_default_config_generates_valid_cluster(self) -> None:
        cfg = build_default_config(num_nodes=4, num_sync_rounds=5, random_seed=123)
        self.assertEqual(len(cfg.nodes), 4)
        self.assertEqual(cfg.initial_leader_id, 4)
        self.assertEqual([n.port for n in cfg.nodes], [5001, 5002, 5003, 5004])
        self.assertTrue(cfg.get_node(4).is_initial_leader)
        self.assertEqual(len(cfg.peer_nodes(4)), 3)

    def test_main_check_config_exits_cleanly(self) -> None:
        exit_code = app_main.main(["--nodes", "3", "--check-config"])
        self.assertEqual(exit_code, 0)

    def test_main_runs_gracefully_with_stubs(self) -> None:
        exit_code = app_main.main(["--nodes", "3", "--rounds", "2"])
        self.assertEqual(exit_code, 0)

    @unittest.skip("TODO (Person 1 - Phase 2): enable once Person 2-4 complete implementation")
    def test_full_system_convergence_under_failures(self) -> None:
        pass


if __name__ == "__main__":
    unittest.main()
