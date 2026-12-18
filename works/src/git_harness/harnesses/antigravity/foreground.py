"""One-child foreground run; finalize only its captured original Core owner."""

import os
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

import psutil

from ...defaults import DEFAULTS, Environment
from ...diagnostics import DiagnosticFileError, run_with_diagnostics, warning_scope
from ...errors import GitHarnessError
from ...history import HistoryConflict, HistoryStore, SourceIdentity, SyncRequest, synchronize
from ...invocation import installed_invocation
from ...processes import ProcessIdentity, stop_workers
from ...session import (
    NativeSession,
    Target,
    retained_native_sessions,
)
from ...validation import duration
from ..base import LaunchPlan
from . import native, read_context, runtime
from .history import session_id

ENTRY = "git_harness.harnesses.antigravity.foreground"
_process = psutil.Process


@dataclass(frozen=True)
class Receipt:
    target: Target
    session: NativeSession
    fresh: bool = False


def route(request):
    """Resume in the one captured native origin, independently of a later caller."""
    if request.session_id is None:
        home = request.environment.get("HOME")
        if not isinstance(home, str) or not home or not Path(home).is_absolute():
            raise HistoryConflict("Antigravity foreground requires its absolute native HOME")
        return request.launch_directory, {**request.environment, "HOME": str(Path(home).resolve())}
    sid = session_id(request.session_id)
    target = Target(request.registration_path, request.launch_directory)
    candidates = [
        session
        for session in retained_native_sessions(target, "antigravity", sid)
        if session.history_context is not None
    ]
    snapshot = HistoryStore(target, Environment.from_environ(request.environment)).snapshot()
    entry = snapshot.sessions.get(SourceIdentity("antigravity", sid).key) if snapshot else None
    if entry is not None and entry.history_context is not None:
        candidates.append(
            read_context.resolve(
                NativeSession(
                    "antigravity",
                    sid,
                    request.launch_directory,
                    history_context=entry.history_context,
                )
            )
        )
    origins = {
        (read_context.resolve(session).launch_directory, read_context.home(session))
        for session in candidates
    }
    if len(origins) != 1:
        raise HistoryConflict("Antigravity saved native origin is missing or disagrees")
    cwd, home = origins.pop()
    return cwd, {**request.environment, "HOME": str(home)}


def plan(target, cwd, environment, client, sid, settings):
    invocation = installed_invocation(module=ENTRY)
    arguments = (
        *invocation,
        str(target),
        str(cwd),
        str(client),
        sid or "",
        str(settings) if settings else "",
    )
    return LaunchPlan(arguments, cwd, environment, finalizes_history=True)


def finalize(receipt, adapters, environment):
    """Reuse existing sync/stop semantics; never look up a newer cleanup identity."""
    session, clean = receipt.session, True
    try:
        synchronize(
            HistoryStore(receipt.target, Environment.from_environ(environment)),
            adapters,
            environment,
            SyncRequest(
                duration(DEFAULTS.timeout),
                expected_owner=session.owner,
                expected_source=SourceIdentity("antigravity", session.session_id),
                enable=False,
                allow_empty=receipt.fresh,
            ),
        )
    except (OSError, ValueError, GitHarnessError):
        clean = False
        print("git-harness: Antigravity original-owner final sync failed", file=sys.stderr)
    finally:
        try:
            stop_workers(
                receipt.target,
                duration(DEFAULTS.stop_timeout),
                agent_id=session.owner.agent_id,
                session_id=session.session_id,
                expected_owner=session.owner,
                adapters=adapters,
            )
        except (OSError, ValueError, GitHarnessError):
            clean = False
            print("git-harness: Antigravity original-owner worker stop failed", file=sys.stderr)
    return clean


def supervise(target, environment, client, sid, settings, adapters):
    if not native.SUPPORTED:
        raise HistoryConflict("Antigravity foreground platform is unverified")
    client = native.selected_executable(client)
    environment = dict(environment)
    if environment.get(runtime.REGISTRATION) != str(target.path):
        raise HistoryConflict("Antigravity foreground selected target changed")
    arguments = [str(client)]
    if sid is not None:
        arguments.extend(("--conversation", session_id(sid)))
    if settings is not None:
        arguments.extend(("--settings", str(settings)))
    from ... import local_state

    helper = ProcessIdentity(os.getpid(), _process(os.getpid()).create_time())
    local_state.begin_helper(target, helper, "antigravity", sid, duration(DEFAULTS.timeout))
    child = None
    receipt, clean = None, False
    try:
        child = subprocess.Popen(
            arguments, cwd=target.launch_directory, env=environment, close_fds=True
        )
        try:
            identity = ProcessIdentity(child.pid, _process(child.pid).create_time())
            local_state.helper_child(target, helper, identity, duration(DEFAULTS.timeout))
        except psutil.NoSuchProcess:
            pass  # A fast child may already have published its receipt and exited.
        while True:
            try:
                child.wait()
                break
            except KeyboardInterrupt:
                # Ctrl-C may clear Native input; it does not establish process exit.
                continue
        captured = local_state.helper_receipt(target, helper)
        if captured is not None:
            if captured.harness != "antigravity" or captured.owner is None:
                raise HistoryConflict("Antigravity original launch receipt is invalid")
            session_id(captured.session_id)
            receipt = Receipt(target, captured, fresh=sid is None)
        if receipt is not None:
            clean = finalize(receipt, adapters, environment)
        else:
            print("git-harness: Antigravity owned startup did not confirm init", file=sys.stderr)
    finally:
        if child is not None:
            while child.poll() is None:
                try:
                    child.wait()
                except KeyboardInterrupt:
                    continue
        try:
            local_state.finish_helper(target, helper, duration(DEFAULTS.stop_timeout))
        except (OSError, GitHarnessError):
            clean = False
            print("git-harness: Antigravity original launch cleanup failed", file=sys.stderr)
    code = child.returncode if child.returncode >= 0 else 128 - child.returncode
    return code if code else (0 if clean else 1)


@warning_scope(new=True)
def main(arguments=None):
    args = list(sys.argv[1:] if arguments is None else arguments)
    try:
        if len(args) != 5:
            raise HistoryConflict("Antigravity foreground arguments are invalid")
        target, cwd, client = (Path(value) for value in args[:3])
        if any(not path.is_absolute() or path.resolve() != path for path in (target, cwd, client)):
            raise HistoryConflict("Antigravity foreground paths are unverified")
        sid = session_id(args[3]) if args[3] else None
        settings = Path(args[4]) if args[4] else None
        if settings is not None and (not settings.is_absolute() or settings.resolve() != settings):
            raise HistoryConflict("Antigravity foreground settings path is unverified")
        if os.environ.get(runtime.REGISTRATION) != str(target):
            raise HistoryConflict("Antigravity foreground selected target changed")
        from .. import HARNESSES

        selected = Target(target, cwd)
        return run_with_diagnostics(
            selected, lambda: supervise(selected, os.environ, client, sid, settings, HARNESSES)
        )
    except DiagnosticFileError as error:
        print(f"{error.code}: {error}", file=sys.stderr)
        return 1
    except (OSError, ValueError, GitHarnessError, psutil.Error):
        print("git-harness: Antigravity owned launch is unverified", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
