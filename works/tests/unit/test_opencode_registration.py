"""Private owned-helper boundary checks; synthetic parent is not native proof."""

import json
import os
import socket
import sys
from dataclasses import asdict
from types import SimpleNamespace

import psutil
import pytest

from git_harness.errors import GitHarnessError
from git_harness.harnesses.opencode import registration as service
from git_harness.session import read_registration


@pytest.fixture
def pipe_io(monkeypatch, fake_clock):
    original_selector = service.selectors.DefaultSelector

    class Selector(original_selector):
        def select(self, timeout=None):
            return super().select(None)

    monkeypatch.setattr(service, "time", SimpleNamespace(monotonic=fake_clock.monotonic))
    monkeypatch.setattr(
        service,
        "selectors",
        SimpleNamespace(**dict(vars(service.selectors), DefaultSelector=Selector)),
    )


@pytest.fixture(params=["linux", "darwin"])
def bridge(request, workspace, processes, monkeypatch):
    child = processes.spawn(
        [sys.executable, "-c", "import time;import threading;threading.Event().wait()"]
    )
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
    from git_harness.harnesses.opencode import adapter

    monkeypatch.setattr(adapter, "sys", SimpleNamespace(platform=request.param))
    monkeypatch.setattr(adapter.platform, "machine", lambda: "x86_64")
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
        from git_harness.harnesses import HARNESSES

        assert set(HARNESSES) <= set(adapters)
        assert isinstance(adapters["opencode"], service.RegistrationAdapter)
        assert all(
            adapters[name] is value for name, value in HARNESSES.items() if name != "opencode"
        )
        observed.append("sync")
        assert request.enable is False and request.require_owner
        assert asdict(request.expected_enrollment) == channel.captured
        assert request.expected_owner == service.runtime_owner(request.expected_enrollment)
        assert request.expected_source.session_id == "A"
        raise GitHarnessError("unsupported", "native history is unavailable")

    def stop(target, timeout, **options):
        from git_harness.harnesses import HARNESSES

        assert set(HARNESSES) <= set(options["adapters"])
        assert isinstance(options["adapters"]["opencode"], service.RegistrationAdapter)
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


def test_pipe_frames_deadline_eof_and_regular_file_refusal(tmp_path, monkeypatch, pipe_io):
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
        with monkeypatch.context() as expired:
            expired.setattr(service, "time", SimpleNamespace(monotonic=lambda: pipe.deadline))
            with pytest.raises(GitHarnessError, match="deadline"):
                pipe.read(0.01)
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


def test_owned_socketpair_uses_same_bounded_frames(pipe_io):
    parent, child = socket.socketpair()
    with parent, child:
        pipe = service.Pipe(child.fileno(), child.fileno(), timeout=1)
        parent.sendall(b'{"native":"request"}\n')
        assert pipe.read() == {"native": "request"}
        pipe.write({"core": "reply"})
        assert parent.recv(100) == b'{"core":"reply"}\n'


@pytest.mark.parametrize("previous_available", [False, None, True])
def test_cross_harness_helper_rechecks_previous_backend_with_owning_adapter(
    bridge, workspace, processes, monkeypatch, previous_available
):
    import git_harness.session as core
    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.base import Activity, ProbeResult
    from git_harness.processes import ProcessIdentity
    from tests.support.history_harness import HistoryHarness

    channel, native_parent = bridge
    target = core.Target(service.Path(channel.context["target"]), workspace.work)
    previous_adapter = HistoryHarness("previous", workspace.root / "native")
    monkeypatch.setitem(HARNESSES, previous_adapter.name, previous_adapter)
    old = processes.spawn(
        [sys.executable, "-c", "import time;import threading;threading.Event().wait()"]
    )
    identity = ProcessIdentity(old.pid, psutil.Process(old.pid).create_time())
    core.register(
        target,
        core.NativeSession(
            "previous",
            "previous-session",
            workspace.work,
            owner=core.RuntimeOwner("", identity, "previous-runtime"),
        ),
        previous_adapter,
        1,
    )
    old.terminate()
    old.wait()
    previous = read_registration(target)
    before = target.path.read_bytes()
    parent = psutil.Process()
    core.atomic_json(
        target.runtime_directory / "launch.json",
        {
            "version": 1,
            "boot": core.local_boot(),
            "previous": core._digest(previous),
            "harness": "opencode",
            "session_id": channel.context["session_id"],
            "child": asdict(ProcessIdentity(native_parent.pid, native_parent.create_time())),
            "parent": asdict(ProcessIdentity(parent.pid, parent.create_time())),
        },
    )
    calls = []

    def old_probe(request):
        calls.append(request)
        assert request.session.harness == "previous"
        assert request.session.session_id == "previous-session"
        assert request.registration_path == target.path
        return ProbeResult(
            previous_available,
            Activity.OFFLINE
            if previous_available is False
            else Activity.UNKNOWN
            if previous_available is None
            else Activity.BUSY,
            "synthetic previous backend",
        )

    monkeypatch.setattr(previous_adapter, "probe", old_probe)
    if previous_available is False:
        service.run(channel)
        descriptor = channel.output[-1]["receipt"]["descriptor"]
        assert descriptor["harness"] == "opencode"
        assert descriptor["previous"]["session_id"] == "previous-session"
        assert descriptor["opencode"]["session_id"] == channel.context["session_id"]
    else:
        with pytest.raises(GitHarnessError) as error:
            service.run(channel)
        assert error.value.exit_code == (5 if previous_available is None else 6)
        assert target.path.read_bytes() == before
        assert channel.enrolled == {}
    assert len(calls) >= 1
