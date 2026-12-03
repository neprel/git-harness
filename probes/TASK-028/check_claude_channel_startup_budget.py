"""Actual serve/consume, controlled monotonic clock; no Native/process/socket I/O."""

import contextlib
import io
import json
import threading
from types import SimpleNamespace
from unittest.mock import patch

from git_harness import activation
from git_harness.harnesses.claude import channel_binding, channel_server, channel_wire


class Clock:
    now = 0.0

    def advance(self, value):
        self.now = round(self.now + value, 8)


def serve_case(ready_at, capture_delay):
    clock, stopped, errors = Clock(), threading.Event(), io.StringIO()
    calls = {"capture": 0, "publish": 0, "ingress": 0, "handled": 0}

    class Ready:
        def wait(self, timeout):
            clock.advance(min(timeout, max(0, ready_at - clock.now)))
            return clock.now >= ready_at

    class Ingress:
        url = "fixture-only-no-socket"

        def __init__(self, wire):
            calls["ingress"] += 1

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def handle_request(self):
            calls["handled"] += 1
            stopped.set()

    def capture(timeout):
        calls["capture"] += 1
        if clock.now < ready_at + capture_delay:
            raise channel_binding.metadata.MetadataUnknown("fixture publication pending")
        return object()

    def publish(*args):
        calls["publish"] += 1
        return object()

    def wait(timeout):
        clock.advance(timeout)
        return stopped.is_set()

    wire = SimpleNamespace(ready=Ready(), failed=False)
    with (
        patch.object(activation.time, "monotonic", lambda: clock.now),
        patch.object(channel_server, "Ingress", Ingress),
        patch.object(channel_binding, "capture", capture),
        patch.object(channel_binding, "publish", publish),
        patch.object(stopped, "wait", wait),
        contextlib.redirect_stderr(errors),
    ):
        channel_server.serve(wire, stopped)
    return dict(ready_at=ready_at, capture_delay=capture_delay,
                ended_at=clock.now, failed=wire.failed, stopped=stopped.is_set(),
                fixed_warning=errors.getvalue() ==
                "git-harness: Claude channel parent/publication is unverified\n", **calls)


def consume_case(initialized_at):
    clock, stopped = Clock(), threading.Event()
    output = []
    wire = channel_wire.Wire(lambda raw, timeout: output.append(raw))
    initialize = channel_wire.frame(dict(jsonrpc="2.0", id=1, method="initialize",
        params=dict(protocolVersion=channel_wire.VERSION, capabilities={},
                    clientInfo=dict(name="fixture", version="1"))))
    initialized = channel_wire.frame(dict(jsonrpc="2.0", method="notifications/initialized"))
    # Normal complete initialize at14 resets consume's deadline; initialized20
    # is legal here even though the independent serve budget expires at15.
    chunks = [(14.0, initialize), (initialized_at, initialized), (initialized_at + 1, b"")]

    class Selector:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def register(self, *args):
            pass

        def select(self, timeout):
            clock.advance(min(timeout, max(0, chunks[0][0] - clock.now)))
            return [True] if clock.now >= chunks[0][0] else []

    status = "EOF"
    with (
        patch.object(activation.time, "monotonic", lambda: clock.now),
        patch.object(channel_wire.selectors, "DefaultSelector", Selector),
        patch.object(channel_wire.os, "read", lambda *args: chunks.pop(0)[1]),
    ):
        try:
            channel_wire.consume(123, wire, stopped, 15)
        except TimeoutError:
            status = "TimeoutError"
    return dict(initialized_at=initialized_at, ended_at=clock.now, status=status,
                negotiated=wire.negotiated, ready=wire.ready.is_set(), responses=len(output))


results = dict(
    immediate_ready=serve_case(0, 2),
    delayed_ready_with_short_publication=serve_case(14, 2),
    ready_after_shared_deadline=serve_case(20, 0),
    consume_reset_allows_later_initialized=consume_case(20),
    consume_still_bounds_missing_initialized=consume_case(31),
)
assert not results["immediate_ready"]["failed"]
assert results["immediate_ready"]["publish"] == 1
for key in ("delayed_ready_with_short_publication", "ready_after_shared_deadline"):
    assert results[key]["failed"] and results[key]["fixed_warning"]
    assert results[key]["ended_at"] == 15 and results[key]["publish"] == 0
assert results["ready_after_shared_deadline"]["capture"] == 0
assert results["consume_reset_allows_later_initialized"]["ready"]
assert results["consume_reset_allows_later_initialized"]["status"] == "EOF"
assert results["consume_still_bounds_missing_initialized"]["status"] == "TimeoutError"
assert not results["consume_still_bounds_missing_initialized"]["ready"]
print(json.dumps(results, indent=2))
