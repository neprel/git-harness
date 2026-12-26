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
    read_registration,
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
    verified, _ = endpoint(value)
    return {"socket": str(Path(verified).resolve(strict=True))}


def discover(request, *, expected_process=None):
    """Refresh an exact Native socket and read origin without a saved owner record."""
    budget = Budget(duration(DEFAULTS.timeout) if request.timeout is None else request.timeout)
    native = NativeSession(
        "claude",
        request.session_id,
        request.launch_directory.resolve(),
        request.endpoints or {},
        history_context=request.history_context,
    )
    home = read_context.home(native) if native.history_context is not None else None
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
        if expected_process is not None and identity != expected_process:
            raise supervisor.OwnedUnknown("Claude Inbox belongs to another Native process")
        from .storage import native_home

        actual_home = native_home(process.environ())
        if home is not None and actual_home != home:
            raise supervisor.OwnedUnknown("Claude Inbox profile differs from selected origin")
        home = actual_home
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
            native,
            owner=RuntimeOwner("", identity),
            history_context=native.history_context
            or read_context.encode(native, home, client_version=state.client_version),
        ),
        (
            "native Inbox peer",
            "current native SID/profile/cwd",
        ),
    )


def bind_endpoint(native, value, timeout):
    """One exact Native address must belong to the already observed Native process."""
    if native.owner is None:
        raise supervisor.OwnedUnknown("Claude Native process is unverified")
    budget = Budget(timeout)
    address = endpoint(value)
    canonical = str(Path(address[0]).resolve(strict=True))
    if endpoint(canonical)[1] != address[1]:
        raise supervisor.OwnedUnknown("Claude Native socket changed during resolution")
    from ..base import DiscoverRequest

    result = discover(
        DiscoverRequest(
            native.launch_directory,
            {},
            native.session_id,
            {"socket": canonical},
            history_context=native.history_context,
            timeout=budget.remaining(),
        ),
        expected_process=native.owner.process,
    )
    if result.session.owner.process != native.owner.process:
        raise supervisor.OwnedUnknown("Claude Native socket belongs to another child")
    if endpoint(value) != address or endpoint(canonical) != (canonical, address[1]):
        raise supervisor.OwnedUnknown("Claude Native socket changed during binding")
    budget.remaining()
    return {"socket": canonical}


def metadata_endpoint(native, observed, timeout):
    """Bind an optional Native PID-snapshot socket to the actual managed child.

    Absence is pending messaging, never a reason to inherit an older frontend's
    socket or abort its TUI. This probes no model and submits no bytes.
    """
    value = getattr(observed, "messaging_socket", None)
    if value is None:
        return {}
    if (
        native.owner is None
        or observed.pid != native.owner.process.pid
        or observed.created_at != native.owner.process.created_at
        or observed.session_id != native.session_id
        or observed.cwd != native.launch_directory
    ):
        raise supervisor.OwnedUnknown("Claude Native socket observation belongs to another child")
    budget = Budget(timeout)
    address = endpoint(value)
    result = bind_endpoint(native, value, budget.remaining())
    canonical = result["socket"]
    current = metadata.observe(
        read_context.home(native),
        native.owner.process.pid,
        native.session_id,
        native.launch_directory,
        budget.remaining(),
    )
    latest = getattr(current, "messaging_socket", None)
    if (
        latest is None
        or endpoint(latest) != address
        or endpoint(canonical) != (canonical, address[1])
    ):
        raise supervisor.OwnedUnknown("Claude Native messaging publication changed")
    budget.remaining()
    return {"socket": canonical}


def verify(native, timeout, *, registration_path=None):
    """Check actual Native process/profile/SID and the selected descriptor only."""
    from . import launch, storage

    budget = Budget(timeout)
    owner = native.owner
    if native.harness != "claude" or owner is None:
        raise supervisor.OwnedUnknown("Claude current session is unavailable")
    home = read_context.home(native)
    process = _process(owner.process.pid)
    environment = process.environ()
    if storage.native_home(environment) != home:
        raise supervisor.OwnedUnknown("Claude native profile differs")
    state = metadata.observe(
        home, owner.process.pid, native.session_id, native.launch_directory, budget.remaining()
    )
    if (
        state.pid != owner.process.pid
        or state.created_at != owner.process.created_at
        or state.session_id != native.session_id
        or process.create_time() != owner.process.created_at
    ):
        raise supervisor.OwnedUnknown("Claude native process or SID changed")
    target = None
    if registration_path is not None:
        target = Target(registration_path, native.launch_directory)
        handoff = environment.get(launch.REGISTRATION)
        if handoff is not None and launch.selected_file(handoff) != registration_path:
            raise supervisor.OwnedUnknown("Claude native selected target differs")
        data = read_registration(target)
        if (
            data["agent_id"] != owner.agent_id
            or data["harness"] != "claude"
            or data["claude"]["session_id"] != native.session_id
            or data["claude"].get("socket") != native.endpoints.get("socket")
        ):
            raise supervisor.OwnedUnknown("Claude selected session changed")
    address = endpoint(native.endpoints.get("socket"))
    budget.remaining()
    return address, state, target


def probe(request):
    if "socket" not in request.session.endpoints:
        return None
    try:
        budget = Budget(request.timeout)
        address, state, target = verify(
            request.session, budget.remaining(), registration_path=request.registration_path
        )
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as client:
            client.settimeout(budget.remaining())
            client.connect(address[0])
            if peer_identity(client) != (request.session.owner.process.pid, os.geteuid()):
                raise supervisor.OwnedUnknown("Claude Inbox peer changed")
            if (
                verify(
                    request.session, budget.remaining(), registration_path=request.registration_path
                )[0]
                != address
            ):
                raise supervisor.OwnedUnknown("Claude Inbox endpoint changed")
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
        address, _, _ = verify(
            native, budget.remaining(), registration_path=request.registration_path
        )
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as client:
            client.settimeout(budget.remaining())
            client.connect(address[0])
            if (
                peer_identity(client) != (native.owner.process.pid, os.geteuid())
                or verify(native, budget.remaining(), registration_path=request.registration_path)[
                    0
                ]
                != address
            ):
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


def preserve_endpoint(native, target, timeout=None):
    """Keep compatible data origins; recover a socket only from its actual peer."""
    from ... import history_origins
    from ..base import DiscoverRequest

    if not target.path.exists():
        return native
    data = read_registration(target)
    if data["harness"] != "claude" or data["claude"].get("session_id") != native.session_id:
        return native
    context = native.history_context
    try:
        origins = {
            saved.history_context
            for saved in history_origins.load(target)
            if saved.harness == "claude"
            and saved.session_id == native.session_id
            and saved.launch_directory == native.launch_directory
            and read_context.home(saved) == read_context.home(native)
        }
        if len(origins) == 1:
            context = origins.pop()
    except ERRORS:
        pass  # Bad read data is not an action authority or a permanent launch veto.
    endpoints = dict(native.endpoints)
    if "socket" not in endpoints and data["claude"].get("socket") and native.owner is not None:
        try:
            observed = discover(
                DiscoverRequest(
                    native.launch_directory,
                    {},
                    native.session_id,
                    {"socket": data["claude"]["socket"]},
                    history_context=native.history_context,
                    timeout=timeout,
                )
            ).session
            if (
                observed.owner.process == native.owner.process
                and observed.session_id == native.session_id
                and observed.launch_directory == native.launch_directory
                and read_context.home(observed) == read_context.home(native)
            ):
                endpoints["socket"] = observed.endpoints["socket"]
        except ERRORS:
            pass  # Never inherit an unobserved previous frontend's address.
    if endpoints == native.endpoints and context == native.history_context:
        return native
    return replace(native, endpoints=endpoints, history_context=context)
