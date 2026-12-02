"""Read-only fixture hook observation; never registration/finalization authority."""

import json
import os
import sys
import time
from pathlib import Path

import psutil

from git_harness.harnesses.claude.channel import endpoint

ROOT = Path("/tmp/task027-observation")
OUTPUT = Path("/task027-evidence")


def alive(pid, birth):
    try:
        return psutil.Process(pid).create_time() == birth
    except psutil.NoSuchProcess:
        return False
    except psutil.Error:
        return None


def write(event, payload):
    record = {
        "event": event,
        "time_ns": time.time_ns(),
        "monotonic_ns": time.monotonic_ns(),
        "pid": os.getpid(),
        "ppid": os.getppid(),
        "hook_event_name": payload.get("hook_event_name"),
        "session_id": payload.get("session_id"),
        "reason": payload.get("reason"),
    }
    try:
        # This is fixture evidence only, not an adopted original receipt.
        registration = json.loads((ROOT / "work/selected/channel.json").read_text())
        _, pid, birth = endpoint(registration["claude"]["url"])
        record.update(
            channel_child_pid=pid, channel_child_birth=birth, channel_child_alive=alive(pid, birth)
        )
    except (OSError, ValueError, TypeError, KeyError):
        record["channel_child_alive"] = None
    descriptor = os.open(
        OUTPUT / "hook-events.jsonl", os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600
    )
    try:
        os.write(descriptor, (json.dumps(record) + "\n").encode())
    finally:
        os.close(descriptor)


def main():
    raw = sys.stdin.buffer.read(65537)
    if len(raw) > 65536:
        return 1
    payload = json.loads(raw)
    if not isinstance(payload, dict) or payload.get("hook_event_name") != "SessionEnd":
        return 1
    write("hook.enter", payload)
    write("hook.exit", payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
