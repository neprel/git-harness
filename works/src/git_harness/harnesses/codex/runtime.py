"""Operations against a captured local Codex server and selected native root."""

import os
import socket
import uuid
from contextlib import contextmanager
from dataclasses import replace
from pathlib import Path

import psutil

from ...defaults import DEFAULTS
from ...delivery import DeliveryResult, DeliveryStatus
from ...errors import GitHarnessError
from ...history import HistoryConflict
from ...processes import ProcessIdentity
from ...runtime import Budget, peer_identity
from ...session import NativeSession, process_alive, process_descends
from ...validation import duration
from ..base import Activity, DiscoverResult, MissingHistory, ProbeResult, ReadHistoryRequest
from . import api, owned, read_context, registration, storage
from .adapter import Adapter
from .history import session_id


def discover(request):
    """Locate the existing Native daemon from a read origin and current kernel peer."""
    if request.launch_process is not None:
        return _launched(request)
    budget = Budget(duration(DEFAULTS.timeout) if request.timeout is None else request.timeout)
    selected = NativeSession(
        "codex",
        request.session_id,
        request.launch_directory.resolve(),
        request.endpoints or {},
        history_context=request.history_context,
    )
    home = read_context.home(selected) if selected.history_context is not None else None
    address = selected.endpoints.get("socket")
    if address is None:
        if home is None:
            raise api.APIError("Codex native endpoint is missing")
        address = str(home / "app-server-control/app-server-control.sock")
    endpoint = Path(address)
    captured = owned.endpoint_identity(endpoint)
    budget.remaining()
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as connection:
        connection.settimeout(budget.remaining())
        connection.connect(str(captured.physical))
        pid, uid = peer_identity(connection)
        if uid != os.getuid():
            raise api.APIError("Codex native daemon belongs to another user")
        process = psutil.Process(pid)
        identity = ProcessIdentity(pid, process.create_time())
        from .storage import native_home

        actual_home = native_home(process.environ())
        if home is not None and home != actual_home:
            raise api.APIError("Codex native profile differs from selected origin")
        home = actual_home
        owned.server(
            identity,
            endpoint,
            selected.launch_directory,
            home,
            budget,
            selected=request.registration_path,
        )
        if peer_identity(connection) != (pid, uid):
            raise api.APIError("Codex native daemon changed during discovery")
    with api.Client(captured.physical, identity, home, budget.remaining()) as client:
        row = owned.root(client, selected.launch_directory, selected.session_id)
        if row is None:
            raise api.APIError("Codex selected native root is not ready")
        result = owned.native(row, endpoint, identity, home)
    if owned.endpoint_identity(endpoint) != captured:
        raise api.APIError("Codex native endpoint changed during discovery")
    if selected.history_context is not None:
        result = replace(result, history_context=selected.history_context)
    budget.remaining()
    return DiscoverResult(result, ("native daemon peer", "selected native direct root"))


def _launched(request):
    """Observe the exact remote TUI in this command's actual process tree.

    The returned frontend is launch association only. Actions retain the separately
    verified backend owner; no process or observation is persisted here.
    """
    budget = Budget(duration(DEFAULTS.timeout) if request.timeout is None else request.timeout)
    parent = request.launch_process
    if process_alive(parent) is not True or request.registration_path is None:
        raise api.APIError("Codex launched frontend is unverified")
    candidates = []
    for process in psutil.Process(parent.pid).children(recursive=True):
        budget.remaining()
        try:
            facts = registration._snapshot(process)
            identity, uid, binary, args, cwd, environment = facts
            if (
                uid != os.getuid()
                or cwd != request.launch_directory.resolve()
                or len(args) not in (3, 5)
                or args[1] != "--remote"
                or len(args) == 5
                and args[3] != "resume"
                or not args[2].startswith("unix:///")
                or not registration.entry_matches(binary, args, cwd, environment)
                or environment.get(registration.REGISTRATION) is None
                or registration.selected_file(environment[registration.REGISTRATION])
                != request.registration_path.resolve()
            ):
                continue
            endpoint = args[2][len("unix://") :]
            fresh = len(args) == 3
            if fresh:
                address = (request.endpoints or {}).get("socket")
                if (
                    request.session_id is None
                    or not isinstance(address, str)
                    or not Path(address).is_absolute()
                    or Path(address).resolve() != Path(endpoint).resolve()
                ):
                    continue
                # Use only the supplied selected SID for existing peer/root
                # validation, never infer a SID from loaded-root counts.
                sid = session_id(request.session_id)
            else:
                sid = session_id(args[4])
            if request.session_id not in (None, sid):
                continue
            if not process_descends(identity, parent):
                continue
            candidates.append((process, facts, endpoint, sid, fresh))
        except (OSError, ValueError, GitHarnessError, psutil.Error):
            continue
    if len(candidates) != 1:
        raise api.APIError("Codex launched frontend is absent or ambiguous")
    process, facts, endpoint, sid, fresh = candidates[0]
    identity, _, _, _, cwd, environment = facts
    result = discover(
        replace(
            request,
            launch_process=None,
            session_id=sid,
            endpoints={"socket": endpoint},
            history_context=request.history_context if request.session_id == sid else None,
            timeout=budget.remaining(),
        )
    )
    if fresh:
        backend = result.session.owner.process if result.session.owner is not None else None
        if (
            backend is None
            or backend in (identity, parent)
            or not process_descends(backend, parent)
        ):
            raise api.APIError("Codex fresh backend is not owned by the captured launch")
        backend_facts = registration._snapshot(psutil.Process(backend.pid))
        if backend_facts[0] != backend or registration.shared_mode(backend_facts[3]):
            raise api.APIError("Codex fresh frontend requires its private backend")
    if (
        read_context.home(result.session) != storage.native_home(environment)
        or registration._snapshot(process) != facts
        or not process_descends(identity, parent)
    ):
        raise api.APIError("Codex launched frontend changed during discovery")
    return replace(result, frontend=identity)


@contextmanager
def connection(native, budget, *, selected=None):
    owner = native.owner
    if (
        native.harness != "codex"
        or owner is None
        or not owner.agent_id
        or native.history_context is None
    ):
        raise api.APIError("Codex owned runtime binding is missing")
    home = read_context.home(native)
    endpoint = native.endpoints.get("socket")
    if not isinstance(endpoint, str) or not endpoint or "\0" in endpoint:
        raise api.APIError("Codex owned endpoint is missing")
    endpoint = Path(endpoint)
    owned.server(owner.process, endpoint, native.launch_directory, home, budget, selected=selected)
    captured = owned.endpoint_identity(endpoint)
    with api.Client(captured.physical, owner.process, home, budget.remaining()) as client:
        yield client
        # Metadata and admission must still belong to the exact pinned process,
        # not merely a PID which has exec'd another program during the request.
        owned.server(
            owner.process, endpoint, native.launch_directory, home, budget, selected=selected
        )
        if owned.endpoint_identity(endpoint) != captured:
            raise api.APIError("Codex owned endpoint changed during request")


def writer_active(native, budget):
    """Point-in-time native writer check, not a lifecycle or admission receipt.

    Pinned WriterLockCoordinator takes coordination before acquiring/removing the
    SID flock, and holds the SID lock through all recorder work. Never creates,
    removes or changes a native lock. Native resume takes its own lock afterwards.
    """
    if not owned.registration._supported_platform():
        raise api.APIError("Codex writer-lock platform is unverified")
    import fcntl

    home = read_context.home(native)
    directory = home / "thread-writer-locks"
    coordinate, thread = (
        directory / ".coordination.lock",
        directory / (session_id(native.session_id) + ".lock"),
    )
    budget.remaining()
    opened = False
    try:
        coordinator = storage._regular_file(coordinate)
        with coordinator as stream:
            opened = True
            try:
                fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as error:
                raise api.APIError("Codex writer coordination is busy") from error
            initial = os.fstat(stream.fileno())
            writer_opened = False
            try:
                with storage._regular_file(thread) as writer:
                    writer_opened = True
                    try:
                        fcntl.flock(writer.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                    except BlockingIOError:
                        return True
                    current = thread.stat()
                    held = os.fstat(writer.fileno())
                    if (current.st_dev, current.st_ino) != (held.st_dev, held.st_ino):
                        raise api.APIError("Codex native writer lock changed")
            except FileNotFoundError:
                if writer_opened:
                    raise api.APIError("Codex native writer lock disappeared") from None
            current = coordinate.stat()
            if (initial.st_dev, initial.st_ino) != (current.st_dev, current.st_ino):
                raise api.APIError("Codex native writer coordinator changed")
            budget.remaining()
            return False
    except FileNotFoundError:
        if opened:
            raise api.APIError("Codex native writer namespace changed") from None
        # Every pinned writer creates/locks this coordinator before its SID lock.
        # Absence establishes only this observation, never a lease for later IO.
        if coordinate.exists() or thread.exists() or coordinate.is_symlink() or thread.is_symlink():
            raise api.APIError("Codex native writer namespace is incomplete") from None
        budget.remaining()
        return False


class OwnedAdapter(Adapter):
    """Probe and deliver against existing native identity without starting a server."""

    def probe(self, request):
        native = request.session
        try:
            budget = Budget(request.timeout)
            if native.harness != self.name or native.history_context is None:
                raise api.APIError("Codex native origin or legacy binding is missing")
            if native.owner is not None:
                if not native.owner.agent_id:
                    raise api.APIError("Codex native owner differs")
                alive = process_alive(native.owner.process)
                if alive is None:
                    raise api.APIError("Codex native owner lifetime is unknown")
                if alive:
                    with connection(native, budget, selected=request.registration_path) as client:
                        row = client.thread(native.session_id, native.launch_directory)
                        if (
                            not row.loaded
                            or not row.direct_input
                            or row.ephemeral
                            or row.parent_id is not None
                        ):
                            raise api.APIError("Codex native direct root is unavailable")
                        if row.status not in {"idle", "active"}:
                            raise api.APIError("Codex native activity is unknown")
                        state = Activity.IDLE if row.status == "idle" else Activity.BUSY
                        if row.active_flags:
                            state = Activity.WAITING
                    return ProbeResult(True, state, "verified owned native root", safe_queue=True)
            # A dead captured process/socket alone never proves writer inactivity.
            # Validate the exact captured native source, then inspect its lock.
            if (
                native.owner is not None
                and not alive
                and storage.absent_source(native, budget.remaining())
            ):
                source = native
            else:
                result = storage.read(ReadHistoryRequest(native, budget.remaining()), {})
                if isinstance(result, MissingHistory):
                    raise api.APIError("Codex native source version is unavailable")
                source = result.session
            active = writer_active(source, budget)
            return ProbeResult(
                active,
                Activity.BUSY if active else Activity.OFFLINE,
                "native writer held" if active else "native writer inactive at observation",
            )
        except (api.APIError, GitHarnessError, OSError, ValueError, RuntimeError, psutil.Error):
            return ProbeResult(None, Activity.UNKNOWN, "Codex owned runtime is unverified")

    def send(self, request):
        if request.session.owner != request.expected_owner:
            return DeliveryResult(
                DeliveryStatus.UNCERTAIN, "Codex expected owner differs", "native"
            )
        completed = False
        try:
            with connection(
                request.session, Budget(request.timeout), selected=request.registration_path
            ) as client:
                client.queue(
                    request.session.session_id,
                    request.session.launch_directory,
                    request.message,
                    uuid.uuid4().hex,
                )
                completed = True
        except (api.APIError, GitHarnessError, OSError, ValueError, RuntimeError, psutil.Error):
            if not completed:
                # Never retry or permit fallback after a possible mutation.
                return DeliveryResult(
                    DeliveryStatus.UNCERTAIN,
                    "Codex native admission is uncertain; do not retry",
                    "native",
                )
        return DeliveryResult(
            DeliveryStatus.ACCEPTED, "native queue admission acknowledged", "native"
        )

    def launch(self, request):
        from .launch import plan

        return plan(request)

    def read_history(self, request):
        if request.session.history_context is None:
            raise HistoryConflict("Codex captured history origin is missing")
        budget = Budget(request.timeout)
        native = request.session
        if (
            request.allow_empty
            and request.cursor is None
            and native.owner is not None
            and process_alive(native.owner.process) is False
            and storage.absent_source(native, budget.remaining())
        ):
            return MissingHistory(native, "empty")
        if (
            native.history_path is None
            and native.owner is not None
            and process_alive(native.owner.process) is True
        ):
            # A new live thread can publish its rollout before its index row.
            # Obtain its path from the same verified native peer, never a scan
            # or another server. Storage still corroborates any existing index
            # and validates the exact rollout header and captured origin.
            try:
                with connection(native, budget) as client:
                    row = client.thread(native.session_id, native.launch_directory)
                    if (
                        not row.loaded
                        or not row.direct_input
                        or row.ephemeral
                        or row.parent_id is not None
                    ):
                        raise api.APIError("Codex native history root is unavailable")
                    if row.path is None:
                        if (
                            request.allow_empty
                            and request.cursor is None
                            and storage.absent_source(native, budget.remaining())
                            and client.empty(native.session_id, native.launch_directory)
                        ):
                            return MissingHistory(native, "empty")
                        raise api.APIError("Codex native history root is unavailable")
                native = replace(native, history_path=row.path)
                request = replace(request, session=native, timeout=budget.remaining())
            except (
                api.APIError,
                GitHarnessError,
                OSError,
                ValueError,
                RuntimeError,
                psutil.Error,
            ) as error:
                raise HistoryConflict("Codex live history path is unverified") from error
        return storage.read(replace(request, timeout=budget.remaining()), {})

    def write_history(self, request):
        return storage.materialize(request)
