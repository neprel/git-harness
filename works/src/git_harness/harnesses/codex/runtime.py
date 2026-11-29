"""Private owned-server common operations; public capabilities remain unverified."""

import os
import uuid
from contextlib import contextmanager
from pathlib import Path

import psutil

from ...activation import Budget
from ...delivery import DeliveryResult, DeliveryStatus
from ...errors import GitHarnessError
from ...history import HistoryConflict
from ...session import process_alive
from ..base import Activity, MissingHistory, ProbeResult, ReadHistoryRequest
from . import api, owned, read_context, storage
from .adapter import Adapter
from .history import session_id


@contextmanager
def connection(native, budget):
    owner = native.owner
    if (
        native.harness != "codex"
        or native.enrollment is not None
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
    """Used only by the private supervisor/verification, not the public registry."""

    def probe(self, request):
        native = request.session
        try:
            budget = Budget(request.timeout)
            if (
                native.harness != self.name
                or native.enrollment is not None
                or native.history_context is None
            ):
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
            result = storage.read(ReadHistoryRequest(native, budget.remaining()), {})
            if isinstance(result, MissingHistory):
                raise api.APIError("Codex native source version is unavailable")
            active = writer_active(result.session, budget)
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
        return storage.read(request, {})

    def write_history(self, request):
        return storage.materialize(request)
