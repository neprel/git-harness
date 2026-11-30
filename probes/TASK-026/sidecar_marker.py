"""One-shot native-managed sidecar observation; no API or model invocation."""

import hashlib
import ipaddress
import json
import os
import shutil
import time
from pathlib import Path
from urllib.parse import urlsplit

import psutil

ROOT = Path("/tmp/task026-context")
OUTPUT = Path("/task026-context-evidence")
CLIENT = Path("/opt/task026/agy")
PIN = "30fad8ef4f3c725f52933c111aaea17c601b9a775873369a6c08ed472cd36b64"
KEYS = (
    "ANTIGRAVITY_LS_ADDRESS",
    "ANTIGRAVITY_CSRF_TOKEN",
    "ANTIGRAVITY_CONVERSATION_ID",
    "ANTIGRAVITY_SOURCE_METADATA",
    "ANTIGRAVITY_AGENTAPI_EXE",
    "ANTIGRAVITY_EXECUTABLE_DATA_DIR",
)


def collect(environment, owner):
    result = {
        "kind": "native_managed_sidecar_start",
        "pid": os.getpid(),
        "ppid": os.getppid(),
        "native_env_present": {key: bool(environment.get(key)) for key in KEYS},
        "agentapi_on_path": bool(shutil.which("agentapi", path=environment.get("PATH", ""))),
        "origin_verified": False,
        "owner_context_verified": False,
        "api_invocations": 0,
    }
    native = psutil.Process(owner["pid"])
    if (
        native.create_time() != owner["birth"]
        or Path(native.cwd()) != ROOT / "work"
        or Path(native.exe()) != CLIENT
        or hashlib.sha256(CLIENT.read_bytes()).hexdigest() != PIN
    ):
        return result
    parent = psutil.Process(os.getppid())
    for _ in range(8):
        if parent.pid == native.pid:
            result["origin_verified"] = True
            break
        parent = parent.parent()
        if parent is None:
            break
    if not result["origin_verified"]:
        return result
    address, secret = (environment.get(key, "") for key in KEYS[:2])
    if not address or not secret or len(address) > 512 or len(secret) > 8192:
        return result
    try:
        parts = urlsplit("//" + address)
        if (
            parts.username
            or parts.password
            or parts.path
            or parts.query
            or parts.fragment
            or not parts.port
            or (
                parts.hostname != "localhost"
                and not ipaddress.ip_address(parts.hostname).is_loopback
            )
        ):
            return result
        result["owner_context_verified"] = any(
            row.status == psutil.CONN_LISTEN
            and row.laddr.port == parts.port
            and ipaddress.ip_address(row.laddr.ip).is_loopback
            for row in native.net_connections(kind="inet")
        )
    except ValueError:
        pass
    return result


def main():
    assert Path("/.dockerenv").is_file()
    # Native can start its sidecar before the controller publishes owner.json.
    until = time.monotonic() + 1
    while not (ROOT / "owner.json").exists() and time.monotonic() < until:
        time.sleep(0.02)
    try:
        result = collect(dict(os.environ), json.loads((ROOT / "owner.json").read_text()))
    except (OSError, ValueError, psutil.Error) as error:
        result = {"kind": "sidecar_observation_failed", "error_type": type(error).__name__}
    with (OUTPUT / "sidecar-start.json").open("x") as stream:
        json.dump(result, stream, indent=2)


if __name__ == "__main__":
    main()
