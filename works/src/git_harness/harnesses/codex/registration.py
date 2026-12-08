"""Private SessionStart bridge for the verified explicit embedded Linux ARM TUI.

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
from ...errors import ExitCode, GitHarnessError
from ...processes import ProcessIdentity
from ...session import NativeSession, RuntimeOwner, Target, process_alive, register, resolve_target
from ...validation import duration
from ..base import DiscoverRequest, DiscoverResult
from . import read_context
from .adapter import Adapter
from .history import _json, session_id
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
        "uncertain_owner", "Codex embedded SessionStart identity is unverified", ExitCode.UNCERTAIN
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
    keys = ("HOME", "CODEX_HOME", "PATH", REGISTRATION, "GIT_HARNESS_DIR", "GIT_HARNESS_FILE")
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
    identity, uid, executable, arguments, cwd, environment = snapshot
    if (
        uid != os.getuid()
        or process_alive(identity) is not True
        or cwd != request.launch_directory.resolve()
        or not isinstance(payload.get("cwd"), str)
        or not Path(payload["cwd"]).is_absolute()
        or Path(payload["cwd"]).resolve() != cwd
        or not _mode(arguments, sid, payload.get("source"))
        or not entry_matches(executable, arguments, cwd, environment)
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
        or meta.get("source") != "cli"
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
    if (
        _snapshot(parent) != snapshot
        or process_alive(identity) is not True
        or not entry_matches(executable, arguments, cwd, environment)
    ):
        raise uncertain()
    native = NativeSession(
        "codex", sid, cwd, history_path=path, owner=RuntimeOwner("", identity, "codex:" + sid)
    )
    return DiscoverResult(
        replace(native, history_context=read_context.encode(native, home, meta.get("cli_version"))),
        ("verified embedded TUI parent", "native rollout root", "fixed process/SID owner"),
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
    return register(
        target,
        native,
        adapter,
        duration(DEFAULTS.timeout),
        adapters={**HARNESSES, adapter.name: adapter},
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


def main():
    """Installed private hook entry. No stdout, user text or native client launches."""
    try:
        raw = sys.stdin.buffer.read(LIMIT + 1)
        if len(raw) > LIMIT:
            raise uncertain()
        payload = _json(raw)
        if not isinstance(payload, dict):
            raise uncertain()
        if payload.get("hook_event_name") == "SessionEnd":
            return end()
        register_start(DiscoverRequest(Path.cwd(), dict(os.environ), hook_payload=payload))
    except (GitHarnessError, OSError, ValueError, RuntimeError) as error:
        # Do not print exceptions from JSON/filesystem/native payload parsing.
        print("git-harness: Codex hook registration refused", file=sys.stderr)
        return int(error.exit_code) if isinstance(error, GitHarnessError) else 5
    return 0
