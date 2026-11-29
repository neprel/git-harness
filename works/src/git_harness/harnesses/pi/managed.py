"""Private installed Pi composition, pending native verification and promotion."""

import os
import stat
from dataclasses import replace

import psutil

from ...activation import Budget
from ...defaults import DEFAULTS, Environment
from ...delivery import DeliveryResult, DeliveryStatus
from ...errors import GitHarnessError
from ...history import HistoryConflict, _boundary
from ...session import (
    Target,
    native_session,
    process_alive,
    read_registration,
    registered_owner,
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
    budget = Budget(request.timeout)
    session = request.session
    first = current(session, budget)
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
        # SDK assigns the path before first persistence. Absence is not an empty
        # branch and must not cause common sync to restore/create another SID.
        raise HistoryConflict("Pi native history has not been verified on disk") from error
    second = current(session, budget)
    stable_fields = (
        "client_version",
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
    """Source candidate only; public registry/capabilities remain unsupported."""

    def probe(self, request):
        selected = None
        try:
            budget = Budget(request.timeout)
            if not native.supported_platform():
                raise HistoryConflict("Pi native writer platform is unverified")
            if request.registration_path is not None:
                selected = activity.select(request)
            value = current(request.session, budget)
            if selected is not None:
                selected.unchanged()
            return ProbeResult(
                True,
                Activity.IDLE if value["idle"] and not value["pending"] else Activity.BUSY,
                "Pi extension confirms exact native SID and captured origin",
                safe_queue=not value["closing"],
            )
        except (
            OSError,
            ValueError,
            TypeError,
            KeyError,
            RuntimeError,
            GitHarnessError,
            protocol.ProtocolError,
        ):
            try:
                if selected is None:
                    raise HistoryConflict("Pi known writer selection is missing")
                active = activity.known_activity(request, selected, budget, current)
                return ProbeResult(
                    active,
                    Activity.BUSY if active else Activity.OFFLINE,
                    "Pi independently checked exact selected known writer references",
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
                return ProbeResult(
                    None, Activity.UNKNOWN, "Pi current view or known writer is unverified"
                )

    def send(self, request):
        if request.session.owner != request.expected_owner:
            return DeliveryResult(DeliveryStatus.UNAVAILABLE, "Pi expected owner differs", "native")
        try:
            if not native.supported_platform():
                return Unsupported(Capability.SEND, "Pi native platform is unverified")
            read_context.decode(request.session)
            protocol.exchange(request.session, "send", request.timeout, message=request.message)
        except (
            OSError,
            ValueError,
            TypeError,
            RuntimeError,
            GitHarnessError,
            protocol.ProtocolError,
        ):
            pass
        # The public mutator discards Promise<void>. Even a successful reply is
        # only invocation observation; never accepted and never retry/fallback.
        return DeliveryResult(
            DeliveryStatus.UNCERTAIN, "Pi native admission has no correlated receipt", "native"
        )

    def read_history(self, request):
        request = replace(request, session=read_context.read_locator(request.session))
        try:
            ended = storage.ended(request.session)
            if ended and request.cursor is not None:
                return storage.read_checkpoint(request)
            if request.session.owner is None:
                return storage.read_import(request)
            if ended:
                if "import" not in read_context.decode(request.session):
                    raise HistoryConflict("Pi ended view has no explicit known branch checkpoint")
                result = storage.read_import(
                    replace(request, session=replace(request.session, owner=None))
                )
                return replace(
                    result,
                    session=replace(request.session, history_path=result.session.history_path),
                )
            return live_read(request)
        except FileNotFoundError as error:
            # A socket can disappear while its owner exits. That does not say
            # whether the exact transcript, including an unsynced suffix, exists.
            path = read_context.decode(request.session)["session_file"]
            try:
                path.lstat()
            except FileNotFoundError:
                if storage.ended(request.session):
                    return MissingHistory(request.session)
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
        except (OSError, ValueError, TypeError, KeyError, RuntimeError, GitHarnessError):
            return Unsupported(Capability.LAUNCH, "Pi owned launch could not be verified")

    def configure(self, request):
        return configuration.configure(request)

    def discover(self, request):
        unsupported = Unsupported(
            Capability.DISCOVER, "Pi existing owned native session is unverified"
        )
        try:
            if (
                request.endpoints
                or request.hook_payload is not None
                or not native.supported_platform()
            ):
                return unsupported
            cwd = request.launch_directory.resolve()
            selected = request.environment.get(native.REGISTRATION)
            target = (
                Target(read_context.path(selected), cwd)
                if selected is not None
                else resolve_target(
                    DEFAULTS.target,
                    cwd,
                    Environment.from_environ(request.environment),
                )
            )
            data = read_registration(target)
            owner, alive = registered_owner(target, data)
            if data["harness"] != "pi" or owner is None or alive is not True:
                return unsupported
            session = native_session(target, data, owner)
            if session.launch_directory != cwd or request.session_id not in (
                None,
                session.session_id,
            ):
                return unsupported
            parent = psutil.Process(os.getppid())
            if (
                not any(
                    (p.pid, p.create_time()) == (owner.process.pid, owner.process.created_at)
                    for p in (parent, *parent.parents())
                )
                or process_alive(owner.process) is not True
            ):
                return unsupported
            current(session, Budget(duration(DEFAULTS.timeout)))
            return DiscoverResult(
                session, ("captured Core owner ancestry", "current native SID/file/leaf")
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
            return unsupported
