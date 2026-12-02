"""Content-free actual callback observations; no message or discovery side effect."""

import hashlib
import json
import os
import sys
from dataclasses import asdict
from pathlib import Path
from uuid import UUID

import psutil

from git_harness.harnesses import HARNESSES
from git_harness.harnesses.antigravity import runtime
from git_harness.harnesses.base import ReadHistoryRequest
from git_harness.history import HistoryStore
from git_harness.processes import ProcessIdentity, read_workers
from git_harness.session import native_session, read_registration, registered_owner


def read_facts(native, cwd):
    """Inspect actual selected origin/Core/SQLite; never sync or write history."""
    environment = native.environ()
    target = runtime.selected(cwd, environment)
    view_path = runtime._view_path(target, ProcessIdentity(native.pid, native.create_time()))
    view = runtime._json(view_path)
    captured = view.get("checkpoint")
    core = read_registration(target)
    core_owner, alive = registered_owner(target, core)
    record = {
        "status_state": view.get("state"),
        "status_callback": view.get("callback"),
        "checkpoint_captured": isinstance(captured, dict),
        "pending_stop_present": isinstance(view.get("pending_stop"), dict),
        "pending_stop_callback": view.get("pending_stop", {}).get("callback"),
        "checkpoint_owner_matches_core": isinstance(captured, dict)
        and captured.get("owner", {}).get("agent_id") == core.get("agent_id"),
        "checkpoint_full_owner_matches_core": isinstance(captured, dict)
        and core_owner is not None
        and captured.get("owner") == asdict(core_owner),
        "core_owner_alive": alive,
        "checkpoint_native_id_matches": isinstance(captured, dict)
        and captured.get("session_id") == view.get("native_id"),
        "captured_callback": captured.get("callback") if isinstance(captured, dict) else None,
        "observer_callback": [psutil.Process().create_time(), os.getpid()],
        "owned_run_environment": runtime.REGISTRATION in environment,
        "selected_target_matches_fixture": target.path == cwd / ".sessions/chosen.json",
        "worker_statuses": [
            row.get("status")
            for kind in ("watchers", "timers")
            for row in read_workers(target, kind)
        ],
        "history_enabled": HistoryStore(target).index_path.exists(),
    }
    try:
        session = native_session(target, core)
        context = runtime.context(session)
        record["view_generation_matches_core"] = view["generation"] == context["generation"]
        result = HARNESSES["antigravity"].read_history(ReadHistoryRequest(session, 1))
        record["native_read_type"] = type(result).__name__
        if hasattr(result, "events"):
            record["persisted_native_event_count"] = len(result.events)
            record["persisted_native_record_count"] = result.cursor.record_count
    except Exception as error:
        record["native_read_error"] = type(error).__name__
    record["view_unchanged_during_read"] = runtime._json(view_path) == view
    return record


def main():
    root, event = Path(sys.argv[1]), sys.argv[2]
    assert event in {"SessionStart", "Stop"}
    out = root / "evidence"
    record = {"event": event, "pid": os.getpid(), "ppid": os.getppid(), "origin_verified": False}
    try:
        raw = sys.stdin.buffer.read(65537)
        assert len(raw) <= 65536
        value = json.loads(raw)
        sid = value["conversationId"]
        assert str(UUID(sid)) == sid
        owner = json.loads((root / "owner.json").read_text())
        native = psutil.Process(owner["pid"])
        assert native.create_time() == owner["birth"] and native.cwd() == owner["cwd"]
        assert owner["cwd"] in value["workspacePaths"]
        assert Path(native.exe()).resolve() == Path(owner["executable"]).resolve()
        with Path(native.exe()).open("rb") as stream:
            assert hashlib.file_digest(stream, "sha256").hexdigest() == owner["sha256"]
        parent = psutil.Process(os.getppid())
        for _ in range(8):
            if parent.pid == native.pid:
                break
            parent = parent.parent()
            assert parent is not None
        assert parent.pid == native.pid
        record.update(origin_verified=True, conversation_id=sid)
        if event == "Stop":
            record.update(
                fully_idle=value.get("fullyIdle"),
                continuation_active=value.get("continuationActive"),
            )
            try:
                record.update(read_facts(native, Path(owner["cwd"])))
            except Exception as error:
                record["status_observation_error"] = type(error).__name__
    except Exception as error:
        record["error_type"] = type(error).__name__
    assert len(list(out.glob("hook-*.json"))) < 16
    (out / f"hook-{event}-{os.getpid()}.json").write_text(json.dumps(record))
    print("{}")


if __name__ == "__main__":
    main()
