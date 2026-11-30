"""Native-provided context only; no token persistence/export and no sender body."""

import contextlib
import hashlib
import ipaddress
import json
import os
import platform
import selectors
import signal
import subprocess
import sys
import time
import uuid
from pathlib import Path
from urllib.parse import urlsplit

import psutil

ROOT = Path("/tmp/task026-context")
OUTPUT = Path("/task026-context-evidence")
CLIENT = Path("/opt/task026/agy")
PIN = "30fad8ef4f3c725f52933c111aaea17c601b9a775873369a6c08ed472cd36b64"
NATIVE_KEYS = (
    "ANTIGRAVITY_LS_ADDRESS",
    "ANTIGRAVITY_CSRF_TOKEN",
    "ANTIGRAVITY_CONVERSATION_ID",
    "ANTIGRAVITY_SOURCE_METADATA",
    "ANTIGRAVITY_AGENTAPI_EXE",
)


def guard():
    assert sys.platform == "linux" and platform.machine() == "aarch64"
    assert Path("/.dockerenv").is_file()
    assert hashlib.sha256(CLIENT.read_bytes()).hexdigest() == PIN


def verified_origin(payload):
    sid = payload.get("conversationId")
    if not isinstance(sid, str) or str(uuid.UUID(sid)) != sid:
        return False
    if str(ROOT / "work") not in payload.get("workspacePaths", []):
        return False
    owner = json.loads((ROOT / "owner.json").read_text())
    native = psutil.Process(owner["pid"])
    if native.create_time() != owner["birth"] or Path(native.cwd()) != ROOT / "work":
        return False
    if Path(native.exe()) != CLIENT or hashlib.sha256(CLIENT.read_bytes()).hexdigest() != PIN:
        return False
    parent = psutil.Process(os.getppid())
    for _ in range(8):
        if parent.pid == native.pid:
            return True
        parent = parent.parent()
        if parent is None:
            break
    return False


def verified_context(payload):
    address, secret = (os.environ.get(key, "") for key in NATIVE_KEYS[:2])
    if not address or not secret or len(secret) > 8192:
        return False
    parts = urlsplit("//" + address)
    if (
        parts.username
        or parts.password
        or parts.path
        or parts.query
        or parts.fragment
        or not parts.port
    ):
        return False
    if parts.hostname != "localhost" and not ipaddress.ip_address(parts.hostname).is_loopback:
        return False
    native_id = os.environ.get("ANTIGRAVITY_CONVERSATION_ID")
    if native_id and native_id != payload["conversationId"]:
        return False
    owner = json.loads((ROOT / "owner.json").read_text())
    if psutil.Process(owner["pid"]).create_time() != owner["birth"]:
        return False
    return any(
        row.status == psutil.CONN_LISTEN
        and row.laddr.port == parts.port
        and ipaddress.ip_address(row.laddr.ip).is_loopback
        for row in psutil.Process(owner["pid"]).net_connections(kind="inet")
    )


def shape(value, sid, depth=0):
    if depth > 5:
        return "bounded"
    if isinstance(value, dict):
        return {str(key): shape(item, sid, depth + 1) for key, item in list(value.items())[:32]}
    if isinstance(value, list):
        return [shape(item, sid, depth + 1) for item in value[:8]]
    if isinstance(value, str):
        return "native-id-match" if value == sid else "string"
    return type(value).__name__


def metadata(sid):
    guard()
    marker = ROOT / "metadata-attempt"
    # One prescribed read, even if Native emits another Stop event. No retry.
    with marker.open("xb"):
        pass
    result = {"attempted": True, "timed_out": False, "output_bound": False}
    process = subprocess.Popen(
        [str(CLIENT), "agentapi", "get-conversation-metadata", sid],
        cwd=ROOT / "work",
        env=dict(os.environ),
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        start_new_session=True,
    )
    buffers = {"stdout": bytearray(), "stderr": bytearray()}
    selector = selectors.DefaultSelector()
    selector.register(process.stdout, selectors.EVENT_READ, "stdout")
    selector.register(process.stderr, selectors.EVENT_READ, "stderr")
    deadline = time.monotonic() + 1.5
    try:
        while selector.get_map():
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                result["timed_out"] = True
                break
            for key, _ in selector.select(remaining):
                raw = os.read(key.fileobj.fileno(), 4096)
                if not raw:
                    selector.unregister(key.fileobj)
                    continue
                buffers[key.data].extend(raw)
                if sum(map(len, buffers.values())) > 65536:
                    result["output_bound"] = True
                    break
            if result["output_bound"]:
                break
        if not result["timed_out"] and not result["output_bound"]:
            process.wait(timeout=max(0.001, deadline - time.monotonic()))
    except subprocess.TimeoutExpired:
        result["timed_out"] = True
    finally:
        with contextlib.suppress(ProcessLookupError):
            os.killpg(process.pid, signal.SIGKILL)
        process.wait(timeout=0.5)
        selector.close()
        process.stdout.close()
        process.stderr.close()
    result["exit"] = process.returncode
    for suffix, value in buffers.items():
        raw = bytes(value)
        result[suffix] = {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
        if suffix == "stdout" and not result["output_bound"]:
            with contextlib.suppress(ValueError, UnicodeError):
                result["json_shape"] = shape(json.loads(raw), sid)
    return result


def main():
    event = sys.argv[1]
    assert event in {"SessionStart", "Stop"}
    assert len(list(OUTPUT.glob("hook-*.json"))) < 8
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
        payload = json.loads(raw)
        record["payload_keys"] = sorted(payload)
        record["origin_verified"] = verified_origin(payload)
        if record["origin_verified"]:
            record["conversation_id"] = payload["conversationId"]
            record["context_verified"] = verified_context(payload)
            if (
                event == "Stop"
                and record["context_verified"]
                and not (ROOT / "metadata-attempt").exists()
            ):
                record["metadata"] = metadata(payload["conversationId"])
    except Exception as error:
        # No exception messages containing native payload/auth values.
        record["error_type"] = type(error).__name__
    OUTPUT.joinpath(f"hook-{event}-{os.getpid()}.json").write_text(json.dumps(record, indent=2))
    print("{}")


if __name__ == "__main__":
    main()
