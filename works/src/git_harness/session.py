"""Target resolution, descriptors and serialized runtime registration.

Native discovery stays in adapters. A descriptor is portable; local process proof
is deliberately separate and never establishes native reachability by itself.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import stat
import subprocess
import sys
import tempfile
import time
import uuid
from collections.abc import Iterator, Mapping
from contextlib import contextmanager, suppress
from dataclasses import dataclass, field
from dataclasses import replace as dataclass_replace
from functools import lru_cache
from pathlib import Path
from typing import TYPE_CHECKING

import namer
import psutil

from .defaults import DEFAULTS, Environment
from .errors import ExitCode, GitHarnessError
from .processes import ProcessIdentity
from .validation import endpoint_url, nonempty

if TYPE_CHECKING:
    from .harnesses.base import Harness


@dataclass(frozen=True)
class RuntimeOwner:
    agent_id: str
    process: ProcessIdentity


@dataclass(frozen=True)
class NativeSession:
    harness: str
    session_id: str
    launch_directory: Path
    endpoints: Mapping[str, str] = field(default_factory=dict)
    history_path: Path | None = None
    owner: RuntimeOwner | None = None
    history_context: str | None = field(default=None, repr=False)
    runtime_context: str | None = field(default=None, repr=False)


@dataclass(frozen=True)
class Target:
    path: Path
    launch_directory: Path

    @property
    def runtime_directory(self) -> Path:
        return self.path.parent / f".{self.path.name}.runtime"


HISTORY_FIELDS = frozenset(
    {"history_context", "history_cwd", "history_import", "history_path", "history_sources"}
)


def action_endpoints(record):
    """History locations/import identities are never Native action inputs."""
    return {
        key: value
        for key, value in record.items()
        if key != "session_id" and key not in HISTORY_FIELDS
    }


def pending_address(harness, record):
    return (
        harness == "antigravity"
        and "api_address" in record
        and set(record) <= {"api_address", "history_import", "history_sources"}
    )


def invalid(message: str, *, user_message: str | None = None) -> GitHarnessError:
    return GitHarnessError(
        "invalid_registration", message, ExitCode.INVALID, user_message=user_message
    )


def resolve_target(
    value: str, launch_directory: Path, environment: Environment, *, create: bool = False
) -> Target:
    """Freeze paths and conventions once; symlink aliases share a mutation lock."""
    source = Path(value)
    if not source.is_absolute():
        source = launch_directory / source
    source = source.resolve()
    if source.is_file():
        return Target(source, source.parent)
    if not source.is_dir() and (
        source.name == environment.session_file or source.suffix.lower() == ".json"
    ):
        if create and (
            source.exists() or not source.parent.is_dir() or source.suffix.lower() != ".json"
        ):
            raise invalid("registration destination requires an existing parent directory")
        return Target(source, source.parent)
    if source.is_dir() or not source.exists():
        candidates = (
            source / environment.session_file,
            (source if source.name == environment.session_dir else source / environment.session_dir)
            / environment.session_file,
        )
        path = next((p for p in candidates if p.is_file()), None)
        if path is None:
            path = candidates[-1]
            if create and not source.is_dir():
                raise invalid("target launch directory must exist")
            if path.exists():
                raise invalid("registration destination is not a regular file")
        path = path.resolve()
        # Directory lookup has two conventional layouts. A symlink out of those
        # layouts gives no unambiguous native launch directory; require a file target.
        if path.parent not in (source, source / environment.session_dir):
            raise invalid("ambiguous registration layout; use an explicit file target")
        launch = path.parent.parent if path.parent.name == environment.session_dir else path.parent
        return Target(path, launch)
    raise invalid("target must be an existing directory or a regular registration file")


def _object(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise ValueError("duplicate JSON field")
        value[key] = item
    return value


def _read_json(path: Path) -> dict:
    # Keep public descriptor parsing semantics, but never wait for a FIFO writer
    # before discovering that the opened object is not a regular JSON file.
    descriptor = os.open(path, os.O_RDONLY | getattr(os, "O_NONBLOCK", 0))
    try:
        if not stat.S_ISREG(os.fstat(descriptor).st_mode):
            raise ValueError("expected regular JSON file")
        with os.fdopen(descriptor, "r", encoding="utf-8", closefd=False) as stream:
            data = json.load(stream, object_pairs_hook=_object)
        if not isinstance(data, dict):
            raise ValueError("expected JSON object")
        return data
    except (ValueError, UnicodeError) as exc:
        raise invalid("file must contain an unambiguous UTF-8 JSON object") from exc
    finally:
        os.close(descriptor)


def read_registration(target: Target) -> dict:
    try:
        return validate_registration(_read_json(target.path))
    except FileNotFoundError as error:
        raise GitHarnessError(
            "invalid_registration",
            "target has no registration file",
            ExitCode.INVALID,
            user_message="Agent not found. Start it in the target directory.",
        ) from error


def validate_registration(data: dict) -> dict:
    try:
        for key in ("agent_id", "harness"):
            nonempty(data[key])
        if "session_id" in data or "transports" in data:
            raise ValueError("unsupported descriptor schema")
        if data["harness"] == "tmux" or not isinstance(data.get(data["harness"]), dict):
            raise ValueError("missing selected harness")
        from .history_origins import pending_record

        selected = data[data["harness"]]
        if not (
            pending_record(selected)
            or data["harness"] == "antigravity"
            and set(selected) == {"api_address"}
        ):
            nonempty(selected["session_id"])
        if "triggers" in data:
            from .triggers import validate_definitions

            validate_definitions(data["triggers"])
        for key, record in data.items():
            if key in {"agent_id", "harness", "triggers"}:
                continue
            if not isinstance(record, dict):
                raise ValueError("invalid harness record")
            if not (pending_record(record) or pending_address(key, record)):
                nonempty(record["pane_id"] if key == "tmux" else record["session_id"])
            for name, value in record.items():
                nonempty(value)
                if name == "url":
                    endpoint_url(value)
    except (KeyError, TypeError, AttributeError, ValueError) as exc:
        raise invalid("descriptor has invalid identity or endpoint fields") from exc
    return data


def validated_read_context(native, context, adapter, timeout):
    """Only an owning adapter can reconcile a nonidentical opaque read basis."""
    from .history import HistoryConflict

    if native.history_context in (None, context):
        return dataclass_replace(native, history_context=context)
    validate = getattr(adapter, "validate_read_context", None)
    if not callable(validate):
        raise HistoryConflict("native proof and checkpoint contexts disagree")
    result = validate(native, context, timeout)
    if (
        not isinstance(result, NativeSession)
        or result.history_context != context
        or dataclass_replace(result, history_context=native.history_context) != native
    ):
        raise HistoryConflict("Native read-context validation changed its source association")
    return result


def native_session(target: Target, data: dict, owner: RuntimeOwner | None = None) -> NativeSession:
    """Read selected addressing and durable source data, never saved PID authority."""
    record = data[data["harness"]]
    if owner is not None and owner.agent_id != data["agent_id"]:
        raise invalid("captured owner belongs to another logical target")
    if "session_id" not in record:
        raise GitHarnessError(
            "native_pending", "Native has not selected a conversation", ExitCode.UNAVAILABLE
        )
    matches = retained_native_sessions(target, data["harness"], record["session_id"])
    contexts = {(native.launch_directory, native.history_context) for native in matches}
    if len(contexts) > 1:
        from .harnesses import HARNESSES

        adapter = HARNESSES.get(data["harness"])
        prepare = getattr(adapter, "prepare_read_origin", None)
        normalized = []
        for item in matches:
            if callable(prepare):
                from .validation import duration

                item, recheck = prepare(item, target, duration(DEFAULTS.timeout))
                if item is None or not callable(recheck):
                    raise invalid("saved Native source has ambiguous local read origins")
                recheck()
            if item not in normalized:
                normalized.append(item)
        from .history_origins import distinct

        matches = distinct(normalized)
        contexts = {(native.launch_directory, native.history_context) for native in matches}
        if len(contexts) != 1:
            raise invalid("saved Native source has ambiguous local read origins")
    cwd, context = next(iter(contexts)) if contexts else (target.launch_directory, None)
    endpoints = action_endpoints(record)
    endpoints.update({f"tmux_{k}": v for k, v in data.get("tmux", {}).items()})
    return NativeSession(
        data["harness"],
        record["session_id"],
        cwd,
        endpoints,
        owner=owner,
        history_context=context,
        history_path=matches[0].history_path if len(matches) == 1 else None,
    )


def retained_native_sessions(
    target: Target, harness: str | None = None, session_id: str | None = None
) -> tuple[NativeSession, ...]:
    """All saved read locations survive process replacement without reviving it."""
    from . import history_origins

    return tuple(
        native
        for native in history_origins.load(target)
        if (harness is None or native.harness == harness)
        and (session_id is None or native.session_id == session_id)
    )


def local_boot() -> str:
    return _os_boot(sys.platform)


@lru_cache(maxsize=3)
def _os_boot(platform_name: str) -> str:
    """Stable OS boot proof; never use uuid.getnode's random fallback.

    A kernel boot UUID survives minimal PATH and differs across machine boots.
    Cache only for this running kernel instance. Other platforms, including
    Windows, remain unverified and fail closed instead of inventing boot proof.
    """
    try:
        if platform_name == "darwin":
            result = subprocess.run(
                ["/usr/sbin/sysctl", "-n", "kern.bootsessionuuid"],
                capture_output=True,
                text=True,
                timeout=2,
                check=True,
            )
            value = str(uuid.UUID(result.stdout.strip()))
        elif platform_name.startswith("linux"):
            value = str(uuid.UUID(Path("/proc/sys/kernel/random/boot_id").read_text().strip()))
        else:
            raise ValueError("unsupported local boot proof")
        if uuid.UUID(value).int == 0:
            raise ValueError("empty kernel boot UUID")
        return "os-boot-v1:" + hashlib.sha256(f"{platform_name}:{value}".encode()).hexdigest()
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        raise GitHarnessError(
            "uncertain_owner", "local OS boot identity cannot be verified", ExitCode.UNCERTAIN
        ) from exc


def valid_boot_proof(value: object) -> bool:
    return isinstance(value, str) and re.fullmatch(r"os-boot-v1:[0-9a-f]{64}", value) is not None


def process_alive(identity: ProcessIdentity) -> bool | None:
    try:
        process = psutil.Process(identity.pid)
        return process.create_time() == identity.created_at and process.status() not in {
            psutil.STATUS_ZOMBIE,
            psutil.STATUS_DEAD,
        }
    except psutil.NoSuchProcess:
        return False
    except psutil.AccessDenied:
        return None


def _bytes(data: dict) -> bytes:
    return (json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()


def registration_identity(data: dict | None) -> dict | None:
    """Exclude only mutable saved definitions, never native/endpoint/unknown fields."""
    return (
        None if data is None else {key: value for key, value in data.items() if key != "triggers"}
    )


def same_registration(left: dict | None, right: dict | None) -> bool:
    return registration_identity(left) == registration_identity(right)


def current_session(target, adapters, timeout, *, data=None, environment=None):
    """Capture one fresh Native association; saved origins supply location only."""
    from . import history_origins
    from .harnesses.base import DiscoverRequest, DiscoverResult, Unsupported
    from .runtime import Budget

    budget = Budget(timeout)
    captured = read_registration(target) if data is None else data
    if not same_registration(read_registration(target), captured):
        raise GitHarnessError("owner_changed", "selected conversation changed", ExitCode.CONFLICT)
    harness = captured["harness"]
    sid = captured[harness].get("session_id")
    if sid is None:
        raise GitHarnessError(
            "native_pending", "Native has not selected a conversation", ExitCode.UNAVAILABLE
        )
    adapter = adapters.get(harness)
    if adapter is None or adapter.name != harness:
        raise GitHarnessError(
            "unsupported", "selected harness is unsupported", ExitCode.UNSUPPORTED
        )
    try:
        origins = tuple(
            native
            for native in history_origins.load(target)
            if (native.harness, native.session_id) == (harness, sid)
        )
    except (OSError, ValueError, GitHarnessError):
        # Preserve unreadable old data unchanged. A Native-owned live endpoint
        # may still provide its current context without that historical hint.
        origins = ()
    if not origins:
        origins = (NativeSession(harness, sid, target.launch_directory),)
    results = []
    for origin in origins:
        result = adapter.discover(
            DiscoverRequest(
                origin.launch_directory,
                dict(os.environ if environment is None else environment),
                sid,
                action_endpoints(captured[harness]),
                history_context=origin.history_context,
                registration_path=target.path,
                timeout=budget.remaining(),
            )
        )
        budget.remaining()
        if isinstance(result, Unsupported):
            continue
        if not isinstance(result, DiscoverResult) or not result.evidence:
            raise invalid("native discovery returned no current association")
        native = result.session
        if (
            (native.harness, native.session_id) != (harness, sid)
            or not isinstance(native.launch_directory, Path)
            or not native.launch_directory.is_absolute()
            or native.launch_directory.resolve() != native.launch_directory
            or (
                origin.history_context is not None
                and native.launch_directory != origin.launch_directory
            )
            or not isinstance(native.owner, RuntimeOwner)
            or not isinstance(native.owner.process, ProcessIdentity)
            or type(native.owner.process.pid) is not int
            or native.owner.process.pid <= 0
            or process_alive(native.owner.process) is not True
        ):
            raise GitHarnessError(
                "uncertain_owner", "selected Native association changed", ExitCode.UNCERTAIN
            )
        native = dataclass_replace(
            native,
            owner=dataclass_replace(native.owner, agent_id=captured["agent_id"]),
            endpoints={
                **native.endpoints,
                **{f"tmux_{key}": value for key, value in captured.get("tmux", {}).items()},
            },
        )
        prepare = getattr(adapter, "prepare_read_origin", None)
        if callable(prepare):
            try:
                observed, recheck = prepare(native, target, budget.remaining())
                if (
                    observed is not None
                    and callable(recheck)
                    and dataclass_replace(observed, history_context=native.history_context)
                    == native
                ):
                    recheck()
                    native = observed
            except (OSError, ValueError, GitHarnessError):
                pass  # Read-location cleanup cannot veto an actual Native recipient.
        if native not in results:
            results.append(native)
    if not same_registration(read_registration(target), captured):
        raise GitHarnessError("owner_changed", "selected conversation changed", ExitCode.CONFLICT)
    if len(results) != 1:
        raise GitHarnessError(
            "native_unavailable",
            "current Native session is unavailable or ambiguous",
            ExitCode.UNCERTAIN,
        )
    return results[0]


def same_native_recipient(left: NativeSession, right: NativeSession) -> bool:
    """Compare only the captured Native action target, never history or activation epochs."""
    return (
        left.owner is not None
        and right.owner is not None
        and left.owner.agent_id == right.owner.agent_id
        and left.owner.process == right.owner.process
        and (left.harness, left.session_id, left.launch_directory)
        == (right.harness, right.session_id, right.launch_directory)
        and {
            key: value
            for key, value in left.endpoints.items()
            if key in {"socket", "url", "api_address"}
        }
        == {
            key: value
            for key, value in right.endpoints.items()
            if key in {"socket", "url", "api_address"}
        }
    )


def portable_predecessor(target: Target, data: dict | None, *, snapshot=None) -> bool:
    """A copied provenance-only descriptor is not a local native binding."""
    if data is None or data[data["harness"]].get("session_id") is None:
        return False
    from .history import HistoryStore, SourceIdentity

    if snapshot is None:
        snapshot = HistoryStore(target).snapshot()
    source = SourceIdentity(data["harness"], data[data["harness"]]["session_id"])
    return bool(
        snapshot is not None
        and snapshot.version == 2
        and source.key in snapshot.portable_sessions
        and source.key not in snapshot.sessions
        and not retained_native_sessions(target, source.harness, source.session_id)
    )


def atomic_json(path: Path, data: dict) -> None:
    """Replace only after a complete, private, fsynced temporary file exists."""
    descriptor, name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(_bytes(data))
            stream.flush()
            os.fsync(stream.fileno())
        # A bootstrap consumer can remove its temporary directory as soon as
        # replace exposes ready. Retain the directory FD before publication so
        # that durability does not depend on reopening the consumed path.
        directory = (
            None
            if os.name == "nt"
            else os.open(path.parent, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
        )
        try:
            os.replace(name, path)
            if directory is not None:
                os.fsync(directory)
        finally:
            if directory is not None:
                os.close(directory)
    finally:
        Path(name).unlink(missing_ok=True)


@contextmanager
def mutation_lock(target: Target, timeout: float) -> Iterator[None]:
    """OS lock releases on process death; no stale PID can remove a live lock."""
    target.path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    anchor = target.path.with_name("." + target.path.name + ".lock")
    if target.runtime_directory.is_symlink():
        raise invalid("legacy runtime directory is an unsafe alias")
    legacy = target.runtime_directory / "mutation.lock"
    if legacy.exists() or legacy.is_symlink():
        before = legacy.lstat()
        if (
            not stat.S_ISREG(before.st_mode)
            or before.st_size != 0
            or os.name != "nt"
            and (before.st_uid != os.getuid() or before.st_mode & 0o077)
        ):
            raise invalid("legacy publication lock is not an empty private regular file")
        with suppress(FileExistsError):
            os.link(legacy, anchor, follow_symlinks=False)
        current = legacy.lstat()
        linked = anchor.lstat()
        if (current.st_dev, current.st_ino) != (before.st_dev, before.st_ino) or (
            linked.st_dev,
            linked.st_ino,
        ) != (before.st_dev, before.st_ino):
            raise invalid("legacy and adjacent publication locks have different identities")
    descriptor = os.open(
        anchor,
        os.O_RDWR | os.O_CREAT | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0),
        0o600,
    )
    info = os.fstat(descriptor)
    if (
        not stat.S_ISREG(info.st_mode)
        or info.st_size != 0
        or os.name != "nt"
        and (info.st_uid != os.getuid() or info.st_mode & 0o077)
    ):
        os.close(descriptor)
        raise invalid("publication lock is not an empty private regular file")
    deadline = time.monotonic() + timeout
    locked = False
    try:
        while not locked:
            try:
                if os.name == "nt":
                    import msvcrt

                    os.lseek(descriptor, 0, os.SEEK_SET)
                    msvcrt.locking(descriptor, msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl

                    fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
                locked = True
            except (BlockingIOError, PermissionError):
                if time.monotonic() >= deadline:
                    raise GitHarnessError(
                        "lock_timeout", "target mutation lock is busy", ExitCode.UNCERTAIN
                    ) from None
                time.sleep(min(0.01, max(0, deadline - time.monotonic())))
        current = anchor.lstat()
        if (current.st_dev, current.st_ino) != (info.st_dev, info.st_ino):
            raise invalid("publication lock changed while waiting")
        yield
    finally:
        # Keep the anchor: unlinking could give an existing waiter a different
        # kernel lock from a newly arriving writer. No contents grant authority.
        os.close(descriptor)


def _new_id(previous: str | None) -> str:
    for _ in range(100):
        # unique-namer calls the approved animal category "animals".
        value = namer.generate(category="animals", suffix_length=DEFAULTS.agent_suffix_length)
        if value != previous:
            return value
    raise GitHarnessError("id_collision", "could not generate a distinct agent identifier")


def process_descends(identity: ProcessIdentity, ancestor: ProcessIdentity) -> bool:
    if identity == ancestor:
        return process_alive(identity) is True
    try:
        process = psutil.Process(identity.pid)
        return process.create_time() == identity.created_at and any(
            p.pid == ancestor.pid and p.create_time() == ancestor.created_at
            for p in process.parents()
        )
    except psutil.Error:
        return False


def register(
    target: Target,
    session: NativeSession,
    adapter: Harness,
    timeout: float,
    *,
    adapters: Mapping[str, Harness] | None = None,
    descriptor_only: bool = False,
    _prepare_session=None,
    select: bool = True,
    expected_registration=...,
) -> dict:
    """Publish Native selection, never a second process/activation authority.

    Explicit init/managed selection may replace the chosen frontend. A Native
    callback may only refresh its already selected frontend. All Native work is
    complete before the short mutation lock; actual resource cleanup belongs to
    the parent which created those resources.
    """
    from . import history_origins
    from .diagnostics import warn_exception
    from .runtime import Budget, conflict, uncertain

    budget = Budget(timeout)
    nonempty(session.session_id)
    nonempty(session.harness)
    if (
        adapter.name != session.harness
        or not session.launch_directory.is_absolute()
        or session.launch_directory.resolve() != session.launch_directory
    ):
        raise invalid("Native adapter or launch directory differs")
    if (session.owner is None and not descriptor_only) or (
        session.owner is not None and process_alive(session.owner.process) is not True
    ):
        raise uncertain("new Native process cannot be verified")
    before = read_registration(target) if target.path.exists() else None
    if expected_registration is not ... and not same_registration(before, expected_registration):
        raise conflict("selected conversation changed before publication")
    if _prepare_session is not None:
        prepared = _prepare_session(session)
        if not isinstance(prepared, NativeSession) or (
            prepared.harness,
            prepared.session_id,
            prepared.launch_directory,
            prepared.owner,
        ) != (session.harness, session.session_id, session.launch_directory, session.owner):
            raise conflict("Native context preparation changed its selected process/session")
        session = prepared
    read_origin, recheck_origin = session, None
    prepare_origin = getattr(adapter, "prepare_read_origin", None)
    if callable(prepare_origin):
        try:
            read_origin, recheck_origin = prepare_origin(session, target, budget.remaining())
            if (
                read_origin is not None
                and dataclass_replace(read_origin, history_context=session.history_context)
                != session
            ):
                raise invalid("Native read-origin preparation changed its source")
            if not callable(recheck_origin):
                raise invalid("Native read-origin preparation has no context recheck")
        except (OSError, ValueError, KeyError, TypeError, GitHarnessError) as error:
            warn_exception("warning: Native read location could not be prepared", error)
            read_origin, recheck_origin = None, None
    with mutation_lock(target, budget.remaining()):
        latest = read_registration(target) if target.path.exists() else None
        if not same_registration(latest, before):
            raise conflict("selected conversation changed during publication")
        if session.owner is not None and process_alive(session.owner.process) is not True:
            raise uncertain("Native process changed before publication")
        if not select and latest is not None:
            record = latest.get(session.harness, {})
            addresses = {
                key: session.endpoints[key]
                for key in ("socket", "url", "api_address")
                if key in session.endpoints
            }
            chosen = {key: record[key] for key in ("socket", "url", "api_address") if key in record}
            if (
                latest["harness"] != session.harness
                or addresses != chosen
                or (not addresses and record.get("session_id") != session.session_id)
            ):
                raise conflict("Native callback belongs to another selected frontend")
        data = _registration_data(latest, session)
        # These are durable read/import locations, not PID/boot/generation data.
        # Unreadable legacy bytes remain intact and cannot permanently veto run.
        try:
            if read_origin is not None:
                if recheck_origin is not None:
                    recheck_origin()
                data = history_origins.preserve(target, read_origin, data=data)
        except (OSError, ValueError, KeyError, TypeError, GitHarnessError) as error:
            warn_exception("warning: Native read location could not be saved", error)
        budget.remaining()
        if not same_registration(data, latest):
            target.path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
            atomic_json(target.path, data)
        return data


def _registration_data(previous, session):
    """Merge current addressing into the latest user configuration."""
    data = dict(previous or {})
    data["agent_id"] = previous["agent_id"] if previous else _new_id(None)
    data["harness"] = session.harness
    record = {"session_id": session.session_id}
    old = (previous or {}).get(session.harness, {})
    if old.get("session_id") == session.session_id:
        record.update({key: old[key] for key in HISTORY_FIELDS if key in old})
    else:
        from .history_origins import retain_previous

        record = retain_previous(record, old)
    for key in ("socket", "url", "api_address", "model_id", "agent_state"):
        if key in session.endpoints:
            record[key] = nonempty(session.endpoints[key])
            if key == "url":
                endpoint_url(record[key])
    data[session.harness] = record
    data.pop("tmux", None)
    if "tmux_pane_id" in session.endpoints:
        data["tmux"] = {"pane_id": nonempty(session.endpoints["tmux_pane_id"])}
        if "tmux_socket" in session.endpoints:
            data["tmux"]["socket"] = nonempty(session.endpoints["tmux_socket"])
    return validate_registration(data)


def discover_session(
    target: Target,
    adapters: Mapping[str, Harness],
    environment: Mapping[str, str],
    *,
    harness: str | None = None,
    session_id: str | None = None,
    endpoints: Mapping[str, str] | None = None,
    native_endpoints: Mapping[str, Mapping[str, str]] | None = None,
    hook: str | None = None,
    hook_payload: Mapping | None = None,
    no_tmux: bool = False,
) -> NativeSession:
    """Select exactly one verified discovery, or a fully explicit native identity.

    A different explicit native ID is never enriched with caller endpoints.
    Hook discovery must include stable runtime process evidence from the adapter.
    """
    from .harnesses.base import DiscoverRequest, Unsupported

    if hook and harness and hook != harness:
        raise invalid("hook and harness disagree")
    selected = hook or harness
    overrides = native_endpoints or {}
    if selected and any(name != selected and fields for name, fields in overrides.items()):
        raise invalid("endpoint options belong to a different harness")
    explicit = dict(endpoints or {})
    if no_tmux:
        explicit = {k: v for k, v in explicit.items() if not k.startswith("tmux_")}
    results = []
    for name, adapter in adapters.items():
        if selected and name != selected:
            continue
        result = adapter.discover(
            DiscoverRequest(
                target.launch_directory,
                dict(environment),
                session_id,
                {**explicit, **overrides.get(name, {})},
                hook_payload,
            )
        )
        if isinstance(result, Unsupported):
            continue
        native = result.session
        if (
            not result.evidence
            or native.harness != name
            or native.launch_directory.resolve() != target.launch_directory
        ):
            raise invalid("discovery has no verified identity or disagrees with the launch target")
        if session_id and native.session_id != session_id:
            # Keep the explicit identity; discard every automatically discovered endpoint.
            continue
        if not native.owner:
            raise GitHarnessError(
                "uncertain_owner", "discovery has no runtime ownership evidence", ExitCode.UNCERTAIN
            )
        results.append(native)
    if len(results) > 1:
        raise GitHarnessError(
            "ambiguous_discovery", "multiple current sessions were discovered", ExitCode.CONFLICT
        )
    if results:
        native = results[0]
        merged = {**native.endpoints, **explicit, **overrides.get(native.harness, {})}
        if no_tmux:
            merged = {k: v for k, v in merged.items() if not k.startswith("tmux_")}
        return NativeSession(
            native.harness,
            native.session_id,
            target.launch_directory,
            merged,
            history_path=native.history_path,
            owner=native.owner,
            runtime_context=native.runtime_context,
            history_context=native.history_context,
        )
    if selected and session_id and not hook:
        return NativeSession(
            selected,
            session_id,
            target.launch_directory,
            {**explicit, **overrides.get(selected, {})},
        )
    raise GitHarnessError(
        "unsupported", "no verified current session discovery is available", ExitCode.UNSUPPORTED
    )


def check_registration(
    target: Target,
    adapters: Mapping[str, Harness],
    timeout: float,
    environment: Environment | None = None,
) -> dict:
    """Read only. Neither a saved descriptor nor OS proof establishes reachability."""
    from .harnesses.base import Activity, ProbeRequest, ProbeResult, probe_reason
    from .history import HistoryStore
    from .processes import read_workers
    from .runtime import Budget

    budget = Budget(timeout)
    last = None
    reason = None
    available, status = None, Activity.UNKNOWN
    descriptor_captured = False
    try:
        budget.remaining()
        data = read_registration(target)
        last = data
        descriptor_captured = True
        if "session_id" not in data[data["harness"]]:
            raise GitHarnessError(
                "native_pending", "Native has not selected a conversation", ExitCode.UNAVAILABLE
            )
        try:
            native = current_session(target, adapters, budget.remaining(), data=data)
        except GitHarnessError as error:
            adapter = adapters.get(data["harness"])
            if (
                error.code not in {"native_unavailable", "uncertain_owner"}
                or adapter is None
                or adapter.name != data["harness"]
                or not adapter.capabilities.probe_after_exit
            ):
                raise
            # A read locator can query an independently surviving Native backend.
            # It supplies no frontend/process authority and is never used by SEND.
            native = native_session(target, data)
        adapter = adapters[native.harness]
        result = adapter.probe(
            ProbeRequest(native, budget.remaining(), registration_path=target.path)
        )
        if (
            isinstance(result, ProbeResult)
            and isinstance(result.status, Activity)
            and (result.available is None or type(result.available) is bool)
        ):
            available, status = result.available, result.status
            reason = probe_reason(result)
        budget.remaining()
        after = read_registration(target)
        last = after
        if not same_registration(data, after):
            available, status, reason = None, Activity.UNKNOWN, None
    except FileNotFoundError:
        available, status, reason = None, Activity.UNKNOWN, None
    except GitHarnessError as error:
        if error.code == "invalid_trigger_config" or (
            error.code == "invalid_registration" and not descriptor_captured
        ):
            raise
        available, status, reason = None, Activity.UNKNOWN, None
    except (OSError, ValueError, TypeError, subprocess.SubprocessError):
        available, status, reason = None, Activity.UNKNOWN, None
    if last is None:
        raise GitHarnessError(
            "uncertain_snapshot", "no complete valid registration snapshot", ExitCode.UNCERTAIN
        )
    data = last
    if available is None:
        status = Activity.UNKNOWN
    transports = [{"name": "native", "available": available}]
    if "tmux" in data:
        transports.append({"name": "tmux", "available": None})
    report = {
        "reason": reason,
        "target": str(target.path),
        "agent_id": data["agent_id"],
        "harness": data["harness"],
        "session_id": data[data["harness"]].get("session_id"),
        "available": available,
        "status": str(status),
        "transports": transports,
        "watchers": read_workers(target, "watchers"),
        "timers": read_workers(target, "timers"),
        "history": HistoryStore(target, environment).status(),
    }

    if data.get("triggers"):
        from .triggers import summaries

        report["saved_triggers"] = summaries(target, data, report)
    if time.monotonic() > budget.deadline:
        report.update(available=None, status=str(Activity.UNKNOWN), reason=None)
        report["transports"][0]["available"] = None
    return report
