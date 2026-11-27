"""Owned worker records, OS leases, startup handshake and bounded trigger stop."""

from __future__ import annotations

import hashlib
import json
import math
import os
import subprocess
import tempfile
import time
import uuid
from collections.abc import Callable, Iterator, Mapping
from contextlib import contextmanager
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
        if self.name is None:
            del data["name"]
        return data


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


def read_workers(target: Target, kind: str) -> list[dict]:
    """Inspect without creating files, locks or directories."""
    reports = []
    for path in sorted((target.path.parent / kind).glob("*.pid")):
        identifier = path.stem
        try:
            if (
                uuid.UUID(hex=identifier).hex != identifier
                or uuid.UUID(hex=identifier).version != 4
            ):
                raise ValueError
            data = _load(path)
            if (
                type(data["pid"]) is not int
                or data["pid"] <= 0
                or not isinstance(data["created_at"], (float, int))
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
    from .session import local_boot

    try:
        proof = _load(_proof_path(target, record.identifier))
        if proof["boot"] != local_boot():
            return "stale"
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
            except (BlockingIOError, PermissionError):
                return "running"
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
    if not spec.command or any(not isinstance(v, str) or not v for v in spec.command):
        raise GitHarnessError(
            "invalid_worker", "worker command must be a public argument array", ExitCode.INVALID
        )
    fingerprint = _fingerprint(spec)
    lease = None
    record = None
    duplicate = False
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
                initialize()
                current = read_registration(spec.target)
                if current != data or registered_owner(spec.target, current)[0] != owner:
                    raise GitHarnessError(
                        "owner_changed",
                        "ownership changed during worker initialization",
                        ExitCode.CONFLICT,
                    )
                process = psutil.Process()
                record = WorkerRecord(
                    uuid.uuid4().hex,
                    spec.kind,
                    process.pid,
                    process.create_time(),
                    owner.agent_id,
                    str(spec.target.launch_directory),
                    spec.command,
                    spec.name,
                )
                folder = spec.target.path.parent / spec.kind
                folder.mkdir(mode=0o700, exist_ok=True)
                (folder / ".gitignore").write_text("*\n")
                proof = _proof_path(spec.target, record.identifier)
                proof.parent.mkdir(mode=0o700, exist_ok=True)
                atomic_json(
                    proof,
                    {
                        "boot": local_boot(),
                        "argv": process.cmdline(),
                        "fingerprint": fingerprint,
                        "owner": asdict(owner),
                    },
                )
                # UUID4 exclusive claim; never overwrite a different worker record.
                descriptor = os.open(
                    _record_path(spec.target, record), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600
                )
                with os.fdopen(descriptor, "w") as stream:
                    json.dump(record.public(), stream, ensure_ascii=False)
                    stream.flush()
                    os.fsync(stream.fileno())
            if bootstrap is not None:
                atomic_json(
                    bootstrap,
                    {"record": record.public(), "id": record.identifier, "duplicate": duplicate},
                )
        yield record, duplicate
    finally:
        if lease is not None:
            lease.__exit__(None, None, None)
        if record is not None and not duplicate:
            try:
                with mutation_lock(spec.target, 0):
                    _remove(spec.target, record)
            except GitHarnessError:
                pass


def select_workers(reports: list[dict], selector: str | None) -> list[dict]:
    if selector is None:
        return reports
    identifiers = [r for r in reports if r["id"].startswith(selector)]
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
                process = psutil.Process(record.pid)
                if process.create_time() != record.created_at or read_registration(target) != data:
                    failures.append(record.identifier)
                    continue
                try:
                    process.terminate()  # psutil rechecks PID reuse before signaling.
                    process.wait(timeout=max(0, deadline - time.monotonic()))
                except psutil.NoSuchProcess:
                    pass
                except psutil.Error:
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
    command: tuple[str, ...], timeout: float, *, log_file: Path | None = None
) -> dict:
    """Launch a fresh supplied invocation; never execute a saved PID record.

    Child must pass its hidden bootstrap path to worker() after initialization.
    No default log exists. Startup success is a published, live worker record.
    """
    from .session import _read_json

    with tempfile.TemporaryDirectory(prefix="git-harness-worker-") as temporary:
        ready = Path(temporary) / "ready.json"
        output = open(log_file, "ab") if log_file else subprocess.DEVNULL
        try:
            process = subprocess.Popen(
                [*command, "--worker-bootstrap", str(ready)],
                stdin=subprocess.DEVNULL,
                stdout=output,
                stderr=output,
                start_new_session=True,
            )
            deadline = time.monotonic() + timeout
            while time.monotonic() < deadline:
                if ready.exists():
                    return _read_json(ready)
                if process.poll() is not None:
                    raise GitHarnessError(
                        "worker_start_failed", "worker exited before initialization"
                    )
                time.sleep(min(0.01, max(0, deadline - time.monotonic())))
            process.terminate()
            try:
                process.wait(timeout=1)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=1)
            raise GitHarnessError(
                "worker_start_timeout",
                "worker did not initialize within timeout",
                ExitCode.UNCERTAIN,
            )
        finally:
            if log_file:
                output.close()
