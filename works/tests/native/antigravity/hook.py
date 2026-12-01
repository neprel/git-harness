"""Content-free actual callback observations; no message or discovery side effect."""

import hashlib
import json
import os
import sys
from pathlib import Path
from uuid import UUID

import psutil

from git_harness.harnesses.antigravity import runtime
from git_harness.processes import ProcessIdentity
from git_harness.session import Target, read_registration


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
                cwd = Path(owner["cwd"])
                target = Target(cwd / ".sessions/chosen.json", cwd)
                view = runtime._json(
                    runtime._view_path(target, ProcessIdentity(native.pid, native.create_time()))
                )
                captured = view.get("checkpoint")
                core = read_registration(target)
                record.update(
                    status_state=view.get("state"),
                    status_callback=view.get("callback"),
                    checkpoint_captured=isinstance(captured, dict),
                    checkpoint_owner_matches_core=(
                        isinstance(captured, dict)
                        and captured.get("owner", {}).get("agent_id") == core.get("agent_id")
                    ),
                    checkpoint_native_id_matches=(
                        isinstance(captured, dict) and captured.get("session_id") == sid
                    ),
                )
            except Exception as error:
                record["status_observation_error"] = type(error).__name__
    except Exception as error:
        record["error_type"] = type(error).__name__
    assert len(list(out.glob("hook-*.json"))) < 16
    (out / f"hook-{event}-{os.getpid()}.json").write_text(json.dumps(record))
    print("{}")


if __name__ == "__main__":
    main()
