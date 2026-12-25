"""Native-owned current-TUI observations, captured origin and conservative probes.

No service, credential store or terminal-input authority. An empty/changed ID
withdraws the old view; legacy Core replacement stays conservative while the
same native process is alive. Current-ID source is the native status command.
"""

import contextlib
import hashlib
import json
import math
import os
import stat
import time
import uuid
from dataclasses import asdict, dataclass, replace
from pathlib import Path

import psutil

from ...defaults import DEFAULTS, Environment
from ...history import HistoryConflict
from ...processes import ProcessIdentity
from ...runtime import Budget, private_runtime
from ...session import (
    NativeSession,
    RuntimeOwner,
    Target,
    atomic_json,
    mutation_lock,
    process_alive,
    resolve_target,
)
from ...validation import duration
from ..base import Activity, DiscoverResult, ProbeResult
from . import native, read_context
from .history import _warn_fields, session_id

REGISTRATION = "_GIT_HARNESS_ANTIGRAVITY_REGISTRATION"
LIMIT = 1024 * 1024
_process = psutil.Process


def _view_path(target, identity):
    name = hashlib.sha256(f"{identity.pid}:{identity.created_at.hex()}".encode()).hexdigest()
    return target.runtime_directory / ("antigravity-" + name + ".json")


def _json(path):
    fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | getattr(os, "O_NOFOLLOW", 0))
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_size > LIMIT:
            raise HistoryConflict("Antigravity integration metadata is not a bounded regular file")
        with os.fdopen(os.dup(fd), "rb") as stream:
            raw = stream.read(LIMIT + 1)
    finally:
        os.close(fd)
    if len(raw) > LIMIT:
        raise HistoryConflict("Antigravity integration metadata exceeds limit")
    value = json.loads(raw)
    if not isinstance(value, dict):
        raise HistoryConflict("Antigravity integration metadata is invalid")
    return value


def selected(cwd, environment):
    explicit = environment.get(REGISTRATION)
    if explicit is not None:
        path = Path(explicit)
        if not path.is_absolute() or str(path.resolve()) != explicit:
            raise HistoryConflict("Antigravity selected Core file is invalid")
        return Target(path, cwd)
    return resolve_target(DEFAULTS.target, cwd, Environment.from_environ(environment), create=True)


def native_parent():
    """Actual native ancestry/environment, never a later caller's HOME/cwd."""
    if not native.SUPPORTED:
        raise HistoryConflict("Antigravity native platform is unverified")
    process = _process(os.getppid())
    for _ in range(8):
        try:
            native.executable(process)
            break
        except (OSError, ValueError, psutil.Error):
            pass
        process = process.parent()
        if process is None:
            raise HistoryConflict("Antigravity native callback parent is missing")
    else:
        raise HistoryConflict("Antigravity native callback parent is unverified")
    cwd = Path(process.cwd()).resolve(strict=True)
    if process.uids().real != os.geteuid():
        raise HistoryConflict("Antigravity callback workspace differs from native origin")
    environment = process.environ()
    home = Path(environment["HOME"])
    if not home.is_absolute():
        raise HistoryConflict("Antigravity native HOME is invalid")
    return process, cwd, home.resolve(strict=True), environment


def parent(payload):
    process, cwd, home, environment = native_parent()
    if payload.get("cwd") != str(cwd):
        raise HistoryConflict("Antigravity callback workspace differs from native origin")
    return process, cwd, home, environment


@dataclass(frozen=True)
class _CallbackOrigin:
    process: ProcessIdentity
    callback: ProcessIdentity
    cwd: Path
    home: Path
    target: Path
    executable: Path


def _parent_from_origin(origin):
    """Recheck this invocation's live native origin before current owner validation."""
    if not isinstance(origin, _CallbackOrigin):
        raise HistoryConflict("Antigravity callback origin is unverified")
    ancestor = _process(os.getppid())
    for _ in range(8):
        if ancestor.pid == origin.process.pid:
            break
        ancestor = ancestor.parent()
        if ancestor is None:
            raise HistoryConflict("Antigravity callback ancestor changed")
    else:
        raise HistoryConflict("Antigravity callback ancestor is unverified")
    process = _process(origin.process.pid)
    try:
        executable = native.executable(process)
    except (OSError, ValueError, psutil.Error) as error:
        raise HistoryConflict("Antigravity callback executable is unverified") from error
    if (
        ProcessIdentity(process.pid, process.create_time()) != origin.process
        or process.uids().real != os.geteuid()
        or Path(process.cwd()).resolve(strict=True) != origin.cwd
        or executable != origin.executable
    ):
        raise HistoryConflict("Antigravity callback native origin changed")
    environment = process.environ()
    home = Path(environment["HOME"])
    if not home.is_absolute() or home.resolve(strict=True) != origin.home:
        raise HistoryConflict("Antigravity callback native HOME changed")
    return process, origin.cwd, origin.home, environment


def observe(payload, timeout=1.0):
    return _observe(payload, timeout)[0]


def _observe(payload, timeout=1.0):
    """Called by native statusLine only. Publish no identity for an unstarted UI."""
    budget = Budget(timeout)
    phases = {"parent_ms": None, "prepare_ms": None, "lock_ms": None, "lock_entered": False}
    phase, phase_started = 0, None
    try:
        if not isinstance(payload, dict):
            raise HistoryConflict("Antigravity status payload is unverified")
        _warn_fields(
            payload,
            {
                "cwd",
                "conversation_id",
                "session_id",
                "agent_state",
                "model",
                "version",
                "cost",
                "context_window",
                "workspace",
            },
            ("version", "model", "agent_state"),
            operation="status observation",
        )
        phase = 1
        phase_started = time.monotonic()
        process, cwd, home, environment = parent(payload)
        now = time.monotonic()
        phases["parent_ms"] = int((now - phase_started) * 1000)
        phase, phase_started = 2, now
        sid = payload.get("conversation_id")
        if sid != "":
            session_id(sid)
        if payload.get("session_id", sid) != sid:
            raise HistoryConflict("Antigravity status identity aliases disagree")
        identity = ProcessIdentity(process.pid, process.create_time())
        executable = native.executable(process)
        callback = _process(os.getpid())
        stamp = (callback.create_time(), callback.pid)
        target = selected(cwd, environment)
        target.path.parent.mkdir(parents=True, exist_ok=True)
        private_runtime(target)
        path = _view_path(target, identity)
        now = time.monotonic()
        phases["prepare_ms"] = int((now - phase_started) * 1000)
        phase, phase_started = 3, now
        with mutation_lock(target, budget.remaining()):
            phases["lock_entered"] = True
            previous = _json(path) if path.exists() else None
            if previous and tuple(previous["callback"]) >= stamp:
                return None, None  # Delayed/duplicate observation cannot revive an older view.
            generation = (
                previous["generation"]
                if previous and previous["native_id"] == sid
                else uuid.uuid4().hex
            )
            # Keep the original v1 authority shape for this unchanged generation.
            capture_executable = not (
                previous and previous["generation"] == generation and "executable" not in previous
            )
            model_id = (
                payload["model"].get("id") if isinstance(payload.get("model"), dict) else None
            )
            value = {
                "version": 1,
                "native_id": sid,
                "process": asdict(identity),
                "executable": str(executable),
                "cwd": str(cwd),
                "home": str(home),
                "target": str(target.path),
                "generation": generation,
                "callback": list(stamp),
                "state": payload.get("agent_state"),
                "model_id": model_id if isinstance(model_id, str) else None,
            }
            if not capture_executable:
                value.pop("executable")
            if previous and "checkpoint" in previous:
                # First original Core authority stays immutable across same-process switches.
                value["checkpoint"] = previous["checkpoint"]
            if previous and previous["generation"] == generation and "pending_stop" in previous:
                value["pending_stop"] = previous["pending_stop"]
            atomic_json(path, value)
        now = time.monotonic()
        phases["lock_ms"] = int((now - phase_started) * 1000)
        phase, phase_started = 4, now
        if not sid:
            return None, None
        context = {
            "version": 1,
            "native_id": sid,
            "home": str(home),
            "target": str(target.path),
            "view": str(path),
            "generation": generation,
            "process": asdict(identity),
            "executable": str(executable),
        }
        if not capture_executable:
            context.pop("executable")
        owner_context = "antigravity-owned-v1:" + json.dumps(
            context, sort_keys=True, separators=(",", ":")
        )
        session = NativeSession(
            "antigravity",
            sid,
            cwd,
            history_path=home / ".gemini/antigravity-cli/conversations" / (sid + ".db"),
            owner=RuntimeOwner("", identity, owner_context),
            history_context=read_context.encode(
                NativeSession("antigravity", sid, cwd),
                home,
                client_version=payload.get("version")
                if isinstance(payload.get("version"), str)
                and payload["version"]
                and "\0" not in payload["version"]
                else None,
            ),
        )
        session = read_context.captured(session, target, environment, budget)
        if environment.get("TMUX_PANE"):
            from ...tmux import TmuxTransport

            # Optional pane discovery must leave time for ordinary registration.
            endpoints = TmuxTransport().discover_current(
                session, environment, min(0.1, budget.remaining() / 4)
            )
            session = replace(session, endpoints=endpoints)
        return (
            DiscoverResult(
                session, ("native statusLine ID", "pinned original parent", "captured profile")
            ),
            _CallbackOrigin(
                identity, ProcessIdentity(stamp[1], stamp[0]), cwd, home, target.path, executable
            ),
        )
    except Exception as error:
        # Only fixed timings of work already performed; never replace the error.
        with contextlib.suppress(Exception):
            if phase in (1, 2, 3):
                phases[("parent_ms", "prepare_ms", "lock_ms")[phase - 1]] = int(
                    (time.monotonic() - phase_started) * 1000
                )
            error._antigravity_observe = {"phase": phase, **phases}
        raise


def context(session):
    prefix = "antigravity-owned-v1:"
    if session.owner is None or not session.owner.runtime_id.startswith(prefix):
        raise HistoryConflict("Antigravity captured original owner is missing")
    if len(session.owner.runtime_id.encode()) > 65536:
        raise HistoryConflict("Antigravity captured original owner exceeds limit")
    value = json.loads(session.owner.runtime_id[len(prefix) :])
    if not isinstance(value, dict) or set(value) - {"executable"} != {
        "version",
        "native_id",
        "home",
        "target",
        "view",
        "generation",
        "process",
    }:
        raise HistoryConflict("Antigravity captured origin is missing")
    if value["version"] != 1 or value["native_id"] != session_id(session.session_id):
        raise HistoryConflict("Antigravity captured identity differs")
    for key in ("home", "target", "view", "executable"):
        if key in value and (not isinstance(value[key], str) or not Path(value[key]).is_absolute()):
            raise HistoryConflict("Antigravity captured path is invalid")
    process = value["process"]
    try:
        generation = value["generation"]
        if not isinstance(generation, str) or uuid.UUID(hex=generation).hex != generation:
            raise ValueError
    except ValueError as error:
        raise HistoryConflict("Antigravity captured generation is invalid") from error
    if (
        not isinstance(process, dict)
        or set(process) != {"pid", "created_at"}
        or type(process["pid"]) is not int
        or process["pid"] <= 0
        or type(process["created_at"]) not in (int, float)
        or not math.isfinite(process["created_at"])
        or process["created_at"] <= 0
    ):
        raise HistoryConflict("Antigravity captured process or generation is invalid")
    identity = ProcessIdentity(process["pid"], float(process["created_at"]))
    target = Target(Path(value["target"]), session.launch_directory)
    if Path(value["view"]) != _view_path(target, identity):
        raise HistoryConflict("Antigravity captured view locator differs")
    expected = (
        Path(value["home"]) / ".gemini/antigravity-cli/conversations" / (session.session_id + ".db")
    )
    # Core restores opaque context; transient NativeSession locators are not
    # persisted independently. Reconstruct from the original captured HOME/ID.
    if session.history_path is not None and session.history_path != expected:
        raise HistoryConflict("Antigravity captured history path differs")
    if read_context.home(session) != Path(value["home"]):
        raise HistoryConflict("Antigravity captured history profile differs from original owner")
    if asdict(session.owner.process) != process:
        raise HistoryConflict("Antigravity captured original process differs")
    return value


def effective_status(process, cwd, home):
    """Validate the original Native process's session override before HOME defaults."""
    arguments = process.cmdline()[1:]
    overrides = []
    index = 0
    while index < len(arguments):
        argument = arguments[index]
        if argument == "--":
            break
        if argument in {"--settings", "-settings"}:
            index += 1
            if index == len(arguments):
                raise HistoryConflict("Antigravity session settings argument is missing")
            overrides.append(arguments[index])
        elif argument.startswith(("--settings=", "-settings=")):
            overrides.append(argument.split("=", 1)[1])
        index += 1
    if len(overrides) > 1:
        raise HistoryConflict("Antigravity repeated session settings are unverified")
    value = {}
    if overrides:
        selected = overrides[0]
        if not selected or len(selected.encode()) > LIMIT:
            raise HistoryConflict("Antigravity session settings exceed limit")
        if selected.lstrip().startswith("{"):
            value = json.loads(selected)
            if not isinstance(value, dict):
                raise HistoryConflict("Antigravity session settings are invalid")
        else:
            path = Path(selected)
            if not path.is_absolute():
                path = cwd / path
            value = _json(path.resolve(strict=True))
    if "statusLine" not in value:
        path = home / ".gemini/antigravity-cli/settings.json"
        value = _json(path.resolve(strict=True))
    return value.get("statusLine")


def current(session, timeout):
    if session.runtime_context is not None:
        return current_selected(session, timeout)
    budget = Budget(timeout)
    value = context(session)
    if session.owner is None or asdict(session.owner.process) != value["process"]:
        raise HistoryConflict("Antigravity captured owner differs")
    if process_alive(session.owner.process) is False:
        return ProbeResult(False, Activity.OFFLINE, "original Antigravity process ended")
    process = _process(session.owner.process.pid)
    if not native._same(process, session):
        raise HistoryConflict("Antigravity current native owner is unverified")
    try:
        executable = native.executable(process)
    except (OSError, ValueError, psutil.Error) as error:
        raise HistoryConflict("Antigravity current executable is unverified") from error
    if "executable" in value and executable != Path(value["executable"]):
        raise HistoryConflict("Antigravity current executable path changed")
    view = _json(Path(value["view"]))
    if any(
        view.get(key) != value[key]
        for key in (
            "native_id",
            "process",
            "home",
            "target",
            "generation",
        )
    ) or view.get("cwd") != str(session.launch_directory):
        raise HistoryConflict("Antigravity current conversation changed or became unknown")
    if "executable" in value and view.get("executable") != value["executable"]:
        raise HistoryConflict("Antigravity captured executable view changed")
    status = effective_status(process, session.launch_directory, Path(value["home"]))
    from .configuration import managed_arguments

    args = managed_arguments(status.get("command")) if isinstance(status, dict) else None
    if (
        not isinstance(status, dict)
        or status.get("enabled", True) is not True
        or args is None
        or len(args) != 2
        or args[0] != "--delegate"
    ):
        raise HistoryConflict("Antigravity current-ID integration is disabled or changed")
    budget.remaining()
    if view != _json(Path(value["view"])) or not native._same(process, session):
        raise HistoryConflict("Antigravity native view changed during observation")
    state = view.get("state")
    activity = {
        "idle": Activity.IDLE,
        "working": Activity.BUSY,
        "tool_use": Activity.BUSY,
        "reviewing": Activity.WAITING,
    }.get(state, Activity.UNKNOWN)
    return ProbeResult(
        True if activity != Activity.UNKNOWN else None,
        activity,
        "native current-ID observation",
        safe_queue=state in {"idle", "working"},
    )


def selected_model(session, timeout):
    """Read the selected ID from the same verified native status observation."""
    if session.runtime_context is not None:
        if current_selected(session, timeout).available is not True:
            raise HistoryConflict("Antigravity current selected model is unavailable")
        model = session.endpoints.get("model_id")
        if not isinstance(model, str) or not model:
            raise HistoryConflict("Antigravity current selected model is unavailable")
        return model
    budget = Budget(timeout)
    path = Path(context(session)["view"])
    view = _json(path)
    if current(session, budget.remaining()).available is not True:
        raise HistoryConflict("Antigravity current selected model owner is unavailable")
    if view != _json(path):
        raise HistoryConflict("Antigravity selected model changed during observation")
    model = view.get("model_id")
    if not isinstance(model, str) or not model:
        raise HistoryConflict("Antigravity current selected model is unavailable")
    return model


def require_inactive_profile(target, home, owners=(), *, executable=None, budget=None):
    """Check actual known original owners/views for this target/profile only.

    Optional writer check also finds normal Native clients for this exact HOME.
    No new registry or file-existence inactivity claim.
    An unstarted TUI with an empty ID is still a writer while its process lives.
    """
    from ...session import read_registration, registered_owner

    active_message = (
        "Cannot switch while another session is using this profile. Close it normally, then retry."
    )
    unknown_message = (
        "Cannot switch: profile use could not be verified. Check other sessions before retrying."
    )

    def inactive(identity):
        alive = process_alive(identity)
        if alive is not False:
            raise HistoryConflict(
                "Antigravity known native writer is active or unknown",
                user_message=active_message if alive is True else unknown_message,
            )

    for identity in owners:
        inactive(identity)
    for path in target.runtime_directory.glob("antigravity-*.json"):
        value = _json(path)
        if value.get("home") != str(home.resolve()):
            continue
        process = value.get("process")
        if not isinstance(process, dict) or set(process) != {"pid", "created_at"}:
            raise HistoryConflict("Antigravity known writer metadata is invalid")
        inactive(ProcessIdentity(**process))
    if target.path.exists():
        data = read_registration(target)
        if data["harness"] == "antigravity":
            owner, alive = registered_owner(target, data)
            if owner is None or alive is not False:
                raise HistoryConflict(
                    "Antigravity registered writer is active or unknown",
                    user_message=active_message
                    if owner is not None and alive is True
                    else unknown_message,
                )

    if executable is not None:
        # Another workspace can share the same Native profile/index/cache.
        # Match only known Native client identities; never inspect other stores.
        try:
            for process in psutil.process_iter(["exe", "name", "uids"]):
                if budget is not None:
                    budget.remaining()
                info = process.info
                if info.get("exe") != str(executable) and str(info.get("name", "")).lower() not in {
                    "agy",
                    "antigravity",
                }:
                    continue
                uids = info.get("uids")
                if uids is None:
                    raise HistoryConflict("Antigravity native writer identity is unknown")
                if uids.real != os.geteuid():
                    continue
                try:
                    selected_home = process.environ().get("HOME")
                    if not selected_home or not Path(selected_home).is_absolute():
                        raise HistoryConflict("Antigravity native writer profile is unknown")
                    if Path(selected_home).resolve() == home.resolve():
                        raise HistoryConflict(
                            "Antigravity native destination profile is active",
                            user_message=active_message,
                        )
                except (psutil.NoSuchProcess, psutil.ZombieProcess):
                    continue
        except psutil.Error as error:
            raise HistoryConflict(
                "Antigravity native profile inactivity is unknown", user_message=unknown_message
            ) from error


def _selected_data(session):
    """Ephemeral target association only; no saved PID/generation/view file."""
    from ...session import _object, read_registration

    value = json.loads(session.runtime_context, object_pairs_hook=_object)
    if not isinstance(value, dict) or set(value) != {"target"}:
        raise HistoryConflict("Antigravity current target is invalid")
    path = Path(value["target"])
    if not path.is_absolute() or path.resolve() != path:
        raise HistoryConflict("Antigravity current target is invalid")
    target = Target(path, session.launch_directory)
    data = read_registration(target)
    if (
        data["harness"] != "antigravity"
        or data["antigravity"].get("session_id") != session.session_id
        or {key: value for key, value in data["antigravity"].items() if key != "session_id"}
        != dict(session.endpoints)
        or session.owner is None or data["agent_id"] != session.owner.agent_id
    ):
        raise HistoryConflict("Antigravity selected conversation changed")
    return data


def current_selected(session, timeout):
    """Read last Native status only after verifying the actual current endpoint."""
    budget = Budget(timeout)
    data = _selected_data(session)
    if process_alive(session.owner.process) is not True:
        raise HistoryConflict("Antigravity current process is unavailable")
    process = _process(session.owner.process.pid)
    native.executable(process)
    if not native._same(process, session):
        raise HistoryConflict("Antigravity current process changed")
    home = read_context.home(session)
    environment = process.environ()
    if Path(environment["HOME"]).resolve(strict=True) != home:
        raise HistoryConflict("Antigravity current profile changed")
    if native._address(process, session, home) != session.endpoints["api_address"]:
        raise HistoryConflict("Antigravity current endpoint changed")
    target = json.loads(session.runtime_context)["target"]
    if environment.get(REGISTRATION, target) != target:
        raise HistoryConflict("Antigravity current target changed")
    from .configuration import managed_arguments

    status = effective_status(process, session.launch_directory, home)
    arguments = managed_arguments(status.get("command")) if isinstance(status, dict) else None
    if (
        not isinstance(status, dict) or status.get("enabled", True) is not True
        or arguments is None or len(arguments) != 2 or arguments[0] != "--delegate"
    ):
        raise HistoryConflict("Antigravity current-ID integration is disabled or changed")
    budget.remaining()
    if _selected_data(session) != data:
        raise HistoryConflict("Antigravity selected conversation changed")
    state = session.endpoints.get("agent_state")
    activity = {
        "idle": Activity.IDLE, "working": Activity.BUSY,
        "tool_use": Activity.BUSY, "reviewing": Activity.WAITING,
    }.get(state, Activity.UNKNOWN)
    return ProbeResult(
        True if activity != Activity.UNKNOWN else None, activity,
        "current Native endpoint and last status observation",
        safe_queue=state in {"idle", "working"},
    )


def discover_current(request):
    """Find the Native listener for the selected standalone endpoint/profile."""
    from ...session import read_registration
    from .addressing import address

    budget = Budget(duration(DEFAULTS.timeout) if request.timeout is None else request.timeout)
    target = Target(request.registration_path, request.launch_directory)
    data = read_registration(target)
    record = data["antigravity"]
    if data["harness"] != "antigravity" or record.get("session_id") != request.session_id:
        raise HistoryConflict("Antigravity selected conversation changed")
    endpoint = address(record.get("api_address"))
    candidate = NativeSession(
        "antigravity", session_id(request.session_id), request.launch_directory,
        endpoints={key: value for key, value in record.items() if key != "session_id"},
        history_context=request.history_context,
    )
    home = read_context.home(candidate)
    matches = []
    for process in psutil.process_iter(["exe", "name", "uids"]):
        budget.remaining()
        info = process.info
        if (
            str(info.get("name", "")).lower() not in {"agy", "antigravity"}
            and Path(info.get("exe") or "").name not in {"agy", "antigravity"}
        ):
            continue
        if info.get("uids") is None or info["uids"].real != os.geteuid():
            continue
        try:
            if Path(process.cwd()).resolve(strict=True) != request.launch_directory:
                continue
            environment = process.environ()
            if Path(environment["HOME"]).resolve(strict=True) != home:
                continue
            native.executable(process)
            identity = ProcessIdentity(process.pid, process.create_time())
            if native._address(process, candidate, home) != endpoint:
                continue
            found = replace(
                candidate, owner=RuntimeOwner(data["agent_id"], identity),
                runtime_context=json.dumps({"target": str(target.path)}, separators=(",", ":")),
            )
            current_selected(found, budget.remaining())
            matches.append(found)
        except (psutil.NoSuchProcess, psutil.ZombieProcess):
            continue
        except (ValueError, OSError):
            continue
    if len(matches) != 1 or read_registration(target) != data:
        raise HistoryConflict("Antigravity current standalone frontend is unavailable or ambiguous")
    return DiscoverResult(matches[0], ("current Native listener", "selected standalone frontend"))
