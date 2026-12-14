"""Unit tests for UDP communication and message loss simulation (Person 1 - Phase 2)."""

import unittest

from config import MessageType
from network.communication import Message


class TestMessageFailures(unittest.TestCase):
    """Tests for `network/` and `failures/message_failures.py`."""

    def test_message_roundtrip_serialization(self) -> None:
        """Verify Message JSON serialization/deserialization works for UDP payloads."""
        msg = Message(
            msg_type=MessageType.TIME_REQUEST.value,
            sender_id=5,
            target_id=1,
            payload={"round": 1},
            timestamp=1000.5,
            round_id=1,
        )
        restored = Message.from_bytes(msg.to_bytes())
        self.assertEqual(restored.msg_type, MessageType.TIME_REQUEST.value)
        self.assertEqual(restored.sender_id, 5)
        self.assertEqual(restored.target_id, 1)
        self.assertEqual(restored.payload, {"round": 1})
        self.assertEqual(restored.round_id, 1)

    @unittest.skip("TODO (Person 1 - Phase 2): implement after Person 4 completes UDP & loss sim")
    def test_message_loss_and_timeouts(self) -> None:
        pass


if __name__ == "__main__":
    unittest.main()
