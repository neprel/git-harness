"""Task-only selected fixture snapshot; no Native calls, profile export or writes."""

import hashlib
import json
import re
import sqlite3
import time
import traceback
from contextlib import closing
from dataclasses import asdict, replace
from datetime import UTC, datetime
from pathlib import Path

from git_harness.harnesses.antigravity import configuration, history, read_context, selection, wire
from git_harness.session import NativeSession

LIMIT = 2 * 1024 * 1024
STAGES = {"before-native", "first-not-found", "init-unconfirmed", "registered", "cleanup"}
SCOPE = Path("/tmp/task044-phase4-scope.json")
OUTPUT = Path("/tmp/task044-phase4-capture")


def digest(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def error_fact(error):
    site = traceback.extract_tb(error.__traceback__)[-1]
    return {
        "available": False,
        "error_class": type(error).__name__,
        "site": {"file": Path(site.filename).name, "line": site.lineno, "function": site.name},
    }


def sqlite_snapshot(path):
    """Same readonly backup shape as storage.read; busy aborts without retry."""
    raw, identity = selection._snapshot(path, LIMIT)
    if raw is None:
        raise FileNotFoundError
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=0.1)) as source:
        source.execute("PRAGMA trusted_schema=OFF")
        source.execute("PRAGMA query_only=ON")
        page_size = source.execute("PRAGMA page_size").fetchone()[0]

        def progress(status, remaining, total):
            if status not in (sqlite3.SQLITE_OK, sqlite3.SQLITE_DONE) or total * page_size > LIMIT:
                raise ValueError("snapshot unavailable")

        with closing(sqlite3.connect(":memory:")) as backup:
            source.backup(backup, pages=32, progress=progress, sleep=0)
            result = backup.serialize()
    after = selection._snapshot(path, LIMIT)[1]
    if after is None or after[:2] != identity[:2] or len(result) > LIMIT:
        raise ValueError("snapshot identity changed")
    return result


def memory_database(raw):
    # The existing codec's documented deserialize-copy normalization, never disk.
    if raw[18:20] == b"\x02\x02":
        raw = raw[:18] + b"\x01\x01" + raw[20:]
    db = sqlite3.connect(":memory:")
    try:
        db.deserialize(raw)
        db.execute("PRAGMA trusted_schema=OFF")
        db.execute("PRAGMA query_only=ON")
        return db
    except BaseException:
        db.close()
        raise


def summary_facts(raw, context):
    fields = wire.fields(raw)
    if {n for n, _, _ in fields} - {1, 2, 3, 4, 5, 7, 9, 10, 15, 16, 17, 22}:
        raise ValueError("unrecognized summary fields")
    uri = Path(context["cwd"]).as_uri()
    if wire.one(fields, 1, 2).decode() != context["expected"][0][1]:
        raise ValueError("uncontrolled summary preview")
    folder = wire.fields(wire.one(fields, 9, 2))
    root = wire.fields(wire.one(fields, 17, 2))
    if wire.one(folder, 1, 2).decode() != uri or wire.one(root, 6, 2).decode() != context["sid"]:
        raise ValueError("summary origin differs")
    trajectory = history.session_id(wire.one(fields, 4, 2).decode())
    return {
        **digest(raw),
        "trajectory_id": trajectory,
        "field_shapes": [[n, k, len(v) if isinstance(v, bytes) else v] for n, k, v in fields],
    }


def collect(context):
    """Read one requested SID; independently record missing/malformed parts."""
    if set(context) != {"root", "home", "cwd", "target", "client", "settings", "sid", "expected"}:
        raise ValueError("unexpected context keys")
    root = Path(context["root"])
    for name in ("root", "home", "cwd", "target", "client", "settings"):
        path = Path(context[name])
        if not path.is_absolute() or path.resolve() != path:
            raise ValueError("noncanonical capture path")
        if name not in {"root", "client"} and not path.is_relative_to(root):
            raise ValueError("foreign capture path")
    sid = history.session_id(context["sid"])
    expected = [tuple(v) for v in context["expected"]]
    if not 0 < len(expected) <= 8 or any(
        r not in {"user", "assistant"} or not isinstance(t, str) or len(t) > 16384
        for r, t in expected
    ):
        raise ValueError("uncontrolled expected projection")
    home, cwd = Path(context["home"]), Path(context["cwd"])
    profile = home / ".gemini/antigravity-cli"
    facts, artifacts = (
        {"context": context, "cross_file_atomic": False, "parts": {}, "snapshot_metadata": {}},
        {},
    )
    expected_summary = None

    def part(name, callback):
        try:
            facts["parts"][name] = {"available": True, "time_ns": time.monotonic_ns(), **callback()}
        except Exception as error:
            facts["parts"][name] = {"time_ns": time.monotonic_ns(), **error_fact(error)}

    def database():
        nonlocal expected_summary
        physical, _ = selection._snapshot(profile / "conversations" / (sid + ".db"), LIMIT)
        try:
            raw = sqlite_snapshot(profile / "conversations" / (sid + ".db"))
        except Exception:
            if physical is not None:
                artifacts["conversation-main.db"] = physical
                facts["snapshot_metadata"]["conversation"] = {
                    "physical_main_file": digest(physical),
                    "coherent_backup_unavailable": True,
                }
            raise
        artifacts["conversation.db"] = raw
        facts["snapshot_metadata"]["conversation"] = {
            "coherent_backup": digest(raw),
            "physical_main_file": digest(physical),
        }
        decoded = history.decode(raw, sid)
        if [(v.role.value, v.content.text) for v in decoded.events] != expected:
            raise ValueError("uncontrolled projection")
        with closing(memory_database(raw)) as db:
            tables = {
                row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")
            }
            if tables != set(history.SCHEMA):
                raise ValueError("unrecognized conversation tables")
            meta = db.execute("SELECT * FROM trajectory_meta").fetchall()
            facts["snapshot_metadata"]["conversation"]["pragmas"] = {
                key: db.execute("PRAGMA " + key).fetchone()[0]
                for key in ("user_version", "application_id", "page_size", "schema_version")
            }
            root = wire.fields(
                db.execute("SELECT data FROM trajectory_metadata_blob WHERE id='main'").fetchone()[
                    0
                ]
            )
        seconds = wire.one(wire.fields(wire.one(root, 2, 2)), 1, 0)
        stamp = datetime.fromtimestamp(seconds, UTC).isoformat()
        generated, _ = history.serialize_candidate(decoded.events, sid, meta[0][0], cwd, stamp)
        # Compare backup with backup: SQLite changes the receiver schema cookie.
        with (
            closing(memory_database(generated)) as reference,
            closing(sqlite3.connect(":memory:")) as copy,
        ):
            reference.backup(copy)
            comparable = copy.serialize()
        actual = raw[:18] + b"\x01\x01" + raw[20:] if raw[18:20] == b"\x02\x02" else raw
        facts["snapshot_metadata"]["conversation"]["matches_existing_writer_backup"] = (
            actual == comparable
        )
        _, cache_entry = selection.render(generated, sid, meta[0][0], cwd, stamp)
        expected_summary = wire.one(wire.fields(wire.one(wire.fields(cache_entry), 1, 2)), 2, 2)
        return {
            **digest(raw),
            "events": len(decoded.events),
            "cursor": asdict(decoded.cursor),
            "trajectory_meta": meta,
            "projection_matches_controlled_prefix": True,
        }

    part("conversation", database)

    def summary():
        raw = sqlite_snapshot(profile / "conversation_summaries.db")
        with closing(memory_database(raw)) as db:
            names = [v[1] for v in db.execute("PRAGMA table_info(conversation_summaries)")]
            rows = db.execute(
                "SELECT * FROM conversation_summaries WHERE conversation_id=?", (sid,)
            ).fetchall()
        if len(rows) != 1:
            return {"selected_rows": len(rows), "database": digest(raw)}
        selected = dict(zip(names, rows[0], strict=True))
        blob = selected.pop("raw_summary")
        with closing(sqlite3.connect(":memory:")) as template:
            template.execute(
                "CREATE TABLE conversation_summaries (" + selection.SUMMARY_SCHEMA + ")"
            )
            known = {
                value[1] for value in template.execute("PRAGMA table_info(conversation_summaries)")
            }
        row = {
            key: value
            if key in known and not isinstance(value, bytes)
            else digest(value if isinstance(value, bytes) else str(value).encode())
            for key, value in selected.items()
        }
        artifacts["summary-row.json"] = (json.dumps(row, sort_keys=True) + "\n").encode()
        if isinstance(blob, bytes):
            artifacts["summary.pb"] = blob
        facts["snapshot_metadata"]["summary_wire"] = {
            **digest(blob),
            "matches_existing_writer_wire": blob == expected_summary
            if expected_summary is not None
            else None,
        }
        data = summary_facts(blob, context)
        facts["snapshot_metadata"]["summary_wire"].update(data)
        return {"selected_rows": 1, "database": digest(raw), "row": row, "wire": data}

    part("summary", summary)

    def cache():
        raw, _ = selection._snapshot(profile / "jetbox_summaries_proto.pb", LIMIT)
        if raw is None:
            return {"present": False, "selected_entries": 0}
        entries = []
        for n, k, value in wire.fields(raw):
            if (n, k) == (1, 2) and wire.one(wire.fields(value), 1, 2).decode() == sid:
                entries.append(value)
        if len(entries) != 1:
            return {"present": True, "file": digest(raw), "selected_entries": len(entries)}
        artifacts["cache-entry.pb"] = entries[0]
        entry = wire.fields(entries[0])
        if {n for n, _, _ in entry} != {1, 2}:
            raise ValueError("unrecognized cache entry")
        selected = wire.one(entry, 2, 2)
        facts["snapshot_metadata"]["cache_selected_wire"] = {
            **digest(selected),
            "matches_existing_writer_wire": selected == expected_summary
            if expected_summary is not None
            else None,
        }
        data = summary_facts(selected, context)
        facts["snapshot_metadata"]["cache_selected_wire"].update(data)
        return {"present": True, "file": digest(raw), "selected_entries": 1, "wire": data}

    part("cache", cache)

    def receipt():
        session = NativeSession("antigravity", sid, cwd)
        session = replace(session, history_context=read_context.encode(session, home))
        origin = read_context.origin(session)
        if origin is None:
            return {"present": False}
        if (
            origin.client != Path(context["client"])
            or origin.target.path != Path(context["target"])
            or origin.projection.event_count != len(expected)
        ):
            raise ValueError("receipt origin differs")
        raw, _ = selection._snapshot(read_context.receipt_path(session, home), 65536)
        artifacts["receipt.json"] = raw
        return {
            "present": True,
            **digest(raw),
            "origin": {
                "home": str(origin.home),
                "client": str(origin.client),
                "target": str(origin.target.path),
            },
            "projection": asdict(origin.projection),
            "cursor": asdict(origin.cursor),
        }

    part("receipt", receipt)

    def configs():
        result = {}
        for name, path in [
            ("native_home", profile / "settings.json"),
            ("selected_settings", Path(context["settings"])),
            ("local_hooks", cwd / configuration.LOCAL_HOOKS),
        ]:
            raw, _ = selection._snapshot(path, 65536)
            if raw is None:
                result[name] = {"present": False}
                continue
            value = json.loads(raw)
            status = value.get("statusLine", {})
            namespace = value.get("git-harness", {})
            hooks = namespace.get("Stop", []) if isinstance(namespace, dict) else []
            result[name] = {
                "present": True,
                **digest(raw),
                "modelProvider_is_gemini": value.get("modelProvider") == "gemini",
                "status_type_command": isinstance(status, dict) and status.get("type") == "command",
                "status_command_sha256": hashlib.sha256(
                    str(status.get("command", "")).encode()
                ).hexdigest()
                if isinstance(status, dict)
                else None,
                "Stop_handler_count": len(hooks),
                "Stop_command_hashes": [
                    hashlib.sha256(str(item.get("command", "")).encode()).hexdigest()
                    for item in hooks
                    if isinstance(item, dict)
                ],
                "Stop_managed_shape": [
                    configuration.checkpoint_hook(item.get("command"))
                    for item in hooks
                    if isinstance(item, dict)
                ],
            }
        return result

    part("configuration", configs)

    def existing_errors():
        path = profile / "cli.log"
        if path.is_symlink():
            path = path.resolve()
            if not path.is_relative_to(profile):
                raise ValueError("foreign native log")
        raw, _ = selection._snapshot(path, LIMIT)
        if raw is None:
            return {"present": False}
        text = raw.decode(errors="replace")
        selected = [line for line in text.splitlines() if sid in line]
        return {
            "present": True,
            **digest(raw),
            "selected_sid_line_count": len(selected),
            "selected_not_found": any("not found" in line.lower() for line in selected),
            "candidate_error_classes": sorted(
                set(
                    re.findall(
                        r"\b[A-Za-z][A-Za-z0-9_]{0,48}(?:Error|Exception)\b", "\n".join(selected)
                    )
                )
            )[:16],
            "candidate_internal_sites": sorted(
                set(
                    re.findall(
                        r"\b[A-Za-z0-9_.-]+\.(?:js|ts|py):[0-9]+(?::[0-9]+)?", "\n".join(selected)
                    )
                )
            )[:16],
            "raw_log_exported": False,
            "structured_native_load_reason_verified": False,
        }

    part("existing_errors", existing_errors)
    parts = facts["parts"]
    facts["relations"] = {
        "receipt_cursor_matches_conversation": parts["receipt"].get("cursor")
        == parts["conversation"].get("cursor")
        if parts["receipt"].get("present") and parts["conversation"]["available"]
        else None,
        "summary_cache_same_wire": parts["summary"].get("wire", {}).get("sha256")
        == parts["cache"].get("wire", {}).get("sha256")
        if parts["summary"].get("selected_rows") == parts["cache"].get("selected_entries") == 1
        else None,
    }
    return facts, artifacts


def capture(context, stage, output):
    """Return unavailable on capture/export failure; never change native authority."""
    try:
        if stage not in STAGES or output.resolve() != output:
            raise ValueError("invalid capture destination")
        directory = output / stage
        directory.mkdir(parents=True, exist_ok=False)
        facts, artifacts = collect(context)
        for name, raw in artifacts.items():
            if len(raw) > LIMIT:
                raise ValueError("artifact over bound")
            (directory / name).write_bytes(raw)
        (directory / "facts.json").write_text(json.dumps(facts, sort_keys=True, indent=2) + "\n")
        return {
            "available": True,
            "stage": stage,
            "parts": facts["parts"],
            "artifacts": {name: digest(raw) for name, raw in artifacts.items()},
        }
    except Exception as error:
        return {"stage": stage, **error_fact(error)}


def before_native(target, environment, client, sid, settings):
    """Called once immediately before the unchanged foreground Popen."""

    def bounded(value, limit=4096):
        value = str(value) if isinstance(value, Path) else value
        return (
            value if isinstance(value, str) and len(value) <= limit and "\0" not in value else None
        )

    launch = {
        "actual_sid": bounded(sid, 64),
        "actual_home": bounded(environment.get("HOME")),
        "actual_cwd": bounded(target.launch_directory),
        "actual_target": bounded(target.path),
        "actual_client": bounded(client),
        "actual_settings": bounded(settings),
        "capture": {"available": False, "reason": "not_started"},
    }
    try:
        if OUTPUT.resolve() != OUTPUT:
            raise ValueError("noncanonical observer output")
        scope = json.loads(SCOPE.read_text())
        launch["match_flags"] = {
            key: scope[key] == launch["actual_" + key]
            for key in ("home", "cwd", "target", "client", "settings")
        }
        OUTPUT.mkdir(exist_ok=True)
        (OUTPUT / "launch.json").write_text(json.dumps(launch, sort_keys=True, indent=2) + "\n")
        if not all(launch["match_flags"].values()):
            raise ValueError("actual launch differs from controlled scope")
        context = {**scope, "sid": history.session_id(sid)}
        result = capture(context, "before-native", OUTPUT)
        if result["available"]:
            (OUTPUT / "context.json").write_text(json.dumps(context, sort_keys=True) + "\n")
        launch["capture"] = result
        # Existing canonical mapping, separately from requested foreground inputs.
        try:
            from git_harness.defaults import Environment
            from git_harness.history import HistoryStore, SourceIdentity

            snapshot = HistoryStore(target, Environment.from_environ(environment)).snapshot()
            entry = (
                snapshot.sessions.get(SourceIdentity("antigravity", sid).key) if snapshot else None
            )
            contexts = (
                {entry.history_context}
                if entry is not None and entry.history_context is not None
                else set()
            )
            pending = HistoryStore(target, Environment.from_environ(environment))._pending()
            candidate = pending.get("candidate") if pending else None
            pending_context = (
                candidate.get("history_context")
                if candidate
                and candidate.get("source") == {"harness": "antigravity", "session_id": sid}
                else None
            )
            if pending_context is not None:
                contexts.add(pending_context)
            if not contexts:
                launch["saved_origin"] = {"available": False, "reason": "mapping_context_missing"}
            elif len(contexts) != 1:
                launch["saved_origin"] = {"available": False, "reason": "mapping_context_disagrees"}
            else:
                saved_context = contexts.pop()
                saved = read_context.resolve(
                    NativeSession(
                        "antigravity",
                        sid,
                        target.launch_directory,
                        history_context=saved_context,
                    )
                )
                launch["saved_origin"] = {
                    "available": True,
                    "home": str(read_context.home(saved)),
                    "cwd": str(saved.launch_directory),
                    "context_sha256": hashlib.sha256(saved_context.encode()).hexdigest(),
                    "pending_candidate_context_present": pending_context is not None,
                    "matches_requested_origin": (read_context.home(saved), saved.launch_directory)
                    == (Path(scope["home"]), Path(scope["cwd"])),
                }
        except Exception as error:
            launch["saved_origin"] = error_fact(error)
        OUTPUT.mkdir(exist_ok=True)
        (OUTPUT / "launch.json").write_text(json.dumps(launch, sort_keys=True, indent=2) + "\n")
        return result
    except Exception as error:
        result = error_fact(error)
        launch["capture"] = result
        try:
            if OUTPUT.resolve() != OUTPUT:
                raise ValueError("noncanonical observer output")
            OUTPUT.mkdir(exist_ok=True)
            (OUTPUT / "launch.json").write_text(json.dumps(launch, sort_keys=True, indent=2) + "\n")
        except Exception:
            pass  # Caller receives unavailable even when metadata cannot be written.
        return result


def observed(case, stage):
    """Consume only an existing frame/registration/cleanup event, never query UI."""
    try:
        context = json.loads((OUTPUT / "context.json").read_text())
        result = capture(context, stage, OUTPUT)
    except Exception as error:
        result = error_fact(error)
    case.report.setdefault("task044_phase4_capture", {})[stage] = result
    return result


class ObservationComplete(RuntimeError):
    """Diagnostic stop, never an original gate failure or success."""


def frame_observed(case, name, frame, controlled_frame=None):
    if name != "antigravity" or case.report["phases"][-1]["phase"] != 4:
        return
    seen = case.report.setdefault("task044_phase4_seen", [])

    def retain(stage):
        result = observed(case, stage)
        if result["available"] and controlled_frame is not None:
            try:
                if (
                    not isinstance(controlled_frame, list)
                    or len(controlled_frame) > 40
                    or any(not isinstance(row, str) or len(row) > 120 for row in controlled_frame)
                ):
                    raise ValueError("unbounded controlled frame")
                (OUTPUT / stage / "frame.json").write_text(json.dumps(controlled_frame) + "\n")
            except Exception as error:
                case.report["task044_phase4_capture"][stage] = error_fact(error)

    if (
        "conversation" in frame
        and "not found" in frame
        and not any(v in seen for v in ("first-not-found", "first-not-found-unavailable"))
    ):
        try:
            context = json.loads((OUTPUT / "context.json").read_text())
            if 'conversation "' + context["sid"] + '" not found' in frame:
                retain("first-not-found")
                seen.append("first-not-found")
        except Exception as error:
            case.report.setdefault("task044_phase4_capture", {})["first-not-found"] = error_fact(
                error
            )
            seen.append("first-not-found-unavailable")
    if (
        "native integration did not confirm init" in frame
        or "run awaits its verified native ID" in frame
    ):
        if "init-unconfirmed" not in seen:
            retain("init-unconfirmed")
            seen.append("init-unconfirmed")
        case.report["task044_observation_stop"] = "init-unconfirmed"
        raise ObservationComplete("phase4 startup observation complete; no gate verdict")


def registered(case, name, native):
    if name == "antigravity":
        observed(case, "registered")
        try:
            case.report["task044_registered_identity"] = {
                "available": True,
                "sid": native.session_id,
                "home": str(read_context.home(native)),
                "cwd": str(native.launch_directory),
                "pid": native.owner.process.pid,
                "birth": native.owner.process.created_at,
            }
        except Exception as error:
            case.report["task044_registered_identity"] = error_fact(error)
        case.report["task044_observation_stop"] = "registered-before-user-turn"
        raise ObservationComplete("phase4 registration observed; no gate verdict")


def export_report(case, out):
    """Retain existing controlled output before its TemporaryDirectory is removed."""
    try:
        if OUTPUT.resolve() != OUTPUT:
            raise ValueError("noncanonical observer output")
        OUTPUT.mkdir(exist_ok=True)
        raw, _ = selection._snapshot(out / "controller.json", 65536)
        if raw is None:
            raise FileNotFoundError
        prefix = OUTPUT / "prefix"
        prefix.mkdir(exist_ok=False)
        with (OUTPUT / "controller.json").open("xb") as stream:
            stream.write(raw)
        exported = {}
        for phase in range(4):
            for kind in ("canonical", "native"):
                name = f"{kind}-{phase}.json"
                raw, _ = selection._snapshot(out / name, LIMIT)
                exported[name] = digest(raw) if raw is not None else {"available": False}
                if raw is not None:
                    (prefix / name).write_bytes(raw)
        status = {"available": True, "prefix": exported}
    except Exception as error:
        status = error_fact(error)
    case.report["task044_cleanup_export"] = status
    try:
        with (OUTPUT / "export-status.json").open("x") as stream:
            stream.write(json.dumps(status, sort_keys=True) + "\n")
    except Exception:
        pass  # Unavailable also remains in existing controller state.
    return status
