"""Actual native root query and independent backend activity, without enrollment."""

import json
import math
import os
import socket
import stat
from dataclasses import replace
from pathlib import Path

import psutil

from ...defaults import DEFAULTS
from ...errors import GitHarnessError
from ...processes import ProcessIdentity, process_entry
from ...runtime import Budget, _private_read, peer_identity
from ...session import NativeSession, RuntimeOwner, _object, process_alive
from ...validation import duration
from ..base import Activity, DiscoverResult, ProbeResult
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


def _query(native, timeout, *, target=None):
    """Read the existing Native frontend; kernel identity replaces cached PID proof."""
    endpoint = native.endpoints.get("socket")
    if endpoint is None and native.runtime_context is not None:
        value, _ = reference(native)
        endpoint = value.get("view", value.get("endpoint"))
    return _query_endpoint(endpoint, native.launch_directory, timeout, target=target)


def _query_endpoint(endpoint, cwd, timeout, *, target=None):
    budget = Budget(timeout)
    path = Path(endpoint) if isinstance(endpoint, str) else None
    if path is None or not path.is_absolute() or path.is_symlink():
        raise APIError("native root endpoint is invalid")
    parent, node = path.parent.lstat(), path.lstat()
    if (
        not stat.S_ISDIR(parent.st_mode)
        or stat.S_IMODE(parent.st_mode) != 0o700
        or parent.st_uid != os.getuid()
        or not stat.S_ISSOCK(node.st_mode)
        or stat.S_IMODE(node.st_mode) != 0o600
        or node.st_uid != os.getuid()
    ):
        raise APIError("native root endpoint is not private")
    captured = (node.st_dev, node.st_ino)
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as connection:
        connection.settimeout(budget.remaining())
        connection.connect(str(path))
        pid, uid = peer_identity(connection)
        if uid != os.getuid():
            raise APIError("native root peer belongs to another user")
        process = psutil.Process(pid)
        identity = ProcessIdentity(pid, process.create_time())
        process_entry(process)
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
    after = path.lstat()
    if (
        not isinstance(row, dict)
        or row.get("pid") != pid
        or row.get("cwd") != str(cwd)
        or (target is not None and row.get("target") != str(target))
        or row.get("state") not in {"root", "ended", "unknown"}
        or process.create_time() != identity.created_at
        or process_alive(identity) is not True
        or (after.st_dev, after.st_ino) != captured
    ):
        raise APIError("native root association changed")
    if row["state"] == "root":
        from .history import native_id

        native_id(row.get("session_id"))
    budget.remaining()
    return row, identity


def current(native, timeout, *, target=None):
    if native.owner is None:
        raise APIError("native view process is unverified")
    row, actual = _query(native, timeout, target=target)
    if actual != native.owner.process:
        raise APIError("native view process changed")
    return row


def discover(request):
    """Capture current frontend/backend data without importing old owner fields."""
    from . import origin, read_context

    budget = Budget(duration(DEFAULTS.timeout) if request.timeout is None else request.timeout)
    if request.launch_process is not None:
        from ...runtime import child_sockets

        candidates = child_sockets(
            request.launch_process, budget, directory_prefix="gh-opencode-", filename="view.sock"
        )
        if len(candidates) != 1:
            raise APIError("native launched root is unavailable or ambiguous")
        expected, endpoint = candidates[0]
        row, frontend = _query_endpoint(
            str(endpoint),
            request.launch_directory.resolve(),
            budget.remaining(),
            target=request.registration_path,
        )
        if (
            frontend != expected
            or row["state"] != "root"
            or (request.session_id is not None and row["session_id"] != request.session_id)
        ):
            raise APIError("native launched root changed")
        selected = NativeSession(
            "opencode",
            row["session_id"],
            request.launch_directory.resolve(),
            {"socket": str(endpoint)},
            history_context=request.history_context,
        )
    else:
        selected = NativeSession(
            "opencode",
            request.session_id,
            request.launch_directory.resolve(),
            request.endpoints or {},
            history_context=request.history_context,
        )
        row, frontend = _query(selected, budget.remaining(), target=request.registration_path)
        if row["state"] != "root" or row["session_id"] != selected.session_id:
            raise APIError("native selected root changed")
    if "backend_pid" in row or "url" in row:
        if type(row.get("backend_pid")) is not int or row["backend_pid"] <= 0:
            raise APIError("native backend PID is invalid")
        Endpoint(row.get("url"))
        process = psutil.Process(row["backend_pid"])
        backend = ProcessIdentity(process.pid, process.create_time())
        process_entry(process)
        captured_origin = origin.capture(backend, row["url"])
        url = row["url"]
    else:
        # Old getters can reconnect an already existing Native-owned service;
        # this reads its current PID rather than a saved Git Harness owner.
        context = read_context.parse(request.history_context, selected.session_id)
        client, backend = origin.connect(context.origin, instance=context.instance)
        captured_origin, url = context.origin, client.endpoint.url
    context = {
        "version": 1,
        "target": str(request.registration_path),
        "session_id": selected.session_id,
        "launch_directory": str(selected.launch_directory),
        "view": selected.endpoints["socket"],
        "backend": {
            "pid": backend.pid,
            "created_at": backend.created_at,
        },
        "url": url,
    }
    if captured_origin is not None:
        context["origin"] = captured_origin
    result = replace(
        selected,
        endpoints={**selected.endpoints, "url": url},
        owner=RuntimeOwner("", frontend),
        runtime_context=json.dumps(context, separators=(",", ":")),
    )
    if result.history_context is None and captured_origin is not None:
        result = replace(
            result,
            history_context=read_context.encode(
                captured_origin,
                result.launch_directory,
                backend=backend,
            ),
        )
    budget.remaining()
    return DiscoverResult(result, ("current Native frontend", "current Native backend"))


class WitnessAdapter(Adapter):
    """Bounded current-root and writer observations for the normal adapter."""

    def probe(self, request):
        from . import origin, read_context

        def unknown(stage, error=None):
            # Finite producer facts use the existing reason field, never error text.
            category = next(
                (
                    name
                    for kind, name in (
                        (APIError, "api-error"),
                        (GitHarnessError, "core-error"),
                        (FileNotFoundError, "missing"),
                        (PermissionError, "permission"),
                        (TimeoutError, "timeout"),
                        (OSError, "os-error"),
                        (psutil.Error, "process-error"),
                    )
                    if isinstance(error, kind)
                ),
                "invalid" if error is not None else "unknown",
            )
            return ProbeResult(
                None, Activity.UNKNOWN, f"native root or backend is unknown ({stage}: {category})"
            )

        native = request.session
        stage = "history-context"
        try:
            budget = Budget(request.timeout)
            context = (
                read_context.parse(native.history_context, native.session_id)
                if native.history_context is not None
                else None
            )
            selected = context.origin if context else None
            if native.runtime_context is not None:
                stage = "runtime-reference"
                value, backend = reference(native)
                if (
                    context is not None
                    and value.get("origin") is not None
                    and value["origin"] != context.origin
                ):
                    raise ValueError("native history origin differs")
                selected = value.get("origin") or selected
                try:
                    stage = "bound-client"
                    client, backend = read_context.bound_client(native)
                except (OSError, APIError, psutil.Error) as error:
                    if selected is None or not origin.offline(selected):
                        raise
                    if (
                        native.owner is not None
                        and process_alive(native.owner.process) is not False
                    ):
                        if process_alive(native.owner.process) is True:
                            stage = "retired-view"
                            row = current(
                                native, budget.remaining(), target=request.registration_path
                            )
                            if row["state"] == "ended" or (
                                row["state"] == "root" and row["session_id"] != native.session_id
                            ):
                                return ProbeResult(
                                    False, Activity.OFFLINE, "named native backend has ended"
                                )
                        return unknown("retired-view", error)
                    return ProbeResult(False, Activity.OFFLINE, "named native backend has ended")
            elif context is not None:
                native = replace(native, launch_directory=context.launch_directory)
                try:
                    stage = "origin-connect"
                    client, backend = origin.connect(selected, instance=context.instance)
                except (OSError, APIError, psutil.Error):
                    if context.instance is not None or not origin.offline(selected):
                        raise
                    return ProbeResult(False, Activity.OFFLINE, "named native backend has ended")
            else:
                return unknown("history-context")
            if context is not None and context.instance is not None and context.instance != backend:
                return unknown("backend-instance")
            stage = "backend-process"
            if process_alive(backend) is not True:
                return unknown(stage)
            stage = "backend-activity"
            busy = client.busy(native.session_id, native.launch_directory, budget.remaining())
            budget.remaining()
            if process_alive(backend) is not True:
                return unknown("backend-after-query")
            if selected is not None:
                stage = "origin-recheck"
                origin.recheck(selected, backend, client)
            stage = "view-process"
            view_alive = process_alive(native.owner.process) if native.owner is not None else False
            if view_alive is None:
                return (
                    ProbeResult(True, Activity.BUSY, BACKEND_ACTIVE_REASON)
                    if busy
                    else unknown(stage)
                )
            if native.owner is not None and view_alive is True:
                try:
                    stage = "view-current"
                    row = current(native, budget.remaining(), target=request.registration_path)
                except (OSError, ValueError, APIError, psutil.Error) as error:
                    if busy:
                        return ProbeResult(True, Activity.BUSY, BACKEND_ACTIVE_REASON)
                    return unknown(stage, error)
                if row["state"] == "unknown":
                    if busy:
                        return ProbeResult(True, Activity.BUSY, BACKEND_ACTIVE_REASON)
                    return unknown("view-state")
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
        ) as error:
            return unknown(stage, error)
