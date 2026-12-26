"""Pinned Pi composition with existing-view delivery and captured native history."""

import os
import socket
import stat
from dataclasses import replace

import psutil

from ...defaults import DEFAULTS, Environment
from ...delivery import DeliveryResult, DeliveryStatus
from ...errors import GitHarnessError
from ...history import HistoryConflict, NativeCursor, _boundary, _cursor_record
from ...processes import ProcessIdentity
from ...runtime import Budget
from ...session import (
    NativeSession,
    RuntimeOwner,
    Target,
    process_alive,
    read_registration,
    resolve_target,
)
from ...validation import duration
from ..base import (
    Activity,
    Capability,
    DiscoverResult,
    MissingHistory,
    ProbeResult,
    ReadHistoryResult,
    Unsupported,
)
from . import activity, configuration, history, native, protocol, read_context, storage
from .adapter import Adapter


def preserve_read_context(selected, context):
    """Compatible opaque import data is not replaced by a release observation."""
    if context is not None:
        try:
            saved = replace(selected, history_context=context)
            if activity.origin(saved) == activity.origin(selected):
                if read_context.decode(saved).get("backend") is not None:
                    return selected
                return saved
        except (OSError, ValueError, GitHarnessError):
            pass
    return selected


def discover_launch(request):
    """Observe only the actual launched SDK process before it is Core-selected."""
    from ...runtime import child_sockets

    budget = Budget(duration(DEFAULTS.timeout) if request.timeout is None else request.timeout)
    candidates = child_sockets(
        request.launch_process, budget, directory_prefix="gh-pi-", filename="native.sock"
    )
    if len(candidates) != 1:
        raise HistoryConflict("Pi launched SDK endpoint is unavailable or ambiguous")
    return _discover_peer(request, *candidates[0], budget)


def _discover_peer(request, identity, endpoint, budget):
    from .registration import target_for

    reply = protocol.inspect(str(endpoint), identity, budget.remaining())
    if reply["status"] != "current":
        raise HistoryConflict("Pi launched SDK context is not ready")
    value = native.validate_context(reply["native"])
    process = psutil.Process(identity.pid)
    observed, environment = native.observe(value, process, request.launch_directory)
    if (
        observed != identity
        or value["closing"]
        or (request.session_id is not None and request.session_id != value["session_id"])
    ):
        raise HistoryConflict("Pi launched SDK selection changed")
    target = target_for(value, environment)
    expected = (
        Target(request.registration_path, request.launch_directory)
        if request.registration_path is not None
        else (
            Target(
                read_context.path(request.environment[native.REGISTRATION]),
                request.launch_directory,
            )
            if native.REGISTRATION in request.environment
            else resolve_target(
                DEFAULTS.target,
                request.launch_directory,
                Environment.from_environ(request.environment),
            )
        )
    )
    if target != expected:
        raise HistoryConflict("Pi SDK target differs")
    selected = NativeSession(
        "pi",
        value["session_id"],
        request.launch_directory,
        {"socket": str(endpoint)},
        owner=RuntimeOwner("", identity),
    )
    selected = replace(
        selected,
        history_context=read_context.encode(
            selected,
            agent_dir=value["agent_directory"],
            session_file=value["session_file"],
            session_dir=value["session_directory"],
            client_version=value["client_version"],
        ),
    )
    selected = preserve_read_context(selected, request.history_context)
    budget.remaining()
    return DiscoverResult(selected, ("actual SDK process/socket", "current Native SDK snapshot"))


def discover_current(request):
    """Query the current SDK peer; old history/process proofs are not action data."""
    from .registration import target_for

    if request.registration_path is None:
        raise HistoryConflict("Pi current discovery needs the selected target")
    budget = Budget(duration(DEFAULTS.timeout) if request.timeout is None else request.timeout)
    cwd = request.launch_directory.resolve()
    target = Target(request.registration_path, cwd)
    data = read_registration(target)
    sid = history.session_id(request.session_id)
    if data["harness"] != "pi" or data["pi"]["session_id"] != sid:
        raise HistoryConflict("Pi selected Native session changed")
    endpoint = read_context.path((request.endpoints or {}).get("socket"))
    captured = protocol._endpoint(endpoint)
    budget.remaining()
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as connection:
        connection.settimeout(budget.remaining())
        connection.connect(str(endpoint))
        pid, uid = protocol.peer_identity(connection)
        if uid != os.getuid():
            raise HistoryConflict("Pi SDK peer belongs to another user")
        process = psutil.Process(pid)
        identity = ProcessIdentity(pid, process.create_time())
    selected = NativeSession(
        "pi",
        sid,
        cwd,
        {"socket": str(endpoint)},
        owner=RuntimeOwner(data["agent_id"], identity),
    )
    reply = protocol.exchange(selected, "probe", budget.remaining())
    if reply["status"] != "current":
        raise HistoryConflict("Pi SDK current session is unavailable")
    value = native.validate_context(reply["native"])
    observed, environment = native.observe(value, process, cwd)
    if (
        observed != identity
        or value["session_id"] != sid
        or target_for(value, environment) != target
        or protocol._endpoint(endpoint) != captured
    ):
        raise HistoryConflict("Pi SDK current process/session/target changed")
    selected = replace(
        selected,
        history_context=read_context.encode(
            selected,
            agent_dir=value["agent_directory"],
            session_file=value["session_file"],
            session_dir=value["session_directory"],
            client_version=value["client_version"],
        ),
    )
    selected = preserve_read_context(selected, request.history_context)
    budget.remaining()
    return DiscoverResult(selected, ("native SDK peer", "current SDK session/profile/target"))


def current(session, budget):
    if not native.supported_platform() or session.owner is None:
        raise HistoryConflict("Pi native runtime is unverified")
    origin = read_context.decode(session)
    reply = protocol.exchange(session, "probe", budget.remaining())
    if reply["status"] != "current":
        raise HistoryConflict("Pi native view is not current")
    value = native.validate_context(reply["native"])
    if (
        value["pid"] != session.owner.process.pid
        or value["session_id"] != session.session_id
        or any(
            str(origin[name]) != value[name]
            for name in (
                "launch_directory",
                "agent_directory",
                "session_directory",
                "session_file",
            )
        )
    ):
        raise HistoryConflict("Pi native current identity differs from captured origin")
    return value


def _stamp(node):
    return node.st_dev, node.st_ino, node.st_size, node.st_mtime_ns, node.st_ctime_ns


def live_read(request):
    from ..base import cached_history

    budget = Budget(request.timeout)
    first = current(request.session, budget)
    path = read_context.decode(request.session)["session_file"]

    def verify():
        if current(request.session, budget) != first:
            raise HistoryConflict("Pi SDK branch changed during cached observation")

    return cached_history(
        request, path, lambda: _read_live(request, first, budget), branch=first, verify=verify,
    )


def _read_live(request, first, budget):
    session = request.session
    path = read_context.decode(session)["session_file"]
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
        with os.fdopen(fd, "rb") as stream:
            before = os.fstat(stream.fileno())
            if not stat.S_ISREG(before.st_mode) or before.st_size > 256 * 1024**2:
                raise HistoryConflict("Pi native history exceeds the codec's verified file bound")
            chunks, remaining = [], before.st_size
            while remaining:
                budget.remaining()
                chunk = stream.read(min(1024**2, remaining))
                if not chunk:
                    raise HistoryConflict("Pi native history was truncated")
                chunks.append(chunk)
                remaining -= len(chunk)
            after = os.fstat(stream.fileno())
        selected = path.stat()
    except FileNotFoundError as error:
        if (
            request.allow_empty
            and request.cursor is None
            and first["leaf_id"] is None
            and read_context.decode(session).get("import") is None
        ):
            second = current(session, budget)
            if first == second and not path.exists():
                return MissingHistory(session, "empty")
        if request.cursor is not None or read_context.decode(session).get("import") is not None:
            raise  # Classify exact known-file absence in the owning read entrypoint.
        # SDK assigns the path before first persistence. Absence is not an empty
        # branch and must not cause common sync to restore/create another SID.
        raise HistoryConflict("Pi native history has not been verified on disk") from error
    second = current(session, budget)
    stable_fields = (
        "pid",
        "session_id",
        "launch_directory",
        "agent_directory",
        "session_directory",
        "session_file",
        "leaf_id",
    )
    if any(first[key] != second[key] for key in stable_fields) or not (
        _stamp(before) == _stamp(after) == _stamp(selected) == _stamp(path.stat())
    ):
        raise HistoryConflict("Pi native branch or file changed while reading")
    raw = b"".join(chunks)
    imported = storage.prefix(session, raw)
    result = history.decode(
        raw,
        session.session_id,
        session.launch_directory,
        native_version=first["client_version"],
        leaf_id=first["leaf_id"],
        cursor=request.cursor,
    )
    if imported is not None:
        history.decode(
            raw,
            session.session_id,
            session.launch_directory,
            native_version=first["client_version"],
            leaf_id=first["leaf_id"],
            cursor=imported.cursor,
        )
    final = current(session, budget)
    if any(first[key] != final[key] for key in stable_fields) or _stamp(path.stat()) != _stamp(
        before
    ):
        raise HistoryConflict("Pi native branch or file changed during decoding")
    budget.remaining()
    return ReadHistoryResult(
        replace(session, history_path=path),
        result.events,
        result.cursor,
        result.losses,
        _boundary(read_context.decode(session)["import"]["projection"]) if imported else None,
    )


class ManagedAdapter(Adapter):
    """Native operations for the verified Linux ARM Pi build."""

    def probe(self, request):
        try:
            budget = Budget(request.timeout)
            if not native.supported_platform():
                raise HistoryConflict("Pi Native platform is unverified")
            if request.session.owner is None and not request.session.endpoints:
                activity.unlaunched_import(request, budget)
                return ProbeResult(
                    False,
                    Activity.OFFLINE,
                    "Pi pending sealed import is unlaunched",
                )
            selected = None
            if request.registration_path is not None:
                selected = Target(request.registration_path, request.session.launch_directory)
                data = read_registration(selected)
                if (
                    request.session.owner is None
                    or data["agent_id"] != request.session.owner.agent_id
                    or data["harness"] != "pi"
                    or data["pi"].get("session_id") != request.session.session_id
                    or data["pi"].get("socket") != request.session.endpoints.get("socket")
                ):
                    raise HistoryConflict("Pi selected Native recipient differs")
            value = current(request.session, budget)
            if selected is not None:
                from ...session import same_registration
                from .registration import target_for

                identity, environment = native.observe(
                    value,
                    psutil.Process(request.session.owner.process.pid),
                    request.session.launch_directory,
                )
                if (
                    identity != request.session.owner.process
                    or target_for(value, environment) != selected
                    or not same_registration(read_registration(selected), data)
                ):
                    raise HistoryConflict("Pi Native target changed during observation")
            budget.remaining()
            return ProbeResult(
                True,
                Activity.IDLE if value["idle"] and not value["pending"] else Activity.BUSY,
                "Pi SDK confirms the current Native session",
                safe_queue=not value["closing"],
            )
        except (
            OSError,
            ValueError,
            TypeError,
            KeyError,
            RuntimeError,
            GitHarnessError,
            psutil.Error,
            protocol.ProtocolError,
        ):
            return ProbeResult(None, Activity.UNKNOWN, "Pi current Native SDK is unavailable")

    def send(self, request):
        if request.session.owner != request.expected_owner:
            return DeliveryResult(DeliveryStatus.UNAVAILABLE, "Pi expected owner differs", "native")
        try:
            if not native.supported_platform():
                return Unsupported(Capability.SEND, "Pi native platform is unverified")
            read_context.decode(request.session)
            result = protocol.exchange(
                request.session, "send", request.timeout, message=request.message
            )
        except protocol.SubmissionUnknown:
            return DeliveryResult(
                DeliveryStatus.UNCERTAIN, "Pi Native submission outcome is unknown", "native"
            )
        except (
            OSError,
            ValueError,
            TypeError,
            RuntimeError,
            GitHarnessError,
            protocol.ProtocolError,
        ):
            return DeliveryResult(
                DeliveryStatus.UNAVAILABLE, "Pi Native recipient is unavailable", "native"
            )
        if result["status"] == "submitted":
            return DeliveryResult(
                DeliveryStatus.ACCEPTED, "Pi Native submission completed", "native"
            )
        if result["status"] in {"unknown", "revoked"}:
            return DeliveryResult(
                DeliveryStatus.UNAVAILABLE, "Pi Native recipient changed", "native"
            )
        return DeliveryResult(
            DeliveryStatus.UNCERTAIN, "Pi Native submission outcome is unknown", "native"
        )

    def read_history(self, request):
        request = replace(request, session=read_context.data_only(request.session))
        try:
            if (
                request.session.owner is None
                or process_alive(request.session.owner.process) is not True
            ):
                return storage.read_checkpoint(request)
            return live_read(request)
        except FileNotFoundError as error:
            # A socket can disappear while its owner exits. That does not say
            # whether the exact transcript, including an unsynced suffix, exists.
            origin = read_context.decode(request.session)
            path = origin["session_file"]
            try:
                path.lstat()
            except FileNotFoundError:
                cursor = request.cursor
                if cursor is not None:
                    if not isinstance(cursor, NativeCursor):
                        raise HistoryConflict("Pi missing source has an invalid cursor") from None
                    _cursor_record(cursor)
                    if (
                        (cursor.harness, cursor.session_id, cursor.format_version)
                        != ("pi", request.session.session_id, history.FORMAT)
                        or cursor.record_count < 1
                        or type(cursor.byte_offset) is not int
                        or cursor.byte_offset <= 0
                        or cursor.last_record_id is None
                    ):
                        raise HistoryConflict("Pi missing source has a foreign cursor") from None
                return MissingHistory(
                    request.session,
                    "empty"
                    if request.allow_empty
                    and request.cursor is None
                    and request.session.owner is not None
                    and process_alive(request.session.owner.process) is False
                    else "not_found",
                )
            raise HistoryConflict("Pi captured transcript absence is unverified") from error
        except protocol.ProtocolError as error:
            raise HistoryConflict("Pi native branch/endpoint cannot be verified") from error

    def write_history(self, request):
        if not native.supported_platform():
            return Unsupported(Capability.WRITE_HISTORY, "Pi native platform is unverified")
        return storage.materialize(request)

    def launch(self, request):
        from .launch import plan

        try:
            return plan(request)
        except HistoryConflict as error:
            return Unsupported(Capability.LAUNCH, str(error))
        except (OSError, ValueError, TypeError, KeyError, RuntimeError, GitHarnessError):
            return Unsupported(
                Capability.LAUNCH, "Pi native entry or saved origin could not be verified"
            )

    def configure(self, request):
        return configuration.configure(request)

    def discover(self, request):
        if request.launch_process is not None:
            try:
                return discover_launch(request)
            except (
                OSError,
                ValueError,
                TypeError,
                KeyError,
                RuntimeError,
                NotImplementedError,
                GitHarnessError,
                psutil.Error,
                protocol.ProtocolError,
            ):
                return Unsupported(Capability.DISCOVER, "Pi launched Native SDK is unavailable")
        if request.registration_path is not None or request.history_context is not None:
            try:
                return discover_current(request)
            except (
                OSError,
                ValueError,
                TypeError,
                KeyError,
                RuntimeError,
                GitHarnessError,
                psutil.Error,
                protocol.ProtocolError,
            ):
                return Unsupported(Capability.DISCOVER, "Pi current Native SDK is unavailable")
        unsupported = Unsupported(Capability.DISCOVER, "Pi Native caller SDK is unavailable")
        try:
            if (
                request.endpoints
                or request.hook_payload is not None
                or not native.supported_platform()
            ):
                return unsupported
            from ...runtime import child_sockets

            budget = Budget(
                duration(DEFAULTS.timeout) if request.timeout is None else request.timeout
            )
            parent = psutil.Process(os.getppid())
            for process in (parent, *parent.parents()):
                budget.remaining()
                try:
                    arguments = tuple(arg for arg in process.cmdline() if arg)
                    if (
                        process.uids().real != os.getuid()
                        or read_context.path(process.cwd()) != request.launch_directory.resolve()
                    ):
                        continue
                    if arguments != ("pi",):
                        if len(arguments) < 2:
                            continue
                        native.package(read_context.path(arguments[1]))
                    identity = ProcessIdentity(process.pid, process.create_time())
                except (OSError, ValueError, psutil.Error):
                    continue
                candidates = child_sockets(
                    identity,
                    budget,
                    directory_prefix="gh-pi-",
                    filename="native.sock",
                )
                if len(candidates) != 1 or candidates[0][0] != identity:
                    return unsupported
                return _discover_peer(request, *candidates[0], budget)
        except (
            OSError,
            ValueError,
            TypeError,
            KeyError,
            RuntimeError,
            NotImplementedError,
            GitHarnessError,
            psutil.Error,
            protocol.ProtocolError,
        ):
            pass
        return unsupported
