"""Best-effort no-worker turn checkpoints; captured authority, never Stop-as-End."""

import os
import sys
from dataclasses import asdict
from pathlib import Path

from ...activation import Budget
from ...defaults import Environment
from ...history import HistoryConflict, HistoryStore, SourceIdentity, SyncRequest, synchronize
from ...processes import ProcessIdentity, read_workers
from ...session import (
    NativeSession,
    RuntimeOwner,
    Target,
    atomic_json,
    mutation_lock,
    native_session,
)
from ..base import Activity
from . import runtime


def capture(observed, data, timeout):
    """Capture only the descriptor returned by this verified native registration."""
    budget = Budget(timeout)
    origin = runtime.context(observed)
    target = Target(Path(origin["target"]), observed.launch_directory)
    saved = native_session(target, data)
    if (
        saved.launch_directory != observed.launch_directory
        or saved.session_id != observed.session_id
        or saved.owner is None
        or saved.owner.process != observed.owner.process
        or saved.owner.runtime_id != observed.owner.runtime_id
    ):
        raise HistoryConflict("Antigravity original checkpoint binding differs")
    callback = runtime._process(os.getpid())
    captured = {
        "version": 1,
        "target": str(target.path),
        "launch_directory": str(saved.launch_directory),
        "session_id": saved.session_id,
        "owner": asdict(saved.owner),
        "history_context": saved.history_context,
        "callback": [callback.create_time(), callback.pid],
    }
    with mutation_lock(target, budget.remaining()):
        view = runtime._json(Path(origin["view"]))
        if any(
            view[key] != origin[key]
            for key in ("native_id", "process", "home", "target", "generation")
        ):
            raise HistoryConflict("Antigravity checkpoint observation changed")
        if "checkpoint" not in view:
            view["checkpoint"] = captured
            atomic_json(Path(origin["view"]), view)


def _skip(reason):
    # Native hook stderr is diagnostic only; never echo callback/session content.
    print("git-harness: Antigravity checkpoint skipped: " + reason, file=sys.stderr)
    return None


def on_stop(payload, timeout):
    if (
        not isinstance(payload, dict)
        or payload.get("fullyIdle") is not True
        or payload.get("continuationActive") is not False
    ):
        return _skip("turn_not_complete")
    budget = Budget(timeout)
    process, cwd, home, environment = runtime.native_parent()
    # Owned run retains its separate verified actual-child-exit finalizer.
    if runtime.REGISTRATION in environment:
        return _skip("owned_run")
    if (
        not isinstance(payload.get("workspacePaths"), list)
        or str(cwd) not in payload["workspacePaths"]
    ):
        raise HistoryConflict("Antigravity completed-turn workspace is unverified")
    target = runtime.selected(cwd, environment)
    identity = ProcessIdentity(process.pid, process.create_time())
    view = runtime._json(runtime._view_path(target, identity))
    captured = view.get("checkpoint")
    if captured is None:
        return _skip("unpaired_event")  # Never adopt today's registration.
    if (
        captured["version"] != 1
        or captured["target"] != str(target.path)
        or captured["launch_directory"] != str(cwd)
        or payload.get("conversationId") != captured["session_id"]
    ):
        raise HistoryConflict("Antigravity completed-turn original source differs")
    callback = runtime._process(os.getpid())
    if tuple(captured["callback"]) >= (callback.create_time(), callback.pid):
        return _skip("older_callback")
    owner = captured["owner"]
    original = RuntimeOwner(
        owner["agent_id"], ProcessIdentity(**owner["process"]), owner["runtime_id"]
    )
    session = NativeSession(
        "antigravity",
        captured["session_id"],
        Path(captured["launch_directory"]),
        owner=original,
        history_context=captured["history_context"],
    )
    context = runtime.context(session)
    if original.process != identity or Path(context["home"]) != home:
        raise HistoryConflict("Antigravity completed-turn original runtime differs")
    if any(
        view[key] != context[key]
        for key in ("native_id", "process", "home", "target", "generation")
    ):
        raise HistoryConflict("Antigravity completed-turn generation changed")
    if any(
        row.get("status") != "stale"
        for kind in ("watchers", "timers")
        for row in read_workers(target, kind)
    ):
        return _skip("worker_mode")
    store = HistoryStore(target, Environment.from_environ(environment))
    if not store.index_path.exists() and not store.journal.exists():
        return _skip("history_disabled")
    state = runtime.current(session, budget.remaining())
    if state.available is not True or state.status is not Activity.IDLE:
        return _skip("current_not_idle")
    from .. import HARNESSES

    return synchronize(
        store,
        HARNESSES,
        environment,
        SyncRequest(
            budget.remaining(),
            expected_owner=original,
            expected_source=SourceIdentity("antigravity", session.session_id),
            enable=False,
            require_owner=True,
        ),
    )
