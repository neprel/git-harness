"""Native-owned current-TUI observations, captured origin and conservative probes.

The Native status command observes SID/state. Only the selected originating
endpoint can refresh addressing; no generation, callback-order or view ledger.
"""

import json
import os
import stat
from dataclasses import dataclass, replace
from pathlib import Path

import psutil

from ...defaults import DEFAULTS, Environment
from ...errors import GitHarnessError
from ...history import HistoryConflict
from ...processes import ProcessIdentity
from ...runtime import Budget
from ...session import (
    NativeSession,
    RuntimeOwner,
    Target,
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
    cwd: Path
    home: Path
    target: Path
    executable: Path
    api_address: str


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
    if native._address(process, None, origin.home) != origin.api_address:
        raise HistoryConflict("Antigravity callback Native endpoint changed")
    return process, origin.cwd, origin.home, environment


def observe(payload, timeout=1.0):
    return _observe(payload, timeout)[0]


def _observe(payload, timeout=1.0):
    """Read actual Native status and endpoint; discovery writes no sidecar."""
    budget = Budget(timeout)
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
    process, cwd, home, environment = parent(payload)
    sid = payload.get("conversation_id")
    if sid != "":
        session_id(sid)
    if payload.get("session_id", sid) != sid:
        raise HistoryConflict("Antigravity status identity aliases disagree")
    identity = ProcessIdentity(process.pid, process.create_time())
    executable = native.executable(process)
    target = selected(cwd, environment)
    endpoint = native._address(process, None, home)
    origin = _CallbackOrigin(identity, cwd, home, target.path, executable, endpoint)
    _parent_from_origin(origin)
    budget.remaining()
    if sid == "":
        return None, origin
    from .addressing import STATES

    endpoints = {"api_address": endpoint}
    model = payload.get("model")
    model_id = model.get("id") if isinstance(model, dict) else None
    state = payload.get("agent_state")
    if (
        isinstance(model_id, str)
        and model_id
        and "\0" not in model_id
        and isinstance(state, str)
        and state in STATES
    ):
        endpoints.update(model_id=model_id, agent_state=state)
    observed = NativeSession(
        "antigravity",
        sid,
        cwd,
        endpoints,
        history_path=home / ".gemini/antigravity-cli/conversations" / (sid + ".db"),
        owner=RuntimeOwner("", identity),
        history_context=read_context.encode(
            NativeSession("antigravity", sid, cwd),
            home,
            client_version=payload.get("version")
            if isinstance(payload.get("version"), str)
            and payload["version"]
            and "\0" not in payload["version"]
            else None,
        ),
        runtime_context=json.dumps({"target": str(target.path)}, separators=(",", ":")),
    )
    try:
        observed = read_context.captured(observed, target, environment, budget)
    except (OSError, ValueError, GitHarnessError) as error:
        from ...diagnostics import warn_exception

        warn_exception("warning: Antigravity captured read origin is unavailable", error)
    if environment.get("TMUX_PANE"):
        from ...tmux import TmuxTransport

        observed = replace(
            observed,
            endpoints={
                **observed.endpoints,
                **TmuxTransport().discover_current(
                    observed,
                    environment,
                    min(0.1, budget.remaining() / 4),
                ),
            },
        )
    budget.remaining()
    return (
        DiscoverResult(observed, ("Native statusLine SID", "actual originating endpoint")),
        origin,
    )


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
    return current_selected(session, timeout)


def selected_model(session, timeout):
    """Use only the selected Native model after current endpoint validation."""
    if current_selected(session, timeout).available is not True:
        raise HistoryConflict("Antigravity current selected model is unavailable")
    model = session.endpoints.get("model_id")
    if not isinstance(model, str) or not model:
        raise HistoryConflict("Antigravity current selected model is unavailable")
    return model


def require_inactive_profile(target, home, owners=(), *, executable=None, budget=None):
    """Check actual known original owners/views for this target/profile only.

    Optional writer check also finds normal Native clients for this exact HOME.
    No new registry or file-existence inactivity claim.
    An unstarted TUI with an empty ID is still a writer while its process lives.
    """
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


def _selected_data(session, registration_path=None):
    """Ephemeral target association only; no saved PID/generation/view file."""
    from ...session import _object, action_endpoints, read_registration

    value = json.loads(session.runtime_context, object_pairs_hook=_object)
    if not isinstance(value, dict) or set(value) != {"target"}:
        raise HistoryConflict("Antigravity current target is invalid")
    path = Path(value["target"])
    if not path.is_absolute() or path.resolve() != path:
        raise HistoryConflict("Antigravity current target is invalid")
    if registration_path is not None and registration_path.resolve() != path:
        raise HistoryConflict("Antigravity requested target differs from current origin")
    target = Target(path, session.launch_directory)
    data = read_registration(target)
    if (
        data["harness"] != "antigravity"
        or data["antigravity"].get("session_id") != session.session_id
        or action_endpoints(data["antigravity"])
        != {key: value for key, value in session.endpoints.items() if not key.startswith("tmux_")}
        or session.owner is None
        or data["agent_id"] != session.owner.agent_id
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
    if selected(session.launch_directory, environment).path != Path(target):
        raise HistoryConflict("Antigravity current target changed")
    from .configuration import managed_arguments

    status = effective_status(process, session.launch_directory, home)
    arguments = managed_arguments(status.get("command")) if isinstance(status, dict) else None
    if (
        not isinstance(status, dict)
        or status.get("enabled", True) is not True
        or arguments is None
        or len(arguments) != 2
        or arguments[0] != "--delegate"
    ):
        raise HistoryConflict("Antigravity current-ID integration is disabled or changed")
    budget.remaining()
    if _selected_data(session) != data:
        raise HistoryConflict("Antigravity selected conversation changed")
    state = session.endpoints.get("agent_state")
    activity = {
        "idle": Activity.IDLE,
        "working": Activity.BUSY,
        "tool_use": Activity.BUSY,
        "reviewing": Activity.WAITING,
    }.get(state, Activity.UNKNOWN)
    return ProbeResult(
        True if activity != Activity.UNKNOWN else None,
        activity,
        "current Native endpoint and last status observation",
        safe_queue=state in {"idle", "working"},
    )


def discover_current(request):
    """Find the Native listener for the selected standalone endpoint/profile."""
    from ...session import action_endpoints, read_registration
    from .addressing import address

    budget = Budget(duration(DEFAULTS.timeout) if request.timeout is None else request.timeout)
    target = Target(request.registration_path, request.launch_directory)
    data = read_registration(target)
    record = data["antigravity"]
    if data["harness"] != "antigravity" or record.get("session_id") != request.session_id:
        raise HistoryConflict("Antigravity selected conversation changed")
    endpoint = address(record.get("api_address"))
    candidate = NativeSession(
        "antigravity",
        session_id(request.session_id),
        request.launch_directory,
        endpoints=action_endpoints(record),
        history_context=request.history_context,
    )
    try:
        hint_home = read_context.home(candidate)
    except (OSError, ValueError, GitHarnessError):
        hint_home = None  # Read metadata is not current action admission.
    matches = []
    for process in psutil.process_iter(["exe", "name", "uids"]):
        budget.remaining()
        info = process.info
        if str(info.get("name", "")).lower() not in {"agy", "antigravity"} and Path(
            info.get("exe") or ""
        ).name not in {"agy", "antigravity"}:
            continue
        if info.get("uids") is None or info["uids"].real != os.geteuid():
            continue
        try:
            if Path(process.cwd()).resolve(strict=True) != request.launch_directory:
                continue
            environment = process.environ()
            home = Path(environment["HOME"]).resolve(strict=True)
            if not Path(environment["HOME"]).is_absolute() or (
                hint_home is not None and home != hint_home
            ):
                continue
            native.executable(process)
            identity = ProcessIdentity(process.pid, process.create_time())
            if native._address(process, candidate, home) != endpoint:
                continue
            found = replace(
                candidate,
                history_context=(
                    candidate.history_context
                    if hint_home is not None
                    else read_context.encode(candidate, home)
                ),
                owner=RuntimeOwner(data["agent_id"], identity),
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
