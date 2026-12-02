"""One-child foreground run; finalize only its captured original Core owner."""

import contextlib
import hashlib
import os
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

import psutil

from ...defaults import DEFAULTS, Environment
from ...errors import GitHarnessError
from ...history import HistoryConflict, HistoryStore, SourceIdentity, SyncRequest, synchronize
from ...invocation import GUARD, installed_invocation
from ...processes import ProcessIdentity, stop_workers
from ...session import (
    NativeSession,
    Target,
    native_session,
    read_registration,
    registered_owner,
    retained_native_sessions,
)
from ...validation import duration
from ..base import LaunchPlan
from . import native, read_context, runtime
from .history import session_id

_DISPATCH = "from git_harness.cli import main\nraise SystemExit(main(sys.argv[4:]))"
ENTRY = GUARD.replace(
    _DISPATCH,
    "from git_harness.harnesses.antigravity.foreground import main\n"
    "raise SystemExit(main(sys.argv[4:]))",
)
_process = psutil.Process


@dataclass(frozen=True)
class Receipt:
    target: Target
    session: NativeSession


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
    invocation = installed_invocation()
    arguments = (
        *invocation[:4],
        ENTRY,
        *invocation[5:],
        str(target),
        str(cwd),
        str(client),
        sid or "",
        str(settings) if settings else "",
    )
    return LaunchPlan(arguments, cwd, environment)


def capture(target, identity, sid, timeout):
    data = read_registration(target)
    owner, alive = registered_owner(target, data)
    if (
        data["harness"] != "antigravity"
        or owner is None
        or owner.process != identity
        or alive is not True
    ):
        return None
    session = native_session(target, data, owner)
    if sid is not None and session.session_id != sid:
        return None
    value = runtime.context(session)
    if value["target"] != str(target.path) or session.launch_directory != target.launch_directory:
        return None
    if runtime.current(session, timeout).available is not True or read_registration(target) != data:
        return None
    return Receipt(target, session)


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
    client = Path(client).resolve(strict=True)
    with client.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != native.PIN:
            raise HistoryConflict("Antigravity foreground executable is unverified")
    environment = dict(environment)
    if environment.get(runtime.REGISTRATION) != str(target.path):
        raise HistoryConflict("Antigravity foreground selected target changed")
    arguments = [str(client)]
    if sid is not None:
        arguments.extend(("--conversation", session_id(sid)))
    if settings is not None:
        arguments.extend(("--settings", str(settings)))
    child = subprocess.Popen(
        arguments, cwd=target.launch_directory, env=environment, close_fds=True
    )
    receipt, identity, warned = None, None, False
    deadline = time.monotonic() + duration(DEFAULTS.timeout)
    try:
        try:
            process = _process(child.pid)
            identity = ProcessIdentity(child.pid, process.create_time())
        except psutil.Error:
            pass
        while child.poll() is None:
            try:
                if receipt is None and identity is not None:
                    with contextlib.suppress(OSError, ValueError, GitHarnessError, psutil.Error):
                        receipt = capture(target, identity, sid, duration(DEFAULTS.timeout))
                if receipt is None and not warned and time.monotonic() >= deadline:
                    print(
                        "git-harness: Antigravity run awaits its verified native ID",
                        file=sys.stderr,
                    )
                    warned = True
                child.wait(timeout=0.05)
            except (subprocess.TimeoutExpired, KeyboardInterrupt):
                # Ctrl-C can clear Native input; it does not establish process exit.
                continue
    finally:
        while child.poll() is None:
            try:
                child.wait()
            except KeyboardInterrupt:
                continue
        clean = finalize(receipt, adapters, environment) if receipt is not None else False
        if receipt is None:
            print("git-harness: Antigravity owned startup did not confirm init", file=sys.stderr)
    code = child.returncode if child.returncode >= 0 else 128 - child.returncode
    return code if code else (0 if clean else 1)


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
        from .. import HARNESSES

        return supervise(Target(target, cwd), os.environ, client, sid, settings, HARNESSES)
    except (OSError, ValueError, GitHarnessError, psutil.Error):
        print("git-harness: Antigravity owned launch is unverified", file=sys.stderr)
        return 1
