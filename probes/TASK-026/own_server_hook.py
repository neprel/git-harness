"""One native metadata read at the current ordinary CLI reported own endpoint."""

import contextlib
import hashlib
import ipaddress
import json
import os
import platform
import re
import selectors
import signal
import subprocess
import sys
import time
import uuid
from pathlib import Path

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
    "ANTIGRAVITY_SERVER_CSRF_TOKEN",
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


def logged_endpoint():
    owner = json.loads((ROOT / "owner.json").read_text())
    native = psutil.Process(owner["pid"])
    if (
        native.create_time() != owner["birth"]
        or Path(native.cwd()) != ROOT / "work"
        or Path(native.exe()) != CLIENT
    ):
        raise ValueError("current owner required")
    logs = list((ROOT / "home/.gemini/antigravity-cli/log").glob("cli-*.log"))
    if len(logs) != 1 or logs[0].is_symlink():
        raise ValueError("single fresh ordinary log required")
    with logs[0].open("rb") as stream:
        raw = stream.read(65537)
    if len(raw) > 65536:
        raise ValueError("finite log required")
    text = raw.decode(errors="replace")
    pids = re.findall(r"Starting language server process with pid (\d+)(?:\n|$)", text)
    hosts = re.findall(r"Language server will attempt to listen on host ([^\n]+)", text)
    ports = re.findall(r"Language server listening on random port at (\d+) for HTTP(?:\n|$)", text)
    if pids != [str(native.pid)] or hosts != ["localhost"] or len(ports) != 1:
        raise ValueError("exact current native endpoint report required")
    port = int(ports[0])
    if not 0 < port < 65536 or not any(
        row.status == psutil.CONN_LISTEN
        and row.laddr.port == port
        and ipaddress.ip_address(row.laddr.ip).is_loopback
        for row in native.net_connections(kind="inet")
    ):
        raise ValueError("current owned loopback listener required")
    if native.create_time() != owner["birth"]:
        raise ValueError("current owner changed")
    return f"localhost:{port}", {
        "pid": native.pid,
        "birth": owner["birth"],
        "port": port,
        "native_log_and_listener_verified": True,
        "reported_transport": "HTTP",
    }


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


def error_text(raw, environment, *, stdout, failed):
    text = raw.decode(errors="replace")
    if stdout:
        try:
            value = json.loads(text)
        except ValueError:
            if not failed:
                return ""
        else:
            text = value.get("error", "") if isinstance(value, dict) else ""
            if not isinstance(text, str):
                return ""
    elif not failed:
        return ""
    for name, value in environment.items():
        if value and re.search(
            r"(?:_TOKEN|_API_KEY|_SECRET|_PASSWORD|_CREDENTIALS?|AUTHORIZATION)$", name, re.I
        ):
            text = text.replace(value, "[credential redacted]")
    return text[:4096]


def metadata(sid, environment):
    guard()
    marker = ROOT / "metadata-attempt"
    # One prescribed read, even if Native emits another Stop event. No retry.
    with marker.open("xb"):
        pass
    result = {"attempted": True, "timed_out": False, "output_bound": False}
    process = subprocess.Popen(
        [str(CLIENT), "agentapi", "get-conversation-metadata", sid],
        cwd=ROOT / "work",
        env=environment,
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
        normalized = raw.lower()
        result[suffix]["refusal_categories"] = [
            label
            for label, needle in (
                ("csrf", b"csrf"),
                ("unauthenticated", b"unauthenticated"),
                ("permission_denied", b"permission denied"),
                ("unavailable", b"unavailable"),
                ("deadline", b"deadline"),
                ("connection_refused", b"connection refused"),
            )
            if needle in normalized
        ]
        diagnostic = error_text(
            raw,
            environment,
            stdout=suffix == "stdout",
            failed=result["exit"] != 0 or bool(result[suffix]["refusal_categories"]),
        )
        if diagnostic:
            result[suffix]["error_text"] = diagnostic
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
            if event == "SessionStart" and not (ROOT / "metadata-attempt").exists():
                address, endpoint = logged_endpoint()
                record["endpoint"] = endpoint
                environment = dict(os.environ)
                environment["ANTIGRAVITY_LS_ADDRESS"] = address
                # Preserve actual supplied context, never invent CSRF or require it.
                record["metadata"] = metadata(payload["conversationId"], environment)
    except Exception as error:
        # No exception messages containing native payload/auth values.
        record["error_type"] = type(error).__name__
    OUTPUT.joinpath(f"hook-{event}-{os.getpid()}.json").write_text(json.dumps(record, indent=2))
    print("{}")


if __name__ == "__main__":
    main()
