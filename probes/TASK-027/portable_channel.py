"""Portable PROBE ONLY. Positive bindings are injected fake facts, never native proof."""

import json
import math
import os
import sys
from contextlib import suppress
from dataclasses import dataclass
from pathlib import Path

from git_harness.configuration import invalid, json_edit
from git_harness.defaults import Environment
from git_harness.delivery import DeliveryResult, DeliveryStatus
from git_harness.harnesses.claude import launch, metadata
from git_harness.harnesses.claude.history import session_id
from git_harness.harnesses.claude.storage import native_home
from git_harness.session import Target, resolve_target

VERSION = "2025-11-25"
NAME = "git-harness-probe"


def frame(value):
    return (
        json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode()
        + b"\n"
    )


class Wire:
    """Only the proposed one-way MCP subset; no Native SDK compatibility claim."""

    def __init__(self, write):
        self.write = write
        self.initialized = self.negotiated = False

    def receive(self, raw):
        if not raw.endswith(b"\n") or b"\n" in raw[:-1]:
            raise ValueError("one complete JSON-RPC line required")
        value = json.loads(raw)
        if not isinstance(value, dict) or value.get("jsonrpc") != "2.0":
            raise ValueError("JSON-RPC object required")
        method = value.get("method")
        if method == "initialize":
            if self.negotiated or "id" not in value:
                raise ValueError("initialize order differs")
            self.negotiated = True
            self.write(
                frame(
                    {
                        "jsonrpc": "2.0",
                        "id": value["id"],
                        "result": {
                            "protocolVersion": VERSION,
                            "serverInfo": {"name": NAME, "version": "0.0.0-probe"},
                            "capabilities": {"experimental": {"claude/channel": {}}},
                        },
                    }
                )
            )
        elif method == "notifications/initialized":
            if not self.negotiated or self.initialized or "id" in value:
                raise ValueError("initialized order differs")
            self.initialized = True
        elif method == "ping" and self.initialized:
            self.write(frame({"jsonrpc": "2.0", "id": value["id"], "result": {}}))
        elif "id" in value:
            self.write(
                frame(
                    {
                        "jsonrpc": "2.0",
                        "id": value["id"],
                        "error": {
                            "code": -32601,
                            "message": "Method not found",
                        },
                    }
                )
            )
        else:
            raise ValueError("unknown notification")

    def send(self, text, expected, current):
        if expected != current:
            return DeliveryResult(DeliveryStatus.UNAVAILABLE, "probe owner differs", "native")
        if not self.initialized:
            return DeliveryResult(DeliveryStatus.UNAVAILABLE, "no native write attempted", "native")
        # A successful write or any partial-write exception is NOT admission.
        with suppress(OSError):
            self.write(
                frame(
                    {
                        "jsonrpc": "2.0",
                        "method": "notifications/claude/channel",
                        "params": {"content": text},
                    }
                )
            )
        return DeliveryResult(
            DeliveryStatus.UNCERTAIN, "transport is not native admission", "native"
        )


@dataclass(frozen=True)
class ParentFacts:
    pid: int
    created_at: float
    uid: int
    proc_start: str
    pid_domain: str
    executable_sha256: str
    cwd: Path


@dataclass(frozen=True)
class ReadScope:
    parent: ParentFacts
    native_id: str
    home: Path
    target: Target


def bind(parent, observation, child_ppid, injected_sid, parent_environment):
    """Fake facts exercise the proposed predicate; callers supply no real authority."""
    session_id(injected_sid)
    if (
        type(parent.pid) is not int
        or parent.pid <= 0
        or parent.created_at <= 0
        or not math.isfinite(parent.created_at)
        or parent.uid != os.geteuid()
        or child_ppid != parent.pid
        or parent.executable_sha256 not in metadata._EXECUTABLE_HASHES
        or observation.pid != parent.pid
        or observation.proc_start != parent.proc_start
        or observation.pid_domain != parent.pid_domain
        or observation.executable_sha256 != parent.executable_sha256
        or observation.cwd != parent.cwd
        or observation.session_id != injected_sid
        or observation.status not in {"idle", "busy"}
        or not parent.cwd.is_absolute()
        or parent.cwd.resolve() != parent.cwd
    ):
        raise ValueError("unverified parent/SID facts")
    environment = Environment.from_environ(parent_environment)
    selected = parent_environment.get(launch.REGISTRATION)
    target = (
        Target(launch.selected_file(selected), parent.cwd)
        if selected is not None
        else resolve_target(".", parent.cwd, environment)
    )
    return ReadScope(parent, injected_sid, native_home(parent_environment), target)


def revalidate(scope, parent, observation, child_ppid, injected_sid, parent_environment):
    current = bind(parent, observation, child_ppid, injected_sid, parent_environment)
    if current != scope:
        raise ValueError("captured scope changed")
    return current


def configuration(path, executable, resource):
    args = ["-I", str(resource.resolve()), "--mcp"]
    owned = {"type": "stdio", "command": executable, "args": args}

    def merge(data):
        servers = data.setdefault("mcpServers", {})
        if not isinstance(servers, dict):
            raise invalid("MCP servers must be an object")
        previous = servers.get(NAME)
        if previous is not None and previous != owned:
            raise invalid("refuse another owner's MCP entry")
        servers[NAME] = owned
        return data

    return json_edit(path, merge)


def main():
    assert sys.argv[1:] == ["--mcp"], "probe supports stdio only"
    wire = Wire(lambda data: (sys.stdout.buffer.write(data), sys.stdout.buffer.flush()))
    for line in sys.stdin.buffer:
        wire.receive(line)


if __name__ == "__main__":
    main()
