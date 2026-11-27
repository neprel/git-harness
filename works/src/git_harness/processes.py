"""Owned worker records, OS leases, startup handshake and bounded trigger stop."""

from __future__ import annotations

import hashlib
import json
import math
import os
import signal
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
    from .session import RuntimeOwner, Target


@dataclass(frozen=True)
class ProcessIdentity:
    pid: int
    created_at: float


@dataclass(frozen=True)
class WorkerSpec:
    target: Target
    kind: str
    owner: RuntimeOwner
    configuration: Mapping
    command: tuple[str, ...]
    name: str | None = None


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


def _fingerprint(spec: WorkerSpec) -> str:
    configuration = {
        key: value
        for key, value in spec.configuration.items()
        if key not in {"name", "log_file", "background"}
    }
    value = {
        "target": str(spec.target.path),
        "owner": asdict(spec.owner),
        "kind": spec.kind,
        "configuration": configuration,
    }
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _proof_path(target: Target, identifier: str) -> Path:
    return target.runtime_directory / "workers" / f"{identifier}.json"


def _record_path(target: Target, record: WorkerRecord) -> Path:
    return target.path.parent / record.kind / f"{record.identifier}.pid"


@contextmanager
def _lease(path: Path) -> Iterator[None]:
    """Nonblocking equivalence lock, automatically released on worker death."""
    descriptor = os.open(path, os.O_RDWR | os.O_CREAT, 0o600)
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


def worker_is_current(spec: WorkerSpec) -> bool:
    from .session import read_registration, registered_owner

    try:
        owner, live = registered_owner(spec.target, read_registration(spec.target))
        return owner == spec.owner and live is True
    except (OSError, GitHarnessError):
        return False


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
        proof = _load(_proof_path(target, record.identifier))
        if not valid_boot_proof(proof["boot"]):
            return "unknown"
        if proof["boot"] != local_boot():
            return "stale"
        if proof.get("state") == "closed":
            return "stale"
        if proof.get("state") != "running":
            return "unknown"
        process = psutil.Process(record.pid)
        if process.create_time() != record.created_at or process.status() in {
            psutil.STATUS_ZOMBIE,
            psutil.STATUS_DEAD,
        }:
            return "stale"
        if process.cmdline() != proof["argv"] or proof["owner"]["process"]["pid"] == record.pid:
            return "unknown"
        fingerprint = proof["fingerprint"]
        if (
            not isinstance(fingerprint, str)
            or len(fingerprint) != 64
            or any(c not in "0123456789abcdef" for c in fingerprint)
        ):
            return "unknown"
        path = target.runtime_directory / f"worker-{fingerprint}.lock"
        # Read-only inspection: do not create a missing lock.
        if not path.is_file():
            return "stale"
        descriptor = os.open(path, os.O_RDWR)
        try:
            try:
                if os.name == "nt":
                    import msvcrt

                    msvcrt.locking(descriptor, msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl

                    fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return "stale"
            except BlockingIOError:
                return "running"
            except PermissionError:
                return "running" if os.name == "nt" else "unknown"
        finally:
            os.close(descriptor)
    except psutil.NoSuchProcess:
        return "stale"
    except (OSError, psutil.Error, KeyError, TypeError, GitHarnessError):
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


def _terminate_worker(signum, frame):
    raise SystemExit(0)


@contextmanager
def worker(
    spec: WorkerSpec,
    initialize: Callable[[], None],
    timeout: float = 15,
    bootstrap: Path | None = None,
) -> Iterator[tuple[WorkerRecord, bool]]:
    """Acquire and initialize before publishing; duplicate=True means do not run.

    Caller owns its event loop and Ctrl+C/resource cleanup. A busy stop lock must
    not prevent process exit: close releases the lease and leaves stale metadata
    for stop to reconcile instead of waiting on a lock held by its waiter.
    """
    from .session import atomic_json, local_boot, mutation_lock, read_registration, registered_owner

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
    proof_published = False
    previous_term = None
    try:
        with mutation_lock(spec.target, timeout):
            data = read_registration(spec.target)
            owner, alive = registered_owner(spec.target, data)
            if owner != spec.owner or alive is not True:
                raise GitHarnessError(
                    "owner_changed", "worker runtime ownership is unverified", ExitCode.CONFLICT
                )
            if os.getpid() == owner.process.pid:
                raise GitHarnessError(
                    "invalid_worker", "the harness process cannot register as a trigger"
                )
            for report in read_workers(spec.target, spec.kind):
                if report["status"] == "stale":
                    _remove(spec.target, _record(report, spec.kind))
            lease = _lease(spec.target.runtime_directory / f"worker-{fingerprint}.lock")
            try:
                lease.__enter__()
            except (BlockingIOError, PermissionError):
                lease = None
                for report in read_workers(spec.target, spec.kind):
                    if report["status"] == "running":
                        proof = _load(_proof_path(spec.target, report["id"]))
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
                if current != data or registered_owner(spec.target, current) != (owner, True):
                    raise GitHarnessError(
                        "owner_changed",
                        "ownership changed during worker initialization",
                        ExitCode.CONFLICT,
                    )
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
                if "*.pid" not in existing.splitlines() and "*" not in existing.splitlines():
                    descriptor = os.open(ignore, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
                    with os.fdopen(descriptor, "w") as stream:
                        stream.write(
                            ("\n" if existing and not existing.endswith("\n") else "") + "*.pid\n"
                        )
                proof = _proof_path(spec.target, record.identifier)
                proof.parent.mkdir(mode=0o700, exist_ok=True)
                _exclusive_json(
                    proof,
                    {
                        "boot": local_boot(),
                        "state": "running",
                        "argv": process.cmdline(),
                        "fingerprint": fingerprint,
                        "owner": asdict(owner),
                    },
                )
                proof_published = True
                _exclusive_json(_record_path(spec.target, record), record.public())
                published = True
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
        if proof_published and not published:
            with suppress(OSError):
                _proof_path(spec.target, record.identifier).unlink(missing_ok=True)
        if published:
            # Mark the context closed before releasing its lease. A read-only
            # lock probe must never make an exited worker look like a duplicate.
            with suppress(OSError, GitHarnessError):
                proof_path = _proof_path(spec.target, record.identifier)
                proof = _load(proof_path)
                proof["state"] = "closed"
                atomic_json(proof_path, proof)
        if lease is not None:
            lease.__exit__(None, None, None)
        if previous_term is not None:
            signal.signal(signal.SIGTERM, previous_term)
        if published:
            try:
                with mutation_lock(spec.target, 0):
                    _remove(spec.target, record)
            except GitHarnessError:
                pass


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
) -> list[str]:
    from .session import mutation_lock, read_registration, registered_owner

    stopped = []
    failures = []
    deadline = time.monotonic() + timeout
    with mutation_lock(target, timeout):
        data = read_registration(target)
        owner, _ = registered_owner(target, data)
        if (
            (agent_id is not None and agent_id != data["agent_id"])
            or (session_id is not None and session_id != data[data["harness"]]["session_id"])
            or (expected_owner is not None and owner != expected_owner)
        ):
            raise GitHarnessError(
                "owner_changed", "expected runtime no longer owns target", ExitCode.CONFLICT
            )
        selection = []
        for kind, selector in (("watchers", watcher), ("timers", timer)):
            if (watcher is not None or timer is not None) and selector is None:
                continue
            selection.extend(
                (kind, report) for report in select_workers(read_workers(target, kind), selector)
            )
        for kind, report in selection:
            if report["status"] == "unknown":
                failures.append(report["id"])
                continue
            record = _record(report, kind)
            if agent_id is not None and record.agent_id != agent_id:
                continue
            status = worker_status(target, record)
            if status == "unknown":
                failures.append(record.identifier)
                continue
            if status == "running":
                if record.pid == (owner.process.pid if owner else None):
                    failures.append(record.identifier)
                    continue
                try:
                    process = psutil.Process(record.pid)
                    proof = _load(_proof_path(target, record.identifier))
                    if (
                        process.create_time() != record.created_at
                        or process.cmdline() != proof["argv"]
                        or read_registration(target) != data
                        or time.monotonic() >= deadline
                    ):
                        failures.append(record.identifier)
                        continue
                    process.terminate()  # psutil rechecks PID reuse before signaling.
                    process.wait(timeout=max(0, deadline - time.monotonic()))
                except psutil.NoSuchProcess:
                    pass
                except (psutil.Error, OSError, GitHarnessError, KeyError):
                    failures.append(record.identifier)
                    continue
            _remove(target, record)
            stopped.append(record.identifier)
    if failures:
        raise GitHarnessError(
            "worker_stop_failed", "some workers could not be verified or stopped; records preserved"
        )
    return stopped


def start_background(
    spec: WorkerSpec,
    child_arguments: tuple[str, ...],
    timeout: float,
    *,
    log_file: Path | None = None,
) -> dict:
    """Launch supplied Python worker arguments, never a saved PID command.

    Children pass --worker-bootstrap to worker(). The parent verifies a published
    live lease before returning success, including duplicate-equivalent workers.
    """
    from .session import atomic_json

    if not child_arguments or any(v in {"-b", "--background"} for v in child_arguments):
        raise GitHarnessError(
            "invalid_worker", "child invocation must run in foreground", ExitCode.INVALID
        )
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
                cwd=spec.target.launch_directory,
                start_new_session=True,
            )
            try:
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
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
                            or _load(_proof_path(spec.target, report["id"]))["fingerprint"]
                            != _fingerprint(spec)
                        ):
                            raise GitHarnessError(
                                "worker_start_failed", "published worker could not be verified"
                            )
                        if report.get("duplicate"):
                            process.wait(timeout=1)
                        return report
                    if process.poll() is not None:
                        raise GitHarnessError(
                            "worker_start_failed", "worker exited before initialization"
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
) -> WorkerRecord:
    """Run one initialized worker; Ctrl+C and caller exceptions release its lease.

    The owning watcher/timer loop emits events and owns resource cleanup. Names,
    IDs, PID, sends and errors can be printed normally; a selected log appends to
    the same terminal output. No file is created when logging is omitted.
    """
    with ExitStack() as stack:
        if log_file is not None:
            descriptor = os.open(log_file, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
            log = stack.enter_context(os.fdopen(descriptor, "a", encoding="utf-8"))
            stack.enter_context(redirect_stdout(_Tee(sys.stdout, log)))
            stack.enter_context(redirect_stderr(_Tee(sys.stderr, log)))
        with worker(spec, initialize, timeout) as (record, duplicate):
            print(
                f"{spec.kind}: {record.identifier} {record.name or ''} PID {record.pid} "
                f"{'already running' if duplicate else 'started'}",
                flush=True,
            )
            if not duplicate:
                with suppress(KeyboardInterrupt):
                    run(record)
            return record
