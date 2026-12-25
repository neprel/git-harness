"""One native Inbox Socket submission; no acknowledgement or helper service."""

import os
import socket
import stat
from dataclasses import replace
from pathlib import Path

import psutil

from ...defaults import DEFAULTS
from ...delivery import DeliveryResult, DeliveryStatus
from ...errors import GitHarnessError
from ...processes import ProcessIdentity
from ...runtime import Budget, peer_identity
from ...session import (
    NativeSession,
    RuntimeOwner,
    Target,
    native_session,
    read_registration,
    registered_owner,
)
from ...validation import duration
from ..base import Activity, DiscoverResult, ProbeResult
from . import metadata, read_context, supervisor
from .history import _dump

SOCKET_ENV = "CLAUDE_CODE_MESSAGING_SOCKET"
LIMIT = 1024 * 1024
_process = psutil.Process
ERRORS = (
    OSError,
    ValueError,
    TypeError,
    KeyError,
    RuntimeError,
    psutil.Error,
    GitHarnessError,
    metadata.MetadataUnknown,
    supervisor.OwnedUnknown,
)


def endpoint(value):
    """Inspect only the exact Native-published address, never a profile scan."""
    if not isinstance(value, str) or not value or "\0" in value:
        raise ValueError("Claude Inbox Socket is unavailable")
    path = Path(value)
    if not path.is_absolute() or path.is_symlink():
        raise ValueError("Claude Inbox Socket path is unverified")
    info = path.lstat()
    if not stat.S_ISSOCK(info.st_mode) or info.st_uid != os.geteuid():
        raise ValueError("Claude Inbox Socket is unverified")
    return str(path), (info.st_dev, info.st_ino)


def hook_endpoint(environment):
    value = environment.get(SOCKET_ENV)
    if value is None:
        return {}
    endpoint(value)
    return {"socket": value}


def discover(request):
    """Refresh an exact Native socket and read origin without a saved owner record."""
    budget = Budget(
        duration(DEFAULTS.timeout) if request.timeout is None else request.timeout
    )
    native = NativeSession(
        "claude", request.session_id, request.launch_directory.resolve(),
        request.endpoints or {}, history_context=request.history_context,
    )
    home = read_context.home(native)
    address = endpoint(native.endpoints.get("socket"))
    budget.remaining()
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as client:
        client.settimeout(budget.remaining())
        client.connect(address[0])
        pid, uid = peer_identity(client)
        if uid != os.geteuid():
            raise supervisor.OwnedUnknown("Claude Inbox peer belongs to another user")
        process = _process(pid)
        identity = ProcessIdentity(pid, process.create_time())
        from .storage import native_home

        if native_home(process.environ()) != home:
            raise supervisor.OwnedUnknown("Claude Inbox profile differs from selected origin")
        state = metadata.observe(
            home, pid, native.session_id, native.launch_directory, budget.remaining()
        )
        if (
            state.created_at != identity.created_at
            or endpoint(address[0]) != address
            or peer_identity(client) != (pid, uid)
            or process.create_time() != identity.created_at
        ):
            raise supervisor.OwnedUnknown("Claude Inbox recipient changed during discovery")
    return DiscoverResult(
        replace(
            native, owner=RuntimeOwner("", identity, "claude:" + native.session_id),
            history_context=read_context.encode(native, home, client_version=state.client_version),
        ),
        ("native Inbox peer", "current native SID/profile/cwd",),
    )


def verify(native, timeout):
    """Bind one selected Native session to its current hook-published endpoint."""
    from . import channel_binding
    from .managed import _owned, scope

    budget = Budget(timeout)
    owner = native.owner
    if native.harness != "claude" or owner is None:
        raise supervisor.OwnedUnknown("Claude current session is unavailable")
    if owner.runtime_id.startswith(channel_binding.PREFIX):
        target = channel_binding.direct_scope(native)
    else:
        value = scope(native)
        _owned(native, value)
        target = Target(value["target"], native.launch_directory)
    state = metadata.observe(
        read_context.home(native),
        owner.process.pid,
        native.session_id,
        native.launch_directory,
        budget.remaining(),
    )
    if state.created_at != owner.process.created_at:
        raise supervisor.OwnedUnknown("Claude native process changed")
    data = read_registration(target)
    actual, alive = registered_owner(target, data)
    if alive is not True or actual != owner or native_session(target, data, actual) != native:
        raise supervisor.OwnedUnknown("Claude selected session changed")
    address = endpoint(native.endpoints.get("socket"))
    budget.remaining()
    return address, state, target


def probe(request):
    if "socket" not in request.session.endpoints:
        return None
    try:
        _, state, target = verify(request.session, request.timeout)
        if request.registration_path is not None and request.registration_path != target.path:
            return ProbeResult(None, Activity.UNKNOWN, "Claude selected target changed")
        return ProbeResult(
            True,
            Activity(state.status),
            "Claude native Inbox Socket is available",
            safe_queue=True,
        )
    except ERRORS:
        return None  # Native-only bootstrap observation may still register; never grants SEND.


def send(request):
    native = request.session
    if native.owner != request.expected_owner:
        return DeliveryResult(
            DeliveryStatus.UNAVAILABLE, "Claude selected session changed", "native"
        )
    if (
        not isinstance(request.message, str)
        or not request.message.strip()
        or "\0" in request.message
    ):
        return DeliveryResult(DeliveryStatus.UNAVAILABLE, "Claude message is invalid", "native")
    frame = (
        _dump({"type": "user", "message": {"role": "user", "content": request.message}}) + "\n"
    ).encode()
    if len(frame) > LIMIT:
        return DeliveryResult(DeliveryStatus.UNAVAILABLE, "Claude message is too large", "native")
    attempted = False
    try:
        budget = Budget(request.timeout)
        address, _, _ = verify(native, budget.remaining())
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as client:
            client.settimeout(budget.remaining())
            client.connect(address[0])
            if verify(native, budget.remaining())[0] != address:
                raise supervisor.OwnedUnknown("Claude Inbox Socket changed")
            client.settimeout(budget.remaining())
            attempted = True
            client.sendall(frame)
        return DeliveryResult(DeliveryStatus.ACCEPTED, "native submission completed", "native")
    except ERRORS:
        return DeliveryResult(
            DeliveryStatus.UNCERTAIN if attempted else DeliveryStatus.UNAVAILABLE,
            "Claude submission is unknown" if attempted else "Claude Inbox Socket is unavailable",
            "native",
        )


def preserve_endpoint(native, target):
    """Keep the validated same-child read context and any hook-published socket."""
    if not target.path.exists():
        return native
    data = read_registration(target)
    owner, alive = registered_owner(target, data)
    if alive is not True or owner is None or data["harness"] != "claude":
        return native
    current = native_session(target, data, owner)
    if (
        native.owner is not None
        and owner.process == native.owner.process
        and owner.runtime_id == native.owner.runtime_id
        and current.session_id == native.session_id
        and current.launch_directory == native.launch_directory
        and read_context.home(current) == read_context.home(native)
    ):
        from dataclasses import replace

        socket_endpoint = (
            {"socket": current.endpoints["socket"]} if "socket" in current.endpoints else {}
        )
        return replace(
            native,
            endpoints={**native.endpoints, **socket_endpoint},
            history_context=current.history_context,
        )
    return native
