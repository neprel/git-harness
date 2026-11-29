"""Captured Pi file/profile origin; never cleanup or writer-inactivity authority."""

import json
from pathlib import Path

from ...history import HistoryConflict
from .history import VERSION, _load, session_id


def path(value):
    if not isinstance(value, str) or not value or "\0" in value:
        raise HistoryConflict("Pi native path is invalid")
    result = Path(value)
    if not result.is_absolute() or str(result.resolve()) != value:
        raise HistoryConflict("Pi native path is not canonical")
    return result


def agent_directory(environment, launch_directory=None):
    value = environment.get("PI_CODING_AGENT_DIR")
    home = path(environment.get("HOME"))
    if "PI_CODING_AGENT_DIR" in environment and not isinstance(value, str):
        raise HistoryConflict("Pi native profile override must be text")
    if not value:
        return (home / ".pi/agent").resolve()
    if "\0" in value or value.startswith("file://"):
        raise HistoryConflict("Pi profile spelling is not verified")
    if value == "~" or value.startswith("~/"):
        value = str(home / value[2:]) if value != "~" else str(home)
    selected = Path(value)
    if not selected.is_absolute():
        if launch_directory is None:
            raise HistoryConflict("Pi relative profile needs its captured native cwd")
        selected = path(str(launch_directory)) / selected
    return selected.resolve()


def encode(native, *, agent_dir, session_file, session_dir):
    if native.harness != "pi":
        raise HistoryConflict("Pi origin identifies another harness")
    value = {
        "version": 1,
        "harness": "pi",
        "client_version": VERSION,
        "session_id": session_id(native.session_id),
        "launch_directory": str(path(str(native.launch_directory))),
        "agent_directory": str(path(str(agent_dir))),
        "session_file": str(path(str(session_file))),
        "session_directory": str(path(str(session_dir))),
    }
    if path(value["session_file"]).parent != path(value["session_directory"]):
        raise HistoryConflict("Pi file differs from captured session directory")
    return json.dumps(value, separators=(",", ":"), sort_keys=True)


def decode(native):
    if not isinstance(native.history_context, str):
        raise HistoryConflict("Pi captured native origin is missing")
    try:
        value = _load(native.history_context.encode("utf-8"))
        if (
            not isinstance(value, dict)
            or set(value)
            != {
                "version",
                "harness",
                "client_version",
                "session_id",
                "launch_directory",
                "agent_directory",
                "session_file",
                "session_directory",
            }
            or type(value["version"]) is not int
            or value["version"] != 1
            or value["harness"] != "pi"
            or native.harness != "pi"
            or value["client_version"] != VERSION
            or session_id(value["session_id"]) != native.session_id
            or path(value["launch_directory"]) != native.launch_directory
        ):
            raise HistoryConflict("Pi captured origin differs from requested native identity")
        for name in ("launch_directory", "agent_directory", "session_file", "session_directory"):
            value[name] = path(value[name])
        if value["session_file"].parent != value["session_directory"] or (
            native.history_path is not None and native.history_path != value["session_file"]
        ):
            raise HistoryConflict("Pi supplied native path differs from captured origin")
        return value
    except (ValueError, TypeError, KeyError, OSError, RuntimeError) as error:
        raise HistoryConflict("Pi captured native origin cannot be verified") from error
