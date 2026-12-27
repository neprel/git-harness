"""Stable captured history origin and per-session import receipt; no runtime authority."""

import json
from dataclasses import dataclass, replace
from pathlib import Path

from ...history import (
    HistoryConflict,
    NativeCursor,
    ProjectionBoundary,
    _boundary,
    _cursor,
)
from ...session import Target, _object
from .history import FORMAT, session_id
from .selection import _snapshot


def _path(value):
    if not isinstance(value, str) or not value or "\0" in value:
        raise HistoryConflict("Antigravity history origin path is invalid")
    path = Path(value)
    if not path.is_absolute() or str(path.resolve()) != value:
        raise HistoryConflict("Antigravity history origin path is not canonical")
    return path


def encode(session, home, *, client_version=None):
    return json.dumps(
        {
            "version": 1,
            "harness": "antigravity",
            "client_version": client_version,
            "session_id": session_id(session.session_id),
            "launch_directory": str(_path(str(session.launch_directory))),
            "home": str(_path(str(home))),
        },
        sort_keys=True,
        separators=(",", ":"),
    )


def same_selection(left, right):
    """A validated activity phase is advisory to this exact persisted source READ."""
    from ...session import registration_identity
    from .addressing import STATES

    if (
        not isinstance(left, dict)
        or not isinstance(right, dict)
        or left.get("harness") != "antigravity"
        or right.get("harness") != "antigravity"
    ):
        return False
    before, after = left.get("antigravity"), right.get("antigravity")
    if not isinstance(before, dict) or not isinstance(after, dict):
        return False
    if any(
        type(record.get("agent_state")) is not str or record["agent_state"] not in STATES
        for record in (before, after)
    ):
        return False
    return registration_identity({**left, "antigravity": {**before, "agent_state": None}}) == (
        registration_identity({**right, "antigravity": {**after, "agent_state": None}})
    )


def _origin(session):
    try:
        value = json.loads(session.history_context or "null", object_pairs_hook=_object)
        if (
            not isinstance(value, dict)
            or set(value)
            != {"version", "harness", "client_version", "session_id", "launch_directory", "home"}
            or type(value["version"]) is not int
            or value["version"] != 1
        ):
            raise ValueError
        if (
            session.harness != "antigravity"
            or value["harness"] != "antigravity"
            or (
                value["client_version"] is not None
                and (
                    not isinstance(value["client_version"], str)
                    or not value["client_version"]
                    or "\0" in value["client_version"]
                )
            )
        ):
            raise ValueError
        if session_id(value["session_id"]) != session.session_id:
            raise ValueError
        cwd = _path(value["launch_directory"])
        if (session.owner is not None) and cwd != _path(str(session.launch_directory)):
            raise ValueError
        _path(value["home"])
        return value
    except (OSError, ValueError, TypeError, KeyError, RecursionError) as error:
        raise HistoryConflict("Antigravity captured history origin is unverified") from error


def home(session):
    return _path(_origin(session)["home"])


def resolve(session):
    """Restore a saved read directory; never replace a live owner's directory."""
    value = _origin(session)
    return replace(session, launch_directory=_path(value["launch_directory"]))


def receipt_path(session, selected_home):
    return _path(str(selected_home / ".gemini/antigravity-cli/.git-harness-imports")) / (
        session_id(session.session_id) + ".json"
    )


@dataclass(frozen=True)
class Origin:
    home: Path
    client: Path
    target: Target
    projection: ProjectionBoundary
    cursor: NativeCursor


def origin(session):
    """Read a receipt only from the captured profile; missing receipt is normal."""
    selected_home = home(session)
    raw, _ = _snapshot(receipt_path(session, selected_home), 65536)
    if raw is None:
        return None
    try:
        value = json.loads(raw, object_pairs_hook=_object)
        if (
            not isinstance(value, dict)
            or set(value)
            != {
                "version",
                "session_id",
                "launch_directory",
                "client",
                "target",
                "projection",
                "cursor",
            }
            or type(value["version"]) is not int
            or value["version"] != 1
        ):
            raise ValueError
        if session_id(value["session_id"]) != session.session_id or _path(
            value["launch_directory"]
        ) != _path(str(session.launch_directory)):
            raise ValueError
        cursor = _cursor(value["cursor"])
        if (cursor.harness, cursor.session_id, cursor.format_version) != (
            "antigravity",
            session.session_id,
            FORMAT,
        ) or any(
            x is not None for x in (cursor.byte_offset, cursor.last_record_id, cursor.branch_head)
        ):
            raise ValueError
        return Origin(
            selected_home,
            _path(value["client"]),
            Target(_path(value["target"]), session.launch_directory),
            _boundary(value["projection"]),
            cursor,
        )
    except (OSError, ValueError, TypeError, KeyError, RecursionError) as error:
        raise HistoryConflict("Antigravity import receipt cannot be verified") from error


def legacy_import_evidence(native, timeout):
    value = origin(native)
    if value is None:
        raise HistoryConflict("legacy Antigravity import has no copied prefix")
    return value.cursor, value.projection
