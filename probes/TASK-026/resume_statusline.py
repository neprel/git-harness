"""Observe only native active-ID/activity fields; no API, registration or payload export."""

import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from own_server_hook import OUTPUT, ROOT, verified_origin  # noqa: E402


def main():
    record = {"pid": os.getpid(), "ppid": os.getppid(), "at_ns": time.time_ns()}
    try:
        raw = sys.stdin.buffer.read(65537)
        assert len(raw) <= 65536
        value = json.loads(raw)
        assert isinstance(value, dict)
        sid = value.get("conversation_id")
        cwd = value.get("cwd")
        record["field_names"] = sorted(value)
        record["id_empty"] = sid == ""
        record["alias_present"] = "session_id" in value
        record["ids_agree"] = sid == value.get("session_id", sid)
        record["cwd_matches"] = cwd == str(ROOT / "work")
        record["version"] = value.get("version") if isinstance(value.get("version"), str) else None
        record["state"] = (
            value.get("agent_state")
            if value.get("agent_state")
            in {
                "idle",
                "working",
                "tool_use",
                "reviewing",
                "authenticating",
                "initializing",
                "error",
            }
            else "unknown"
        )
        state = value.get("agent_state")
        record["state_value"] = state if isinstance(state, str) and len(state) <= 64 else None
        until = time.monotonic() + 0.5
        while not (ROOT / "owner.json").exists() and time.monotonic() < until:
            time.sleep(0.01)
        record["origin_verified"] = (
            record["ids_agree"]
            and record["cwd_matches"]
            and verified_origin({"conversationId": sid, "workspacePaths": [cwd]})
        )
        if record["origin_verified"]:
            record["conversation_id"] = sid
    except Exception as error:
        record["error_type"] = type(error).__name__
    # Bounded useful observations only; the native command continues normally.
    if len(list(OUTPUT.glob("statusline-*.json"))) < 16:
        temporary = OUTPUT / f"statusline-{os.getpid()}.tmp"
        temporary.write_text(json.dumps(record, indent=2))
        temporary.replace(OUTPUT / f"statusline-{os.getpid()}.json")
    print("")


if __name__ == "__main__":
    main()
