"""Owned worker records, OS leases, startup handshake and bounded trigger stop."""

from __future__ import annotations

import hashlib
import json
import math
import os
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import threading
import time
import uuid
from collections.abc import Callable, Iterator, Mapping
from contextlib import (
    ExitStack,
    contextmanager,
    nullcontext,
    redirect_stderr,
    redirect_stdout,
    suppress,
)
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import TYPE_CHECKING

import psutil

from .errors import ExitCode, GitHarnessError

if TYPE_CHECKING:
    from .harnesses.base import Harness, ProbeResult
    from .session import NativeSession, RuntimeOwner, Target


@dataclass(frozen=True)
class ProcessIdentity:
    pid: int
    created_at: float


def process_entry(process) -> Path:
    """Associate an OS executable with its own argv/PATH without executing it."""
    executable = Path(process.exe())
    arguments = process.cmdline()
    if not arguments or not isinstance(arguments[0], str) or not arguments[0]:
        raise GitHarnessError("uncertain_owner", "process entry is unavailable", ExitCode.UNCERTAIN)
    entry = Path(arguments[0])
    cwd = Path(process.cwd())
    if not entry.is_absolute():
        if "/" in arguments[0]:
            entry = cwd / entry
        else:
            search = process.environ().get("PATH")
            if not isinstance(search, str):
                raise GitHarnessError(
                    "uncertain_owner", "process PATH is unavailable", ExitCode.UNCERTAIN
                )
            found = shutil.which(
                arguments[0],
                path=os.pathsep.join(str(cwd / part) for part in search.split(os.pathsep)),
            )
            if found is None:
                raise GitHarnessError(
                    "uncertain_owner", "process entry is unavailable", ExitCode.UNCERTAIN
                )
            entry = Path(found)
    if not executable.samefile(entry):
        raise GitHarnessError(
            "uncertain_owner", "process executable differs from its entry", ExitCode.UNCERTAIN
        )
    return executable


@dataclass(frozen=True)
class WorkerSpec:
    target: Target
    kind: str
    owner: RuntimeOwner
    configuration: Mapping
    command: tuple[str, ...]
    name: str | None = None
    definition: dict | None = None
    native: NativeSession | None = None


@dataclass(frozen=True)
class WorkerRecord:
    identifier: str
    kind: str
    pid: int
    created_at: float
    agent_id: str
    cwd: str
    command: tuple[str, ...]
    name: str | None = None

    def public(self) -> dict:
        data = asdict(self)
        del data["identifier"], data["kind"]
        data["command"] = list(self.command)
        if self.name is None:
            del data["name"]
        return data


def public_invocation(arguments: tuple[str, ...]) -> tuple[str, ...]:
    """Keep observed public arguments, removing only our private child handshake."""
    public = []
    skip = False
    for value in arguments:
        if skip:
            skip = False
        elif value == "--worker-bootstrap":
            skip = True
        elif not value.startswith("--worker-bootstrap="):
            public.append(value)
    return tuple(public)


def foreground_arguments(
    invocation: tuple[str, ...], application: tuple[str, ...]
) -> tuple[str, ...]:
    """Consume background only in the parsed application's exact argv suffix."""
    if (
        not application
        or len(invocation) <= len(application)
        or invocation[-len(application) :] != application
    ):
        raise GitHarnessError(
            "invalid_worker", "application invocation is unavailable", ExitCode.INVALID
        )
    result = list(invocation[1 : -len(application)])
    for value in application:
        if value in {"-b", "--background"}:
            continue
        if value.startswith("-") and len(value) > 2 and set(value[1:]) <= {"b", "v", "q"}:
            value = "-" + value[1:].replace("b", "")
            if value == "-":
                continue
        result.append(value)
    return tuple(result)


def _fingerprint(spec: WorkerSpec) -> str:
    configuration = {
        key: value
        for key, value in spec.configuration.items()
        if key not in {"name", "log_file", "background"}
    }
    value = {
        "target": str(spec.target.path),
        "recipient": {
            "agent_id": spec.owner.agent_id,
            "process": asdict(spec.owner.process),
            "harness": spec.native.harness if spec.native else None,
            "session_id": spec.native.session_id if spec.native else None,
            "endpoints": _recipient_endpoints(spec.native),
        },
        "kind": spec.kind,
        "configuration": configuration,
    }
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _proof_path(target: Target, identifier: str) -> Path:
    return target.runtime_directory / "workers" / f"{identifier}.json"


def _worker_state(target: Target, record: WorkerRecord) -> dict:
    """Read one ordinary PID record, or an existing pre-consolidation pair."""
    data = _load(_record_path(target, record))
    if "runtime" in data:
        state = data["runtime"]
        if not isinstance(state, dict):
            raise ValueError("worker runtime is invalid")
        return state
    return _load(_proof_path(target, record.identifier))


def _resource_owner(value):
    """Legacy/new worker recipient process only; ignore old activation metadata."""
    from .session import RuntimeOwner

    process = ProcessIdentity(**value["process"])
    agent = value["agent_id"]
    if (
        not isinstance(agent, str)
        or not agent
        or type(process.pid) is not int
        or process.pid <= 0
        or type(process.created_at) not in {int, float}
        or not math.isfinite(process.created_at)
        or process.created_at <= 0
    ):
        raise ValueError("worker Native process association is invalid")
    return RuntimeOwner(agent, process)


def _record_path(target: Target, record: WorkerRecord) -> Path:
    return target.path.parent / record.kind / f"{record.identifier}.pid"


def _lease_path(target, kind, fingerprint, *, create=False):
    folder = target.path.parent / kind
    path = folder / f".worker-{fingerprint}.lock"
    legacy = target.runtime_directory / f"worker-{fingerprint}.lock"
    if not create:
        return path if path.exists() else legacy
    if folder.is_symlink():
        raise ValueError("worker tracking directory is an unsafe alias")
    folder.mkdir(mode=0o700, exist_ok=True)
    if legacy.exists() or legacy.is_symlink():
        info = legacy.lstat()
        if (
            not stat.S_ISREG(info.st_mode)
            or info.st_size != 0
            or os.name != "nt"
            and (info.st_uid != os.getuid() or info.st_mode & 0o077)
        ):
            raise ValueError("legacy worker lock is not an empty private regular file")
        with suppress(FileExistsError):
            os.link(legacy, path, follow_symlinks=False)
        if not legacy.samefile(path):
            raise ValueError("worker lock has different kernel identities")
    return path


@contextmanager
def _lease(path: Path) -> Iterator[None]:
    """Nonblocking equivalence lock, automatically released on worker death."""
    descriptor = os.open(
        path, os.O_RDWR | os.O_CREAT | os.O_NONBLOCK | getattr(os, "O_NOFOLLOW", 0), 0o600
    )
    info = os.fstat(descriptor)
    if (
        not stat.S_ISREG(info.st_mode)
        or info.st_size != 0
        or os.name != "nt"
        and (info.st_uid != os.getuid() or info.st_mode & 0o077)
    ):
        os.close(descriptor)
        raise ValueError("worker lock is not an empty private regular file")
    try:
        if os.name == "nt":
            import msvcrt

            msvcrt.locking(descriptor, msvcrt.LK_NBLCK, 1)
        else:
            import fcntl

            fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield
    finally:
        os.close(descriptor)


def _load(path: Path) -> dict:
    from .session import _read_json

    return _read_json(path)


def _unique_identifier(target: Target, kind: str) -> str:
    for _ in range(100):
        identifier = uuid.uuid4().hex
        if (
            not (target.path.parent / kind / f"{identifier}.pid").exists()
            and not _proof_path(target, identifier).exists()
        ):
            return identifier
    raise GitHarnessError("worker_id_collision", "could not allocate a distinct worker ID")


def _recipient_endpoints(native):
    return (
        {
            key: value
            for key, value in native.endpoints.items()
            if key in {"socket", "url", "api_address"}
        }
        if native is not None
        else {}
    )


def worker_is_current(spec: WorkerSpec) -> bool:
    """Match the captured Native recipient; logical ID alone cannot route a worker."""
    from .session import process_alive, read_registration

    native = spec.native
    if native is None or native.owner is None:
        return False
    try:
        data = read_registration(spec.target)
        record = data.get(native.harness, {})
        return (
            data["agent_id"] == spec.owner.agent_id
            and data["harness"] == native.harness
            and record.get("session_id") == native.session_id
            and all(record.get(key) == value for key, value in _recipient_endpoints(native).items())
            and native.owner.process == spec.owner.process
            and process_alive(spec.owner.process) is not False
        )
    except (OSError, GitHarnessError):
        return False


class WorkerSession:
    """Bounded availability and delivery policy shared by trigger event loops."""

    def __init__(
        self,
        spec: WorkerSpec,
        adapters: Mapping[str, Harness],
        timeout: float,
        unavailable_timeout: float | None,
        *,
        clock: Callable[[], float] = time.monotonic,
    ):
        self.spec, self.adapters = spec, adapters
        self.timeout, self.unavailable_timeout = timeout, unavailable_timeout
        self.clock = clock
        self.offline_since = None
        self._environment = dict(os.environ)
        self._source = None
        self._owner_ended = False

    def check_owner(self) -> None:
        """Cheap ownership only; do not advance availability or trigger schedules."""
        self._current()

    def _current(self) -> None:
        if not worker_is_current(self.spec):
            from .session import process_alive

            self._owner_ended = process_alive(self.spec.owner.process) is False
            raise GitHarnessError(
                "owner_changed",
                "trigger registration was removed or its owner changed",
                ExitCode.CONFLICT,
                user_message="The agent changed. Restart this worker for the current session.",
            )

    def observe(self, available: bool | None) -> None:
        now = self.clock()
        if available is False:
            if self.offline_since is None:
                self.offline_since = now
            if (
                self.unavailable_timeout is not None
                and now - self.offline_since >= self.unavailable_timeout
            ):
                raise GitHarnessError(
                    "session_unavailable",
                    "trigger session remained confirmed unavailable",
                    ExitCode.UNAVAILABLE,
                )
        else:
            # Unknown breaks continuous confirmed unavailability; it is not offline.
            self.offline_since = None

    def check(self) -> ProbeResult:
        from .harnesses.base import Activity, ProbeRequest, ProbeResult, Unsupported
        from .session import (
            current_session,
            read_registration,
            same_native_recipient,
            same_registration,
        )

        self._current()
        data = read_registration(self.spec.target)
        adapter = self.adapters.get(data["harness"])
        if adapter is None:
            raise GitHarnessError(
                "unsupported", "trigger harness is unsupported", ExitCode.UNSUPPORTED
            )
        try:
            original = current_session(self.spec.target, self.adapters, self.timeout, data=data)
            if not same_native_recipient(original, self.spec.native):
                raise GitHarnessError("owner_changed", "trigger Native process changed")
            state = adapter.probe(
                ProbeRequest(original, self.timeout, registration_path=self.spec.target.path)
            )
        except (OSError, subprocess.SubprocessError, GitHarnessError):
            state = ProbeResult(None, Activity.UNKNOWN, "availability check failed")
        self._current()
        if isinstance(state, Unsupported):
            raise GitHarnessError(
                "unsupported", "trigger availability probe is unsupported", ExitCode.UNSUPPORTED
            )
        # Keep the first verified source and environment; never adopt a successor.
        if (
            self._source is None
            and state.available is True
            and same_registration(read_registration(self.spec.target), data)
        ):
            self._source = (original, data)
        self.observe(state.available)
        return state

    def finish(self) -> None:
        """After own lease closes, checkpoint only a positively ended original owner."""
        from .defaults import Environment
        from .history import HistoryStore, SourceIdentity, SyncRequest, synchronize
        from .session import process_alive, read_registration, same_registration

        error = sys.exception()
        while error is not None:
            if isinstance(error, _WorkerTerminated):
                # Explicit stop's caller owns finalization, even if cleanup failed.
                self._source = None
                return
            error = error.__context__
        if not self._owner_ended or self._source is None:
            return
        original, data = self._source
        self._source = None
        try:
            if (
                process_alive(self.spec.owner.process) is not False
                or not self.spec.target.path.exists()
                or not same_registration(read_registration(self.spec.target), data)
                or original.owner.process != self.spec.owner.process
            ):
                return
            synchronize(
                HistoryStore(self.spec.target, Environment.from_environ(self._environment)),
                self.adapters,
                self._environment,
                SyncRequest(
                    self.timeout,
                    enable=False,
                    expected_source=SourceIdentity(original.harness, original.session_id),
                ),
            )
        except (OSError, GitHarnessError):
            print("git-harness: original worker history checkpoint failed", file=sys.stderr)

    def send(self, message: str):
        from .delivery import DeliveryResult, DeliveryStatus, deliver
        from .harnesses.base import Activity

        state = self.check()
        if state.available is not True or (state.status != Activity.IDLE and not state.safe_queue):
            return DeliveryResult(DeliveryStatus.DEFERRED, "session cannot safely accept input")
        result = deliver(
            self.spec.target,
            message,
            self.adapters,
            self.timeout,
            expected_owner=self.spec.owner,
            expected_session=self.spec.native,
        )
        if result.status == DeliveryStatus.ACCEPTED:
            return result
        self._current()
        if result.status == DeliveryStatus.UNCERTAIN:
            raise GitHarnessError(
                "delivery_uncertain",
                "trigger delivery is uncertain; no automatic retry",
                ExitCode.UNCERTAIN,
                user_message="Message status unknown.",
            )
        if result.status == DeliveryStatus.UNSUPPORTED:
            raise GitHarnessError(
                "unsupported", "trigger delivery is unsupported", ExitCode.UNSUPPORTED
            )
        if result.status == DeliveryStatus.UNAVAILABLE:
            self.observe(False)
        return result


def read_workers(target: Target, kind: str) -> list[dict]:
    """Inspect without creating files, locks or directories."""
    reports = []
    try:
        paths = sorted((target.path.parent / kind).iterdir())
    except FileNotFoundError:
        return []
    except OSError:
        return [{"id": None, "status": "unknown"}]
    for path in paths:
        if path.suffix != ".pid":
            continue
        identifier = path.stem
        try:
            if (
                uuid.UUID(hex=identifier).hex != identifier
                or uuid.UUID(hex=identifier).version != 4
            ):
                raise ValueError
            if path.is_symlink():
                raise ValueError
            data = _load(path)
            if (
                type(data["pid"]) is not int
                or data["pid"] <= 0
                or type(data["created_at"]) not in (float, int)
                or not math.isfinite(data["created_at"])
                or data["created_at"] <= 0
                or not isinstance(data["agent_id"], str)
                or not data["agent_id"]
                or not isinstance(data["cwd"], str)
                or not Path(data["cwd"]).is_absolute()
                or not isinstance(data["command"], list)
                or not data["command"]
                or any(not isinstance(v, str) or not v or "\0" in v for v in data["command"])
                or ("name" in data and (not isinstance(data["name"], str) or not data["name"]))
            ):
                raise ValueError
            record = WorkerRecord(
                identifier,
                kind,
                data["pid"],
                data["created_at"],
                data["agent_id"],
                data["cwd"],
                tuple(data["command"]),
                data.get("name"),
            )
            reports.append(
                {"id": identifier, **record.public(), "status": worker_status(target, record)}
            )
        except (ValueError, KeyError, TypeError, OSError, GitHarnessError):
            reports.append({"id": identifier, "status": "unknown"})
    return reports


def worker_status(target: Target, record: WorkerRecord) -> str:
    from .session import local_boot, valid_boot_proof

    try:
        proof = _worker_state(target, record)
        if not valid_boot_proof(proof["boot"]):
            return "unknown"
        if proof["boot"] != local_boot():
            return "stale"
        if proof.get("state") not in {"running", "closed"}:
            return "unknown"
        process = psutil.Process(record.pid)
        if process.create_time() != record.created_at or process.status() in {
            psutil.STATUS_ZOMBIE,
            psutil.STATUS_DEAD,
        }:
            return "stale"
        if proof["owner"]["process"]["pid"] == record.pid:
            return "unknown"
        arguments = process.cmdline()
        empty = not arguments
        if empty or arguments != proof["argv"]:
            if not empty:
                return "unknown"
            # Linux exit_mm can empty cmdline before status becomes zombie.
            # Empty argv alone never authorizes a signal or proves inactivity.
            if not process.is_running() or process.status() in {
                psutil.STATUS_ZOMBIE,
                psutil.STATUS_DEAD,
            }:
                return "stale"
        fingerprint = proof["fingerprint"]
        if (
            not isinstance(fingerprint, str)
            or len(fingerprint) != 64
            or any(c not in "0123456789abcdef" for c in fingerprint)
        ):
            return "unknown"
        if proof["state"] == "closed":
            # Closed is a publication state, not positive process exit.
            return "unknown" if empty else "running"
        path = _lease_path(target, record.kind, fingerprint)
        # Read-only inspection: do not create a missing lock.
        if not path.is_file():
            return "unknown"
        descriptor = os.open(path, os.O_RDWR)
        try:
            try:
                if os.name == "nt":
                    import msvcrt

                    msvcrt.locking(descriptor, msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl

                    fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return "unknown"
            except BlockingIOError:
                return "unknown" if empty else "running"
            except PermissionError:
                return "running" if os.name == "nt" and not empty else "unknown"
        finally:
            os.close(descriptor)
    except psutil.NoSuchProcess:
        return "stale"
    except (OSError, psutil.Error, KeyError, TypeError, ValueError, GitHarnessError):
        return "unknown"


def _remove(target: Target, record: WorkerRecord) -> None:
    _record_path(target, record).unlink(missing_ok=True)
    _proof_path(target, record.identifier).unlink(missing_ok=True)


def _record(report: dict, kind: str) -> WorkerRecord:
    return WorkerRecord(
        report["id"],
        kind,
        report["pid"],
        report["created_at"],
        report["agent_id"],
        report["cwd"],
        tuple(report["command"]),
        report.get("name"),
    )


def _exclusive_json(path: Path, data: dict) -> None:
    descriptor, temporary = tempfile.mkstemp(prefix=".worker-", dir=path.parent)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            json.dump(data, stream, ensure_ascii=False)
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


class _WorkerTerminated(SystemExit):
    """Distinguish explicit SIGTERM from normal owner-ended trigger completion."""


def _terminate_worker(signum, frame):
    raise _WorkerTerminated(0)


@contextmanager
def worker(
    spec: WorkerSpec,
    initialize: Callable[[], None],
    timeout: float = 15,
    bootstrap: Path | None = None,
    *,
    adapters: Mapping[str, Harness] | None = None,
) -> Iterator[tuple[WorkerRecord, bool]]:
    """Acquire and initialize before publishing; duplicate=True means do not run.

    Caller owns its event loop and Ctrl+C/resource cleanup. A busy stop lock must
    not prevent process exit: close releases the lease and leaves stale metadata
    for stop to reconcile instead of waiting on a lock held by its waiter.
    """
    from .session import (
        atomic_json,
        local_boot,
        mutation_lock,
        process_alive,
        read_registration,
        same_registration,
    )

    if spec.kind not in {"watchers", "timers"}:
        raise GitHarnessError(
            "invalid_worker", "worker kind must be watchers or timers", ExitCode.INVALID
        )
    if (
        not spec.command
        or any(not isinstance(v, str) or not v or "\0" in v for v in spec.command)
        or (
            spec.name is not None
            and (not isinstance(spec.name, str) or not spec.name.strip() or "\0" in spec.name)
        )
    ):
        raise GitHarnessError(
            "invalid_worker", "worker command must be a public argument array", ExitCode.INVALID
        )
    fingerprint = _fingerprint(spec)
    if bootstrap is not None:
        request = _load(bootstrap)
        if request.get("status") != "starting" or request.get("fingerprint") != fingerprint:
            raise GitHarnessError(
                "owner_changed", "worker bootstrap no longer matches its runtime", ExitCode.CONFLICT
            )
    lease = None
    record = None
    duplicate = False
    published = False
    previous_term = None
    try:
        with mutation_lock(spec.target, timeout):
            data = read_registration(spec.target)
            owner = spec.owner
            if not worker_is_current(spec) or process_alive(spec.owner.process) is not True:
                raise GitHarnessError(
                    "owner_changed", "worker runtime ownership is unverified", ExitCode.CONFLICT
                )
            if os.getpid() == owner.process.pid:
                raise GitHarnessError(
                    "invalid_worker", "the harness process cannot register as a trigger"
                )
            if spec.definition is not None:
                from .triggers import require_definition

                require_definition(spec.target, spec.kind, spec.definition)
            for report in read_workers(spec.target, spec.kind):
                if report["status"] == "stale":
                    _remove(spec.target, _record(report, spec.kind))
            lease = _lease(_lease_path(spec.target, spec.kind, fingerprint, create=True))
            try:
                lease.__enter__()
            except (BlockingIOError, PermissionError):
                lease = None
                for report in read_workers(spec.target, spec.kind):
                    if report["status"] == "running":
                        proof = _worker_state(spec.target, _record(report, spec.kind))
                        if proof["fingerprint"] == fingerprint:
                            record = _record(report, spec.kind)
                            duplicate = True
                            break
                if record is None:
                    raise GitHarnessError(
                        "worker_busy", "equivalent worker is initializing", ExitCode.UNCERTAIN
                    ) from None
            if not duplicate:
                if (
                    threading.current_thread() is threading.main_thread()
                    and signal.getsignal(signal.SIGTERM) == signal.SIG_DFL
                ):
                    previous_term = signal.getsignal(signal.SIGTERM)
                    signal.signal(signal.SIGTERM, _terminate_worker)
                initialize()
                current = read_registration(spec.target)
                if (
                    not same_registration(current, data)
                    or not worker_is_current(spec)
                    or process_alive(spec.owner.process) is not True
                ):
                    raise GitHarnessError(
                        "owner_changed",
                        "ownership changed during worker initialization",
                        ExitCode.CONFLICT,
                    )
                if spec.definition is not None:
                    require_definition(spec.target, spec.kind, spec.definition)
                process = psutil.Process()
                record = WorkerRecord(
                    _unique_identifier(spec.target, spec.kind),
                    spec.kind,
                    process.pid,
                    process.create_time(),
                    owner.agent_id,
                    process.cwd(),
                    public_invocation(spec.command),
                    spec.name,
                )
                folder = spec.target.path.parent / spec.kind
                folder.mkdir(mode=0o700, exist_ok=True)
                ignore = folder / ".gitignore"
                existing = ignore.read_text() if ignore.exists() else ""
                missing = [
                    rule
                    for rule in ("*.pid", ".worker-*.lock")
                    if rule not in existing.splitlines() and "*" not in existing.splitlines()
                ]
                if missing:
                    descriptor = os.open(ignore, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
                    with os.fdopen(descriptor, "w") as stream:
                        stream.write(
                            ("\n" if existing and not existing.endswith("\n") else "")
                            + "\n".join(missing)
                            + "\n"
                        )
                _exclusive_json(
                    _record_path(spec.target, record),
                    {
                        **record.public(),
                        "runtime": {
                            "boot": local_boot(),
                            "state": "running",
                            "argv": process.cmdline(),
                            "fingerprint": fingerprint,
                            "owner": {
                                "agent_id": owner.agent_id,
                                "process": asdict(owner.process),
                            },
                            "recipient": {
                                "harness": spec.native.harness,
                                "session_id": spec.native.session_id,
                                "endpoints": _recipient_endpoints(spec.native),
                            },
                            **(
                                {"definition": spec.definition}
                                if spec.definition is not None
                                else {}
                            ),
                        },
                    },
                )
                published = True
            if spec.definition is not None and duplicate:
                # The existing equivalence lease can have selected a transient
                # worker. Associate only that exact verified record, not a name.
                path = _record_path(spec.target, record)
                stored = _load(path)
                state = stored.get("runtime")
                if state is None:
                    raise GitHarnessError(
                        "uncertain_worker",
                        "saved worker record has no local state",
                        ExitCode.UNCERTAIN,
                    )
                from .triggers import same_association

                if state.get("definition") is not None and not same_association(
                    spec.kind, state["definition"], spec.definition
                ):
                    raise GitHarnessError(
                        "trigger_conflict",
                        "worker already belongs to another saved definition",
                        ExitCode.CONFLICT,
                    )
                require_definition(spec.target, spec.kind, spec.definition)
                atomic_json(path, {**stored, "runtime": {**state, "definition": spec.definition}})
            if bootstrap is not None:
                atomic_json(
                    bootstrap,
                    {
                        "status": "ready",
                        "record": record.public(),
                        "id": record.identifier,
                        "duplicate": duplicate,
                    },
                )
        yield record, duplicate
    finally:
        try:
            if published:
                # Closed publication is best effort; termination can interrupt it.
                with suppress(OSError, GitHarnessError):
                    record_path = _record_path(spec.target, record)
                    data = _load(record_path)
                    data["runtime"]["state"] = "closed"
                    atomic_json(record_path, data)
        finally:
            try:
                if lease is not None:
                    lease.__exit__(None, None, None)
            finally:
                if previous_term is not None:
                    signal.signal(signal.SIGTERM, previous_term)
        # Only an external waiter can positively observe this process returning.
        # Preserve its closed proof for the parent reaper or guarded stop/GC.


def select_workers(reports: list[dict], selector: str | None) -> list[dict]:
    if selector is None:
        return reports
    if any(report.get("status") == "unknown" for report in reports):
        raise GitHarnessError(
            "uncertain_worker", "worker selector cannot be verified", ExitCode.UNCERTAIN
        )
    identifiers = [r for r in reports if isinstance(r["id"], str) and r["id"].startswith(selector)]
    names = [r for r in reports if r.get("name") == selector]
    if len(identifiers) > 1 or (
        identifiers and names and {r["id"] for r in identifiers} != {r["id"] for r in names}
    ):
        raise GitHarnessError(
            "ambiguous_worker", "selector matches conflicting IDs or names", ExitCode.CONFLICT
        )
    return identifiers or names


def stop_workers(
    target: Target,
    timeout: float,
    *,
    watcher: str | None = None,
    timer: str | None = None,
    agent_id: str | None = None,
    session_id: str | None = None,
    expected_owner: RuntimeOwner | None = None,
    adapters: Mapping[str, Harness] | None = None,
) -> list[str]:
    complete = _prepare_worker_stop(
        target,
        timeout,
        watcher=watcher,
        timer=timer,
        agent_id=agent_id,
        session_id=session_id,
        expected_owner=expected_owner,
        adapters=adapters,
    )
    return complete()


def stop_captured_workers(target, captured, timeout):
    """Close only resources this parent actually created, even after selection changes."""
    return _prepare_worker_stop(target, timeout, _captured=tuple(captured))()


def _prepare_worker_stop(
    target: Target,
    timeout: float,
    *,
    watcher: str | None = None,
    timer: str | None = None,
    agent_id: str | None = None,
    session_id: str | None = None,
    expected_owner: RuntimeOwner | None = None,
    adapters: Mapping[str, Harness] | None = None,
    _locked: bool = False,
    _captured: tuple[tuple[WorkerRecord, dict], ...] | None = None,
) -> Callable[[], list[str]]:
    from .diagnostics import warn, warn_exception
    from .runtime import conflict
    from .session import mutation_lock, read_registration, same_registration

    stopped = []
    failures = []

    def refused(reason, kind, report, state="unknown", error=None):
        failures.append(report["id"])
        pid, birth = report.get("pid"), report.get("created_at")
        pid = pid if type(pid) is int and pid > 0 else "unknown"
        birth = (
            birth
            if type(birth) in {int, float} and math.isfinite(birth) and birth > 0
            else "unknown"
        )
        error_class = type(error).__name__ if error is not None else "none"
        if error_class not in {
            "none",
            "AccessDenied",
            "TimeoutExpired",
            "GitHarnessError",
            "HistoryConflict",
            "KeyError",
            "OSError",
            "FileNotFoundError",
            "PermissionError",
            "TimeoutError",
        }:
            error_class = "unknown"
        errno = (
            error.errno if isinstance(error, OSError) and type(error.errno) is int else "unknown"
        )
        warn(
            f"git-harness: worker stop refused (launcher_pid={os.getpid()}, kind={kind}, "
            f"reason={reason}, worker_pid={pid}, worker_birth={birth}, state={state}, "
            f"exception_class={error_class}, exception_errno={errno})"
        )
        if error is not None:
            warn_exception("git-harness: worker stop exception", error)

    deadline = time.monotonic() + timeout
    pending = []
    with nullcontext() if _locked else mutation_lock(target, timeout):
        data = read_registration(target) if _captured is None else {}
        if (
            (agent_id is not None and agent_id != data["agent_id"])
            or (session_id is not None and session_id != data[data["harness"]].get("session_id"))
            or (expected_owner is not None and expected_owner.agent_id != data["agent_id"])
        ):
            raise conflict("expected Native selection no longer matches target")

        def callback_proof():
            if _captured is not None:
                return {}
            latest = read_registration(target)
            if not same_registration(latest, data):
                raise conflict("selected conversation changed during worker stop")
            return latest

        callback_proof()
        selection = []
        if _captured is not None:
            from .session import process_alive

            for record, proof in _captured:
                try:
                    if not _same_worker_record(target, record, proof):
                        raise conflict("captured worker record changed before cleanup")
                except FileNotFoundError:
                    if process_alive(ProcessIdentity(record.pid, record.created_at)) is False:
                        stopped.append(record.identifier)
                        continue
                    raise conflict("captured worker record missing before confirmed exit") from None
                selection.append(
                    (
                        record.kind,
                        {
                            **record.public(),
                            "id": record.identifier,
                            "status": worker_status(target, record),
                        },
                    )
                )
        else:
            for kind, selector in (("watchers", watcher), ("timers", timer)):
                if (watcher is not None or timer is not None) and selector is None:
                    continue
                selection.extend(
                    (kind, report)
                    for report in select_workers(read_workers(target, kind), selector)
                )
        for kind, report in selection:
            if report["status"] == "unknown":
                refused("inspection_unknown", kind, report)
                continue
            record = _record(report, kind)
            if (agent_id is not None and record.agent_id != agent_id) or (
                expected_owner is not None and record.agent_id != expected_owner.agent_id
            ):
                continue
            try:
                proof = _worker_state(target, record)
                if expected_owner is not None:
                    actual_owner = _resource_owner(proof["owner"])
                    if (
                        actual_owner.agent_id != expected_owner.agent_id
                        or actual_owner.process != expected_owner.process
                    ):
                        continue
                status = worker_status(target, record)
                if status == "unknown":
                    refused("status_unknown", kind, report)
                    continue
                if status == "stale":
                    _remove(target, record)
                    stopped.append(record.identifier)
                    continue
                if record.pid == _resource_owner(proof["owner"]).process.pid:
                    refused("owner_pid", kind, report, status)
                    continue
                process = psutil.Process(record.pid)
                if process.create_time() != record.created_at:
                    refused("create_time_mismatch", kind, report, status)
                    continue
                arguments = process.cmdline()
                if not arguments or arguments != proof["argv"]:
                    current_status = worker_status(target, record)
                    if not arguments and current_status == "stale":
                        _remove(target, record)
                        stopped.append(record.identifier)
                    else:
                        refused(
                            "cmdline_empty" if not arguments else "cmdline_mismatch",
                            kind,
                            report,
                            current_status,
                        )
                    continue
                if time.monotonic() >= deadline:
                    refused("deadline_expired", kind, report, status)
                    continue
                callback_proof()
                if not _same_worker_record(target, record, proof):
                    refused("inspection_unknown", kind, report)
                    continue
                proof = _worker_state(target, record)
                if proof.get("state") != "closed":
                    process.terminate()  # psutil rechecks PID reuse before signaling.
                pending.append((kind, report, record, proof, process))
            except psutil.NoSuchProcess:
                _remove(target, record)
                stopped.append(record.identifier)
            except (
                psutil.Error,
                OSError,
                GitHarnessError,
                KeyError,
                TypeError,
                ValueError,
            ) as error:
                refused("process_exception", kind, report, "unknown", error)

    def complete():
        """Invoke once, outside every target mutation lock."""
        # A worker's original-owner checkpoint may need the target lock before exit.
        for kind, report, record, proof, process in pending:
            try:
                process.wait(timeout=max(0, deadline - time.monotonic()))
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise psutil.TimeoutExpired(0, pid=record.pid)
                with mutation_lock(target, remaining):
                    latest = callback_proof()
                    definition = proof.get("definition")
                    if (
                        _captured is None
                        and definition is not None
                        and (
                            latest.get("triggers", {}).get(kind, {}).get(definition["name"])
                            != data.get("triggers", {}).get(kind, {}).get(definition["name"])
                        )
                    ):
                        raise conflict("saved definition changed during cleanup")
                    path = _record_path(target, record)
                    if path.exists() or path.is_symlink():
                        if not _same_worker_record(target, record, proof):
                            raise conflict("worker record changed during cleanup")
                        _remove(target, record)
                    stopped.append(record.identifier)
            except (
                psutil.Error,
                OSError,
                GitHarnessError,
                KeyError,
                TypeError,
                ValueError,
            ) as error:
                refused("process_exception", kind, report, "running", error)
        if not failures and _captured is None:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise GitHarnessError(
                    "worker_stop_failed", "worker cleanup exceeded its time budget"
                )
            with mutation_lock(target, remaining):
                callback_proof()
                for kind, selector in (("watchers", watcher), ("timers", timer)):
                    if (watcher is not None or timer is not None) and selector is None:
                        continue
                    for report in select_workers(read_workers(target, kind), selector):
                        if report["status"] == "unknown":
                            refused("inspection_unknown", kind, report)
                            continue
                        record = _record(report, kind)
                        if agent_id is not None and record.agent_id != agent_id:
                            continue
                        try:
                            if expected_owner is not None and _resource_owner(
                                _worker_state(target, record)["owner"]
                            ) != _resource_owner(
                                {
                                    "agent_id": expected_owner.agent_id,
                                    "process": asdict(expected_owner.process),
                                }
                            ):
                                continue
                        except (OSError, GitHarnessError, KeyError, TypeError, ValueError):
                            refused("inspection_unknown", kind, report)
                            continue
                        refused(
                            "process_exception",
                            kind,
                            report,
                            "unknown",
                            conflict("worker set changed during cleanup"),
                        )
        if failures:
            raise GitHarnessError(
                "worker_stop_failed",
                "some workers could not be verified or stopped; records preserved",
            )
        return stopped

    return complete


def _same_worker_record(target, record, proof):
    path = _record_path(target, record)
    if path.is_symlink():
        return False
    data = _load(path)
    state = _worker_state(target, record)
    allowed = {"closed"} if proof.get("state") == "closed" else {"running", "closed"}
    return (
        {key: value for key, value in data.items() if key != "runtime"} == record.public()
        and state.get("state") in allowed
        and {**state, "state": proof.get("state")} == proof
    )


def _reap_background(process, target, record, proof):
    from .session import mutation_lock

    try:
        process.wait()
        with mutation_lock(target, 0):
            if _same_worker_record(target, record, proof):
                _remove(target, record)
    except (OSError, GitHarnessError, KeyError, TypeError, ValueError):
        pass  # Another cleanup or an uncertain/replaced record is never adopted.


def start_background(
    spec: WorkerSpec,
    child_arguments: tuple[str, ...],
    timeout: float,
    *,
    log_file: Path | None = None,
    cwd: Path | None = None,
    created: list[tuple[WorkerRecord, dict]] | None = None,
) -> dict:
    """Launch supplied Python worker arguments, never a saved PID command.

    Children pass --worker-bootstrap to worker(). The parent verifies a published
    live lease before returning success, including duplicate-equivalent workers.
    """
    from .session import atomic_json

    # Python flags and literal values can also equal -b. The parsed worker
    # command rejects background + bootstrap before it can detach recursively.
    if not child_arguments:
        raise GitHarnessError("invalid_worker", "child invocation is required", ExitCode.INVALID)
    with tempfile.TemporaryDirectory(prefix="git-harness-worker-") as temporary:
        ready = Path(temporary) / "ready.json"
        atomic_json(ready, {"status": "starting", "fingerprint": _fingerprint(spec)})
        output_context = (
            os.fdopen(os.open(log_file, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600), "ab")
            if log_file
            else nullcontext(subprocess.DEVNULL)
        )
        with output_context as output:
            process = subprocess.Popen(
                [sys.executable, *child_arguments, "--worker-bootstrap", str(ready)],
                stdin=subprocess.DEVNULL,
                stdout=output,
                stderr=output,
                cwd=cwd or spec.target.launch_directory,
                start_new_session=True,
            )
            try:
                deadline = time.monotonic() + timeout
                while True:
                    report = _load(ready)
                    if report.get("status") == "ready":
                        matching = [
                            r
                            for r in read_workers(spec.target, spec.kind)
                            if r["id"] == report.get("id") and r["status"] == "running"
                        ]
                        if (
                            not matching
                            or not worker_is_current(spec)
                            or matching[0]["agent_id"] != spec.owner.agent_id
                            or report.get("record") != _record(matching[0], spec.kind).public()
                            or (not report.get("duplicate") and matching[0]["pid"] != process.pid)
                            or _worker_state(spec.target, _record(matching[0], spec.kind))[
                                "fingerprint"
                            ]
                            != _fingerprint(spec)
                        ):
                            raise GitHarnessError(
                                "worker_start_failed", "published worker could not be verified"
                            )
                        if report.get("duplicate"):
                            process.wait(timeout=1)
                        else:
                            # A managed parent can outlive its worker while a
                            # separate helper waits for that worker to disappear.
                            record = _record(matching[0], spec.kind)
                            proof = _worker_state(spec.target, record)
                            if created is not None:
                                created.append((record, proof))
                            threading.Thread(
                                target=_reap_background,
                                args=(
                                    process,
                                    spec.target,
                                    record,
                                    proof,
                                ),
                                daemon=True,
                            ).start()
                        return report
                    if time.monotonic() >= deadline:
                        break
                    status = process.poll()
                    if status is not None:
                        raise GitHarnessError(
                            "worker_start_failed",
                            "worker exited before initialization",
                            ExitCode(status) if status in range(1, 7) else ExitCode.FAILURE,
                        )
                    time.sleep(min(0.01, max(0, deadline - time.monotonic())))
                raise GitHarnessError(
                    "worker_start_timeout",
                    "worker did not initialize within timeout",
                    ExitCode.UNCERTAIN,
                )
            except BaseException:
                if process.poll() is None:
                    process.terminate()
                    try:
                        process.wait(timeout=1)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        process.wait(timeout=1)
                raise


class _Tee:
    def __init__(self, terminal, log):
        self.terminal = terminal
        self.log = log

    def write(self, text: str) -> int:
        self.terminal.write(text)
        self.log.write(text)
        return len(text)

    def flush(self) -> None:
        self.terminal.flush()
        self.log.flush()


def run_foreground(
    spec: WorkerSpec,
    initialize: Callable[[], None],
    run: Callable[[WorkerRecord], None],
    *,
    timeout: float = 15,
    log_file: Path | None = None,
    bootstrap: Path | None = None,
    quiet: bool = False,
    verbose: bool = False,
    adapters: Mapping[str, Harness] | None = None,
) -> WorkerRecord:
    """Run one initialized worker; Ctrl+C and caller exceptions release its lease.

    The owning watcher/timer loop emits events and owns resource cleanup. Names,
    IDs, sends and errors can be printed normally; verbose adds process details.
    A selected log appends to the same terminal output. No file is created when logging is omitted.
    """
    with ExitStack() as stack:
        if log_file is not None:
            descriptor = os.open(log_file, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
            log = stack.enter_context(os.fdopen(descriptor, "a", encoding="utf-8"))
            stack.enter_context(redirect_stdout(_Tee(sys.stdout, log)))
            stack.enter_context(redirect_stderr(_Tee(sys.stderr, log)))
        try:
            with worker(spec, initialize, timeout, bootstrap, adapters=adapters) as (
                record,
                duplicate,
            ):
                if not quiet:
                    from .presentation import worker_message

                    print(
                        worker_message(
                            spec.kind, record.name, record.identifier, existing=duplicate
                        ),
                        flush=True,
                    )
                    if verbose:
                        print(f"worker {record.identifier} PID {record.pid}", flush=True)
                if not duplicate:
                    with suppress(KeyboardInterrupt):
                        run(record)
                return record
        except (GitHarnessError, OSError) as error:
            # The CLI prints after this redirection context has closed. Retain one
            # matching error in the explicit log, without duplicating terminal output.
            if log_file is not None:
                text = (
                    f"{error.code}: {error}"
                    if isinstance(error, GitHarnessError)
                    else "operation_failed: operating system operation failed"
                )
                log.write(text + "\n")
                log.flush()
            raise


def migrate_legacy_workers(target):
    """Consolidate only known old resource proof into its actual PID record."""
    from .session import atomic_json, valid_boot_proof

    old_folder = target.runtime_directory / "workers"
    old_records = {path.name: path for path in old_folder.iterdir()} if old_folder.exists() else {}
    matched = set()
    linked = set()
    for kind in ("watchers", "timers"):
        for report in read_workers(target, kind):
            if not report.get("id") or report.get("pid") is None:
                continue  # An unrelated unknown public file is never modified.
            record = _record(report, kind)
            path = _record_path(target, record)
            before = _load(path)
            legacy = old_records.get(record.identifier + ".json")
            if "runtime" in before:
                proof = before["runtime"]
            elif legacy is not None:
                if legacy.is_symlink() or not legacy.is_file():
                    raise ValueError("legacy worker record is an unsafe alias")
                proof = _load(legacy)
            else:
                continue
            if (
                not isinstance(proof, dict)
                or set(proof) - {
                    "boot", "state", "argv", "fingerprint", "owner", "recipient", "definition"
                }
                or not valid_boot_proof(proof.get("boot"))
                or proof.get("state") not in {"running", "closed"}
                or not isinstance(proof.get("argv"), list)
                or not proof["argv"]
                or any(not isinstance(arg, str) or not arg for arg in proof["argv"])
            ):
                raise ValueError("legacy worker resource data is invalid")
            if "definition" in proof:
                from .triggers import validate_definition
                from .validation import nonempty

                definition = proof["definition"]
                if not isinstance(definition, dict) or set(definition) != {"name", "configuration"}:
                    raise ValueError("legacy worker definition association is invalid")
                nonempty(definition["name"]).encode("utf-8")
                validate_definition(kind, definition["configuration"])
            fingerprint = proof.get("fingerprint")
            if (
                not isinstance(fingerprint, str)
                or len(fingerprint) != 64
                or any(c not in "0123456789abcdef" for c in fingerprint)
            ):
                raise ValueError("legacy worker fingerprint is invalid")
            owner = _resource_owner(proof["owner"])
            if set(proof["owner"]) - {"agent_id", "process", "generation", "runtime_id"}:
                raise ValueError("legacy worker owner contains unknown data")
            cleaned = {**proof, "owner": asdict(owner)}
            if legacy is not None:
                old = _load(legacy)
                old["owner"] = asdict(_resource_owner(old["owner"]))
                if old != cleaned:
                    raise ValueError("legacy and public worker records disagree")
                matched.add(legacy.name)
            old_lease = target.runtime_directory / f"worker-{fingerprint}.lock"
            if old_lease.exists():
                linked.add(old_lease.name)
                _lease_path(target, kind, fingerprint, create=True)
            if _load(path) != before:
                raise ValueError("worker PID record changed during recovery")
            if before.get("runtime") != cleaned:
                atomic_json(path, {**before, "runtime": cleaned})
    if set(old_records) != matched:
        raise ValueError("legacy worker proof has no exact corresponding PID record")
    # A lock without a published PID may still be an initializing worker. Never
    # remove a held unknown kernel resource; empty released caches can retire.
    for path in target.runtime_directory.glob("worker-*.lock"):
        if path.name not in linked:
            with _lease(path):
                pass
    for name in matched:
        old_records[name].unlink()
