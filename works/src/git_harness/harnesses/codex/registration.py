"""SessionStart bridge for an actual embedded TUI or shared-daemon native hook.

No public discovery/mode capability is advertised. A legacy process/SID owner is
not a conversation generation or an immutable receipt for a later SessionEnd.
"""

import os
import platform
import shutil
import sys
from dataclasses import replace
from pathlib import Path

import psutil

from ...defaults import DEFAULTS, Environment
from ...diagnostics import warning_scope
from ...errors import ExitCode, GitHarnessError
from ...processes import ProcessIdentity
from ...runtime import Budget
from ...session import (
    NativeSession,
    RuntimeOwner,
    Target,
    process_alive,
    read_registration,
    register,
    resolve_target,
)
from ...validation import duration
from ..base import DiscoverRequest, DiscoverResult
from . import read_context
from .adapter import Adapter
from .history import _json, _warn_fields, session_id
from .storage import _regular_file, _rollout_path, native_home

REGISTRATION = "_GIT_HARNESS_CODEX_REGISTRATION"
LIMIT = 1024 * 1024
# Pinned cli/src/main.rs Subcommand names/aliases. A bare token here is parsed
# as a native subcommand, not a TUI prompt, even after the global flags.
SUBCOMMANDS = frozenset(
    [
        "agents",
        "tcp-tunnel",
        "exec",
        "e",
        "review",
        "login",
        "logout",
        "mcp",
        "plugin",
        "app-server",
        "remote-control",
        "app",
        "completion",
        "update",
        "doctor",
        "sandbox",
        "debug",
        "execpolicy",
        "apply",
        "a",
        "resume",
        "queue",
        "archive",
        "delete",
        "migrate-rollouts",
        "migrate-nfs-db",
        "unarchive",
        "fork",
        "cloud",
        "cloud-tasks",
        "responses-api-proxy",
        "stdio-to-uds",
        "exec-server",
        "features",
    ]
)


def uncertain():
    return GitHarnessError(
        "uncertain_owner", "Codex native SessionStart identity is unverified", ExitCode.UNCERTAIN
    )


def selected_file(value):
    """Consume Core's canonical file selection without repeating path completion."""
    if not isinstance(value, str) or not value or "\0" in value:
        raise uncertain()
    path = Path(value)
    if (
        not path.is_absolute()
        or str(path.resolve()) != value
        or (path.exists() and not path.is_file())
        or path.is_symlink()
    ):
        raise uncertain()
    return path


def launch_environment(request):
    """Copy Core's exact file into a child environment; choose no native mode here."""
    return {**request.environment, REGISTRATION: str(selected_file(str(request.registration_path)))}


def _supported_platform():
    return platform.system() in {"Linux", "Darwin"}


def _parent():
    return psutil.Process(os.getppid())


def entry_matches(executable, arguments, cwd, environment):
    """Bind actual kernel executable to argv's native entry, including aliases."""
    if not arguments or not isinstance(arguments[0], str) or not arguments[0]:
        return False
    try:
        entry = Path(arguments[0])
        if not entry.is_absolute():
            if os.path.dirname(arguments[0]):
                entry = cwd / entry
            else:
                path = environment.get("PATH")
                if not isinstance(path, str):
                    return False
                # Resolve relative PATH entries in the actual process cwd, never
                # through the observer's ambient environment or launch directory.
                search = os.pathsep.join(str(cwd / folder) for folder in path.split(os.pathsep))
                selected = shutil.which(arguments[0], path=search)
                if selected is None:
                    return False
                entry = Path(selected)
        return entry.samefile(executable)
    except (OSError, ValueError):
        return False


def shared_mode(arguments):
    """Recognize the local daemon form; process/profile/socket checks still apply."""
    tail = tuple(arguments[1:])
    if tail[:3] != ("app-server", "--listen", "unix://"):
        return False
    flags = tail[3:]
    return len(flags) == len(set(flags)) and set(flags) <= {
        "--analytics-default-enabled",
        "--managed-daemon",
    }


def _mode(arguments, sid, source):
    # Only the new/resume forms actually observed with the embedded TUI. Unknown
    # options/subcommands are not inferred to be interactive from a process name.
    args = list(arguments[1:])
    if not args or args.pop(0) != "--no-daemon":
        return False
    resumed = bool(args and args[0] == "resume")
    if resumed:
        if len(args) < 2 or args[1] != sid:
            return False
        args = args[2:]
    if args and args[0] == "--no-alt-screen":
        args.pop(0)
    return (
        source == ("resume" if resumed else "startup")
        and len(args) <= 1
        and (not args or (bool(args[0]) and not args[0].startswith("-")))
        and (resumed or not args or args[0] not in SUBCOMMANDS)
    )


def _snapshot(parent):
    environment = parent.environ()
    # Retain only routing values, never native auth/config or the full environment.
    keys = (
        "HOME",
        "CODEX_HOME",
        "PATH",
        REGISTRATION,
        "GIT_HARNESS_DIR",
        "GIT_HARNESS_FILE",
        "TMUX",
        "TMUX_PANE",
    )
    return (
        ProcessIdentity(parent.pid, parent.create_time()),
        parent.uids().real,
        Path(parent.exe()),
        tuple(parent.cmdline()),
        Path(parent.cwd()).resolve(),
        {key: environment[key] for key in keys if key in environment},
    )


def _discover(request):
    if not _supported_platform():
        raise uncertain()
    payload = request.hook_payload
    if not isinstance(payload, dict) or payload.get("hook_event_name") != "SessionStart":
        raise uncertain()
    sid = session_id(payload.get("session_id"))
    if request.session_id not in (None, sid) or request.endpoints:
        raise uncertain()
    parent = _parent()
    snapshot = _snapshot(parent)
    identity, uid, executable, arguments, parent_cwd, environment = snapshot
    shared = shared_mode(arguments)
    cwd = request.launch_directory.resolve()
    if (
        uid != os.getuid()
        or process_alive(identity) is not True
        or (not shared and parent_cwd != cwd)
        or not isinstance(payload.get("cwd"), str)
        or not Path(payload["cwd"]).is_absolute()
        or Path(payload["cwd"]).resolve() != cwd
        or (
            payload.get("source") not in {"startup", "resume"}
            if shared
            else not _mode(arguments, sid, payload.get("source"))
        )
        or not entry_matches(executable, arguments, parent_cwd, environment)
    ):
        raise uncertain()
    with _regular_file(executable):
        pass
    for key in (REGISTRATION, "HOME", "CODEX_HOME", "GIT_HARNESS_DIR", "GIT_HARNESS_FILE"):
        if environment.get(key) != request.environment.get(key):
            raise uncertain()
    home = native_home(environment)
    value = payload.get("transcript_path")
    if not isinstance(value, str) or "\0" in value:
        raise uncertain()
    path = _rollout_path(home, Path(value))
    with _regular_file(path) as stream:
        raw = stream.readline(LIMIT + 1)
    if len(raw) > LIMIT or not raw.endswith(b"\n"):
        raise uncertain()
    first = _json(raw)
    meta = first.get("payload") if isinstance(first, dict) else None
    if (
        not isinstance(first, dict)
        or first.get("type") != "session_meta"
        or not isinstance(meta, dict)
        or meta.get("id", meta.get("session_id")) != sid
        or meta.get("session_id", sid) != sid
        # The shared daemon labels an actual TUI user thread as "vscode".
        # Its source label is a hint, not the verified SID/process/root binding.
        or (not shared and meta.get("source") != "cli")
        or meta.get("thread_source", "user") != "user"
        or not isinstance(meta.get("cwd"), str)
        or not Path(meta["cwd"]).is_absolute()
        or Path(meta["cwd"]).resolve() != cwd
        or meta.get("history_base") is not None
        or meta.get("subagent_history_start_ordinal") is not None
    ):
        raise uncertain()
    if REGISTRATION in environment:
        selected_file(environment[REGISTRATION])
    endpoints = {}
    if shared:
        from . import owned

        endpoint = home / "app-server-control/app-server-control.sock"
        owned.server(identity, endpoint, cwd, home, Budget(duration(DEFAULTS.timeout)))
        endpoints = {"socket": str(endpoint)}
    if (
        _snapshot(parent) != snapshot
        or process_alive(identity) is not True
        or not entry_matches(executable, arguments, parent_cwd, environment)
    ):
        raise uncertain()
    native = NativeSession(
        "codex",
        sid,
        cwd,
        endpoints=endpoints,
        history_path=path,
        owner=RuntimeOwner("", identity),
    )
    if not shared:
        from ...tmux import TmuxTransport

        native = replace(
            native,
            endpoints={
                **native.endpoints,
                **TmuxTransport().discover_current(native, environment, duration(DEFAULTS.timeout)),
            },
        )
    return DiscoverResult(
        replace(native, history_context=read_context.encode(native, home, meta.get("cli_version"))),
        ("verified native hook parent", "native rollout root", "fixed process/SID owner"),
    )


def discover_start(request):
    """Refuse unsupported contexts without mutating a target or starting a client."""
    try:
        return _discover(request)
    except (OSError, ValueError, RuntimeError, psutil.Error, GitHarnessError) as error:
        raise uncertain() from error


def register_start(request):
    """Use existing Core ownership checks, including first registration without a predecessor."""
    native = discover_start(request).session
    environment = request.environment
    if REGISTRATION in environment:
        target = Target(selected_file(environment[REGISTRATION]), native.launch_directory)
    else:
        target = resolve_target(
            DEFAULTS.target,
            native.launch_directory,
            Environment.from_environ(environment),
            create=True,
        )
    from .. import HARNESSES

    adapter = Adapter()
    before = read_registration(target) if target.path.exists() else None
    # Only the shared-daemon discovery branch above supplies a Native socket.
    # It identifies a backend serving several frontends, not the emitting TUI.
    # A callback may refresh the selected root but cannot choose another root.
    if (
        native.endpoints.get("socket")
        and before is not None
        and (
            before["harness"] != "codex"
            or before.get("codex", {}).get("session_id") != native.session_id
        )
    ):
        raise GitHarnessError(
            "owner_changed",
            "Codex shared-backend callback cannot select another conversation",
            ExitCode.CONFLICT,
        )
    return register(
        target,
        native,
        adapter,
        duration(DEFAULTS.timeout),
        adapters={**HARNESSES, adapter.name: adapter},
        select=False,
        expected_registration=before,
    )


def _unpaired_end_guard(operation):
    # Native End has no immutable Core label/receipt. Never look up today's
    # descriptor to fill it in, including when the same TUI has returned to A.
    raise GitHarnessError(
        "uncertain_owner",
        f"Codex automatic {operation} refused: SessionEnd has no paired original owner",
        ExitCode.UNCERTAIN,
    )


def end():
    """Attempt both guards, even after sync refusal; neither can authorize mutation."""
    for operation in ("history sync", "trigger stop"):
        try:
            _unpaired_end_guard(operation)
        except GitHarnessError as error:
            print(str(error), file=sys.stderr)
    return int(ExitCode.UNCERTAIN)


def _owned_callback(payload):
    """Acknowledge our existing foreground children; grant no callback authority."""
    if payload.get("hook_event_name") not in ("SessionStart", "SessionEnd"):
        return False
    selected = os.environ.get(REGISTRATION)
    if selected is None:
        return False
    parent = _parent()
    facts = _snapshot(parent)
    identity, uid, binary, arguments, cwd, environment = facts
    if shared_mode(arguments):
        return False  # Shared callbacks use ordinary discovery, never helper authority.
    if len(arguments) < 2 or arguments[1] not in {"app-server", "--remote"}:
        return False
    if len(arguments) == 4 and arguments[1:3] == ("app-server", "--listen"):
        endpoint = arguments[3]
    elif len(arguments) in {3, 5} and arguments[1] == "--remote":
        endpoint = arguments[2]
        if len(arguments) == 5 and (
            arguments[3] != "resume" or session_id(arguments[4]) != arguments[4]
        ):
            raise uncertain()
    else:
        raise uncertain()
    selected_file(selected)
    if (
        not _supported_platform()
        or uid != os.getuid()
        or process_alive(identity) is not True
        or not endpoint.startswith("unix://")
        or not Path(endpoint[7:]).is_absolute()
        or not entry_matches(binary, arguments, cwd, environment)
    ):
        raise uncertain()
    if payload["hook_event_name"] == "SessionStart":
        session_id(payload.get("session_id"))
        if (
            not isinstance(payload.get("cwd"), str)
            or not Path(payload["cwd"]).is_absolute()
            or Path(payload["cwd"]).resolve() != cwd
        ):
            raise uncertain()
    helper = psutil.Process(parent.ppid())
    helper_identity = ProcessIdentity(helper.pid, helper.create_time())
    helper_environment = helper.environ()
    if helper.uids().real != uid or process_alive(helper_identity) is not True:
        raise uncertain()
    home = native_home(environment)
    if any(
        values.get(REGISTRATION) != selected or native_home(values) != home
        for values in (os.environ, environment, helper_environment)
    ):
        raise uncertain()
    if (
        _snapshot(parent) != facts
        or helper.create_time() != helper_identity.created_at
        or helper.uids().real != uid
        or helper.environ() != helper_environment
        or parent.ppid() != helper_identity.pid
        or process_alive(identity) is not True
        or process_alive(helper_identity) is not True
    ):
        raise uncertain()
    return True


def _shared_end():
    """Acknowledge a verified Native lifecycle observation without state access."""
    parent = _parent()
    facts = _snapshot(parent)
    identity, uid, binary, arguments, cwd, environment = facts
    if not shared_mode(arguments):
        return False
    if environment.get(REGISTRATION) is not None:
        selected_file(environment[REGISTRATION])
    if (
        not _supported_platform()
        or uid != os.getuid()
        or process_alive(identity) is not True
        or not entry_matches(binary, arguments, cwd, environment)
        or native_home(environment) != native_home(os.environ)
        or environment.get(REGISTRATION) != os.environ.get(REGISTRATION)
    ):
        raise uncertain()
    with _regular_file(binary):
        pass
    if _snapshot(parent) != facts or process_alive(identity) is not True:
        raise uncertain()
    return True


@warning_scope(new=True)
def main():
    """Installed private hook entry. No stdout, user text or native client launches."""
    try:
        raw = sys.stdin.buffer.read(LIMIT + 1)
        if len(raw) > LIMIT:
            raise uncertain()
        payload = _json(raw)
        if not isinstance(payload, dict):
            raise uncertain()
        event = payload.get("hook_event_name")
        if not isinstance(event, str) or event not in {"SessionStart", "SessionEnd"}:
            print(
                "git-harness: Codex hook registration refused: "
                "supported hook_event_name is required",
                file=sys.stderr,
            )
            return int(ExitCode.UNCERTAIN)
        if event == "SessionStart":
            for field in ("session_id", "cwd"):
                if field not in payload:
                    print(
                        "git-harness: Codex hook registration refused: "
                        f"SessionStart requires {field}",
                        file=sys.stderr,
                    )
                    return int(ExitCode.UNCERTAIN)
        _warn_fields(
            payload,
            {
                "hook_event_name",
                "session_id",
                "cwd",
                "transcript_path",
                "source",
                "reason",
                "model",
                "permission_mode",
            },
            operation="lifecycle hook",
        )
        if _owned_callback(payload):
            return 0
        if payload.get("hook_event_name") == "SessionEnd":
            if _shared_end():
                return 0  # No descriptor lookup, history sync or worker cleanup.
            return end()
        try:
            register_start(DiscoverRequest(Path.cwd(), dict(os.environ), hook_payload=payload))
        except GitHarnessError as error:
            if error.code != "owner_changed":
                raise
            print("git-harness: select this Codex conversation explicitly.", file=sys.stderr)
            return 0  # Optional publication declined; Native startup itself remains successful.
    except (GitHarnessError, OSError, ValueError, RuntimeError, psutil.Error) as error:
        # Do not print exceptions from JSON/filesystem/native payload parsing.
        print("git-harness: Codex hook registration refused", file=sys.stderr)
        return int(error.exit_code) if isinstance(error, GitHarnessError) else 5
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
