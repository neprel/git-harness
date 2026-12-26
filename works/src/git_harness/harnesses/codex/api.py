"""Pinned Codex local RPC over its existing native WebSocket.

Adapted from Git Harness's verified TASK-011 API2 client. Protocol checked against
native remote.rs at 360319d8dee62d87e2d59fc0c21805d79519cfed; no native code copied.
Thread creation is restricted to the explicit fresh managed launch workflow.
Metadata does not attest a TUI activation. Queue admission uses a separate exact
thread preflight and echo-checked receipt; never starts a backend or retries.
"""

import base64
import ctypes
import hashlib
import json
import math
import os
import socket
import struct
import sys
import time
from contextlib import suppress
from dataclasses import dataclass
from pathlib import Path

from ... import __version__
from ...diagnostics import warn
from ...history import HistoryConflict
from ...processes import ProcessIdentity
from ...session import process_alive
from .history import _json, _warn_fields, release, session_id

LIMIT = 1024 * 1024


class APIError(RuntimeError):
    pass


class AdmissionUncertain(APIError):
    """The queue request may have reached native code; never repeat it automatically."""


@dataclass(frozen=True)
class QueueReceipt:
    submission_id: str
    client_message_id: str


@dataclass(frozen=True)
class CreatedThread:
    session_id: str
    path: Path | None


def _fresh_observation(stage, row):
    """Closed already-computed facts; diagnostic failure never affects creation."""
    with suppress(Exception):
        value = row if isinstance(row, dict) else {}
        mode = value.get("historyMode")
        mode = mode if mode in ("legacy", "paginated") else "unknown"
        path = value.get("path")
        path_state = "absent" if "path" not in value else "null" if path is None else (
            "absolute" if isinstance(path, str) and "\0" not in path
            and Path(path).is_absolute() else "malformed"
        )
        turns = value.get("turns")
        turns_state = "absent" if "turns" not in value else (
            "empty" if turns == [] else "nonempty" if isinstance(turns, list) else "malformed"
        )
        warn(f"Codex fresh {stage}: mode={mode}, path={path_state}, turns={turns_state}")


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
    if sys.platform == "darwin":
        # Darwin's public getpeereid and SOL_LOCAL/LOCAL_PEERPID APIs.
        query = ctypes.CDLL(None, use_errno=True).getpeereid
        query.argtypes = [
            ctypes.c_int,
            ctypes.POINTER(ctypes.c_uint),
            ctypes.POINTER(ctypes.c_uint),
        ]
        query.restype = ctypes.c_int
        uid, gid = ctypes.c_uint(), ctypes.c_uint()
        if query(connection.fileno(), ctypes.byref(uid), ctypes.byref(gid)) != 0:
            code = ctypes.get_errno()
            raise OSError(code, os.strerror(code))
        pid = connection.getsockopt(0, 2)
        return pid, uid.value, gid.value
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
    client_version: str | None = None


class Client:
    """Bounded metadata and single admission against one already-running backend."""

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
            _warn_fields(
                result,
                {"userAgent", "codexHome", "platformFamily", "platformOs"},
                ("userAgent",),
                operation="initialize",
            )
            version = (
                agent.split("/", 1)[1].split() if isinstance(agent, str) and "/" in agent else []
            )
            self.client_version = release(version[0]) if version else None
            native_home = _path(result.get("codexHome"))
            if native_home != self.home:
                raise APIError("Codex RPC native home differs")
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

    def configuration(self, cwd: Path) -> dict:
        """Read effective receiving configuration without a thread or model request."""
        self._current()
        result = self._request("config/read", {"cwd": str(cwd.resolve()), "includeLayers": False})
        config = result.get("config")
        if not isinstance(config, dict):
            raise APIError("Codex native configuration is unverified")
        self._current()
        return config

    def configured_provider(self, cwd: Path) -> str:
        """Match Native history_model_provider, including its configured default."""
        config = self.configuration(cwd)
        provider = config.get("model_provider")
        if provider is None:
            provider = "openai"
        if not isinstance(provider, str) or not provider or "\0" in provider:
            raise APIError("Codex configured provider is unverified")
        return provider

    def start(self, cwd: Path) -> CreatedThread:
        """Create one zero-turn root using the receiving Native configuration.

        Pinned thread/start loads configuration for cwd and applies Native project
        trust policy. No permission, model, provider or trust override is supplied.
        A lost response is unknown creation; callers must not retry or infer an ID.
        """
        self._current()
        directory = cwd.resolve()
        result = self._request("thread/start", {"cwd": str(directory)})
        row = result.get("thread")
        _fresh_observation("start", row)
        if not isinstance(row, dict):
            raise APIError("Codex created thread is unverified")
        identifier = row.get("id")
        try:
            session_id(identifier)
        except HistoryConflict as error:
            raise APIError("Codex created thread identity is unverified") from error
        if (
            _path(result.get("cwd")) != directory
            or _path(row.get("cwd")) != directory
            or row.get("sessionId", identifier) != identifier
            or row.get("parentThreadId", "missing") is not None
            or row.get("ephemeral") is not False
            or row.get("canAcceptDirectInput") is not True
            or row.get("turns") != []
            or row.get("historyMode") != "paginated"
            or not isinstance(row.get("status"), dict)
            or row["status"] != {"type": "idle"}
            or any(
                not isinstance(result.get(key), str) or not result[key]
                for key in ("model", "modelProvider")
            )
        ):
            raise APIError("Codex created thread configuration is unverified")
        # Native's actual Paginated full read persists initial metadata and
        # exhausts its own full-history pages. Never request another mode.
        read = self._request("thread/read", {"threadId": identifier, "includeTurns": True})
        complete = read.get("thread")
        _fresh_observation("read", complete)
        if (
            not isinstance(complete, dict)
            or complete.get("id") != identifier or complete.get("sessionId") != identifier
            or _path(complete.get("cwd")) != directory
            or complete.get("historyMode") != "paginated"
            or complete.get("parentThreadId", "missing") is not None
            or complete.get("ephemeral") is not False
            or complete.get("canAcceptDirectInput") is not True
            or complete.get("turns") != [] or complete.get("status") != {"type": "idle"}
            or complete.get("model") != result["model"]
            or complete.get("modelProvider") != result["modelProvider"]
            or "path" not in complete
        ):
            raise APIError("Codex fresh complete history is unverified")
        persisted_path = _path(complete["path"]) if complete["path"] is not None else None
        self._current()
        return CreatedThread(identifier, persisted_path)

    def empty(self, identifier: str, cwd: Path) -> bool:
        """Prove a complete empty legacy history, never infer omitted/page contents."""
        session_id(identifier)
        self._current()
        result = self._request("thread/read", {"threadId": identifier, "includeTurns": True})
        row = result.get("thread")
        if not isinstance(row, dict):
            return False
        complete = (
            row.get("id") == identifier and row.get("sessionId") == identifier
            and _path(row.get("cwd")) == cwd.resolve()
            and row.get("historyMode") == "legacy" and row.get("turns") == []
            and "path" in row and row["path"] is None
            and row.get("parentThreadId", "missing") is None
            and row.get("ephemeral") is False
            and row.get("canAcceptDirectInput") is True
            and row.get("status") == {"type": "idle"}
        )
        self._current()
        return complete

    def thread(self, identifier: str, cwd: Path) -> Thread:
        """Read one exact thread; unloaded is metadata, never a view-generation proof."""
        session_id(identifier)
        result = self._request("thread/read", {"threadId": identifier, "includeTurns": False})
        row = result.get("thread")
        if not isinstance(row, dict):
            raise APIError("Codex RPC thread metadata is absent")
        _warn_fields(
            row,
            {
                "id",
                "sessionId",
                "cwd",
                "path",
                "status",
                "canAcceptDirectInput",
                "ephemeral",
                "parentThreadId",
                "cliVersion",
                "preview",
                "modelProvider",
                "createdAt",
                "updatedAt",
                "turns",
                "source",
                "gitInfo",
                "name",
            },
            ("sessionId", "path", "cliVersion"),
            operation="thread/read",
        )
        for field in ("id", "cwd", "status", "canAcceptDirectInput", "ephemeral", "parentThreadId"):
            if field not in row:
                print(f"error: Codex thread/read requires native field {field}", file=sys.stderr)
                raise APIError(f"Codex thread/read requires native field {field}")
        status = row.get("status")
        flags = status.get("activeFlags", []) if isinstance(status, dict) else None
        path, parent = row.get("path"), row.get("parentThreadId")
        native_cwd = _path(row.get("cwd"))
        native_path = _path(path) if path is not None else None
        if (
            row.get("id") != identifier
            or row.get("sessionId", identifier) != identifier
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
        identities, cursor = self._loaded()
        if identifier not in identities and cursor is not None:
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
            release(row.get("cliVersion")),
        )

    def _loaded(self):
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
        return tuple(identities), loaded["nextCursor"]

    def loaded(self) -> tuple[str, ...]:
        """Complete loaded IDs on this owned endpoint; no arbitrary client census."""
        identities, cursor = self._loaded()
        if cursor is not None:
            raise APIError("Codex RPC loaded-thread inventory is incomplete")
        for identifier in identities:
            session_id(identifier)
        self._current()
        return identities

    def queue(self, identifier: str, cwd: Path, text: str, client_message_id: str) -> QueueReceipt:
        """Submit once to a freshly checked root; receipt is admission, not processing."""
        if (
            not isinstance(text, str)
            or not text.strip()
            or "\0" in text
            or not isinstance(client_message_id, str)
            or not client_message_id
            or "\0" in client_message_id
        ):
            raise APIError("Codex queue input is invalid")
        params = {
            "threadId": session_id(identifier),
            # UserInput is a tagged enum: rename_all changes its variant name,
            # not this variant's field (v2/turn.rs455-461).
            "input": [{"type": "text", "text": text, "text_elements": []}],
            "clientUserMessageId": client_message_id,
        }
        # Validate size before the mutation boundary; the actual request uses the
        # next sequence number after these two native metadata reads.
        size = len(
            json.dumps(
                {"id": self.sequence + 3, "method": "thread/queue/add", "params": params},
                ensure_ascii=False,
                separators=(",", ":"),
            ).encode()
        )
        if size > LIMIT:
            raise APIError("Codex queue message is oversized")
        thread = self.thread(identifier, cwd)
        if (
            not thread.loaded
            or not thread.direct_input
            or thread.parent_id is not None
            or thread.ephemeral
            or thread.status not in {"idle", "active"}
        ):
            raise APIError("Codex queue requires an available direct-input root")
        self._current()
        try:
            result = self._request("thread/queue/add", params)
            receipt = result.get("queuedSubmission")
            if not isinstance(receipt, dict):
                print("error: Codex queue requires native field queuedSubmission", file=sys.stderr)
                raise APIError("Codex queue receipt is absent")
            _warn_fields(receipt, {"id", "input", "clientUserMessageId"}, operation="queue")
            for field in ("input", "id", "clientUserMessageId"):
                if field not in receipt:
                    print(
                        f"error: Codex queue requires native field queuedSubmission.{field}",
                        file=sys.stderr,
                    )
                    raise APIError("Codex queue receipt is incomplete")
            inputs = receipt.get("input")
            if inputs != params["input"]:
                raise APIError("Codex queue receipt input differs")
            submission = receipt.get("id")
            if (
                not isinstance(submission, str)
                or not submission.strip()
                or "\0" in submission
                or receipt.get("clientUserMessageId") != client_message_id
            ):
                raise APIError("Codex queue receipt identity differs")
            return QueueReceipt(submission, client_message_id)
        except (APIError, OSError, ValueError, TypeError) as error:
            raise AdmissionUncertain("Codex queue admission is uncertain; do not retry") from error
