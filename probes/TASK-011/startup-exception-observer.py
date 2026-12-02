"""Test-only private-main exception capture; install solely in a disposable fixture venv.

No product code replacement, normal-value tracing, config/env dump, or native call.
"""

import json
import os
import sys
import time
from pathlib import Path


def install(directory, origin):
    directory, origin = Path(directory), Path(origin)
    row_keys = (
        "id",
        "sessionId",
        "cliVersion",
        "cwd",
        "path",
        "status",
        "canAcceptDirectInput",
        "ephemeral",
        "parentThreadId",
    )
    attributes = (
        "session_id",
        "cwd",
        "path",
        "status",
        "active_flags",
        "direct_input",
        "loaded",
        "parent_id",
        "ephemeral",
    )

    def safe(value):
        if value is None or type(value) in (bool, int, float):
            return value
        if isinstance(value, (str, Path)):
            return str(value)[:512]
        if isinstance(value, (list, tuple)):
            return [safe(item) for item in value[:16]]
        if isinstance(value, dict):
            return {str(key)[:64]: safe(item) for key, item in list(value.items())[:16]}
        return "<unrecorded type>"

    def observe(frame, event, argument):
        if event == "call":
            return (
                observe
                if frame.f_code.co_filename == str(origin) and frame.f_code.co_name == "main"
                else None
            )
        if event != "exception":
            return observe
        kind, value, traceback = argument
        record = {
            "pid": os.getpid(),
            "ppid": os.getppid(),
            "monotonic_ns": time.monotonic_ns(),
            "exception_type": kind.__name__,
            "message": str(value)[:512],
            "stages": [],
        }
        while traceback is not None and len(record["stages"]) < 12:
            current = traceback.tb_frame
            stage = {
                "file": current.f_code.co_filename,
                "function": current.f_code.co_name,
                "line": traceback.tb_lineno,
            }
            # Only the public root DTO at the actual failing guard, never arbitrary locals.
            if Path(stage["file"]) == origin.parent / "api.py" and stage["function"] == "thread":
                row = current.f_locals.get("row")
                if isinstance(row, dict):
                    stage["root_fields"] = {key: safe(row[key]) for key in row_keys if key in row}
            if Path(stage["file"]) == origin.parent / "owned.py" and stage["function"] == "root":
                row = current.f_locals.get("row")
                if row is not None:
                    stage["root_fields"] = {
                        key: safe(getattr(row, key)) for key in attributes if hasattr(row, key)
                    }
            record["stages"].append(stage)
            traceback = traceback.tb_next
        try:
            directory.mkdir(parents=True, exist_ok=True)
            data = (json.dumps(record, ensure_ascii=False) + "\n").encode()
            assert len(data) <= 16384
            descriptor = os.open(
                directory / "exceptions.jsonl", os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600
            )
            try:
                written = os.write(descriptor, data)
                assert written == len(data)
            finally:
                os.close(descriptor)
        except Exception:
            # Observation must not replace a caught product exception/return value.
            print("TASK011 startup exception observer export failed", file=sys.stderr)
        return observe

    sys.settrace(observe)
    return observe
