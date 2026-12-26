"""Adapter-owned opaque origin and existing native-prefix projection receipt."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, replace
from pathlib import Path

from ...history import NativeCursor, ProjectionBoundary, _boundary, _cursor, _cursor_record, _shape
from ...processes import ProcessIdentity
from ...runtime import namespace
from ...session import _object, local_boot, process_alive
from . import origin
from .api import APIError
from .history import _dump


@dataclass(frozen=True)
class Context:
    origin: dict
    launch_directory: Path
    imported_cursor: NativeCursor | None = None
    projection: ProjectionBoundary | None = None
    instance: ProcessIdentity | None = None


def parse(value, session_id):
    if not isinstance(value, str):
        raise ValueError("invalid native read context")
    record = json.loads(value, object_pairs_hook=_object)
    _shape(
        record,
        {"version", "origin", "launch_directory"},
        {"imported_cursor", "projection", "instance"},
    )
    if type(record["version"]) is not int or record["version"] != 1:
        raise ValueError("unsupported native read context")
    selected = origin.validate(record["origin"])
    launch = origin.canonical(record["launch_directory"])
    prefix = projection = None
    if "imported_cursor" in record or "projection" in record:
        prefix, projection = _cursor(record["imported_cursor"]), _boundary(record["projection"])
        if (prefix.harness, prefix.session_id) != ("opencode", session_id):
            raise ValueError("native projection belongs to another source")
    instance = None
    if selected["database"] == ":memory:":
        saved = record["instance"]
        _shape(saved, {"boot", "namespace", "process"})
        if saved["boot"] != local_boot() or saved["namespace"] != namespace():
            raise ValueError("native in-memory instance differs")
        instance = origin.identity(saved["process"])
    elif "instance" in record:
        raise ValueError("persistent origin has an unexpected instance")
    return Context(selected, launch, prefix, projection, instance)


def encode(selected, launch_directory, *, backend=None, imported_cursor=None, projection=None):
    record = {
        "version": 1,
        "origin": origin.validate(selected),
        "launch_directory": str(launch_directory),
    }
    if imported_cursor is not None or projection is not None:
        record.update(
            imported_cursor=_cursor_record(imported_cursor), projection=asdict(projection)
        )
    if selected["database"] == ":memory:":
        record["instance"] = {
            "boot": local_boot(),
            "namespace": namespace(),
            "process": asdict(backend),
        }
    return _dump(record)


def bound_client(native):
    """Read/activity reconnect only. Native send keeps its instance-bound client."""
    from . import witness

    value, backend = witness.reference(native)
    selected = value.get("origin")
    if native.owner is None:
        # A binding from another boot has no current-boot native instance.
        # Reconnect only a named persistent origin; never inspect/revive its
        # historical PID or infer that a new in-memory server is the old one.
        if selected is None or selected["database"] == ":memory:":
            raise APIError("native backend instance is unverified")
        return origin.connect(selected)
    alive = process_alive(backend)
    if alive is False and selected is not None:
        return origin.connect(selected)
    client, backend = witness.native_client(native)
    if selected is not None and origin.capture(backend, client.endpoint.url) != selected:
        raise APIError("captured native history origin changed")
    return client, backend


def data_only(native):
    """Persistent coordinates only; an in-memory instance has no cold locator."""
    if native.history_context is None:
        return native
    try:
        value = json.loads(native.history_context, object_pairs_hook=_object)
        if (
            not isinstance(value, dict)
            or set(value) - {"imported_cursor", "projection", "instance"}
            != {"version", "origin", "launch_directory"}
            or type(value["version"]) is not int
            or value["version"] != 1
        ):
            raise ValueError("invalid source schema")
        selected = origin.validate(value["origin"])
        cwd = origin.canonical(value["launch_directory"])
        if native.owner is not None and cwd != native.launch_directory:
            raise ValueError("native read directory differs")
        context = None if selected["database"] == ":memory:" else encode(selected, cwd)
        return replace(native, launch_directory=cwd, history_context=context)
    except (AttributeError, KeyError, TypeError, ValueError, OSError) as error:
        from ...history import HistoryConflict

        raise HistoryConflict("OpenCode source coordinates cannot be validated") from error


def legacy_import_evidence(native, timeout):
    value = parse(native.history_context, native.session_id)
    if value.imported_cursor is None or value.projection is None:
        raise ValueError("legacy Native import has no exact copied prefix")
    return value.imported_cursor, value.projection
