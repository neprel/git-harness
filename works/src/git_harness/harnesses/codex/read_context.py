"""Opaque native history location, bound to one SID/cwd, not runtime authority."""

import json
from pathlib import Path

from ...history import HistoryConflict
from .history import _json, release, session_id


def _path(value):
    if not isinstance(value, str) or not value or "\0" in value:
        raise HistoryConflict("Codex history origin has an invalid path")
    path = Path(value)
    if not path.is_absolute() or str(path.resolve()) != value:
        raise HistoryConflict("Codex history origin path is not canonical")
    return path


def encode(native, home, client_version=None):
    if native.harness != "codex":
        raise HistoryConflict("Codex history origin identifies another harness")
    record = {
        "version": 1,
        "harness": "codex",
        "client_version": release(client_version),
        "session_id": session_id(native.session_id),
        "launch_directory": str(_path(str(native.launch_directory.resolve()))),
        "home": str(_path(str(home))),
    }
    return json.dumps(record, sort_keys=True, separators=(",", ":"))


def home(native):
    """A known origin takes precedence. Malformed context never falls back to ambient HOME."""
    try:
        if not isinstance(native.history_context, str):
            raise HistoryConflict("Codex history origin must be an opaque string")
        record = _json(native.history_context)
        if (
            not isinstance(record, dict)
            or set(record)
            != {"version", "harness", "client_version", "session_id", "launch_directory", "home"}
            or type(record["version"]) is not int
            or record["version"] != 1
            or record["harness"] != native.harness
            or native.harness != "codex"
            or (record["client_version"] is not None and release(record["client_version"]) is None)
            or session_id(record["session_id"]) != native.session_id
            or _path(record["launch_directory"]) != native.launch_directory.resolve()
        ):
            raise HistoryConflict("Codex history origin differs from the selected source")
        return _path(record["home"])
    except (OSError, ValueError, TypeError, RuntimeError) as error:
        raise HistoryConflict("Codex history origin cannot be verified") from error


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
        raise HistoryConflict("Codex history origin cannot be verified") from error
