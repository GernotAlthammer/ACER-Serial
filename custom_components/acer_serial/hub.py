"""Serial communication with the projector."""

from __future__ import annotations

import asyncio

import serialx

from .models import Model

OPEN_TIMEOUT = 5
FIRST_BYTE_TIMEOUT = 1.0
IDLE_TIMEOUT = 0.3
MAX_READ_TIME = 2.0


class ProjectorHub:
    """Serialise access to one serial port. The port is opened per command."""

    def __init__(self, port: str, model: Model) -> None:
        """Initialise."""
        self.port = port
        self.model = model
        self._lock = asyncio.Lock()

    async def _open(self):
        async with asyncio.timeout(OPEN_TIMEOUT):
            return await serialx.open_serial_connection(self.port, **self.model.serial)

    async def async_test(self) -> None:
        """Check that the port can be opened."""
        async with self._lock:
            _, writer = await self._open()
            writer.close()
            await writer.wait_closed()

    async def async_send(self, data: bytes) -> str:
        """Send bytes and return the reply ('' if the projector stays silent)."""
        async with self._lock:
            reader, writer = await self._open()
            try:
                writer.write(data)
                await writer.drain()
                return (await self._read(reader)).decode("ascii", errors="replace")
            finally:
                writer.close()
                await writer.wait_closed()

    async def _read(self, reader) -> bytes:
        reply = b""
        try:
            async with asyncio.timeout(MAX_READ_TIME):
                timeout = FIRST_BYTE_TIMEOUT
                while True:
                    chunk = await asyncio.wait_for(reader.read(64), timeout)
                    if not chunk:
                        break
                    reply += chunk
                    timeout = IDLE_TIMEOUT
        except TimeoutError:
            pass
        return reply
