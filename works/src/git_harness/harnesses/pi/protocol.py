"""Bounded private Pi extension RPC; no native launch or inferred admission."""

import json
import math
import os
import socket
import stat
from pathlib import Path

from ...errors import GitHarnessError
from ...runtime import Budget
from ...runtime import peer_identity as peer_identity
from ...session import _object, process_alive
from .history import session_id

MAX_FRAME = 65536


class ProtocolError(Exception):
    """The exact native endpoint or reply cannot be established."""


class SubmissionUnknown(ProtocolError):
    """A submitted frame may already have invoked the Native API; never retry."""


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
    return owner


def exchange(native, operation, timeout, *, message=None):
    """One same-user Native request, no ownership record or receipt challenge."""
    if (
        operation not in {"probe", "send"}
        or (operation == "send" and (not isinstance(message, str) or not message))
        or (operation == "probe" and message is not None)
    ):
        raise ProtocolError("Pi request operation is invalid")
    budget = Budget(timeout)
    owner = _owner(native)
    endpoint = native.endpoints.get("socket")
    if not isinstance(endpoint, str) or not endpoint:
        raise ProtocolError("Pi native socket is missing")
    request = {
        "version": 1, "operation": operation,
        "agent_id": owner.agent_id, "session_id": native.session_id,
    }
    if operation == "send":
        request["message"] = message
    return _exchange(endpoint, owner.process, request, budget)


def inspect(endpoint, process, timeout):
    """Read the actual SDK snapshot before Core publication; never enable SEND."""
    if (
        type(process.pid) is not int or process.pid <= 0
        or type(process.created_at) not in {int, float}
        or not math.isfinite(process.created_at) or process.created_at <= 0
        or process_alive(process) is not True
    ):
        raise ProtocolError("Pi captured Native process is unavailable")
    return _exchange(endpoint, process, {"version": 1, "operation": "probe"}, Budget(timeout))


def _exchange(endpoint, process, request, budget):
    operation = request["operation"]
    path = Path(endpoint)
    identity = _endpoint(path)
    frame = (
        json.dumps(request, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()
        + b"\n"
    )
    if len(frame) > MAX_FRAME:
        raise ProtocolError("Pi request exceeds the native frame budget")
    attempted = False
    try:
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as connection:
            connection.settimeout(budget.remaining())
            connection.connect(str(path))
            if peer_identity(connection) != (process.pid, os.geteuid()):
                raise ProtocolError("Pi socket peer differs from the expected native owner")
            if _endpoint(path) != identity or process_alive(process) is not True:
                raise ProtocolError("Pi socket changed before request")
            connection.settimeout(budget.remaining())
            attempted = operation == "send"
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
                or reply["status"] not in {
                    "current", "revoked", "unknown", "uncertain", "submitted"
                }
                or operation == "send"
                and reply["status"] == "current"
                or operation == "probe"
                and reply["status"] == "submitted"
                or reply["status"] == "current"
                and (
                    not isinstance(reply["native"], dict)
                    or reply["native"].get("pid") != process.pid
                )
            ):
                raise ProtocolError("Pi reply does not bind the exact request and owner")
            if not (operation == "send" and reply["status"] == "submitted") and (
                _endpoint(path) != identity or process_alive(process) is not True
            ):
                raise ProtocolError("Pi endpoint or process changed during request")
            budget.remaining()
            return reply
    except (OSError, ValueError, TypeError, GitHarnessError, ProtocolError) as error:
        if attempted:
            raise SubmissionUnknown("Pi Native submission outcome is unknown") from error
        raise
