"""Content-free actual callback observations; no message or discovery side effect."""

import json
import os
import sys
from pathlib import Path
from uuid import UUID

import psutil

from git_harness.harnesses import HARNESSES
from git_harness.harnesses.antigravity import runtime
from git_harness.harnesses.base import ReadHistoryRequest
from git_harness.history import HistoryStore
from git_harness.processes import ProcessIdentity, read_workers
from git_harness.session import current_session, read_registration


def read_facts(native, cwd):
    """Inspect actual selected origin/Core/SQLite; never sync or write history."""
    environment = native.environ()
    target = runtime.selected(cwd, environment)
    core = read_registration(target)
    original = target.path.read_bytes()
    record = {
        "status_state": core.get("antigravity", {}).get("agent_state"),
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
        selected = current_session(target, HARNESSES, 1, data=core, environment=environment)
        identity = ProcessIdentity(native.pid, native.create_time())
        if selected.owner is None or selected.owner.process != identity:
            raise ValueError("selected Native frontend differs from the fixture child")
        record["current_native_matches_child"] = True
        result = HARNESSES["antigravity"].read_history(ReadHistoryRequest(selected, 1))
        record["native_read_type"] = type(result).__name__
        if hasattr(result, "events"):
            record["persisted_native_event_count"] = len(result.events)
            record["persisted_native_record_count"] = result.cursor.record_count
    except Exception as error:
        record["native_read_error"] = type(error).__name__
    record["descriptor_unchanged_during_read"] = target.path.read_bytes() == original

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
    except Exception as error:
        record["error_type"] = type(error).__name__
    assert len(list(out.glob("hook-*.json"))) < 16
    (out / f"hook-{event}-{os.getpid()}.json").write_text(json.dumps(record))
    print("{}")


if __name__ == "__main__":
    main()
