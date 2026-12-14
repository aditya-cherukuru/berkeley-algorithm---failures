"""UDP client for sending messages through failure simulation (Person 4 - Paavo)."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from failures.message_failures import MessageFailureSimulator
    from network.communication import Message


class UDPClient:
    """Sends outgoing UDP messages through `MessageFailureSimulator` with timeouts.

    TODO (Person 4 - Paavo):
        - Route EVERY outgoing message through `failure_simulator.apply(message.to_bytes())`.
        - Handle `socket.timeout` and optional retries (`max_retries`).
        - Support `send` (fire-and-forget) and `send_and_wait` (request/response).
    """

    def __init__(
        self,
        failure_simulator: MessageFailureSimulator,
        timeout_sec: float = 1.0,
        max_retries: int = 2,
    ) -> None:
        self.failure_simulator = failure_simulator
        self.timeout_sec = timeout_sec
        self.max_retries = max_retries

    def send(self, message: Message, host: str, port: int) -> bool:
        """Send a UDP message via failure simulation; return True if transmitted."""
        raise NotImplementedError("Person 4 (Paavo): implement UDPClient.send()")

    def send_and_wait(self, message: Message, host: str, port: int) -> Message | None:
        """Send a UDP message and wait for a reply within `timeout_sec`, or None on timeout."""
        raise NotImplementedError("Person 4 (Paavo): implement UDPClient.send_and_wait()")
