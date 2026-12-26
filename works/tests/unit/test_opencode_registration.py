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
                native,
                session_id=context["session_id"],
                runtime_context=json.dumps(metadata),
                endpoints={"socket": metadata["endpoint"], "url": metadata["url"]},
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


def test_repeat_root_switch_and_return_preserve_logical_identity_without_receipt(bridge):
    first = bridge.execute()
    assert set(first) == {"operation", "descriptor"}
    assert bridge.execute() == first
    bridge.view["value"] = "other-root"
    bridge.context["session_id"] = "ses_other"
    second = bridge.execute()["descriptor"]
    assert second["agent_id"] == first["descriptor"]["agent_id"]
    bridge.context["session_id"] = bridge.native.session_id
    bridge.view["value"] = "current"
    third = bridge.execute()["descriptor"]
    from git_harness.session import HISTORY_FIELDS

    def addressing(data):
        return {
            **data,
            "opencode": {k: v for k, v in data["opencode"].items() if k not in HISTORY_FIELDS},
        }

    assert addressing(third) == addressing(first["descriptor"])
    assert "ses_other" in third["opencode"]["history_sources"]


@pytest.mark.parametrize("root", ["current", "unknown", "other-root"])
def test_old_cleanup_cannot_fetch_same_sid_successor_workers(bridge, monkeypatch, root):
    from git_harness import processes, session

    first = bridge.execute()["descriptor"]
    bridge.view["value"] = root

    def forbidden(*a, **kw):
        pytest.fail("callback borrowed process/history/worker authority")

    monkeypatch.setattr(service, "_native", forbidden)
    monkeypatch.setattr(session, "registered_owner", forbidden, raising=False)
    monkeypatch.setattr(processes, "stop_workers", forbidden)
    with pytest.raises(ValueError, match="unsupported OpenCode bridge operation"):
        bridge.execute("cleanup", {"descriptor": first, "owner": {"generation": "old"}})
    assert service.read_registration(service._target(bridge.context)) == first


@pytest.mark.parametrize("field", ["receipt", "retired_owner"])
def test_old_private_callback_fields_are_not_a_new_publication_capability(bridge, field):
    channel = bridge.Channel()
    channel.start[field] = {"generation": "discarded"}
    with pytest.raises(ValueError, match="unsupported OpenCode bridge operation"):
        service.run(channel)
    assert not service.Path(bridge.context["target"]).exists()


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
        captured=dict(selected)
        launch=target.launch_directory
        backend=ProcessIdentity(context["backend_pid"],psutil.Process(context["backend_pid"]).create_time())
        if change=="imported-origin":captured["database"]+=".other"
        if change=="imported-cwd":launch=launch.parent
        if change=="imported-instance":backend=ProcessIdentity(backend.pid,backend.created_at+1)
        saved=read_context.encode(captured,launch,backend=backend)
        target.runtime_directory.mkdir(mode=0o700)
        old=target.runtime_directory/"owners.json"
        old.write_text(json.dumps({"version":2,"target":str(target.path),"bindings":[{
            "harness":"opencode","session_id":context["session_id"],
            "launch_directory":str(launch),"history_context":saved}]}))
        before=old.read_bytes()
    native=registration._native(context,target)
    if selected is not None:assert old.read_bytes()==before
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
    if change == "valid" or change.startswith("imported"):
        assert result["owner"]["process"]["pid"] == response["parent_pid"]
        assert result["owner"]["process"]["created_at"] > 0
        assert result["session_id"] == "ses_parent" and result["cwd"] == str(workspace.work)
        if change == "valid" or change in {"imported-memory", "imported-instance"}:
            assert result["history_context"] is None
        else:
            origin_context = json.loads(result["history_context"])
            assert origin_context["launch_directory"] == str(workspace.work)
            assert origin_context["origin"]["database"] == str(workspace.work / "opencode.db")
            assert "instance" not in origin_context and "imported_cursor" not in origin_context
        assert result["endpoints"]["tmux_pane_id"] == "%7"
        assert result["endpoints"]["tmux_socket"] == "/private/verified.sock"
    else:
        assert result == {"refused": True}
    assert not (workspace.work / "selected.json").exists()


def test_closed_old_cleanup_reply_preserves_refusal_without_actions(bridge, monkeypatch):
    channel = bridge.Channel("cleanup", {"owner": {"generation": "old"}})
    calls = []

    def write(value):
        calls.append(value["operation"])
        raise BrokenPipeError("closed original bridge")

    channel.write = write
    monkeypatch.setattr(service, "Pipe", lambda: channel)
    monkeypatch.setattr(service, "_native", lambda *a: pytest.fail("cleanup inspected Native"))
    assert service.main([]) == 1
    assert calls == ["error"]
    assert not service.Path(bridge.context["target"]).exists()


def test_registration_refuses_actual_native_root_change_during_publication(bridge, monkeypatch):
    real = service.register

    def interleave(*args, **kwargs):
        result = real(*args, **kwargs)
        bridge.view["value"] = "other-root"
        return result

    monkeypatch.setattr(service, "register", interleave)
    with pytest.raises(ValueError, match="changed during registration"):
        bridge.execute()
