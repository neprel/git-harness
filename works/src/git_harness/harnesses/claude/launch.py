"""Owned one-child launch; only its original helper receipt can finalize."""

import os
import shutil
import sys
import uuid

from ...defaults import Environment
from ...diagnostics import DiagnosticFileError, run_with_diagnostics
from ...errors import ExitCode, GitHarnessError
from ...history import HistoryConflict, HistoryStore, SourceIdentity
from ...invocation import GUARD, installed_invocation
from ...session import NativeSession, Target, retained_native_sessions
from ..base import LaunchPlan
from . import read_context, supervisor
from .history import _json, session_id

REGISTRATION = "_GIT_HARNESS_CLAUDE_REGISTRATION"
IDENTITY_ENVIRONMENT = (REGISTRATION, "CLAUDE_CODE_SESSION_ID")
_DISPATCH = "from git_harness.cli import main\nraise SystemExit(main(sys.argv[4:]))"
ENTRY = GUARD.replace(
    _DISPATCH,
    "from git_harness.harnesses.claude.launch import main\nraise SystemExit(main(sys.argv[4:]))",
)


def selected_file(value):
    path = read_context._path(value)
    if path.is_symlink() or path.exists() and not path.is_file():
        raise supervisor.OwnedUnknown("Claude selected file is unverified")
    return path


def helper_argv(target, cwd, client, sid, mode):
    invocation = installed_invocation()
    return (*invocation[:4], ENTRY, *invocation[5:], str(target), str(cwd), str(client), sid, mode)


def route(request):
    environment = {
        key: value for key, value in request.environment.items() if key not in IDENTITY_ENVIRONMENT
    }
    target = selected_file(str(request.registration_path))
    environment[REGISTRATION] = str(target)
    if "CLAUDE_CODE_PROJECT_DIR_NAME" in environment:
        raise supervisor.OwnedUnknown("custom Claude project layouts are not verified")
    if request.session_id is None:
        return request.launch_directory.resolve(), environment
    sid = session_id(request.session_id)
    selected = Target(target, request.launch_directory)
    captured = [
        native
        for native in retained_native_sessions(selected, "claude", sid)
        if native.history_context is not None
    ]
    snapshot = HistoryStore(selected, Environment.from_environ(environment)).snapshot()
    entry = snapshot.sessions.get(SourceIdentity("claude", sid).key) if snapshot else None
    if entry is not None and entry.history_context is not None:
        value = _json(entry.history_context)
        if not isinstance(value, dict):
            raise HistoryConflict("Claude saved origin is unverified")
        directory = read_context._path(value.get("launch_directory"))
        captured.append(
            NativeSession("claude", sid, directory, history_context=entry.history_context)
        )
    origins = {(native.launch_directory, read_context.home(native)) for native in captured}
    if len(origins) != 1:
        raise HistoryConflict("Claude saved origin is missing or disagrees")
    cwd, home = origins.pop()
    try:
        current_home = supervisor.native_home(environment)
    except (HistoryConflict, OSError, ValueError, RuntimeError):
        current_home = None
    if current_home == home:
        return cwd, environment
    return cwd, {**environment, "CLAUDE_CONFIG_DIR": str(home)}


def plan(request):
    if not supervisor.supported_platform():
        raise supervisor.OwnedUnknown("Claude owned run requires Linux ARM")
    cwd, environment = route(request)
    executable = shutil.which("claude", path=environment.get("PATH", ""))
    if executable is None:
        raise supervisor.OwnedUnknown("Claude verified executable is missing")
    from ...defaults import DEFAULTS
    from ...validation import duration

    client = supervisor.verify_client(executable, duration(DEFAULTS.timeout))
    sid = session_id(request.session_id) if request.session_id is not None else str(uuid.uuid4())
    mode = "resume" if request.session_id is not None else "new"
    return LaunchPlan(
        helper_argv(request.registration_path, cwd, client, sid, mode),
        request.launch_directory,
        environment,
    )


def main(argv=None):
    """Only this owning helper finalizes its in-memory original receipt."""
    args = list(sys.argv[1:] if argv is None else argv)
    try:
        if len(args) != 5 or args[4] not in {"new", "resume"}:
            raise supervisor.OwnedUnknown("Claude helper arguments are invalid")
        target, cwd, client = (
            selected_file(args[0]),
            read_context._path(args[1]),
            read_context._path(args[2]),
        )
        sid = session_id(args[3])
        if os.environ.get(REGISTRATION) != str(target):
            raise supervisor.OwnedUnknown("Claude helper target selection changed")
        from .. import HARNESSES

        adapters = HARNESSES
        selected = Target(target, cwd)
        return run_with_diagnostics(
            selected,
            lambda: supervisor.supervise(
                selected,
                cwd,
                os.environ,
                client,
                sid,
                args[4] == "resume",
                adapters["claude"],
                adapters,
            ),
        )
    except DiagnosticFileError as error:
        print(f"{error.code}: {error}", file=sys.stderr)
        return ExitCode.FAILURE
    except (OSError, ValueError, supervisor.OwnedUnknown, GitHarnessError):
        print("git-harness: Claude owned launch is unverified", file=sys.stderr)
        return 1
