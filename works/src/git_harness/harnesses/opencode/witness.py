"""Read-only exact native binding witness and independent backend activity.

The native-owned helper alone enrolls. This client neither changes native state
nor starts services. Responder metadata contains process/endpoint references,
never credentials; backend auth is read only from that verified local process
or its native managed-service connection file.
"""

from __future__ import annotations

import ctypes
import json
import math
import os
import socket
import stat
import struct
import sys
import uuid
from dataclasses import asdict, replace
from pathlib import Path

import psutil

from ...activation import (
    ActivationState,
    Budget,
    EnrollmentRequest,
    InvocationResult,
    VerifyResult,
    _private_read,
    enrollment_from_record,
    namespace,
)
from ...errors import GitHarnessError
from ...processes import ProcessIdentity
from ...session import _object, local_boot, process_alive
from ..base import Activity, ProbeResult
from .adapter import Adapter
from .api import APIError, Client, Endpoint
from .history import VERSION

MAX_FRAME = 65536


def reference(enrollment):
    """Decode the private native reference; it grants no enrollment authority."""
    if enrollment_from_record(asdict(enrollment)) != enrollment:
        raise ValueError("invalid enrollment")
    value = json.loads(enrollment.responder.identity, object_pairs_hook=_object)
    if (
        not isinstance(value, dict)
        or type(value["version"]) is not int
        or value["version"] not in (1, 2)
        or set(value)
        != (
            {"version", "setup", "endpoint", "backend", "url"}
            | ({"origin"} if value["version"] == 2 else set())
        )
        or any(
            not isinstance(value[name], str) or not value[name]
            for name in ("setup", "endpoint", "url")
        )
    ):
        raise ValueError("invalid native reference")
    if value["version"] == 2:
        from .origin import validate

        validate(value["origin"])
    backend = ProcessIdentity(**value["backend"])
    if (
        type(backend.pid) is not int
        or backend.pid <= 0
        or type(backend.created_at) not in (int, float)
        or not math.isfinite(backend.created_at)
        or backend.created_at <= 0
    ):
        raise ValueError("invalid backend reference")
    Endpoint(value["url"])
    return value, backend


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
        raise ValueError("native witness is verified on Linux only")
    pid, uid, _ = struct.unpack(
        "3i", connection.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12)
    )
    return pid, uid


def native_client(enrolled):
    """Read auth only from the captured live backend, never the calling shell."""
    value, backend = reference(enrolled)
    if process_alive(backend) is not True:
        raise APIError("bound native backend is unverified")
    process = psutil.Process(backend.pid)
    if process.uids().real != os.getuid() or process.create_time() != backend.created_at:
        raise APIError("bound native backend changed")
    environment = process.environ()
    arguments = process.cmdline()
    if len(arguments) >= 3 and arguments[1] == "serve" and "--service" in arguments[2:]:
        state = environment.get("XDG_STATE_HOME")
        if not state:
            home = environment.get("HOME")
            if not home or not Path(home).is_absolute():
                raise APIError("bound native profile is unverified")
            state = str(Path(home) / ".local/state")
        if not Path(state).is_absolute():
            raise APIError("bound native profile is unverified")
        info = _private_read(Path(state) / "opencode/service.json")
        if (
            type(info.get("pid")) is not int
            or info["pid"] != backend.pid
            or info.get("version") != VERSION
            or info.get("url") != value["url"]
            or not isinstance(info.get("password"), str)
            or not info["password"]
        ):
            raise APIError("bound native service connection is unverified")
        password = info["password"]
    else:
        password = environment.get("OPENCODE_PASSWORD", environment.get("OPENCODE_SERVER_PASSWORD"))
    return Client(Endpoint(value["url"], password=password), backend.pid), backend


def exchange(request):
    budget = Budget(request.timeout)
    enrolled = request.enrollment
    value, _ = reference(enrolled)
    key = enrolled.owner.key
    if (
        key.boot != local_boot()
        or key.namespace != namespace()
        or process_alive(key.process) is not True
    ):
        raise ValueError("native process is unverified")
    path = Path(value["endpoint"])
    parent, node = path.parent.lstat(), path.lstat()
    if (
        not path.is_absolute()
        or len(os.fsencode(path)) >= 108
        or not stat.S_ISDIR(parent.st_mode)
        or stat.S_IMODE(parent.st_mode) != 0o700
        or not stat.S_ISSOCK(node.st_mode)
        or stat.S_IMODE(node.st_mode) != 0o600
        or parent.st_uid != os.getuid()
        or node.st_uid != os.getuid()
    ):
        raise ValueError("native endpoint is unverified")
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as connection:
        connection.settimeout(budget.remaining())
        connection.connect(str(path))
        if peer_identity(connection) != (key.process.pid, os.getuid()):
            raise ValueError("native peer changed")
        frame = (
            json.dumps(
                {
                    "operation": "verify",
                    "challenge": request.challenge,
                    "enrollment": asdict(enrolled),
                },
                ensure_ascii=False,
                separators=(",", ":"),
                allow_nan=False,
            ).encode()
            + b"\n"
        )
        if len(frame) > MAX_FRAME:
            raise ValueError("native frame exceeds limit")
        connection.settimeout(budget.remaining())
        connection.sendall(frame)
        received = bytearray()
        while b"\n" not in received and len(received) <= MAX_FRAME:
            connection.settimeout(budget.remaining())
            chunk = connection.recv(min(4096, MAX_FRAME + 1 - len(received)))
            if not chunk:
                break
            received.extend(chunk)
        if len(received) > MAX_FRAME or not received.endswith(b"\n") or received.count(b"\n") != 1:
            raise ValueError("invalid native reply frame")
        reply = json.loads(received, object_pairs_hook=_object)
        if (
            set(reply) != {"challenge", "enrollment", "state"}
            or reply["challenge"] != request.challenge
            or enrollment_from_record(reply["enrollment"]) != enrolled
        ):
            raise ValueError("native binding changed")
        state = ActivationState(reply["state"])
        after, parent_after = path.lstat(), path.parent.lstat()
        if (after.st_ino, after.st_dev, after.st_mode, after.st_uid) != (
            node.st_ino,
            node.st_dev,
            node.st_mode,
            node.st_uid,
        ) or (
            parent_after.st_ino,
            parent_after.st_dev,
            parent_after.st_mode,
            parent_after.st_uid,
        ) != (parent.st_ino, parent.st_dev, parent.st_mode, parent.st_uid):
            raise ValueError("native endpoint changed")
        if process_alive(key.process) is not True:
            raise ValueError("native process changed")
        budget.remaining()
        return VerifyResult(state, enrolled, request.challenge)


def verify(request):
    try:
        return exchange(request)
    except (
        OSError,
        ValueError,
        TypeError,
        KeyError,
        APIError,
        psutil.Error,
        GitHarnessError,
        RecursionError,
        struct.error,
        OverflowError,
    ):
        return VerifyResult()


class WitnessAdapter(Adapter):
    """Private adapter for external verification; public flags remain unchanged."""

    capabilities = replace(Adapter.capabilities, activation_ownership=True)

    def authorize_activation(self, request):
        return InvocationResult()

    def enroll_activation(self, request):
        return VerifyResult()

    def verify_activation(self, request):
        return verify(request)

    def probe(self, request):
        unknown = ProbeResult(None, Activity.UNKNOWN, "native backend or binding is unverified")
        try:
            from . import origin, read_context

            budget = Budget(request.timeout)
            enrolled = request.session.enrollment
            context = (
                read_context.parse(request.session.history_context, request.session.session_id)
                if request.session.history_context is not None
                else None
            )
            if enrolled is None and context is not None:
                if request.session.harness != "opencode":
                    return unknown
                try:
                    client, backend = origin.connect(context.origin, instance=context.instance)
                except (OSError, APIError, psutil.Error):
                    if context.instance is not None or not origin.offline(context.origin):
                        raise
                    budget.remaining()
                    return ProbeResult(False, Activity.OFFLINE, "named native backend has ended")
                busy = client.busy(
                    request.session.session_id, context.launch_directory, budget.remaining()
                )
                origin.recheck(context.origin, backend, client)
                budget.remaining()
                return ProbeResult(
                    busy,
                    Activity.BUSY if busy else Activity.OFFLINE,
                    "native imported history has an active drain"
                    if busy
                    else "native imported history is inactive",
                )
            value, backend = reference(enrolled)
            key = enrolled.owner.key
            if (
                key.boot != local_boot()
                or key.namespace != namespace()
                or (
                    request.session.session_id,
                    str(request.session.launch_directory),
                    request.session.harness,
                )
                != (key.session_id, key.launch_directory, key.harness)
            ):
                return unknown
            if context is not None and (
                context.launch_directory != request.session.launch_directory
                or (value["version"] == 2 and context.origin != value["origin"])
            ):
                return unknown
            alive = process_alive(backend)
            if alive is False and value["version"] == 1:
                # v1 has no persistent origin with which to exclude a restarted
                # logical writer. Its old backend's death is not inactivity.
                return unknown
            if alive is None:
                return unknown
            from .read_context import enrolled_client

            try:
                client, backend = enrolled_client(enrolled)
            except (OSError, APIError, psutil.Error):
                if (
                    alive is not False
                    or value["version"] != 2
                    or not origin.offline(value["origin"])
                ):
                    raise
                ended = process_alive(key.process) is False
                if not ended:
                    view = verify(EnrollmentRequest(enrolled, uuid.uuid4().hex, budget.remaining()))
                    ended = view.state == ActivationState.REVOKED
                budget.remaining()
                return (
                    ProbeResult(False, Activity.OFFLINE, "known view and named backend ended")
                    if ended
                    else unknown
                )
            if context is not None and context.instance is not None and context.instance != backend:
                return unknown
            busy = client.busy(key.session_id, request.session.launch_directory, budget.remaining())
            if process_alive(backend) is not True:
                return unknown
            if value["version"] == 2:
                from .origin import recheck

                recheck(value["origin"], backend, client)
            elif context is not None:
                origin.recheck(context.origin, backend, client)
            if busy:
                return ProbeResult(
                    True, Activity.BUSY, "native backend has an active drain", safe_queue=True
                )
            if process_alive(key.process) is False:
                # Exact view death plus fresh backend inactivity; never infer
                # this from endpoint loss or from view retirement alone.
                budget.remaining()
                return ProbeResult(
                    False, Activity.OFFLINE, "native view exited and backend inactive"
                )
            view = verify(EnrollmentRequest(enrolled, uuid.uuid4().hex, budget.remaining()))
            if view.state == ActivationState.CURRENT:
                return ProbeResult(True, Activity.IDLE, "native view current and backend inactive")
            # This result comes from the independent fresh backend API query,
            # never from treating view revocation as writer inactivity.
            if view.state == ActivationState.REVOKED:
                return ProbeResult(False, Activity.OFFLINE, "native backend has no active drain")
            return unknown
        except (
            OSError,
            ValueError,
            TypeError,
            KeyError,
            APIError,
            psutil.Error,
            GitHarnessError,
            RecursionError,
            struct.error,
            OverflowError,
        ):
            return unknown
