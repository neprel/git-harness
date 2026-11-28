"""Read-only pinned Codex daemon RPC over its existing local WebSocket.

Adapted from Git Harness's verified TASK-011 API2 client. Protocol checked against
native remote.rs at 360319d8dee62d87e2d59fc0c21805d79519cfed; no native code copied.
Never starts or resumes a native thread.
This metadata connection does not attest a TUI activation or authorize delivery.
"""

import base64
import hashlib
import json
import math
import os
import socket
import struct
import time
from dataclasses import dataclass
from pathlib import Path

from ... import __version__
from ...processes import ProcessIdentity
from ...session import process_alive
from .history import VERSION, _json, session_id

LIMIT = 1024 * 1024


class APIError(RuntimeError):
    pass


def _path(value):
    try:
        if not isinstance(value, str) or not value or "\0" in value:
            raise ValueError
        value.encode("utf-8")
        path = Path(value)
        if not path.is_absolute():
            raise ValueError
        return path.resolve()
    except (OSError, ValueError, RuntimeError) as error:
        raise APIError("Codex RPC native path is unverified") from error


def _peer(connection):
    if not hasattr(socket, "SO_PEERCRED"):
        raise APIError("Codex local RPC peer identity is unsupported")
    return struct.unpack("3i", connection.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12))


@dataclass(frozen=True)
class Thread:
    session_id: str
    cwd: Path
    path: Path | None
    status: str
    active_flags: tuple[str, ...]
    direct_input: bool
    loaded: bool
    parent_id: str | None
    ephemeral: bool


class Client:
    """One bounded read operation against an exact, already-running daemon."""

    def __init__(self, path: Path, backend: ProcessIdentity, home: Path, timeout: float):
        if type(timeout) not in {float, int} or not math.isfinite(timeout) or timeout <= 0:
            raise APIError("Codex RPC requires a positive finite time budget")
        if not path.is_absolute() or not home.is_absolute():
            raise APIError("Codex local RPC identity is unsupported")
        self.backend, self.home = backend, home.resolve()
        self.deadline, self.sequence = time.monotonic() + timeout, 0
        self.socket = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        try:
            self._current()
            self.socket.settimeout(self._remaining())
            self.socket.connect(str(path))
            peer = _peer(self.socket)
            if peer[:2] != (backend.pid, os.getuid()):
                raise APIError("Codex RPC daemon identity changed")
            self._upgrade()
            result = self._request(
                "initialize",
                {
                    "clientInfo": {"name": "git_harness", "version": __version__},
                    "capabilities": {"experimentalApi": True},
                },
            )
            agent = result.get("userAgent")
            if not isinstance(agent, str) or "/" not in agent:
                raise APIError("Codex RPC version is unverified")
            version = agent.split("/", 1)[1].split()
            native_home = _path(result.get("codexHome"))
            if not version or version[0] != VERSION or native_home != self.home:
                raise APIError("Codex RPC version or native home differs")
            self._send({"method": "initialized"})
            self._current()
        except BaseException:
            self.close()
            raise

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()

    def close(self):
        self.socket.close()

    def _remaining(self):
        remaining = self.deadline - time.monotonic()
        if remaining <= 0:
            raise APIError("Codex RPC operation exceeded its time budget")
        return remaining

    def _current(self):
        self._remaining()
        if process_alive(self.backend) is not True:
            raise APIError("Codex RPC daemon process is unverified")

    def _exact(self, count):
        result = bytearray()
        while len(result) < count:
            self.socket.settimeout(self._remaining())
            chunk = self.socket.recv(count - len(result))
            if not chunk:
                raise APIError("Codex RPC connection closed")
            result.extend(chunk)
        return bytes(result)

    def _bytes(self, value):
        self.socket.settimeout(self._remaining())
        self.socket.sendall(value)

    def _upgrade(self):
        key = base64.b64encode(os.urandom(16)).decode()
        self._bytes(
            (
                "GET /rpc HTTP/1.1\r\nHost: localhost\r\nUpgrade: websocket\r\n"
                "Connection: Upgrade\r\nSec-WebSocket-Key: "
                + key
                + "\r\nSec-WebSocket-Version: 13\r\n\r\n"
            ).encode()
        )
        response = bytearray()
        while not response.endswith(b"\r\n\r\n"):
            if len(response) >= 16384:
                raise APIError("Codex RPC handshake is oversized")
            response.extend(self._exact(1))
        try:
            lines = response.decode("ascii").split("\r\n")
            if lines[0].split(" ", 2)[:2] != ["HTTP/1.1", "101"]:
                raise ValueError
            headers = {}
            for line in lines[1:-2]:
                name, value = line.split(":", 1)
                if name.lower() in headers:
                    raise ValueError
                headers[name.lower()] = value.strip()
            expected = base64.b64encode(
                hashlib.sha1((key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()).digest()
            ).decode()
            if (
                headers.get("sec-websocket-accept") != expected
                or headers.get("upgrade", "").lower() != "websocket"
                or "upgrade"
                not in {value.strip().lower() for value in headers.get("connection", "").split(",")}
            ):
                raise ValueError
        except (UnicodeError, ValueError) as error:
            raise APIError("Codex RPC handshake is unverified") from error

    def _send(self, value, opcode=1):
        data = (
            value
            if isinstance(value, bytes)
            else json.dumps(
                value, ensure_ascii=False, allow_nan=False, separators=(",", ":")
            ).encode()
        )
        if len(data) > LIMIT:
            raise APIError("Codex RPC message is oversized")
        length, mask = len(data), os.urandom(4)
        header = (
            bytes([128 | length])
            if length < 126
            else (
                b"\xfe" + struct.pack(">H", length)
                if length < 65536
                else b"\xff" + struct.pack(">Q", length)
            )
        )
        self._bytes(
            bytes([128 | opcode])
            + header
            + mask
            + bytes(value ^ mask[index % 4] for index, value in enumerate(data))
        )

    def _receive(self):
        content, started = bytearray(), False
        for _ in range(256):
            first, second = self._exact(2)
            opcode, final = first & 15, bool(first & 128)
            if first & 112 or second & 128:
                raise APIError("Codex RPC frame is unverified")
            length = second & 127
            if length == 126:
                length = struct.unpack(">H", self._exact(2))[0]
            elif length == 127:
                length = struct.unpack(">Q", self._exact(8))[0]
            if length > LIMIT or len(content) + length > LIMIT:
                raise APIError("Codex RPC message is oversized")
            if opcode >= 8 and (not final or length > 125):
                raise APIError("Codex RPC control frame is unverified")
            data = self._exact(length)
            if opcode == 9:
                self._send(data, 10)
                continue
            if opcode == 10:
                continue
            if opcode == 8:
                raise APIError("Codex RPC connection closed")
            if (opcode != 1 or started) and (opcode != 0 or not started):
                raise APIError("Codex RPC message framing is unverified")
            started = True
            content.extend(data)
            if final:
                try:
                    result = _json(content.decode("utf-8"))
                    if not isinstance(result, dict):
                        raise ValueError
                    return result
                except (UnicodeError, ValueError, RecursionError) as error:
                    raise APIError("Codex RPC JSON is unverified") from error
        raise APIError("Codex RPC frame limit exceeded")

    def _request(self, method, params):
        self.sequence += 1
        identifier = self.sequence
        self._send({"id": identifier, "method": method, "params": params})
        for _ in range(256):
            result = self._receive()
            if "id" not in result and isinstance(result.get("method"), str):
                continue
            if type(result.get("id")) is not int or result["id"] != identifier:
                raise APIError("Codex RPC response identity differs")
            if "error" in result or not isinstance(result.get("result"), dict):
                raise APIError("Codex RPC request was not verified")
            return result["result"]
        raise APIError("Codex RPC notification limit exceeded")

    def thread(self, identifier: str, cwd: Path) -> Thread:
        """Read one exact thread; unloaded is metadata, never a view-generation proof."""
        session_id(identifier)
        result = self._request("thread/read", {"threadId": identifier, "includeTurns": False})
        row = result.get("thread")
        if not isinstance(row, dict):
            raise APIError("Codex RPC thread metadata is absent")
        status = row.get("status")
        flags = status.get("activeFlags", []) if isinstance(status, dict) else None
        path, parent = row.get("path"), row.get("parentThreadId")
        native_cwd = _path(row.get("cwd"))
        native_path = _path(path) if path is not None else None
        if (
            row.get("id") != identifier
            or row.get("sessionId") != identifier
            or row.get("cliVersion") != VERSION
            or native_cwd != cwd.resolve()
            or not isinstance(status, dict)
            or not isinstance(status.get("type"), str)
            or not isinstance(flags, list)
            or any(not isinstance(flag, str) for flag in flags)
            or type(row.get("canAcceptDirectInput")) is not bool
            or type(row.get("ephemeral")) is not bool
            or "parentThreadId" not in row
            or (parent is not None and not isinstance(parent, str))
        ):
            raise APIError("Codex RPC thread metadata is unverified")
        loaded = self._request("thread/loaded/list", {})
        identities = loaded.get("data")
        if not isinstance(identities, list) or any(
            not isinstance(value, str) for value in identities
        ):
            raise APIError("Codex RPC loaded threads are unverified")
        if "nextCursor" not in loaded or (
            loaded["nextCursor"] is not None
            and (not isinstance(loaded["nextCursor"], str) or not loaded["nextCursor"])
        ):
            raise APIError("Codex RPC loaded-thread cursor is unverified")
        if identifier not in identities and loaded.get("nextCursor") is not None:
            raise APIError("Codex RPC loaded-thread inventory is incomplete")
        self._current()
        return Thread(
            identifier,
            cwd.resolve(),
            native_path,
            status["type"],
            tuple(flags),
            row["canAcceptDirectInput"],
            identifier in identities,
            parent,
            row["ephemeral"],
        )
