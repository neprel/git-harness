"""Finite service startup cap and independent publication, with no Native I/O."""

import json
import threading
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from git_harness import runtime as activation
from git_harness.harnesses.claude import channel_binding, channel_server, channel_wire


@pytest.fixture
def run_case(monkeypatch, capsys):
    def run(
        ready_at,
        capture_delay=0,
        publish_delay=0,
        cancel=False,
        oversleep=False,
        publication_pause=0,
    ):
        clock = [0.0]
        calls = dict(ingress=0, capture=[], publish=[], handled=0)
        stopped = threading.Event()
        protocol = channel_wire.Wire(lambda *args: None)
        protocol.receive(
            channel_wire.frame(
                dict(
                    jsonrpc="2.0",
                    id=1,
                    method="initialize",
                    params=dict(
                        protocolVersion=channel_wire.VERSION,
                        capabilities={},
                        clientInfo=dict(name="fixture", version="1"),
                    ),
                )
            ),
            15,
        )

        def advance(amount):
            clock[0] = round(clock[0] + amount, 8)

        class Ready:
            flag = False

            def set(self):
                self.flag = True

            def is_set(self):
                return self.flag

            def wait(self, timeout):
                if cancel:
                    stopped.set()
                if oversleep:
                    clock[0] = ready_at
                else:
                    advance(min(timeout, max(0, ready_at - clock[0])))
                if clock[0] >= ready_at:
                    protocol.receive(
                        channel_wire.frame(dict(jsonrpc="2.0", method="notifications/initialized")),
                        15,
                    )
                return self.flag

        protocol.ready = Ready()

        class Ingress:
            url = "fixture-no-socket"

            def __init__(self, wire):
                assert wire is protocol and wire.ready.is_set() and not stopped.is_set()
                calls["ingress"] += 1

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def handle_request(self):
                calls["handled"] += 1
                stopped.set()

        def capture(timeout):
            assert protocol.ready.is_set() and clock[0] >= ready_at
            calls["capture"].append(timeout)
            if clock[0] < ready_at + capture_delay:
                raise channel_binding.metadata.MetadataUnknown("fixture not yet published")
            return object()

        def publish(*args):
            calls["publish"].append(args[-1])
            if clock[0] < ready_at + capture_delay + publish_delay:
                raise channel_binding.metadata.MetadataUnknown("fixture not yet enrolled")
            return object()

        def wait(timeout):
            advance(timeout)
            return stopped.is_set()

        reads = [0]

        def monotonic():
            reads[0] += 1
            # Pause between post-ready remaining check and new Budget creation;
            # the original absolute startup deadline must still clamp the latter.
            if publication_pause and protocol.ready.is_set() and reads[0] == 4:
                advance(publication_pause)
            return clock[0]

        deny = Mock(side_effect=AssertionError("real process/socket query"))
        with monkeypatch.context() as patch:
            patch.setattr(activation.time, "monotonic", monotonic)
            patch.setattr(channel_server, "Ingress", Ingress)
            patch.setattr(channel_binding, "capture", capture)
            patch.setattr(channel_binding, "publish", publish)
            patch.setattr(stopped, "wait", wait)
            patch.setattr(channel_server.psutil, "Process", deny)
            patch.setattr(channel_server.HTTPServer, "__init__", deny)
            channel_server.serve(protocol, stopped)
        deny.assert_not_called()
        return SimpleNamespace(
            clock=clock[0],
            failed=protocol.failed,
            stopped=stopped.is_set(),
            calls=calls,
            warning=capsys.readouterr().err,
        )

    return run


@pytest.mark.parametrize("ready", [0, 14, 20, 29])
def test_normal_initialized_gets_one_fresh_publication_budget(run_case, ready):
    result = run_case(ready, capture_delay=2 if ready < 29 else 0.5)
    assert not result.failed and result.stopped and result.warning == ""
    assert result.calls["handled"] == 1 and len(result.calls["publish"]) == 1
    assert result.calls["capture"][0] == 15
    assert result.clock == ready + (2 if ready < 29 else 0.5)


@pytest.mark.parametrize("ready", [30, 31, 32, 100])
def test_explicit_overall_ready_cap_refuses_without_any_native_capture(run_case, ready):
    result = run_case(ready)
    assert result.failed and result.stopped and result.clock == 30
    assert result.calls == dict(ingress=0, capture=[], publish=[], handled=0)
    lines = result.warning.splitlines()
    assert lines[0] == "git-harness: Claude channel parent/publication is unverified"
    fields = json.loads(lines[1].removeprefix("git-harness: Claude channel failure "))
    expected = dict(
        phase=2 if ready == 30 else 1,
        type=3,
        site=3 if ready == 30 else 1,
        last_callback=None,
        last_type=None,
    )
    assert {key: fields[key] for key in expected} == expected
    assert fields["code"] == fields["file"] == 1 and fields["line"] > 0


def test_readiness_observed_after_cap_cannot_bypass_it_on_scheduling_resume(run_case):
    result = run_case(32, oversleep=True)
    assert result.failed and result.calls["ingress"] == 0 and result.calls["capture"] == []


@pytest.mark.parametrize("phase", ["capture", "publish"])
def test_one_publication_budget_never_refreshes_on_retry(run_case, phase):
    result = run_case(29, **{phase + "_delay": 16})
    assert result.failed and result.clock == 44 and result.stopped
    values = result.calls[phase]
    assert len(values) > 1 and values[0] == 15
    assert all(a > b > 0 for a, b in zip(values, values[1:], strict=False))
    assert result.calls["handled"] == 0
    fields = json.loads(
        result.warning.splitlines()[1].removeprefix("git-harness: Claude channel failure ")
    )
    expected = dict(
        phase=3 if phase == "capture" else 4,
        type=3,
        site=5 if phase == "capture" else 8,
        last_callback=1 if phase == "capture" else 2,
        last_type=1,
    )
    assert {key: fields[key] for key in expected} == expected
    assert fields["code"] == fields["file"] == 1 and fields["line"] > 0


@pytest.mark.parametrize("ready", [0, 20])
def test_eof_cancellation_before_capture_even_if_ready_races(run_case, ready):
    result = run_case(ready, cancel=True)
    assert not result.failed and result.stopped and result.warning == ""
    assert result.calls == dict(ingress=0, capture=[], publish=[], handled=0)


def test_total_cap_clamps_post_ready_budget_if_worker_pauses(run_case):
    result = run_case(0, capture_delay=100, publication_pause=40)
    assert result.failed and result.clock == 45
    assert result.calls["capture"][0] == 5


def test_consume_still_allows_output_delay_and_ready32_but_service_cap_refuses(
    monkeypatch, run_case
):
    clock, output = [0.0], []

    def response(raw, timeout):
        assert timeout == 15
        output.append(raw)
        clock[0] += 8

    wire = channel_wire.Wire(response)
    chunks = [
        (
            14,
            channel_wire.frame(
                dict(
                    jsonrpc="2.0",
                    id=1,
                    method="initialize",
                    params=dict(
                        protocolVersion=channel_wire.VERSION,
                        capabilities={},
                        clientInfo=dict(name="fixture", version="1"),
                    ),
                )
            ),
        ),
        (32, channel_wire.frame(dict(jsonrpc="2.0", method="notifications/initialized"))),
        (33, b""),
    ]

    class Selector:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def register(self, *args):
            pass

        def select(self, timeout):
            clock[0] = round(clock[0] + min(timeout, max(0, chunks[0][0] - clock[0])), 8)
            return [True] if clock[0] >= chunks[0][0] else []

    with monkeypatch.context() as patch:
        patch.setattr(activation.time, "monotonic", lambda: clock[0])
        patch.setattr(channel_wire.selectors, "DefaultSelector", Selector)
        patch.setattr(channel_wire.os, "read", lambda *args: chunks.pop(0)[1])
        channel_wire.consume(123, wire, threading.Event(), 15)
    assert clock[0] == 33 and wire.ready.is_set() and len(output) == 1
    result = run_case(32)
    assert result.failed and result.clock == 30 and result.calls["capture"] == []


@pytest.mark.parametrize("mode", ["EOF", "initialized_EOF", "invalid", "failed"])
def test_actual_main_cancels_before_ingress_and_preserves_exit_join_and_transport(
    monkeypatch, capsys, mode
):
    events = []
    deny = Mock(side_effect=AssertionError("ingress after EOF/cancel"))

    class Thread:
        def __init__(self, target, args, name):
            assert args[0] is channel_server.serve and name == "claude-channel-ingress"
            self.target, self.args = target, args

        def start(self):
            events.append("start")

        def join(self, timeout):
            assert timeout == 16 and self.args[2].is_set()
            events.append("join")
            self.target(*self.args)  # Actual serve observes cancellation before capture.

        def is_alive(self):
            return False

    def consume(descriptor, wire, stopped, timeout):
        events.append("consume")
        assert timeout == 15 and not stopped.is_set()
        if mode == "initialized_EOF":
            wire.receive(
                channel_wire.frame(
                    dict(
                        jsonrpc="2.0",
                        id=1,
                        method="initialize",
                        params=dict(
                            protocolVersion=channel_wire.VERSION,
                            capabilities={},
                            clientInfo=dict(name="fixture", version="1"),
                        ),
                    )
                ),
                15,
            )
            wire.receive(
                channel_wire.frame(dict(jsonrpc="2.0", method="notifications/initialized")), 15
            )
        if mode == "invalid":
            raise ValueError("fixture invalid transport")
        if mode == "failed":
            wire.failed = True

    monkeypatch.setattr(channel_binding, "parent_opted_in", lambda: True)
    monkeypatch.setattr(channel_server.threading, "Thread", Thread)
    monkeypatch.setattr(
        channel_server,
        "sys",
        SimpleNamespace(
            stdout=SimpleNamespace(fileno=lambda: 123),
            stdin=SimpleNamespace(fileno=lambda: 124),
            stderr=channel_server.sys.stderr,
        ),
    )
    monkeypatch.setattr(channel_wire, "Output", lambda descriptor: lambda *args: None)
    monkeypatch.setattr(channel_wire, "consume", consume)
    monkeypatch.setattr(channel_server, "Ingress", deny)
    monkeypatch.setattr(channel_binding, "capture", deny)
    assert channel_server.main() == (1 if mode in {"invalid", "failed"} else 0)
    assert events == ["start", "consume", "join"]
    deny.assert_not_called()
    warning = capsys.readouterr().err
    if mode == "invalid":
        lines = warning.splitlines()
        assert lines[0] == "git-harness: Claude MCP transport closed or invalid"
        fields = json.loads(lines[1].removeprefix("git-harness: Claude channel failure "))
        expected = dict(phase=6, type=6, site=10, last_callback=None, last_type=None)
        assert {key: fields[key] for key in expected} == expected
        assert fields["code"] is None and fields["file"] == 10 and fields["line"] > 0
    else:
        assert warning == ""
