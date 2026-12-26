"""Opaque native history origin, not runtime or activation authority."""

import json
from pathlib import Path

from ...history import HistoryConflict
from .history import _json, session_id


def _path(value):
    if not isinstance(value, str) or not value or "\0" in value:
        raise HistoryConflict("Claude history origin path is invalid")
    path = Path(value)
    if not path.is_absolute() or str(path.resolve()) != value:
        raise HistoryConflict("Claude history origin path is not canonical")
    return path


def encode(native, home, *, client_version=None):
    if native.harness != "claude":
        raise HistoryConflict("Claude history origin identifies another harness")
    return json.dumps(
        {
            "version": 1,
            "harness": "claude",
            "client_version": client_version,
            "session_id": session_id(native.session_id),
            "launch_directory": str(_path(str(native.launch_directory))),
            "home": str(_path(str(home))),
        },
        sort_keys=True,
        separators=(",", ":"),
    )


def home(native):
    """Validate the selected origin; malformed context never selects caller HOME."""
    try:
        if not isinstance(native.history_context, str):
            raise HistoryConflict("Claude history origin must be an opaque string")
        value = _json(native.history_context)
        if (
            not isinstance(value, dict)
            or set(value)
            != {"version", "harness", "client_version", "session_id", "launch_directory", "home"}
            or type(value["version"]) is not int
            or value["version"] != 1
            or value["harness"] != native.harness
            or native.harness != "claude"
            or (
                value["client_version"] is not None
                and (
                    not isinstance(value["client_version"], str)
                    or not value["client_version"]
                    or "\0" in value["client_version"]
                )
            )
            or session_id(value["session_id"]) != native.session_id
            or _path(value["launch_directory"]) != _path(str(native.launch_directory))
        ):
            raise HistoryConflict("Claude history origin differs from the selected source")
        return _path(value["home"])
    except (OSError, ValueError, TypeError, RuntimeError) as error:
        raise HistoryConflict("Claude history origin cannot be verified") from error


def resolve(native):
    """A saved read location does not need a former process or caller cwd."""
    from dataclasses import replace

    if native.owner is not None or native.history_context is None:
        return native
    try:
        if not isinstance(native.history_context, str):
            raise ValueError("source context is not text")
        value = _json(native.history_context)
        if not isinstance(value, dict):
            raise ValueError("source context is not an object")
        restored = replace(native, launch_directory=_path(value["launch_directory"]))
        home(restored)
        return restored
    except (OSError, ValueError, TypeError, KeyError, RuntimeError) as error:
        raise HistoryConflict("Claude history origin cannot be verified") from error
