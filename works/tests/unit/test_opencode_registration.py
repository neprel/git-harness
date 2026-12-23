"""Ordinary plugin helper publication/cleanup and bounded real pipe framing."""

import json
import os
import socket
from dataclasses import replace
from types import SimpleNamespace

import pytest

from git_harness.errors import GitHarnessError
from git_harness.harnesses import HARNESSES
from git_harness.harnesses.base import Activity, ProbeResult
from git_harness.harnesses.opencode import registration as service
from tests.support.fake_harness import FakeHarness
from tests.unit.test_opencode_witness import native_witness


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


@pytest.fixture
def bridge(workspace, monkeypatch):
    with native_witness(workspace, monkeypatch) as (native, view):
        adapter = FakeHarness()
        adapter.name = "opencode"

        def selected(context, target):
            metadata = json.loads(native.runtime_context)
            metadata["session_id"] = context["session_id"]
            return replace(
                native, session_id=context["session_id"], runtime_context=json.dumps(metadata)
            )

        def probe(request):
            row = service.current(request.session, request.timeout)
            known = row["state"] == "root" and row["session_id"] == request.session.session_id
            return ProbeResult(
                known if row["state"] != "unknown" else None,
                Activity.IDLE if known else Activity.UNKNOWN,
                "actual root query",
            )

        adapter.probe = probe
        monkeypatch.setitem(HARNESSES, "opencode", adapter)
        monkeypatch.setattr(service, "_native", selected)
        context = {
            "target": str(workspace.work / "agent.json"),
            "launch_directory": str(workspace.work),
            "session_id": native.session_id,
        }

        class Channel:
            def __init__(self, operation="init", receipt=None, retired_owner=None):
                self.start = {"operation": operation, "context": dict(context)}
                if receipt is not None:
                    self.start["receipt"] = receipt
                if retired_owner is not None:
                    self.start["retired_owner"] = retired_owner
                self.output = []

            def read(self):
                return self.start

            def write(self, value):
                self.output.append(value)

        def execute(operation="init", receipt=None, retired_owner=None):
            channel = Channel(operation, receipt, retired_owner)
            assert service.run(channel) == 0
            return channel.output[-1]

        yield SimpleNamespace(**locals())


def test_repeat_root_switch_return_and_delayed_callback_keep_exact_generations(bridge, monkeypatch):
    state = bridge
    first = state.execute()["receipt"]
    repeated = state.execute()["receipt"]
    assert first == repeated
    state.view["value"] = "other-root"
    state.context["session_id"] = "ses_other"
    second = state.execute()["receipt"]
    assert second["descriptor"]["agent_id"] == first["descriptor"]["agent_id"]
    assert second["owner"]["generation"] != first["owner"]["generation"]
    stopped = []
    monkeypatch.setattr(service, "stop_workers", lambda *args, **kwargs: stopped.append(kwargs))
    state.context["session_id"] = state.native.session_id
    with pytest.raises(ValueError, match="older session label"):
        state.execute("cleanup", first)
    assert stopped == []
    state.view["value"] = "current"
    third = state.execute()["receipt"]
    assert len({item["descriptor"]["agent_id"] for item in (first, second, third)}) == 1
    assert len({item["owner"]["generation"] for item in (first, second, third)}) == 3
    with pytest.raises(ValueError, match="older session label"):
        state.execute("cleanup", first)
    assert state.execute("cleanup", third)["removed"] == []
    assert stopped == []


def test_missed_middle_init_can_retire_only_its_captured_generation(bridge):
    first = bridge.execute()["receipt"]
    returned = bridge.execute(retired_owner=first["owner"])["receipt"]
    assert returned["descriptor"]["agent_id"] == first["descriptor"]["agent_id"]
    assert returned["owner"]["generation"] != first["owner"]["generation"]
    with pytest.raises(GitHarnessError, match="older owner generation"):
        bridge.execute(retired_owner=first["owner"])


def test_cleanup_keeps_same_sid_reload_and_unknown_root_workers(bridge, monkeypatch):
    first = bridge.execute()["receipt"]
    monkeypatch.setattr(
        service,
        "stop_workers",
        lambda *args, **kwargs: pytest.fail("reload stopped current workers"),
    )
    assert bridge.execute("cleanup", first)["removed"] == []
    bridge.view["value"] = "unknown"
    with pytest.raises(ValueError, match="current root is unknown"):
        bridge.execute("cleanup", first)


def test_original_cleanup_stops_once_without_bulk_history(bridge, monkeypatch):
    first = bridge.execute()["receipt"]
    bridge.view["value"] = "other-root"
    seen = []

    def sync(*args, **kwargs):
        pytest.fail("native cleanup must not perform bulk history work")

    def stop(target, timeout, **kwargs):
        seen.append(("stop", kwargs))
        assert kwargs["expected_owner"] == service.captured_owner(first["owner"])
        return ["original-worker"]

    monkeypatch.setattr("git_harness.history.synchronize", sync)
    monkeypatch.setattr(service, "stop_workers", stop)
    assert bridge.execute("cleanup", first)["removed"] == ["original-worker"]
    assert [value[0] for value in seen] == ["stop"]


def test_changed_root_before_init_never_creates_a_descriptor(bridge):
    bridge.view["value"] = "unknown"
    with pytest.raises(ValueError, match="selected root changed"):
        bridge.execute()
    assert not service.Path(bridge.context["target"]).exists()


def test_error_reply_on_closed_pipe_returns_nonzero_without_retry_or_second_exception(monkeypatch):
    calls = []

    class Closed:
        def write(self, value):
            calls.append(value)
            raise BrokenPipeError("controlled closed bridge")

    def fail(channel):
        calls.append("operation")
        raise GitHarnessError("uncertain_owner", "original failure")

    monkeypatch.setattr(service, "Pipe", Closed)
    monkeypatch.setattr(service, "run", fail)
    assert service.main([]) == 1
    assert calls[0] == "operation" and len(calls) == 2 and calls[1]["operation"] == "error"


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
            with pytest.raises(ValueError, match="invalid"):
                pipe.read()
        with monkeypatch.context() as expired:
            expired.setattr(service, "time", SimpleNamespace(monotonic=lambda: pipe.deadline))
            with pytest.raises(ValueError, match="deadline"):
                pipe.read(0.01)
        monkeypatch.setattr(service, "MAX_FRAME", 32)
        os.write(writer, b"x" * 33)
        with pytest.raises(ValueError, match="limit"):
            pipe.read()
    finally:
        for fd in (incoming, writer, reader, outgoing):
            os.close(fd)
    path = tmp_path / "regular"
    path.write_text("{}")
    fd = os.open(path, os.O_RDONLY)
    try:
        with pytest.raises(ValueError, match="pipes"):
            service.Pipe(fd, fd)
    finally:
        os.close(fd)
    incoming, writer = os.pipe()
    reader, outgoing = os.pipe()
    os.close(writer)
    try:
        with pytest.raises(ValueError, match="closed"):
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


@pytest.mark.parametrize(
    "change",
    [
        "valid",
        "imported",
        "imported-memory",
        "imported-origin",
        "imported-cwd",
        "imported-instance",
        "parent-pid",
        "cwd",
        "backend-pid",
    ],
)
def test_native_context_binds_actual_owned_python_parent_without_starting_a_client(
    workspace, processes, change
):
    import sys

    workspace.environment["TMUX_PANE"] = "%7"
    code = """
import json,sys
import psutil
from dataclasses import asdict
from git_harness.harnesses.opencode import registration
from git_harness.history import HistoryStore, SourceIdentity, NativeCursor
from git_harness.harnesses.opencode import read_context
from git_harness.harnesses.opencode.history import VERSION
from git_harness.processes import ProcessIdentity
import hashlib
context=json.loads(sys.argv[1])
change=context.pop("saved_change","valid")
selected=context.pop("selected",None)
registration.origin.capture=lambda *args:selected
from git_harness.tmux import TmuxTransport
def tmux_discovery(self,native,environment,timeout):
    assert native.owner.process.pid==context["pid"]
    assert environment["TMUX_PANE"]=="%7"
    return {"tmux_pane_id":"%7","tmux_socket":"/private/verified.sock"}
TmuxTransport.discover_current=tmux_discovery
try:
    target=registration._target(context)
    saved=None
    if selected is not None:
        store=HistoryStore(target)
        store.enable()
        cursor=NativeCursor("opencode",context["session_id"],VERSION,0,hashlib.sha256(b"").hexdigest())
        captured=dict(selected)
        launch=target.launch_directory
        backend=ProcessIdentity(context["backend_pid"],psutil.Process(context["backend_pid"]).create_time())
        if change=="imported-origin":captured["database"]+=".other"
        if change=="imported-cwd":launch=launch.parent
        if change=="imported-instance":backend=ProcessIdentity(backend.pid,backend.created_at+1)
        saved=read_context.encode(captured,launch,backend=backend,imported_cursor=cursor,projection=store.snapshot().boundary)
        with store.writer() as writer:
            writer.checkpoint(SourceIdentity("opencode",context["session_id"]),(),cursor,history_context=saved)
    native=registration._native(context,target)
    print(json.dumps({"owner":asdict(native.owner),"session_id":native.session_id,"cwd":str(native.launch_directory),"history_context":native.history_context,"saved":saved,"endpoints":dict(native.endpoints)}))
except (ValueError,psutil.Error):
    print(json.dumps({"refused":True}))
"""
    parent = f"""
import json,os,subprocess,sys
context={{"target":{str(workspace.work / "selected.json")!r},"launch_directory":{str(workspace.work)!r},"pid":os.getpid(),"backend_pid":os.getpid(),"url":"http://127.0.0.1:1","endpoint":"/tmp/unused-test-root.sock","session_id":"ses_parent"}}
change={change!r}
if change.startswith("imported"):
    context["saved_change"]=change
    context["selected"]={{
        "version":1,"mode":"managed",
        "service_file":{str(workspace.work / "service.json")!r},
        "database":{str(workspace.work / "opencode.db")!r},
    }}
    if change in {{"imported-memory","imported-instance"}}:
        context["selected"]["database"]=":memory:"
if change=="parent-pid":context["pid"]+=1
if change=="cwd":context["launch_directory"]={str(workspace.root)!r}
if change=="backend-pid":context["backend_pid"]=999999999
result=subprocess.run([sys.executable,"-I","-c",{code!r},json.dumps(context)],capture_output=True,text=True)
assert result.returncode==0,(result.stdout,result.stderr)
assert not result.stderr,result.stderr
print(json.dumps({{"parent_pid":os.getpid(),"result":json.loads(result.stdout)}}))
"""
    completed = processes.capture([sys.executable, "-I", "-c", parent], timeout=5)
    assert completed.returncode == 0, completed.stderr
    response = json.loads(completed.stdout)
    result = response["result"]
    if change in {"valid", "imported", "imported-memory"}:
        assert result["owner"]["process"]["pid"] == response["parent_pid"]
        assert result["owner"]["process"]["created_at"] > 0
        assert result["session_id"] == "ses_parent" and result["cwd"] == str(workspace.work)
        assert result["history_context"] == result["saved"]
        assert result["endpoints"]["tmux_pane_id"] == "%7"
        assert result["endpoints"]["tmux_socket"] == "/private/verified.sock"
    else:
        assert result == {"refused": True}
    assert not (workspace.work / "selected.json").exists()


def test_closed_cleanup_reply_preserves_original_stop_once_without_bulk_sync(bridge, monkeypatch):
    receipt = bridge.execute()["receipt"]
    bridge.view["value"] = "other-root"
    calls = []
    channel = bridge.Channel("cleanup", receipt)

    def write(value):
        calls.append(value["operation"])
        raise BrokenPipeError("closed original bridge")

    def sync(*args, **kwargs):
        pytest.fail("closed cleanup must not perform bulk history work")

    def stop(target, timeout, **kwargs):
        calls.append("stop")
        assert kwargs["expected_owner"] == service.captured_owner(receipt["owner"])
        return ["original-worker"]

    channel.write = write
    monkeypatch.setattr(service, "Pipe", lambda: channel)
    monkeypatch.setattr("git_harness.history.synchronize", sync)
    monkeypatch.setattr(service, "stop_workers", stop)
    assert service.main([]) == 1
    assert calls == ["stop", "result", "error"]
    target = service._target(bridge.context)
    assert service.read_registration(target) == receipt["descriptor"]


def test_original_registration_refuses_identical_descriptor_successor_receipt(bridge, monkeypatch):
    from git_harness import session

    real = service.register
    captured = {}

    def interleave(target, native, adapter, timeout, **kwargs):
        result = real(target, native, adapter, timeout, **kwargs)
        data = result.descriptor if isinstance(result, session.RegistrationReceipt) else result
        original = session.registered_owner(target, data)[0]
        captured["original"] = original
        real(target, native, adapter, timeout, **{**kwargs, "retired_owner": original})
        assert session.read_registration(target) == data
        captured["successor"] = session.registered_owner(target, data)[0]
        return result

    monkeypatch.setattr(service, "register", interleave)
    with pytest.raises(ValueError, match="changed during registration"):
        bridge.execute()
    assert captured["original"].process == captured["successor"].process
    assert captured["original"].generation != captured["successor"].generation
