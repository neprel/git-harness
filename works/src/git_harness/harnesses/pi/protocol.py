"""Bounded private Pi extension RPC; no native launch or inferred admission."""

import ctypes
import json
import math
import os
import socket
import stat
import struct
import sys
import uuid
from dataclasses import asdict
from pathlib import Path

from ...activation import Budget
from ...session import _object, process_alive
from .history import session_id

MAX_FRAME = 65536


class ProtocolError(Exception):
    """The exact native endpoint or reply cannot be established."""


def peer_identity(connection):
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
        return pid, uid.value
    if not hasattr(socket, "SO_PEERCRED"):
        raise ProtocolError("Pi peer credentials are verified on Linux only")
    pid, uid, _ = struct.unpack(
        "3i", connection.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12)
    )
    return pid, uid


def _endpoint(path):
    parent, node = path.parent.lstat(), path.lstat()
    if (
        not path.is_absolute()
        or len(os.fsencode(path)) >= 108
        or path.resolve() != path
        or not stat.S_ISDIR(parent.st_mode)
        or stat.S_IMODE(parent.st_mode) != 0o700
        or not stat.S_ISSOCK(node.st_mode)
        or stat.S_IMODE(node.st_mode) != 0o600
        or parent.st_uid != os.geteuid()
        or node.st_uid != os.geteuid()
    ):
        raise ProtocolError("Pi endpoint identity or permissions are unverified")
    return parent.st_dev, parent.st_ino, node.st_dev, node.st_ino


def _owner(native):
    session_id(native.session_id)
    owner = native.owner
    if (
        native.harness != "pi"
        or owner is None
        or not isinstance(owner.agent_id, str)
        or not owner.agent_id
        or owner.runtime_id != "pi:" + native.session_id
        or type(owner.process.pid) is not int
        or owner.process.pid <= 0
        or type(owner.process.created_at) not in (int, float)
        or not math.isfinite(owner.process.created_at)
        or owner.process.created_at <= 0
        or process_alive(owner.process) is not True
    ):
        raise ProtocolError("Pi expected runtime owner is unverified")
    record = asdict(owner)
    birth = record["process"]["created_at"]
    if float(birth).is_integer():
        record["process"]["created_at"] = int(birth)
    return owner, record


def exchange(native, operation, timeout, *, message=None):
    """One request and one challenged response within one total budget.

    A send exception may follow native invocation; callers must not retry or
    treat it as definite non-delivery. This layer grants no accepted receipt.
    """
    if (
        operation not in {"probe", "send"}
        or (operation == "send" and (not isinstance(message, str) or not message))
        or (operation == "probe" and message is not None)
    ):
        raise ProtocolError("Pi request operation is invalid")
    budget = Budget(timeout)
    owner, record = _owner(native)
    endpoint = native.endpoints.get("socket")
    if not isinstance(endpoint, str) or not endpoint:
        raise ProtocolError("Pi native socket is missing")
    path = Path(endpoint)
    identity = _endpoint(path)
    request = {
        "version": 1,
        "operation": operation,
        "challenge": uuid.uuid4().hex,
        "owner": record,
        "session_id": native.session_id,
    }
    if operation == "send":
        request["message"] = message
    frame = (
        json.dumps(request, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()
        + b"\n"
    )
    if len(frame) > MAX_FRAME:
        raise ProtocolError("Pi request exceeds the native frame budget")
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as connection:
        connection.settimeout(budget.remaining())
        connection.connect(str(path))
        if peer_identity(connection) != (owner.process.pid, os.geteuid()):
            raise ProtocolError("Pi socket peer differs from the expected native owner")
        if _endpoint(path) != identity or process_alive(owner.process) is not True:
            raise ProtocolError("Pi socket changed before request")
        connection.settimeout(budget.remaining())
        connection.sendall(frame)
        pending = bytearray()
        while True:
            connection.settimeout(budget.remaining())
            chunk = connection.recv(min(4096, MAX_FRAME + 1 - len(pending)))
            if not chunk:
                break
            pending.extend(chunk)
            if len(pending) > MAX_FRAME:
                raise ProtocolError("Pi reply exceeds the native frame budget")
        if pending[-1:] != b"\n" or b"\n" in pending[:-1]:
            raise ProtocolError("Pi reply must contain exactly one frame")
        reply = json.loads(
            pending[:-1],
            object_pairs_hook=_object,
            parse_constant=lambda _: (_ for _ in ()).throw(ValueError()),
        )
        expected = {name: value for name, value in request.items() if name != "message"}
        if (
            not isinstance(reply, dict)
            or set(reply) != {*expected, "status", "native"}
            or type(reply.get("version")) is not int
            or any(reply[name] != value for name, value in expected.items())
            or reply["status"] not in {"current", "revoked", "unknown", "uncertain"}
            or operation == "send"
            and reply["status"] == "current"
            or reply["status"] == "current"
            and not isinstance(reply["native"], dict)
        ):
            raise ProtocolError("Pi reply does not bind the exact request and owner")
        if _endpoint(path) != identity or process_alive(owner.process) is not True:
            raise ProtocolError("Pi endpoint or process changed during request")
        budget.remaining()
        return reply
