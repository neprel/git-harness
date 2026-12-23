"""Actual native root query and independent backend activity, without enrollment."""

import json
import math
import os
import socket
from dataclasses import replace
from pathlib import Path

import psutil

from ...errors import GitHarnessError
from ...processes import ProcessIdentity
from ...runtime import Budget, _private_read
from ...session import _object, process_alive
from ..base import Activity, ProbeResult
from .adapter import Adapter
from .api import APIError, Client, Endpoint

MAX_FRAME = 65536
BACKEND_ACTIVE_REASON = (
    "Native backend still has session work. Finish or interrupt the selected session "
    "in the native client, then retry; Git Harness will not cancel it automatically."
)


def reference(native):
    """Read adapter-local endpoint/origin locators, never a challenge receipt."""
    raw = native.runtime_context
    if not isinstance(raw, str):
        raise ValueError("native endpoint context is missing")
    value = json.loads(raw, object_pairs_hook=_object)
    if native.harness != "opencode" or any(
        name in value and value[name] != expected
        for name, expected in (
            ("session_id", native.session_id),
            ("launch_directory", str(native.launch_directory)),
        )
    ):
        raise ValueError("native source locator differs")
    backend = ProcessIdentity(**value["backend"])
    if (
        type(backend.pid) is not int
        or backend.pid <= 0
        or type(backend.created_at) not in {int, float}
        or not math.isfinite(backend.created_at)
        or backend.created_at <= 0
    ):
        raise ValueError("native backend identity is invalid")
    Endpoint(value["url"])
    if "origin" in value and value["origin"] is not None:
        from .origin import validate

        validate(value["origin"])
    if not isinstance(value.get("view", value.get("endpoint")), str):
        raise ValueError("native root endpoint is missing")
    return value, backend


def native_client(native):
    """Read auth only from the captured live backend, never the calling shell."""
    value, backend = reference(native)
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
            or info.get("url") != value["url"]
            or not isinstance(info.get("password"), str)
            or not info["password"]
        ):
            raise APIError("bound native service connection is unverified")
        password = info["password"]
    else:
        password = environment.get("OPENCODE_PASSWORD", environment.get("OPENCODE_SERVER_PASSWORD"))
    return Client(Endpoint(value["url"], password=password), backend.pid), backend


def current(native, timeout, *, target=None):
    """Query the selected root of the captured existing TUI; never mutate it."""
    if native.owner is None or process_alive(native.owner.process) is not True:
        raise APIError("native view process is unverified")
    budget = Budget(timeout)
    value, _ = reference(native)
    endpoint = Path(value.get("view", value.get("endpoint")))
    if not endpoint.is_absolute():
        raise APIError("native root endpoint is invalid")
    process = psutil.Process(native.owner.process.pid)
    if (
        process.create_time() != native.owner.process.created_at
        or process.uids().real != os.getuid()
    ):
        raise APIError("native view process changed")
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as connection:
        connection.settimeout(budget.remaining())
        connection.connect(str(endpoint))
        connection.sendall(b'{"operation":"current"}\n')
        raw = bytearray()
        while b"\n" not in raw:
            connection.settimeout(budget.remaining())
            chunk = connection.recv(min(4096, MAX_FRAME + 1 - len(raw)))
            if not chunk:
                raise APIError("native root query closed before reply")
            raw.extend(chunk)
            if len(raw) > MAX_FRAME:
                raise APIError("native root reply exceeds limit")
    row = json.loads(raw, object_pairs_hook=_object)
    if (
        not isinstance(row, dict)
        or row.get("pid") != native.owner.process.pid
        or row.get("cwd") != str(native.launch_directory)
        or (target is not None and row.get("target") != str(target))
        or row.get("state") not in {"root", "ended", "unknown"}
        or process.create_time() != native.owner.process.created_at
        or process_alive(native.owner.process) is not True
    ):
        raise APIError("native root association changed")
    if row["state"] == "root":
        from .history import native_id

        native_id(row.get("session_id"))
    budget.remaining()
    return row


class WitnessAdapter(Adapter):
    """Bounded current-root and writer observations for the normal adapter."""

    def probe(self, request):
        from . import origin, read_context

        unknown = ProbeResult(None, Activity.UNKNOWN, "native root or backend is unknown")
        native = request.session
        try:
            budget = Budget(request.timeout)
            context = (
                read_context.parse(native.history_context, native.session_id)
                if native.history_context is not None
                else None
            )
            selected = context.origin if context else None
            if native.runtime_context is not None:
                value, backend = reference(native)
                if (
                    context is not None
                    and value.get("origin") is not None
                    and value["origin"] != context.origin
                ):
                    raise ValueError("native history origin differs")
                selected = value.get("origin") or selected
                try:
                    client, backend = read_context.bound_client(native)
                except (OSError, APIError, psutil.Error):
                    if selected is None or not origin.offline(selected):
                        raise
                    if (
                        native.owner is not None
                        and process_alive(native.owner.process) is not False
                    ):
                        if process_alive(native.owner.process) is True:
                            row = current(
                                native, budget.remaining(), target=request.registration_path
                            )
                            if row["state"] == "ended" or (
                                row["state"] == "root" and row["session_id"] != native.session_id
                            ):
                                return ProbeResult(
                                    False, Activity.OFFLINE, "named native backend has ended"
                                )
                        return unknown
                    return ProbeResult(False, Activity.OFFLINE, "named native backend has ended")
            elif context is not None:
                native = replace(native, launch_directory=context.launch_directory)
                try:
                    client, backend = origin.connect(selected, instance=context.instance)
                except (OSError, APIError, psutil.Error):
                    if context.instance is not None or not origin.offline(selected):
                        raise
                    return ProbeResult(False, Activity.OFFLINE, "named native backend has ended")
            else:
                return unknown
            if context is not None and context.instance is not None and context.instance != backend:
                return unknown
            if process_alive(backend) is not True:
                return unknown
            busy = client.busy(native.session_id, native.launch_directory, budget.remaining())
            budget.remaining()
            if process_alive(backend) is not True:
                return unknown
            if selected is not None:
                origin.recheck(selected, backend, client)
            view_alive = process_alive(native.owner.process) if native.owner is not None else False
            if view_alive is None:
                return ProbeResult(True, Activity.BUSY, BACKEND_ACTIVE_REASON) if busy else unknown
            if native.owner is not None and view_alive is True:
                try:
                    row = current(native, budget.remaining(), target=request.registration_path)
                except (OSError, ValueError, APIError, psutil.Error):
                    if busy:
                        return ProbeResult(True, Activity.BUSY, BACKEND_ACTIVE_REASON)
                    return unknown
                if row["state"] == "unknown":
                    if busy:
                        return ProbeResult(True, Activity.BUSY, BACKEND_ACTIVE_REASON)
                    return unknown
                if row["state"] == "root" and row["session_id"] == native.session_id:
                    return ProbeResult(
                        True,
                        Activity.BUSY if busy else Activity.IDLE,
                        "native root current",
                        safe_queue=True,
                    )
            # Actual backend activity, not view retirement, proves writer activity.
            return ProbeResult(
                busy,
                Activity.BUSY if busy else Activity.OFFLINE,
                BACKEND_ACTIVE_REASON if busy else "native backend inactive",
            )
        except (
            OSError,
            ValueError,
            TypeError,
            KeyError,
            AttributeError,
            APIError,
            psutil.Error,
            GitHarnessError,
            RecursionError,
            OverflowError,
        ):
            return unknown
