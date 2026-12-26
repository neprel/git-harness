"""Machine-local native read locations, never admission or cleanup authority."""

from pathlib import Path

from .errors import GitHarnessError
from .history import HistoryConflict
from .session import (
    NativeSession,
    _read_json,
    atomic_json,
    read_registration,
    validate_registration,
)


def _record(value):
    """Keep only the fields needed to select native persisted history."""
    try:
        harness, sid, cwd, context = (
            value["harness"],
            value["session_id"],
            value["launch_directory"],
            value["history_context"],
        )
        if (
            any(
                not isinstance(item, str) or not item or "\0" in item
                for item in (harness, sid, cwd)
            )
            or (
                context is not None
                and (not isinstance(context, str) or not context or "\0" in context)
            )
            or not Path(cwd).is_absolute()
            or str(Path(cwd).resolve()) != cwd
        ):
            raise ValueError
        file = value.get("history_path")
        if file is not None and (
            not isinstance(file, str)
            or not Path(file).is_absolute()
            or str(Path(file).resolve()) != file
        ):
            raise ValueError
        return dict(
            harness=harness,
            session_id=sid,
            launch_directory=cwd,
            history_context=context,
            history_path=file,
        )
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
    result = []
    if target.path.exists():
        data = read_registration(target)
        for harness, record in data.items():
            if not isinstance(record, dict) or harness in {"tmux", "triggers"}:
                continue
            if "history_context" in record or "history_cwd" in record:
                result.append(
                    _record(
                        {
                            "harness": harness,
                            "session_id": record["session_id"],
                            "launch_directory": record.get("history_cwd"),
                            "history_context": record.get("history_context"),
                            "history_path": record.get("history_path"),
                        }
                    )
                )
    preferred = {(r["harness"], r["session_id"]) for r in result}
    if target.path.exists():
        for harness, record in data.items():
            if not isinstance(record, dict) or harness in {"tmux", "triggers"}:
                continue
            for sid, imported in import_metadata(record)["imports"].items():
                if (harness, sid) not in preferred:
                    item = location(imported["location"])
                    result.append({**item, "harness": harness, "session_id": sid})
                    preferred.add((harness, sid))
    if target.path.exists():
        for harness, record in data.items():
            if not isinstance(record, dict) or harness in {"tmux", "triggers"}:
                continue
            for sid, values in saved_sources(record).items():
                for value in values:
                    item = {**location(value), "harness": harness, "session_id": sid}
                    if item not in result:
                        result.append(item)
                preferred.add((harness, sid))
    result.extend(
        record
        for record in _new_records(target)
        if (record["harness"], record["session_id"]) not in preferred
    )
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
                    if (
                        (record["harness"], record["session_id"]) not in preferred
                        and record not in result
                        and record not in recovered
                    ):
                        recovered.append(record)
            result.extend(recovered)
        except (OSError, ValueError, KeyError, TypeError, AttributeError, GitHarnessError) as error:
            from .diagnostics import warn_exception

            # Keep every old byte. Unreadable/foreign authority is not a new read
            # basis, and must not hide independently recorded valid locations.
            warn_exception("warning: legacy Native read locations could not be recovered", error)
    return distinct(
        NativeSession(
            item["harness"],
            item["session_id"],
            Path(item["launch_directory"]),
            history_context=item["history_context"],
            history_path=Path(item["history_path"]) if item.get("history_path") else None,
        )
        for item in result
    )


def _native_record(native):
    return _record(
        {
            "harness": native.harness,
            "session_id": native.session_id,
            "launch_directory": str(native.launch_directory),
            "history_context": native.history_context,
            "history_path": str(native.history_path) if native.history_path is not None else None,
        }
    )


def preserve(target, native, *, data=None):
    """Save one actual source in its existing harness record, never a side map.

    Registration passes its pending descriptor so addressing and read location
    publish in one atomic replacement. Other callers hold the target lock.
    """
    supplied = data is not None
    data = dict(read_registration(target) if data is None else data)
    record = dict(data.get(native.harness, {}))
    if record.get("session_id") != native.session_id:
        raise HistoryConflict("Native read location differs from the saved harness session")
    source = _native_record(native)
    if record.get("history_cwd"):
        previous = {
            "cwd": record["history_cwd"],
            "context": record.get("history_context"),
            "path": record.get("history_path"),
        }
        incoming = {
            "cwd": source["launch_directory"],
            "context": source["history_context"],
            "path": source["history_path"],
        }
        if not same_location(previous, incoming):
            from .history import _encode

            sources = saved_sources(record)
            known = sources.setdefault(native.session_id, [])
            if previous not in known:
                known.append(previous)
            record["history_sources"] = _encode(sources).decode("utf-8")
    record["history_cwd"] = source["launch_directory"]
    if source["history_context"] is not None:
        record["history_context"] = source["history_context"]
    else:
        record.pop("history_context", None)
    if source.get("history_path") is not None:
        record["history_path"] = source["history_path"]
    else:
        record.pop("history_path", None)
    data[native.harness] = record
    validate_registration(data)
    if not supplied:
        atomic_json(target.path, data)
    return data


def import_metadata(record):
    """Actual copied-event identities plus one unresolved creation, never progress."""
    from .history import _decode, _digest, _text

    raw = record.get("history_import")
    if raw is None:
        return {"imports": {}, "unresolved": None}
    try:
        value = _decode(raw.encode("utf-8"))
        if set(value) != {"imports", "unresolved"} or not isinstance(value["imports"], dict):
            raise ValueError

        def canonical_ids(ids):
            if not isinstance(ids, list) or not ids or len(set(ids)) != len(ids):
                raise ValueError
            for identity in ids:
                _text(identity)

        for sid, imported in value["imports"].items():
            _text(sid)
            if set(imported) != {"canonical", "native", "location"}:
                raise ValueError
            canonical_ids(imported["canonical"])
            if not isinstance(imported["native"], dict):
                raise ValueError
            for identity, digest in imported["native"].items():
                _text(identity)
                _digest(digest)
            location(imported["location"])
        pending = value["unresolved"]
        if pending is not None:
            if set(pending) != {"canonical", "candidate", "location"}:
                raise ValueError
            canonical_ids(pending["canonical"])
            if pending["candidate"] is None:
                if pending["location"] is not None:
                    raise ValueError
            else:
                _text(pending["candidate"])
                location(pending["location"])
        return value
    except (AttributeError, KeyError, TypeError, ValueError, GitHarnessError) as error:
        raise HistoryConflict("saved Native import identity is invalid") from error


def location(value):
    """Only non-derivable local source coordinates, no Native activity evidence."""
    if not isinstance(value, dict) or set(value) != {"cwd", "context", "path"}:
        raise HistoryConflict("saved import location is invalid")
    return _record(
        {
            "harness": "location",
            "session_id": "location",
            "launch_directory": value["cwd"],
            "history_context": value["context"],
            "history_path": value["path"],
        }
    )


def native_location(native):
    value = _native_record(native)
    return {
        "cwd": value["launch_directory"],
        "context": value["history_context"],
        "path": value["history_path"],
    }


def import_identity(record, session_id):
    return import_metadata(record)["imports"].get(session_id)


def pending_record(record):
    """A narrow SID-absent unknown creation, never a fabricated Native session."""
    return set(record) == {"history_import"} and import_metadata(record)["unresolved"] is not None


def saved_sources(record):
    """Only older non-derivable source locations from this harness descriptor."""
    from .history import _decode, _text

    raw = record.get("history_sources")
    if raw is None:
        return {}
    try:
        sources = _decode(raw.encode("utf-8"))
        for sid, values in sources.items():
            _text(sid)
            if not isinstance(values, list) or not values:
                raise ValueError
            for value in values:
                location(value)
        return sources
    except (AttributeError, TypeError, ValueError, GitHarnessError) as error:
        raise HistoryConflict("saved Native source coordinates are invalid") from error


def retain_previous(record, previous):
    """A new Native SID does not erase the sole coordinates of the old source."""
    from .history import _encode

    sources = saved_sources(previous)
    sid = previous.get("session_id")
    if sid and sid == record.get("session_id"):
        for field in ("history_cwd", "history_context", "history_path"):
            if field in previous:
                record.setdefault(field, previous[field])
    if (
        sid
        and sid != record.get("session_id")
        and previous.get("history_cwd")
        and sid not in import_metadata(previous)["imports"]
    ):
        old = {
            "cwd": previous["history_cwd"],
            "context": previous.get("history_context"),
            "path": previous.get("history_path"),
        }
        location(old)
        known = sources.setdefault(sid, [])
        if old not in known:
            known.append(old)
    if sources:
        record["history_sources"] = _encode(sources).decode("utf-8")
    if "history_import" in previous:
        record["history_import"] = previous["history_import"]
    return record


def retain(data, native):
    """Keep a recovered old source's necessary location without selecting it."""
    from .history import _encode

    record = dict(data.get(native.harness, {}))
    if not record.get("session_id"):
        record["session_id"] = native.session_id
    data = {**data, native.harness: record}
    if record["session_id"] == native.session_id:
        return preserve(None, native, data=data)
    if native.session_id not in import_metadata(record)["imports"]:
        sources = saved_sources(record)
        known = sources.setdefault(native.session_id, [])
        value = native_location(native)
        if value not in known:
            known.append(value)
        record["history_sources"] = _encode(sources).decode("utf-8")
    return data


def same_location(left, right):
    if left["cwd"] != right["cwd"]:
        return False
    if left["context"] == right["context"] and left["context"] is not None:
        return True
    if left["path"] is not None and left["path"] == right["path"]:
        return True
    if (left["context"] is None and left["path"] is None) or (
        right["context"] is None and right["path"] is None
    ):
        return True  # No non-derivable information in the unbound alternative.
    return (
        left["context"] is None
        and right["context"] is None
        and (left["path"] is None or right["path"] is None)
    )


def distinct(native_sessions):
    """Coalesce redundant coordinates, keeping actual file paths when available."""
    result = []
    for native in native_sessions:
        for position, previous in enumerate(result):
            if (previous.harness, previous.session_id) == (
                native.harness,
                native.session_id,
            ) and same_location(native_location(previous), native_location(native)):
                previous_score = int(previous.history_context is not None) + int(
                    previous.history_path is not None
                )
                incoming_score = int(native.history_context is not None) + int(
                    native.history_path is not None
                )
                if incoming_score > previous_score:
                    result[position] = native
                break
        else:
            result.append(native)
    return tuple(result)


def legacy_sources(target):
    """Strict retirement input, unlike best-effort hints for ordinary actions."""
    result = _new_records(target)
    path = target.runtime_directory / "owners.json"
    if path.exists() or path.is_symlink():
        if path.is_symlink():
            raise HistoryConflict("legacy source metadata is an unsafe alias")
        value = _read_json(path)
        if value.get("version") == 2 and (
            value.get("target") != str(target.path)
            or set(value) - {"version", "target", "current", "previous", "bindings", "launch"}
        ):
            raise HistoryConflict("legacy source metadata is foreign or has unknown data")
        for item in _legacy(value):
            if item.get("history_context") is not None:
                record = _record(item)
                if record not in result:
                    result.append(record)
    return tuple(
        NativeSession(
            item["harness"],
            item["session_id"],
            Path(item["launch_directory"]),
            history_context=item["history_context"],
            history_path=Path(item["history_path"]) if item.get("history_path") else None,
        )
        for item in result
    )


def retire_legacy(target):
    """Remove only recovered generated metadata, keeping adjacent kernel anchors."""
    import os
    import re
    import stat

    from .processes import migrate_legacy_workers

    root = target.runtime_directory
    if not root.exists():
        return
    if root.is_symlink():
        raise HistoryConflict("legacy source directory is an unsafe alias")
    paths = tuple(root.iterdir())
    known = {"owners.json", "history-origins.json", "mutation.lock", ".gitignore", "workers"}
    if any(
        path.name not in known and re.fullmatch(r"worker-[0-9a-f]{64}\.lock", path.name) is None
        for path in paths
    ):
        raise HistoryConflict("legacy runtime contains unresolved or unknown data")
    for path in paths:
        if (
            path.is_symlink()
            or (path.name == "workers" and not path.is_dir())
            or (path.name != "workers" and not path.is_file())
        ):
            raise HistoryConflict("legacy runtime contains an unsafe resource")
        if path.name == ".gitignore" and path.read_bytes() != b"*\n":
            raise HistoryConflict("legacy runtime contains an unknown ignore file")
        if path.name == "mutation.lock":
            adjacent = target.path.with_name("." + target.path.name + ".lock")
            if not path.samefile(adjacent) or path.stat().st_size != 0:
                raise HistoryConflict("legacy runtime lock has another kernel identity")
        if path.name.startswith("worker-"):
            info = path.stat()
            if (
                not stat.S_ISREG(info.st_mode)
                or info.st_size != 0
                or os.name != "nt"
                and (info.st_uid != os.getuid() or info.st_mode & 0o077)
            ):
                raise HistoryConflict("legacy worker lock is not an empty private file")
    # Actual PID records keep their exact resource association. This does not
    # discover processes, signal them, or adopt today's Native owner.
    try:
        migrate_legacy_workers(target)
    except (OSError, ValueError, GitHarnessError) as error:
        raise HistoryConflict("legacy worker resources could not be recovered safely") from error
    for path in paths:
        if path.name == "workers":
            if any(path.iterdir()):
                raise HistoryConflict("legacy worker records still need recovery")
            path.rmdir()
        else:
            path.unlink()
    root.rmdir()
