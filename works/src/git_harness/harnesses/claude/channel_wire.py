"""Bounded legacy MCP stdio subset for the native-owned Channels child."""

import os
import selectors
import threading
import time

from ...runtime import Budget
from .history import _dump, _json

VERSION = "2025-11-25"
NAME = "git-harness"
LIMIT = 1024 * 1024


def frame(value):
    raw = (_dump(value) + "\n").encode("utf-8")
    if len(raw) > LIMIT:
        raise ValueError("Claude channel frame exceeds transport limit")
    return raw


class Output:
    """Serialize complete frames; partial writes never imply native admission."""

    def __init__(self, descriptor):
        self.descriptor = descriptor
        self.lock = threading.Lock()
        self.failed = False
        os.set_blocking(descriptor, False)

    def __call__(self, raw, timeout):
        budget = Budget(timeout)
        if not self.lock.acquire(timeout=budget.remaining()):
            raise TimeoutError("Claude channel output is busy")
        try:
            if self.failed:
                raise BrokenPipeError("Claude channel output failed")
            with selectors.DefaultSelector() as selector:
                selector.register(self.descriptor, selectors.EVENT_WRITE)
                remaining = memoryview(raw)
                while remaining:
                    if not selector.select(budget.remaining()):
                        raise TimeoutError("Claude channel output timed out")
                    try:
                        count = os.write(self.descriptor, remaining)
                    except BlockingIOError:
                        continue
                    if not count:
                        raise BrokenPipeError("Claude channel output closed")
                    remaining = remaining[count:]
        except Exception:
            # Check and poison under the same lock: a writer already queued
            # behind a damaged response must never append another JSON frame.
            self.failed = True
            raise
        finally:
            self.lock.release()


class Wire:
    def __init__(self, output, *, channel_enabled=False):
        self.output = output
        self.channel_enabled = channel_enabled
        self.negotiated = False
        self.failed = False
        self.ready = threading.Event()

    def emit(self, raw, timeout):
        try:
            self.output(raw, timeout)
        except Exception:
            self.failed = True
            self.ready.clear()
            raise

    def receive(self, raw, timeout):
        if self.failed:
            raise ValueError("Claude MCP output failed")
        if len(raw) > LIMIT or not raw.endswith(b"\n") or b"\n" in raw[:-1]:
            raise ValueError("Claude MCP requires one bounded JSON line")
        value = _json(raw)
        if not isinstance(value, dict) or value.get("jsonrpc") != "2.0":
            raise ValueError("Claude MCP requires a JSON-RPC object")
        identifier = value.get("id")
        if "id" in value and type(identifier) not in {int, str}:
            raise ValueError("Claude MCP request identifier is invalid")
        method = value.get("method")
        if not isinstance(method, str) or not method:
            raise ValueError("Claude MCP method is invalid")
        params = value.get("params", {})
        if not isinstance(params, dict):
            raise ValueError("Claude MCP parameters must be an object")
        if method == "initialize":
            if self.negotiated or "id" not in value:
                raise ValueError("Claude MCP initialize order is invalid")
            client = params.get("clientInfo")
            if (
                not isinstance(params.get("protocolVersion"), str)
                or not isinstance(params.get("capabilities"), dict)
                or not isinstance(client, dict)
                or not isinstance(client.get("name"), str)
                or not isinstance(client.get("version"), str)
            ):
                raise ValueError("Claude MCP initialization is invalid")
            self.emit(
                frame(
                    {
                        "jsonrpc": "2.0",
                        "id": identifier,
                        "result": {
                            "protocolVersion": VERSION,
                            "serverInfo": {"name": NAME, "version": "1.0.0"},
                            "capabilities": (
                                {"experimental": {"claude/channel": {}}}
                                if self.channel_enabled
                                else {}
                            ),
                        },
                    }
                ),
                timeout,
            )
            self.negotiated = True
        elif method == "notifications/initialized":
            if not self.negotiated or self.ready.is_set() or "id" in value:
                raise ValueError("Claude MCP initialized order is invalid")
            self.ready.set()
        elif "id" in value:
            if method == "ping":
                result = {"result": {}}
            elif not self.channel_enabled and method in {
                "tools/list",
                "resources/list",
                "resources/templates/list",
                "prompts/list",
            }:
                key = {
                    "tools/list": "tools",
                    "resources/list": "resources",
                    "resources/templates/list": "resourceTemplates",
                    "prompts/list": "prompts",
                }[method]
                result = {"result": {key: []}}
            else:
                result = {"error": {"code": -32601, "message": "Method not found"}}
            self.emit(frame({"jsonrpc": "2.0", "id": identifier, **result}), timeout)
        # MCP notifications without a supported handler do not require a reply.

    def channel(self, text, timeout):
        if not self.channel_enabled or not self.ready.is_set():
            raise ValueError("Claude MCP initialization is incomplete")
        raw = frame(
            {
                "jsonrpc": "2.0",
                "method": "notifications/claude/channel",
                "params": {"content": text},
            }
        )
        self.emit(raw, timeout)


def consume(descriptor, wire, stopped, timeout):
    """Idle input can wait indefinitely; startup/partial frames have a deadline."""
    pending = bytearray()
    deadline = time.monotonic() + timeout
    with selectors.DefaultSelector() as selector:
        selector.register(descriptor, selectors.EVENT_READ)
        while not stopped.is_set():
            if (pending or not wire.ready.is_set()) and time.monotonic() >= deadline:
                raise TimeoutError("Claude MCP input timed out")
            if not selector.select(
                min(0.1, max(0, deadline - time.monotonic()))
                if pending or not wire.ready.is_set()
                else 0.1
            ):
                continue
            chunk = os.read(descriptor, 65536)
            if not chunk:
                if pending:
                    raise ValueError("Claude MCP input ended inside a frame")
                return
            if not pending:
                deadline = time.monotonic() + timeout
            pending.extend(chunk)
            while b"\n" in pending:
                end = pending.index(b"\n") + 1
                wire.receive(bytes(pending[:end]), timeout)
                del pending[:end]
                deadline = time.monotonic() + timeout
            if len(pending) >= LIMIT:
                raise ValueError("Claude MCP input exceeds transport limit")
