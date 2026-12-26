"""Selected Native endpoint and last status inputs; no process ownership ledger."""

import re

from ...history import HistoryConflict
from ...session import (
    _new_id,
    atomic_json,
    mutation_lock,
    read_registration,
    same_registration,
    validate_registration,
)
from .history import session_id

STATES = frozenset({"idle", "working", "tool_use", "reviewing"})


def address(value):
    match = re.fullmatch(r"localhost:([0-9]{1,5})", value) if isinstance(value, str) else None
    if match is None or not 0 < int(match[1]) < 65536:
        raise HistoryConflict("Antigravity Native endpoint is invalid")
    return value


def pin(target, endpoint, sid=None, *, timeout, expected_registration=...):
    """Explicit selection only, after the parent observes its actual Native endpoint.

    A missing SID is addressing, not a registered conversation. Old history and
    read origins are untouched. A status callback cannot use this takeover path.
    """
    record = {"api_address": address(endpoint)}
    if sid is not None:
        record["session_id"] = session_id(sid)
    with mutation_lock(target, timeout):
        before = read_registration(target) if target.path.exists() else None
        if expected_registration is not ... and not same_registration(
            before, expected_registration
        ):
            raise HistoryConflict("Antigravity selection changed before endpoint publication")
        previous = before or {}
        from ...history_origins import retain_previous

        record = retain_previous(record, previous.get("antigravity", {}))
        data = {
            **previous,
            "agent_id": previous.get("agent_id") or _new_id(None),
            "harness": "antigravity",
            "antigravity": record,
        }
        atomic_json(target.path, validate_registration(data))
    return data


def refresh(target, endpoint, sid, model_id, agent_state, *, timeout):
    """Called only after actual callback-origin/endpoint validation by the adapter.

    Native status is the SID observation. Saved activity is never a liveness
    claim. An older different endpoint cannot acquire the selected frontend.
    """
    record = {"api_address": address(endpoint)}
    if sid != "":
        record["session_id"] = session_id(sid)
        if (
            isinstance(model_id, str)
            and model_id
            and "\0" not in model_id
            and isinstance(agent_state, str)
            and agent_state in STATES
        ):
            record.update(model_id=model_id, agent_state=agent_state)
    with mutation_lock(target, timeout):
        previous = read_registration(target)
        if (
            previous["harness"] != "antigravity"
            or previous["antigravity"].get("api_address") != endpoint
        ):
            raise HistoryConflict("Antigravity callback is from another selected frontend")
        from ...history_origins import retain_previous

        record = retain_previous(record, previous["antigravity"])
        data = {**previous, "antigravity": record}
        atomic_json(target.path, validate_registration(data))
    return data
