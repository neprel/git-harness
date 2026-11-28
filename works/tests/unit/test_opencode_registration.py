"""Private owned-helper boundary checks; synthetic parent is not native proof."""

import json
import os
import socket
import sys
import time
from dataclasses import asdict
from types import SimpleNamespace

import psutil
import pytest

from git_harness.errors import GitHarnessError
from git_harness.harnesses.opencode import registration as service
from git_harness.session import read_registration


@pytest.fixture
def bridge(workspace, processes, monkeypatch):
    child = processes.spawn([sys.executable, "-c", "import time;time.sleep(60)"])
    process = psutil.Process(child.pid)
    parent = SimpleNamespace(
        pid=child.pid,
        create_time=process.create_time,
        exe=lambda: "/opt/opencode",
        uids=lambda: SimpleNamespace(real=os.getuid()),
    )
    monkeypatch.setattr(
        service,
        "psutil",
        SimpleNamespace(
            Process=lambda pid=None: parent if pid else SimpleNamespace(parent=lambda: parent)
        ),
    )
    monkeypatch.setattr(service, "sys", SimpleNamespace(platform="linux", stderr=sys.stderr))
    monkeypatch.setattr(service, "capture", lambda backend, url: None)
    context = {
        "target": str(workspace.work / "agent.json"),
        "launch_directory": str(workspace.work),
        "pid": child.pid,
        "session_id": "A",
        "token": "token-A",
        "setup": "setup-A",
        "endpoint": "/tmp/synthetic-view.sock",
        "backend_pid": child.pid,
        "url": "http://127.0.0.1:12345",
    }

    class NativeState:
        def __init__(self):
            self.context = context.copy()
            self.states = {"token-A": "current"}
            self.enrolled = {}
            self.operation = "init"
            self.captured = None
            self.output = []

        def read(self):
            return {
                "operation": self.operation,
                "context": self.context.copy(),
                "enrollment": self.captured,
            }

        def write(self, value):
            self.output.append(value)

        def exchange(self, operation, request):
            if operation == "authorize":
                return {
                    "challenge": request.challenge,
                    "verified": self.states[request.invocation.key.token] == "current",
                }
            enrolled = asdict(request.enrollment)
            token = request.enrollment.owner.key.token
            if (
                operation == "enroll"
                and token not in self.enrolled
                and self.states[token] == "current"
            ):
                self.enrolled[token] = enrolled
            return {
                "challenge": request.challenge,
                "enrollment": enrolled,
                "state": self.states[token] if self.enrolled.get(token) == enrolled else "unknown",
            }

    return NativeState(), parent


def test_real_core_receipt_repeat_switch_and_delayed_cleanup(bridge):
    channel, parent = bridge
    service.run(channel)
    first = channel.output[-1]["receipt"]
    assert first["descriptor"]["agent_id"] == first["enrollment"]["owner"]["agent_id"]
    service.run(channel)
    assert channel.output[-1]["receipt"] == first and len(channel.enrolled) == 1
    channel.states["token-A"] = "revoked"
    channel.states["token-B"] = "current"
    channel.context.update(token="token-B", session_id="B")
    service.run(channel)
    second = channel.output[-1]["receipt"]
    assert second["descriptor"]["agent_id"] != first["descriptor"]["agent_id"]
    channel.operation = "cleanup"
    channel.context.update(token="token-A", session_id="A")
    channel.captured = first["enrollment"]
    with pytest.raises(GitHarnessError, match="expected runtime"):
        service.run(channel)
    target = service.Target(
        service.Path(channel.context["target"]), service.Path(channel.context["launch_directory"])
    )
    assert read_registration(target) == second["descriptor"]


def test_v2_helper_captures_origin_in_opaque_responder_and_repeats_exactly(
    bridge, monkeypatch, workspace
):
    from git_harness.activation import enrollment_from_record
    from git_harness.harnesses.opencode.witness import reference

    channel, parent = bridge
    selected = {
        "version": 1,
        "mode": "managed",
        "service_file": str(workspace.work / "service.json"),
        "database": str(workspace.work / "opencode.db"),
    }
    calls = []
    monkeypatch.setattr(
        service, "capture", lambda backend, url: (calls.append((backend, url)), selected)[1]
    )
    service.run(channel)
    first = channel.output[-1]["receipt"]
    enrolled = enrollment_from_record(first["enrollment"])
    value, backend = reference(enrolled)
    assert value["version"] == 2 and value["origin"] == selected and backend.pid == parent.pid
    assert "password" not in json.dumps(value)
    service.run(channel)
    assert channel.output[-1]["receipt"] == first and len(calls) == 2


def test_captured_current_cleanup_and_unknown_refusal(bridge):
    channel, _ = bridge
    service.run(channel)
    channel.operation = "cleanup"
    channel.captured = channel.output[-1]["receipt"]["enrollment"]
    service.run(channel)
    assert channel.output[-1] == {"operation": "result", "removed": []}
    channel.states["token-A"] = "unknown"
    with pytest.raises(GitHarnessError):
        service.run(channel)


def test_cleanup_attempts_disabled_by_default_sync_then_stops_even_on_failure(bridge, monkeypatch):
    channel, _ = bridge
    service.run(channel)
    channel.operation = "cleanup"
    channel.captured = channel.output[-1]["receipt"]["enrollment"]
    observed = []

    def failed_sync(store, adapters, environment, request):
        observed.append("sync")
        assert request.enable is False and request.require_owner
        assert asdict(request.expected_enrollment) == channel.captured
        assert request.expected_owner == service.runtime_owner(request.expected_enrollment)
        assert request.expected_source.session_id == "A"
        raise GitHarnessError("unsupported", "native history is unavailable")

    def stop(target, timeout, **options):
        observed.append("stop")
        assert asdict(options["expected_enrollment"]) == channel.captured
        return []

    monkeypatch.setattr(service, "synchronize", failed_sync)
    monkeypatch.setattr(service, "stop_workers", stop)
    service.run(channel)
    assert observed == ["sync", "stop"]
    assert channel.output[-1] == {"operation": "result", "removed": []}


def test_helper_parent_context_and_malformed_operation_fail_before_commit(bridge, monkeypatch):
    channel, parent = bridge
    channel.context["pid"] += 1
    with pytest.raises(GitHarnessError, match="native parent"):
        service.run(channel)
    channel.context["pid"] = parent.pid
    channel.context["target"] += "/../agent.json"
    with pytest.raises(GitHarnessError, match="canonical"):
        service.run(channel)
    channel.context["target"] = str(
        service.Path(channel.context["launch_directory"]) / "agent.json"
    )
    channel.operation = "unsupported"
    monkeypatch.setattr(service, "Pipe", lambda: channel)
    assert service.main() == 1 and channel.output[-1]["operation"] == "error"
    assert not service.Path(channel.context["target"]).exists()


def test_pipe_frames_deadline_eof_and_regular_file_refusal(tmp_path, monkeypatch):
    incoming, writer = os.pipe()
    reader, outgoing = os.pipe()
    try:
        pipe = service.Pipe(incoming, outgoing, timeout=1)
        os.write(writer, b'{"ok":1}\n')
        assert pipe.read() == {"ok": 1}
        pipe.write({"reply": True})
        assert os.read(reader, 100) == b'{"reply":true}\n'
        for raw in [b"{bad\n", b'{"a":1,"a":2}\n', b"[]\n", b'{"a":NaN}\n']:
            os.write(writer, raw)
            with pytest.raises(GitHarnessError, match="invalid"):
                pipe.read()
        started = time.monotonic()
        with pytest.raises(GitHarnessError, match="deadline"):
            pipe.read(0.01)
        assert time.monotonic() - started < 0.5
        monkeypatch.setattr(service, "MAX_FRAME", 32)
        os.write(writer, b"x" * 33)
        with pytest.raises(GitHarnessError, match="limit"):
            pipe.read()
    finally:
        for fd in (incoming, writer, reader, outgoing):
            os.close(fd)
    path = tmp_path / "regular"
    path.write_text("{}")
    fd = os.open(path, os.O_RDONLY)
    try:
        with pytest.raises(GitHarnessError, match="pipes"):
            service.Pipe(fd, fd)
    finally:
        os.close(fd)
    incoming, writer = os.pipe()
    reader, outgoing = os.pipe()
    os.close(writer)
    try:
        with pytest.raises(GitHarnessError, match="closed"):
            service.Pipe(incoming, outgoing).read()
    finally:
        for fd in (incoming, reader, outgoing):
            os.close(fd)


def test_owned_socketpair_uses_same_bounded_frames():
    parent, child = socket.socketpair()
    with parent, child:
        pipe = service.Pipe(child.fileno(), child.fileno(), timeout=1)
        parent.sendall(b'{"native":"request"}\n')
        assert pipe.read() == {"native": "request"}
        pipe.write({"core": "reply"})
        assert parent.recv(100) == b'{"core":"reply"}\n'
