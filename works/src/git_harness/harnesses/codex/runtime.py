"""Operations against a captured local Codex server and selected native root."""

import os
import socket
import sys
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
from ...session import NativeSession, process_alive
from ...validation import duration
from ..base import Activity, DiscoverResult, MissingHistory, ProbeResult, ReadHistoryRequest
from . import api, owned, read_context, storage
from .adapter import Adapter
from .history import session_id


def discover(request):
    """Locate the existing Native daemon from a read origin and current kernel peer."""
    budget = Budget(duration(DEFAULTS.timeout) if request.timeout is None else request.timeout)
    selected = NativeSession(
        "codex", request.session_id, request.launch_directory.resolve(),
        request.endpoints or {}, history_context=request.history_context,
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
        connection.connect(str(endpoint))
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
        owned.server(identity, endpoint, selected.launch_directory, home, budget)
        if peer_identity(connection) != (pid, uid):
            raise api.APIError("Codex native daemon changed during discovery")
    with api.Client(endpoint, identity, home, budget.remaining()) as client:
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


@contextmanager
def connection(native, budget):
    owner = native.owner
    if (
        native.harness != "codex"
        or owner is None
        or not owner.agent_id
        or owner.runtime_id != "codex:" + session_id(native.session_id)
        or native.history_context is None
    ):
        raise api.APIError("Codex owned runtime binding is missing")
    home = read_context.home(native)
    endpoint = native.endpoints.get("socket")
    if not isinstance(endpoint, str) or not endpoint or "\0" in endpoint:
        raise api.APIError("Codex owned endpoint is missing")
    endpoint = Path(endpoint)
    owned.server(owner.process, endpoint, native.launch_directory, home, budget)
    captured = owned.endpoint_identity(endpoint)
    with api.Client(endpoint, owner.process, home, budget.remaining()) as client:
        yield client
        # Metadata and admission must still belong to the exact pinned process,
        # not merely a PID which has exec'd another program during the request.
        owned.server(owner.process, endpoint, native.launch_directory, home, budget)
        if owned.endpoint_identity(endpoint) != captured:
            raise api.APIError("Codex owned endpoint changed during request")


def writer_active(native, budget, *, expected_process=None):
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
                        if sys.platform == "darwin" and expected_process is not None:
                            held = os.fstat(writer.fileno())
                            result = _darwin_fd_owned(held, expected_process, budget)
                            for path, captured in ((coordinate, initial), (thread, held)):
                                current = path.stat()
                                if (current.st_dev, current.st_ino) != (
                                    captured.st_dev,
                                    captured.st_ino,
                                ):
                                    raise api.APIError(
                                        "Codex native writer namespace changed"
                                    ) from None
                            return result
                        return (
                            True
                            if expected_process is None
                            else _fd_owned(os.fstat(writer.fileno()), expected_process, budget)
                        )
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


def _fdinfo_directory(process):
    return Path("/proc") / str(process.pid) / "fdinfo"


def _darwin_fd_owned(info, process, budget):
    """Pinned server only, under its SID coordinator; not generic lock ownership.

    RegistrationAdapter verifies the exact server before/after this sole caller.
    Pinned WriterLockCoordinator never unlocks and retains its SID File. Normal
    close takes coordination; failed coordination still drops the File. Only under this native
    invariant can FWASLOCKED identify its current writer. The flag alone is sticky
    and cannot identify a generic process's current locks. No process census.
    """
    import ctypes
    import errno
    import stat

    if process_alive(process) is not True:
        raise api.APIError("Codex candidate writer process is unverified")
    budget.remaining()
    library = ctypes.CDLL("/usr/lib/libproc.dylib", use_errno=True)
    inventory = library.proc_pidinfo
    inventory.argtypes = [
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_uint64,
        ctypes.c_void_p,
        ctypes.c_int,
    ]
    inventory.restype = ctypes.c_int
    query = library.proc_pidfdinfo
    query.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_void_p, ctypes.c_int]
    query.restype = ctypes.c_int

    class Descriptor(ctypes.Structure):
        _fields_ = [("fd", ctypes.c_int32), ("kind", ctypes.c_uint32)]

    class FileInfo(ctypes.Structure):
        _fields_ = [
            ("flags", ctypes.c_uint32),
            ("status", ctypes.c_uint32),
            ("offset", ctypes.c_int64),
            ("kind", ctypes.c_int32),
            ("guard", ctypes.c_uint32),
        ]

    class VStat(ctypes.Structure):
        _fields_ = [
            ("dev", ctypes.c_uint32),
            ("mode", ctypes.c_uint16),
            ("nlink", ctypes.c_uint16),
            ("ino", ctypes.c_uint64),
            ("uid", ctypes.c_uint32),
            ("gid", ctypes.c_uint32),
            ("times", ctypes.c_int64 * 8),
            ("size", ctypes.c_int64),
            ("blocks", ctypes.c_int64),
            ("blksize", ctypes.c_int32),
            ("flags", ctypes.c_uint32),
            ("gen", ctypes.c_uint32),
            ("rdev", ctypes.c_uint32),
            ("spare", ctypes.c_int64 * 2),
        ]

    class VInfo(ctypes.Structure):
        _fields_ = [
            ("stat", VStat),
            ("kind", ctypes.c_int32),
            ("pad", ctypes.c_int32),
            ("fsid", ctypes.c_int32 * 2),
        ]

    class FDInfo(ctypes.Structure):
        _fields_ = [("file", FileInfo), ("vnode", VInfo)]

    # Public Darwin proc_info.h: PROC_PIDLISTFDS / PROC_PIDFDVNODEINFO=1,
    # PROX_FDTYPE_VNODE=1, FWASLOCKED=0x4000. Extra slot detects truncation.
    entries = (Descriptor * 4097)()
    size = inventory(process.pid, 1, 0, entries, ctypes.sizeof(entries))
    if size <= 0:
        raise OSError(ctypes.get_errno(), "Codex candidate FD inventory is unavailable")
    if size % ctypes.sizeof(Descriptor) or size >= ctypes.sizeof(entries):
        raise api.APIError("Codex candidate FD inventory exceeds the bounded check")
    for entry in entries[: size // ctypes.sizeof(Descriptor)]:
        budget.remaining()
        if entry.kind != 1 or entry.fd < 0:
            continue
        value = FDInfo()
        count = query(process.pid, entry.fd, 1, ctypes.byref(value), ctypes.sizeof(value))
        if count <= 0:
            error = ctypes.get_errno()
            if error in {errno.EBADF, errno.ENOENT}:
                continue  # An unrelated descriptor can close during observation.
            raise OSError(error, "Codex candidate FD metadata is unavailable")
        if count != ctypes.sizeof(value):
            raise api.APIError("Codex candidate FD metadata is incomplete")
        actual = value.vnode.stat
        if (
            stat.S_ISREG(actual.mode)
            and (actual.dev, actual.ino) == (info.st_dev, info.st_ino)
            and value.file.flags & 0x4000
        ):
            budget.remaining()
            if process_alive(process) is not True:
                raise api.APIError("Codex candidate writer process changed")
            return True
    budget.remaining()
    if process_alive(process) is not True:
        raise api.APIError("Codex candidate writer process changed")
    return False


def _fd_owned(info, process, budget):
    """Only one known Linux candidate PID, current SID lock; no process census."""
    if process_alive(process) is not True:
        raise api.APIError("Codex candidate writer process is unverified")
    device = (os.major(info.st_dev), os.minor(info.st_dev), info.st_ino)
    directory = _fdinfo_directory(process)
    for index, entry in enumerate(directory.iterdir()):
        budget.remaining()
        if index >= 4096:
            raise api.APIError("Codex candidate FD inventory exceeds the bounded check")
        if not entry.name.isdecimal():
            continue
        try:
            with storage._regular_file(entry) as stream:
                raw = stream.read(8193)
            if len(raw) > 8192:
                raise api.APIError("Codex candidate FD metadata is oversized")
            for line in raw.decode("ascii").splitlines():
                fields = line.split()
                if (
                    len(fields) != 9
                    or fields[0] != "lock:"
                    or fields[2:6] != ["FLOCK", "ADVISORY", "WRITE", str(process.pid)]
                    or fields[7:] != ["0", "EOF"]
                ):
                    continue
                parts = fields[6].split(":")
                if (
                    len(parts) != 3
                    or (int(parts[0], 16), int(parts[1], 16), int(parts[2])) != device
                ):
                    continue
                actual = (directory.parent / "fd" / entry.name).stat()
                if (actual.st_dev, actual.st_ino) != (info.st_dev, info.st_ino):
                    continue
                budget.remaining()
                if process_alive(process) is not True:
                    raise api.APIError("Codex candidate writer process changed")
                return True
        except FileNotFoundError:
            # Unrelated descriptors may close during this point observation.
            continue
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
                if not native.owner.agent_id or native.owner.runtime_id != "codex:" + session_id(
                    native.session_id
                ):
                    raise api.APIError("Codex native owner differs")
                alive = process_alive(native.owner.process)
                if alive is None:
                    raise api.APIError("Codex native owner lifetime is unknown")
                if alive:
                    with connection(native, budget) as client:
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
        try:
            with connection(request.session, Budget(request.timeout)) as client:
                client.queue(
                    request.session.session_id,
                    request.session.launch_directory,
                    request.message,
                    uuid.uuid4().hex,
                )
            return DeliveryResult(
                DeliveryStatus.ACCEPTED, "native queue admission acknowledged", "native"
            )
        except (api.APIError, GitHarnessError, OSError, ValueError, RuntimeError, psutil.Error):
            # Never return a fallback-eligible outcome after a possible mutation.
            return DeliveryResult(
                DeliveryStatus.UNCERTAIN,
                "Codex native admission is uncertain; do not retry",
                "native",
            )

    def launch(self, request):
        from .launch import plan

        return plan(request)

    def read_history(self, request):
        if request.session.history_context is None:
            raise HistoryConflict("Codex captured history origin is missing")
        native = request.session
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
                budget = Budget(request.timeout)
                with connection(native, budget) as client:
                    row = client.thread(native.session_id, native.launch_directory)
                    if (
                        not row.loaded
                        or not row.direct_input
                        or row.ephemeral
                        or row.parent_id is not None
                        or row.path is None
                    ):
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
        return storage.read(request, {})

    def write_history(self, request):
        return storage.materialize(request)
