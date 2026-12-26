"""One-shot cleanup of verified orphan workers; no registry or native probing."""

from __future__ import annotations

import os
import re
import time
from contextlib import suppress
from dataclasses import dataclass, field
from pathlib import Path

import psutil

from .defaults import DEFAULTS, Environment
from .errors import GitHarnessError
from .invocation import COMMAND_MARKER
from .processes import (
    _record,
    _record_path,
    _remove,
    _resource_owner,
    _same_worker_record,
    _worker_state,
    read_workers,
    worker_status,
)
from .session import (
    Target,
    mutation_lock,
    process_alive,
    read_registration,
    resolve_target,
)


@dataclass
class Collection:
    cleaned: list[str] = field(default_factory=list)
    skipped: list[tuple[str, str]] = field(default_factory=list)
    failed: list[tuple[str, str]] = field(default_factory=list)


def worker_arguments(argv):
    """Recognize our executable/module/installed-hook worker entry points."""
    if not argv:
        return None
    if Path(argv[0]).name == "git-harness":
        args = argv[1:]
    elif Path(argv[0]).name == "Python" or re.fullmatch(
        r"(?:python|pypy)(?:\d+(?:\.\d+)*)?", Path(argv[0]).name
    ):
        index = 1
        # Python options precede its one script/module/code operand. Never look
        # through a different program's argv (for example uv run git-harness).
        while index < len(argv) and argv[index].startswith("-"):
            option = argv[index]
            if option in {"-m", "-c", "-"}:
                break
            index += 2 if option in {"-W", "-X"} else 1
        if index >= len(argv):
            return None
        if argv[index] == "-m":
            if len(argv) <= index + 1 or argv[index + 1] not in {
                "git_harness",
                "git_harness.__main__",
            }:
                return None
            args = argv[index + 2 :]
        elif argv[index] == "-c":
            if len(argv) <= index + 5 or not argv[index + 1].startswith(COMMAND_MARKER + "\n"):
                return None
            args = argv[index + 5 :]
        elif Path(argv[index]).name == "git-harness":
            args = argv[index + 1 :]
        else:
            return None
    else:
        return None
    return args if args and args[0] in {"watcher", "timer"} else None


def target_without_registration(value, cwd, environment):
    """Recover only conventional locations, never recursively search disk."""
    selected = resolve_target(value, cwd, environment)
    if selected.path.exists():
        return selected
    source = (cwd / value).resolve()
    if source.is_dir() and source.name != environment.session_dir:
        candidates = [
            source / environment.session_file,
            source / environment.session_dir / environment.session_file,
        ]
        found = [p for p in candidates if (p.parent / f".{p.name}.runtime").is_dir()]
        if len(found) > 1:
            raise GitHarnessError("ambiguous_target", "multiple removed registration locations")
        if found:
            return Target(found[0], source)
    return selected


def discover_targets(deadline, result, scope=None, candidates=None):
    targets = {}
    for process in psutil.process_iter(["pid", "uids", "cmdline", "cwd"]):
        if time.monotonic() >= deadline:
            result.failed.append(("discovery", "cleanup budget expired"))
            break
        info = process.info
        args = worker_arguments(info.get("cmdline"))
        if args is None:
            continue
        identifier = f"pid:{process.pid}"
        uids = info.get("uids")
        if uids is not None and uids.real != os.getuid():
            continue
        if uids is None or not info.get("cwd"):
            if scope is not None:
                continue
            result.skipped.append((identifier, "process ownership or cwd is unknown"))
            continue
        try:
            environment = Environment.from_environ(process.environ())
            value = DEFAULTS.target
            for index, arg in enumerate(args):
                if arg == "--target":
                    value = args[index + 1]
                elif arg.startswith("--target="):
                    value = arg.partition("=")[2]
            target = target_without_registration(value, Path(info["cwd"]), environment)
            if scope is not None and target.path != scope.path:
                continue
            targets[str(target.path)] = target
            if candidates is not None:
                candidates.setdefault(str(target.path), set()).add(process.pid)
        except (OSError, psutil.Error, GitHarnessError, IndexError):
            if scope is not None:
                continue
            result.skipped.append((identifier, "worker target is unknown"))
    return [targets[key] for key in sorted(targets)]


def orphan(target, record, proof):
    """Actual worker recipient association, independent of an owner registry."""
    try:
        saved = _resource_owner(proof["owner"])
        alive = process_alive(saved.process)
    except (GitHarnessError, OSError, ValueError, TypeError, KeyError):
        return None
    if alive is False:
        return True
    if alive is not True:
        return None
    try:
        data = read_registration(target)
    except (GitHarnessError, OSError):
        if not target.path.exists() and not target.path.is_symlink():
            return True
        return None
    if data["agent_id"] != saved.agent_id:
        return True
    recipient = proof.get("recipient")
    if not isinstance(recipient, dict) or set(recipient) != {"harness", "session_id", "endpoints"}:
        return None  # A live legacy process record has no confirmed SID association.
    selected = data.get(recipient["harness"], {})
    return (
        data["harness"] != recipient["harness"]
        or selected.get("session_id") != recipient["session_id"]
        or {
            key: value for key, value in selected.items() if key in {"socket", "url", "api_address"}
        }
        != recipient["endpoints"]
    )


def wait_exit(process, deadline):
    while True:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise psutil.TimeoutExpired(0, pid=process.pid)
        try:
            process.wait(timeout=min(0.05, remaining))
            return
        except psutil.TimeoutExpired:
            # A non-child can remain a zombie until its own parent reaps it.
            if process.status() in {psutil.STATUS_ZOMBIE, psutil.STATUS_DEAD}:
                return


def collect(timeout, target=None):
    """Shared deadline; incomplete inspections never authorize a signal."""
    deadline = time.monotonic() + timeout
    result = Collection()
    candidates = {}
    targets = discover_targets(deadline, result, target, candidates)
    if target is not None and all(value.path != target.path for value in targets):
        targets.append(target)
    for selected in targets:
        reports = [
            (kind, row) for kind in ("watchers", "timers") for row in read_workers(selected, kind)
        ]
        recorded_pids = {row.get("pid") for _, row in reports}
        for pid in sorted(candidates.get(str(selected.path), set()) - recorded_pids):
            result.skipped.append((f"pid:{pid}", "worker record is missing or unreadable"))
        if not reports:
            continue
        for kind, report in reports:
            identifier = report.get("id") or "unknown"
            try:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    result.failed.append((identifier, "cleanup budget expired"))
                    continue
                with mutation_lock(selected, remaining):
                    if report["status"] == "unknown":
                        result.skipped.append((identifier, "worker proof is unknown"))
                        continue
                    record = _record(report, kind)
                    proof = _worker_state(selected, record)
                    if not _same_worker_record(selected, record, proof):
                        result.skipped.append((identifier, "worker changed during cleanup"))
                        continue
                    status = worker_status(selected, record)
                    if status == "stale":
                        _remove(selected, record)
                        result.cleaned.append(identifier)
                        continue
                    if status != "running":
                        result.skipped.append((identifier, "worker identity is unknown"))
                        continue
                    try:
                        process = psutil.Process(record.pid)
                        if (
                            process.uids().real != os.getuid()
                            or worker_arguments(process.cmdline()) is None
                        ):
                            result.skipped.append(
                                (identifier, "not a current-user Git Harness worker")
                            )
                            continue
                        state = orphan(selected, record, proof)
                        if state is not True:
                            result.skipped.append(
                                (
                                    identifier,
                                    "current worker" if state is False else "owner is unknown",
                                )
                            )
                            continue
                        if (
                            worker_status(selected, record) != "running"
                            or process.create_time() != record.created_at
                            or process.cmdline() != proof["argv"]
                            or not _same_worker_record(selected, record, proof)
                            or orphan(selected, record, proof) is not True
                        ):
                            result.skipped.append((identifier, "worker changed during cleanup"))
                            continue
                        proof = _worker_state(selected, record)
                        association = proof.get("definition")
                        configuration = None
                        if association is not None and selected.path.exists():
                            configuration = (
                                read_registration(selected)
                                .get("triggers", {})
                                .get(kind, {})
                                .get(association["name"])
                            )
                        if time.monotonic() >= deadline:
                            result.failed.append((identifier, "cleanup budget expired"))
                            continue
                        if proof.get("state") != "closed":
                            process.terminate()
                    except psutil.NoSuchProcess:
                        _remove(selected, record)
                        result.cleaned.append(identifier)
                        continue
                # No target lock is held while the worker's final checkpoint completes.
                with suppress(psutil.NoSuchProcess):
                    wait_exit(process, deadline)
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise psutil.TimeoutExpired(0, pid=record.pid)
                with mutation_lock(selected, remaining):
                    if association is not None:
                        latest = read_registration(selected) if selected.path.exists() else {}
                        if (
                            latest.get("triggers", {}).get(kind, {}).get(association["name"])
                            != configuration
                        ):
                            raise GitHarnessError(
                                "owner_changed", "saved definition changed during cleanup"
                            )
                    if _record_path(selected, record).exists():
                        if (
                            not _same_worker_record(selected, record, proof)
                            or orphan(selected, record, proof) is not True
                        ):
                            raise GitHarnessError("owner_changed", "worker changed during cleanup")
                        _remove(selected, record)
                    result.cleaned.append(identifier)
            except (OSError, psutil.Error, GitHarnessError, KeyError, TypeError, ValueError):
                result.failed.append((identifier, "worker could not be verified or stopped"))
    return result
