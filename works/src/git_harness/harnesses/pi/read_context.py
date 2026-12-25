"""Captured Pi file/profile origin; never cleanup or writer-inactivity authority."""

import hashlib
import json
import math
import os
from dataclasses import asdict, replace
from pathlib import Path

from ...history import HistoryConflict, _boundary
from ...processes import ProcessIdentity
from ...session import valid_boot_proof
from .history import _load, session_id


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


def encode(native, *, agent_dir, session_file, session_dir, client_version=None):
    if native.harness != "pi":
        raise HistoryConflict("Pi origin identifies another harness")
    value = {
        "version": 1,
        "harness": "pi",
        "client_version": client_version,
        "session_id": session_id(native.session_id),
        "launch_directory": str(path(str(native.launch_directory))),
        "agent_directory": str(path(str(agent_dir))),
        "session_file": str(path(str(session_file))),
        "session_directory": str(path(str(session_dir))),
    }
    if path(value["session_file"]).parent != path(value["session_directory"]):
        raise HistoryConflict("Pi file differs from captured session directory")
    return json.dumps(value, separators=(",", ":"), sort_keys=True)


def read_locator(native):
    """Resolve only an unbound former-read locator; confer no runtime authority."""
    if (
        native.owner is not None
        or native.endpoints
        or native.history_path is not None
        or native.history_context is None
    ):
        return native
    try:
        value = _load(native.history_context.encode("utf-8"))
        captured = replace(native, launch_directory=path(value["launch_directory"]))
    except (AttributeError, KeyError, TypeError, ValueError) as error:
        raise HistoryConflict("Pi former read origin cannot be verified") from error
    decode(captured)
    return captured


def decode(native):
    if not isinstance(native.history_context, str):
        raise HistoryConflict("Pi captured native origin is missing")
    try:
        value = _load(native.history_context.encode("utf-8"))
        if (
            not isinstance(value, dict)
            or set(value) - {"import", "backend"}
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
            or (
                value["client_version"] is not None
                and (
                    not isinstance(value["client_version"], str)
                    or not value["client_version"]
                    or "\0" in value["client_version"]
                )
            )
            or session_id(value["session_id"]) != native.session_id
            or path(value["launch_directory"]) != native.launch_directory
        ):
            raise HistoryConflict("Pi captured origin differs from requested native identity")
        for name in ("launch_directory", "agent_directory", "session_file", "session_directory"):
            value[name] = path(value[name])
        if "backend" in value:
            backend = value["backend"]
            if (
                not isinstance(backend, dict)
                or set(backend) != {"process", "boot"}
                or not valid_boot_proof(backend["boot"])
                or not isinstance(backend["process"], dict)
                or set(backend["process"]) != {"pid", "created_at"}
                or type(backend["process"]["pid"]) is not int
                or backend["process"]["pid"] <= 0
                or type(backend["process"]["created_at"]) not in (int, float)
                or not math.isfinite(backend["process"]["created_at"])
                or backend["process"]["created_at"] <= 0
            ):
                raise HistoryConflict("Pi captured backend reference is malformed")
            value["backend"] = {**backend, "process": ProcessIdentity(**backend["process"])}
        if "import" in value:
            imported = value["import"]
            if (
                not isinstance(imported, dict)
                or set(imported) != {"projection", "byte_offset", "prefix_sha256", "leaf_id"}
                or type(imported["byte_offset"]) is not int
                or not 0 < imported["byte_offset"] <= 256 * 1024**2
                or not isinstance(imported["prefix_sha256"], str)
                or len(imported["prefix_sha256"]) != 64
                or any(c not in "0123456789abcdef" for c in imported["prefix_sha256"])
                or not isinstance(imported["leaf_id"], str)
                or len(imported["leaf_id"]) != 8
                or any(c not in "0123456789abcdef" for c in imported["leaf_id"])
            ):
                raise HistoryConflict("Pi imported native prefix receipt is malformed")
            _boundary(imported["projection"])
        if value["session_file"].parent != value["session_directory"] or (
            native.history_path is not None and native.history_path != value["session_file"]
        ):
            raise HistoryConflict("Pi supplied native path differs from captured origin")
        return value
    except (ValueError, TypeError, KeyError, OSError, RuntimeError) as error:
        raise HistoryConflict("Pi captured native origin cannot be verified") from error


def with_import(native, projected, projection):
    """Existing opaque Core context carries this immutable projection receipt."""
    value = _load(native.history_context.encode())
    value["import"] = {
        "projection": asdict(_boundary(asdict(projection))),
        "byte_offset": len(projected.data),
        "prefix_sha256": hashlib.sha256(projected.data).hexdigest(),
        "leaf_id": projected.leaf_id,
    }
    return json.dumps(value, separators=(",", ":"), sort_keys=True)


def with_backend(native, identity, boot):
    """Capture only the bridge's verified parent, before its first checkpoint."""
    value = _load(native.history_context.encode())
    value["backend"] = {"process": asdict(identity), "boot": boot}
    return json.dumps(value, separators=(",", ":"), sort_keys=True)


def validate_match(native_session, canonical, timeout):
    """Retain exact canonical bytes only after locator and import-prefix checks."""
    from ...runtime import Budget
    from . import activity, native, storage

    budget = Budget(timeout)
    captured = replace(native_session, history_context=canonical)
    if activity.origin(native_session) != activity.origin(captured):
        raise HistoryConflict("Pi canonical and Native read origins differ")
    current, previous = decode(native_session), decode(captured)
    if current.get("import") is not None and current["import"] != previous.get("import"):
        raise HistoryConflict("Pi canonical and Native import bases differ")
    if previous.get("import") is not None:
        raw = native.raw_file(previous["session_file"], 256 * 1024**2)
        prefix = storage.prefix(captured, raw)
        projected = _boundary(previous["import"]["projection"])
        if len(prefix.events) != projected.event_count:
            raise HistoryConflict("Pi canonical import projection differs from its Native prefix")
    budget.remaining()
    return captured


def prepare_publication(selected, target, timeout):
    """Qualify data-only export; old canonical/legacy bytes remain in place."""
    from ... import history_origins
    from ...defaults import Environment
    from ...history import HistoryStore, SourceIdentity
    from ...runtime import Budget
    from . import activity

    budget = Budget(timeout)
    origins = history_origins.load(target)
    store = HistoryStore(target, Environment.from_environ(os.environ))
    pin = store.pin()
    snapshot = store.snapshot()
    key = SourceIdentity("pi", selected.session_id).key
    entry = snapshot.sessions.get(key) if snapshot else None
    candidates = list(origins)
    if entry is not None and entry.history_context is not None:
        candidates.append(replace(selected, history_context=entry.history_context))
    export = selected
    if decode(selected).get("backend") is not None:
        export = None
    for candidate in candidates:
        if (candidate.harness, candidate.session_id) != ("pi", selected.session_id):
            continue
        value = decode(candidate)
        if (value.get("backend") is not None
                and activity.origin(candidate) == activity.origin(selected)):
            validate_match(selected, candidate.history_context, budget.remaining())
            export = None
    store.check_pin(pin)
    def recheck():
        store.check_pin(pin)
        if history_origins.load(target) != origins:
            raise HistoryConflict("Pi read origins changed during publication")
    return export, recheck
