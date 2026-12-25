"""Best-effort no-worker checkpoints from actual Native callback observations."""

import json
import sys
from dataclasses import replace

from ...defaults import Environment
from ...history import HistoryConflict, HistoryStore, SourceIdentity, SyncRequest, synchronize
from ...processes import ProcessIdentity, read_workers
from ...runtime import Budget
from ...session import NativeSession, RuntimeOwner, Target, read_registration
from ..base import Activity
from . import native, read_context, runtime
from .history import session_id


def _skip(reason):
    print("git-harness: Antigravity checkpoint skipped: " + reason, file=sys.stderr)
    return None


def after_status(observed, timeout, *, origin):
    """An actual idle observation may synchronize its currently selected source."""
    budget = Budget(timeout)
    process, cwd, home, environment = runtime._parent_from_origin(origin)
    if runtime.REGISTRATION in environment:
        return _skip("owned_run")
    if (
        observed.owner is None or observed.owner.process != origin.process
        or observed.launch_directory != cwd or read_context.home(observed) != home
    ):
        raise HistoryConflict("Antigravity checkpoint callback source differs")
    target = Target(origin.target, cwd)
    current = replace(observed, endpoints={
        key: value for key, value in observed.endpoints.items()
        if key in {"api_address", "model_id", "agent_state"}
    })
    state = runtime.current_selected(current, budget.remaining())
    if state.available is not True or state.status is not Activity.IDLE:
        return _skip("current_not_idle")
    if any(row.get("status") != "stale" for kind in ("watchers", "timers")
           for row in read_workers(target, kind)):
        return _skip("worker_mode")
    store = HistoryStore(target, Environment.from_environ(environment))
    if not store.index_path.exists() and not store.journal.exists():
        return _skip("history_disabled")
    from .. import HARNESSES

    return synchronize(
        store, HARNESSES, environment,
        SyncRequest(budget.remaining(), expected_owner=observed.owner,
                    expected_source=SourceIdentity("antigravity", observed.session_id),
                    enable=False, require_owner=True),
    )


def on_stop(payload, timeout):
    if (
        not isinstance(payload, dict) or payload.get("fullyIdle") is not True
        or payload.get("continuationActive") is not False
    ):
        return _skip("turn_not_complete")
    budget = Budget(timeout)
    process, cwd, home, environment = runtime.native_parent()
    if runtime.REGISTRATION in environment:
        return _skip("owned_run")
    if (not isinstance(payload.get("workspacePaths"), list)
            or str(cwd) not in payload["workspacePaths"]):
        raise HistoryConflict("Antigravity completed-turn workspace differs")
    sid = session_id(payload.get("conversationId"))
    target = runtime.selected(cwd, environment)
    endpoint = native._address(process, None, home)
    data = read_registration(target)
    if (
        data["harness"] != "antigravity" or data["antigravity"].get("session_id") != sid
        or data["antigravity"].get("api_address") != endpoint
    ):
        raise HistoryConflict("Antigravity completed-turn selected frontend differs")
    identity = ProcessIdentity(process.pid, process.create_time())
    origin = runtime._CallbackOrigin(
        identity, cwd, home, target.path, native.executable(process), endpoint,
    )
    observed = NativeSession(
        "antigravity", sid, cwd,
        endpoints={key: value for key, value in data["antigravity"].items() if key != "session_id"},
        owner=RuntimeOwner(data["agent_id"], identity),
        runtime_context=json.dumps({"target": str(target.path)}, separators=(",", ":")),
    )
    observed = replace(observed, history_context=read_context.encode(observed, home))
    observed = read_context.captured(observed, target, environment, budget)
    return after_status(observed, budget.remaining(), origin=origin)
