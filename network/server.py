"""UDP server for receiving messages at a node (Person 4 - Paavo)."""

from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from network.communication import Message


class UDPServer:
    """Listens on a node's UDP socket and dispatches incoming Message objects.

    TODO (Person 4 - Paavo):
        - Bind `socket.AF_INET, socket.SOCK_DGRAM` to `(host, port)`.
        - Run a background listener thread that receives datagrams, parses `Message.from_bytes`,
          and invokes `on_message(message, addr)`.
        - Handle socket timeouts and clean shutdown (`stop()`).
    """

    def __init__(
        self,
        host: str,
        port: int,
        on_message: Callable[[Message, tuple[str, int]], None],
        buffer_size: int = 4096,
    ) -> None:
        self.host = host
        self.port = port
        self.on_message = on_message
        self.buffer_size = buffer_size

    def start(self) -> None:
        """Start the UDP listener thread."""
        raise NotImplementedError("Person 4 (Paavo): implement UDPServer.start()")

    def stop(self) -> None:
        """Stop the UDP listener thread and close the socket."""
        raise NotImplementedError("Person 4 (Paavo): implement UDPServer.stop()")
