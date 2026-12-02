"""Native callback observations only; external controller performs the ONE send."""

import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from local_settings_origin import verified_origin  # noqa:E402
from own_server_hook import NATIVE_KEYS, OUTPUT


def main():
    event = sys.argv[1]
    assert event in {"SessionStart", "Stop"} and len(list(OUTPUT.glob("hook-*.json"))) < 8
    record = {
        "event": event,
        "pid": os.getpid(),
        "ppid": os.getppid(),
        "at_ns": time.time_ns(),
        "native_env_present": {key: bool(os.environ.get(key)) for key in NATIVE_KEYS},
    }
    try:
        raw = sys.stdin.buffer.read(65537)
        assert len(raw) <= 65536
        value = json.loads(raw)
        record["origin_verified"] = verified_origin(value)
        if record["origin_verified"]:
            record["conversation_id"] = value["conversationId"]
            if event == "Stop":
                record["fully_idle"] = (
                    value.get("fullyIdle") if type(value.get("fullyIdle")) is bool else None
                )
                record["continuation_active"] = (
                    value.get("continuationActive")
                    if type(value.get("continuationActive")) is bool
                    else None
                )
                record["execution_num"] = (
                    value.get("executionNum") if type(value.get("executionNum")) is int else None
                )
    except Exception as error:
        record["error_type"] = type(error).__name__
    (OUTPUT / f"hook-{event}-{os.getpid()}.json").write_text(json.dumps(record, indent=2))
    print("{}")


if __name__ == "__main__":
    main()
