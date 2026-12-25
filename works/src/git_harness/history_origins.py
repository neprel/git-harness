"""Machine-local native read locations, never admission or cleanup authority."""

from pathlib import Path

from .errors import GitHarnessError
from .history import HistoryConflict
from .session import NativeSession, _read_json, _runtime_directory, atomic_json


def _record(value):
    """Keep only the fields needed to select native persisted history."""
    try:
        harness, sid, cwd, context = (
            value["harness"], value["session_id"],
            value["launch_directory"], value["history_context"],
        )
        if (
            any(not isinstance(item, str) or not item or "\0" in item
                for item in (harness, sid, cwd, context))
            or not Path(cwd).is_absolute()
            or str(Path(cwd).resolve()) != cwd
        ):
            raise ValueError
        return dict(harness=harness, session_id=sid, launch_directory=cwd, history_context=context)
    except (KeyError, TypeError, ValueError, OSError) as error:
        raise HistoryConflict("saved native history location is invalid") from error


def _legacy(value):
    """Read old source fields without consulting old process/boot/generation proof."""
    if value.get("version") == 2:
        yield from value.get("bindings", ())
        for name in ("current", "previous"):
            pair = value.get(name)
            if isinstance(pair, dict) and isinstance(pair.get("entry"), dict):
                yield from pair["entry"].get("bindings", ())
        return
    entries = value.get("entries", value)
    if not isinstance(entries, dict):
        raise HistoryConflict("saved native history locations are invalid")
    for entry in entries.values():
        if not isinstance(entry, dict):
            continue
        for harness, context in entry.get("native_contexts", {}).items():
            yield {
                "harness": harness,
                "session_id": context["descriptor"][harness]["session_id"],
                "launch_directory": context["launch_directory"],
                "history_context": context["history_context"],
            }


def _new_records(target):
    """The new map never grows by copying retired process-context records."""
    result = []
    path = target.runtime_directory / "history-origins.json"
    if path.exists() or path.is_symlink():
        value = _read_json(path)
        if value.get("version") != 1 or value.get("target") != str(target.path):
            raise HistoryConflict("saved native history locations belong to another target")
        if not isinstance(value.get("origins"), list):
            raise HistoryConflict("saved native history locations are invalid")
        result.extend(_record(item) for item in value["origins"])
    return result


def load(target):
    """Retain all distinct origins; the owning reader resolves source ambiguity."""
    result = _new_records(target)
    legacy = target.runtime_directory / "owners.json"
    if legacy.exists() or legacy.is_symlink():
        try:
            value = _read_json(legacy)
            if value.get("version") == 2 and value.get("target") != str(target.path):
                raise HistoryConflict("legacy Native read locations belong to another target")
            recovered = []
            for item in _legacy(value):
                if item.get("history_context") is not None:
                    record = _record(item)
                    if record not in result and record not in recovered:
                        recovered.append(record)
            result.extend(recovered)
        except (OSError, ValueError, KeyError, TypeError, AttributeError, GitHarnessError) as error:
            from .diagnostics import warn_exception

            # Keep every old byte. Unreadable/foreign authority is not a new read
            # basis, and must not hide independently recorded valid locations.
            warn_exception("warning: legacy Native read locations could not be recovered", error)
    return tuple(
        NativeSession(
            item["harness"], item["session_id"], Path(item["launch_directory"]),
            history_context=item["history_context"],
        )
        for item in result
    )


def _native_record(native):
    return _record({
        "harness": native.harness, "session_id": native.session_id,
        "launch_directory": str(native.launch_directory),
        "history_context": native.history_context,
    })


def preserve(target, native):
    """Called under the short target publication lock; never remove legacy bytes."""
    origins = _new_records(target)
    if native.history_context is not None:
        record = _native_record(native)
        if record not in origins:
            origins.append(record)
    if origins:
        _runtime_directory(target)
        atomic_json(
            target.runtime_directory / "history-origins.json",
            {"version": 1, "target": str(target.path), "origins": origins},
        )
