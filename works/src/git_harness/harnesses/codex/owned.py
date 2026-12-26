"""Verified explicit or shared local Codex server and selected native root."""

import hashlib
import os
import stat
from dataclasses import dataclass, replace
from pathlib import Path

import psutil

from ...session import NativeSession, RuntimeOwner, process_alive
from . import api, read_context, registration, storage


def executable(path, budget):
    """Resolve a regular executable without running it or loading user state."""
    if not registration._supported_platform():
        raise api.APIError("Codex owned-server platform is unverified")
    path = Path(path).resolve(strict=True)
    if not os.access(path, os.X_OK):
        raise api.APIError("Codex owned-server executable is unavailable")
    budget.remaining()
    with storage._regular_file(path):
        pass
    budget.remaining()
    return path


def server(identity, endpoint, cwd, home, budget, *, selected=None):
    """Exact existing native process, not a process-name or socket-only proof."""
    if process_alive(identity) is not True:
        raise api.APIError("Codex owned server is not current")
    process = psutil.Process(identity.pid)
    facts = registration._snapshot(process)
    actual, uid, binary, arguments, native_cwd, environment = facts
    endpoint = Path(endpoint)
    shared = (
        registration.shared_mode(arguments)
        and registration.entry_matches(binary, arguments, native_cwd, environment)
        and endpoint == home.resolve() / "app-server-control/app-server-control.sock"
    )
    if (
        actual != identity
        or uid != os.getuid()
        or not endpoint.is_absolute()
        or endpoint.parent.resolve() != endpoint.parent
        or (
            not shared
            and arguments != (str(binary), "app-server", "--listen", "unix://" + str(endpoint))
        )
        or (not shared and native_cwd != cwd.resolve())
        or storage.native_home(environment) != home.resolve()
        or (
            selected is not None
            and not shared
            and (
                not isinstance(environment.get(registration.REGISTRATION), str)
                or registration.selected_file(environment[registration.REGISTRATION])
                != selected.resolve()
            )
        )
    ):
        raise api.APIError("Codex owned-server process context differs")
    if shared or endpoint.exists() or endpoint.is_symlink():
        endpoint_identity(endpoint)
    executable(binary, budget)
    if registration._snapshot(process) != facts or process_alive(identity) is not True:
        raise api.APIError("Codex owned-server process changed")


@dataclass(frozen=True)
class Endpoint:
    alias: tuple[int, int]
    physical: Path
    socket: tuple[int, int]


def _socket_directory():
    # Pinned codex-rs/uds/src/daemon_directory.rs: fixed executor-local root,
    # independent of user HOME, TMPDIR and native configuration.
    return Path("/tmp").resolve() / f"codex-daemon-{os.geteuid()}"


def _physical(endpoint):
    endpoint = Path(endpoint)
    if not endpoint.is_absolute() or endpoint.parent.resolve() != endpoint.parent:
        raise api.APIError("Codex advertised endpoint path is unverified")
    # Pinned protected_socket_path: SHA256(canonical parent joined with filename).
    name = hashlib.sha256(os.fsencode(endpoint)).hexdigest()
    return _socket_directory() / name


def _inode(value):
    return value.st_dev, value.st_ino


def endpoint_identity(endpoint):
    """Only the native deterministic rendezvous alias and protected physical UDS."""
    endpoint = Path(endpoint)
    physical = _physical(endpoint)
    alias = endpoint.lstat()
    if (
        not stat.S_ISLNK(alias.st_mode)
        or alias.st_uid != os.getuid()
        or os.readlink(endpoint) != str(physical)
    ):
        raise api.APIError("Codex native rendezvous alias is unverified")
    directory = physical.parent.lstat()
    sock = physical.lstat()
    if (
        not stat.S_ISDIR(directory.st_mode)
        or directory.st_uid != os.getuid()
        or stat.S_IMODE(directory.st_mode) != 0o700
        or not stat.S_ISSOCK(sock.st_mode)
        or sock.st_uid != os.getuid()
        or stat.S_IMODE(sock.st_mode) != 0o600
        or _inode(endpoint.lstat()) != _inode(alias)
    ):
        raise api.APIError("Codex native rendezvous identity is unverified")
    return Endpoint(_inode(alias), physical, _inode(sock))


def remove_endpoint(endpoint, captured):
    """Called only after owned native children exit; never follow an arbitrary link."""
    endpoint = Path(endpoint)
    if not isinstance(captured, Endpoint) or captured.physical != _physical(endpoint):
        raise api.APIError("Codex private endpoint changed; cleanup refused")
    try:
        alias = endpoint.lstat()
    except FileNotFoundError:
        alias = None
    try:
        sock = captured.physical.lstat()
    except FileNotFoundError:
        sock = None
    if (
        alias is not None
        and (
            not stat.S_ISLNK(alias.st_mode)
            or _inode(alias) != captured.alias
            or os.readlink(endpoint) != str(captured.physical)
        )
    ) or (
        sock is not None and (not stat.S_ISSOCK(sock.st_mode) or _inode(sock) != captured.socket)
    ):
        raise api.APIError("Codex private endpoint changed; cleanup refused")
    if alias is not None:
        endpoint.unlink()
    if sock is not None:
        captured.physical.unlink()


def root(client, cwd, requested=None, *, pending=False):
    """None means the native root is not ready; ambiguity refuses."""
    identities = client.loaded()
    if not identities:
        return None
    if requested is None:
        if len(identities) != 1:
            raise api.APIError("Codex selected native root is unassociated")
        selected = identities[0]
    else:
        if pending and requested not in identities:
            return None  # Other shared roots cannot veto a TUI still attaching this SID.
        if identities.count(requested) != 1:
            raise api.APIError("Codex requested native root is absent or ambiguous")
        selected = requested
    row = client.thread(selected, cwd)
    if not row.loaded or not row.direct_input or row.parent_id is not None or row.ephemeral:
        raise api.APIError("Codex owned endpoint has no available direct root")
    # The manager can list a new thread before the separate status watcher has
    # observed it. This is not readiness: the existing startup budget must wait
    # for a later fully verified idle/active read before registration.
    if row.status == "notLoaded" and not row.active_flags:
        return None
    if row.status not in {"idle", "active"}:
        raise api.APIError("Codex owned endpoint has no available direct root")
    return row


def native(row, endpoint, identity, home):
    result = NativeSession(
        "codex",
        row.session_id,
        row.cwd,
        endpoints={"socket": str(endpoint)},
        history_path=row.path,
        owner=RuntimeOwner("", identity),
    )
    return replace(result, history_context=read_context.encode(result, home, row.client_version))
