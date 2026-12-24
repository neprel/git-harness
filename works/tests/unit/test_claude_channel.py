"""Portable product IO/Core composition; OS/native boundaries are explicit fakes."""

import io
import json
import os
import socket
import threading
import time
from dataclasses import asdict, replace
from pathlib import Path
from types import SimpleNamespace

import psutil
import pytest

from git_harness import runtime as activation
from git_harness.delivery import DeliveryResult, DeliveryStatus, deliver, message_payload
from git_harness.errors import GitHarnessError
from git_harness.harnesses.base import Activity, ProbeRequest, SendRequest
from git_harness.harnesses.claude import (
    channel,
    channel_server,
    launch,
    managed,
    metadata,
    read_context,
    supervisor,
)
from git_harness.harnesses.claude import (
    channel_binding as binding,
)
from git_harness.harnesses.claude import (
    channel_wire as wire,
)
from git_harness.harnesses.claude.adapter import Adapter
from git_harness.processes import ProcessIdentity
from git_harness.session import (
    NativeSession,
    RuntimeOwner,
    Target,
    native_session,
    read_registration,
    register,
)

pytestmark = pytest.mark.unit
SID = "10000000-0000-4000-8000-000000000001"


@pytest.fixture
def wire_io(monkeypatch, fake_clock):
    original_selector = wire.selectors.DefaultSelector
    original_lock = threading.Lock

    class Selector(original_selector):
        poll = False

        def select(self, timeout=None):
            if self.poll:
                ready = super().select(0)
                if not ready:
                    fake_clock.advance(timeout or 0)
                return ready
            return super().select(None)

    class Lock:
        try_only = False

        def __init__(self):
            self.value = original_lock()

        def acquire(self, blocking=True, timeout=-1):
            if self.try_only:
                assert blocking and timeout == pytest.approx(0.01)
                return self.value.acquire(False)
            return self.value.acquire(blocking)

        def release(self):
            self.value.release()

    controlled_time = SimpleNamespace(monotonic=fake_clock.monotonic)
    monkeypatch.setattr(activation, "time", controlled_time)
    monkeypatch.setattr(wire, "time", controlled_time)
    monkeypatch.setattr(wire, "threading", SimpleNamespace(**dict(vars(threading), Lock=Lock)))
    monkeypatch.setattr(
        wire, "selectors", SimpleNamespace(**dict(vars(wire.selectors), DefaultSelector=Selector))
    )
    return Selector


def initialized(output=None):
    stream = io.BytesIO()
    protocol = wire.Wire(output or (lambda raw, timeout: stream.write(raw)), channel_enabled=True)
    protocol.receive(
        wire.frame(
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2026-07-28",
                    "capabilities": {},
                    "clientInfo": {"name": "fake", "version": "0"},
                },
            }
        ),
        1,
    )
    protocol.receive(wire.frame({"jsonrpc": "2.0", "method": "notifications/initialized"}), 1)
    return protocol, stream


@pytest.mark.parametrize(
    "raw",
    [
        b"[]\n",
        b"{}\n",
        b"{}",
        b"{}\n{}\n",
        b'{"jsonrpc":"2.0","jsonrpc":"2.0"}\n',
        b'{"jsonrpc":"2.0","method":"ping","id":true}\n',
        b'{"jsonrpc":"2.0","method":"initialize","id":1}\n',
        b'{"jsonrpc":"2.0","id":1}\n',
    ],
)
def test_malformed_mcp_never_initializes(raw):
    protocol = wire.Wire(lambda *args: pytest.fail("unexpected output"))
    with pytest.raises(ValueError):
        protocol.receive(raw, 1)
    assert not protocol.ready.is_set()


def test_handshake_order_and_exact_channel_frame():
    protocol, stream = initialized()
    reply = json.loads(stream.getvalue().splitlines()[0])
    assert reply["result"]["protocolVersion"] == wire.VERSION
    assert reply["result"]["capabilities"] == {"experimental": {"claude/channel": {}}}
    text = '/literal 世界\n{"from":"/somewhere","message":"body"}'
    protocol.channel(text, 1)
    assert json.loads(stream.getvalue().splitlines()[-1])["params"] == {"content": text}
    with pytest.raises(ValueError):
        protocol.receive(wire.frame({"jsonrpc": "2.0", "method": "notifications/initialized"}), 1)
    protocol.receive(wire.frame({"jsonrpc": "2.0", "id": 3, "method": "tools/list"}), 1)
    assert json.loads(stream.getvalue().splitlines()[-1])["error"]["code"] == -32601


def test_partial_output_poison_prevents_another_channel_frame():
    protocol, _ = initialized()
    writes = []

    def partial(raw, timeout):
        writes.append(raw[:8])
        raise BrokenPipeError("synthetic partial write")

    protocol.output = partial
    with pytest.raises(BrokenPipeError):
        protocol.channel("one", 1)
    with pytest.raises(ValueError):
        protocol.channel("two", 1)
    assert len(writes) == 1 and not protocol.ready.is_set()
    with pytest.raises(ValueError):
        protocol.receive(wire.frame({"jsonrpc": "2.0", "method": "notifications/initialized"}), 1)


def test_partial_response_poison_blocks_an_already_queued_channel_writer(monkeypatch, wire_io):
    reader, writer = os.pipe()
    entered, queued, release = threading.Event(), threading.Event(), threading.Event()
    errors, writes = [], []
    output = wire.Output(writer)
    protocol, _ = initialized(output)
    original_write, lock = os.write, output.lock

    def acquire(**kwargs):
        if threading.current_thread().name == "queued-channel":
            queued.set()
        return lock.acquire(**kwargs)

    output.lock = SimpleNamespace(acquire=acquire, release=lock.release)

    def partial(descriptor, raw):
        if descriptor != writer:
            return original_write(descriptor, raw)
        writes.append(bytes(raw))
        original_write(descriptor, raw[:4])
        entered.set()
        assert release.wait(), "test did not release partial writer"
        raise BrokenPipeError("synthetic partial ping response")

    def run(function):
        try:
            function()
        except (OSError, ValueError) as error:
            errors.append(error)

    ping = threading.Thread(
        target=run,
        args=(
            lambda: protocol.receive(wire.frame({"jsonrpc": "2.0", "id": 2, "method": "ping"}), 2),
        ),
    )
    notification = threading.Thread(
        name="queued-channel", target=run, args=(lambda: protocol.channel("must not append", 2),)
    )
    monkeypatch.setattr(wire.os, "write", partial)
    try:
        ping.start()
        assert entered.wait()
        notification.start()
        assert queued.wait(), "channel writer did not reach existing output lock"
        release.set()
        for thread in (ping, notification):
            thread.join()
            assert not thread.is_alive()
        assert len(writes) == 1 and len(errors) == 2
        assert output.failed and protocol.failed and not protocol.ready.is_set()
        raw = os.read(reader, 65536)
        complete, partial_frame = raw.split(b"\n", 1)
        assert json.loads(complete)["id"] == 1 and partial_frame == writes[0][:4]
    finally:
        release.set()
        for thread in (ping, notification):
            if thread.ident is not None:
                thread.join()
        os.close(reader)
        os.close(writer)


def test_pipe_output_serializes_frames_and_bounds_full_pipe(wire_io):
    reader, writer = os.pipe()
    try:
        output = wire.Output(writer)
        threads = [
            threading.Thread(target=output, args=(wire.frame({"n": n}), 1)) for n in range(8)
        ]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
            assert not thread.is_alive()
        values = [json.loads(line)["n"] for line in os.read(reader, 4096).splitlines()]
        assert sorted(values) == list(range(8))
        wire_io.poll = True
        with pytest.raises((TimeoutError, GitHarnessError)):
            output(b"x" * wire.LIMIT, 0.05)
    finally:
        os.close(reader)
        os.close(writer)


def test_mcp_duplicate_initialize_ping_and_unknown_notification():
    protocol, stream = initialized()
    with pytest.raises(ValueError):
        protocol.receive(wire.frame({"jsonrpc": "2.0", "id": 2, "method": "initialize"}), 1)
    protocol.receive(wire.frame({"jsonrpc": "2.0", "id": 3, "method": "ping"}), 1)
    assert json.loads(stream.getvalue().splitlines()[-1]) == {
        "jsonrpc": "2.0",
        "id": 3,
        "result": {},
    }
    before = stream.getvalue()
    protocol.receive(wire.frame({"jsonrpc": "2.0", "method": "notifications/cancelled"}), 1)
    assert stream.getvalue() == before


def test_output_lock_deadline_and_input_truncated_at_eof(wire_io):
    reader, writer = os.pipe()
    try:
        output = wire.Output(writer)
        output.lock.acquire()
        output.lock.try_only = True
        try:
            with pytest.raises(TimeoutError):
                output(wire.frame({"n": 1}), 0.01)
        finally:
            output.lock.release()
        os.write(writer, b'{"jsonrpc":')
        os.close(writer)
        writer = None
        protocol, _ = initialized()
        with pytest.raises(ValueError, match="inside a frame"):
            wire.consume(reader, protocol, threading.Event(), 1)
    finally:
        os.close(reader)
        if writer is not None:
            os.close(writer)


@pytest.mark.parametrize("partial", [False, True])
def test_input_startup_or_partial_frame_timeout_and_eof(partial, wire_io):
    wire_io.poll = True
    reader, writer = os.pipe()
    try:
        protocol, _ = initialized() if partial else (wire.Wire(lambda *args: None), None)
        if partial:
            os.write(writer, b'{"jsonrpc":')
        with pytest.raises(TimeoutError):
            wire.consume(reader, protocol, threading.Event(), 0.04)
        os.close(writer)
        writer = None
        wire.consume(reader, wire.Wire(lambda *args: None), threading.Event(), 1)
    finally:
        os.close(reader)
        if writer is not None:
            os.close(writer)


@pytest.fixture
def facts(workspace, monkeypatch):
    monkeypatch.setenv("CLAUDE_CODE_SESSION_ID", SID)
    monkeypatch.setattr(supervisor, "supported_platform", lambda: True)
    env = {
        **workspace.environment,
        "GIT_HARNESS_DIR": "selected",
        "GIT_HARNESS_FILE": "custom.json",
    }
    parent = SimpleNamespace(
        pid=os.getppid(),
        create_time=lambda: 100.5,
        uids=lambda: SimpleNamespace(real=os.geteuid()),
        cwd=lambda: str(workspace.work),
        environ=lambda: env.copy(),
        cmdline=lambda: ["claude", binding.DEVELOPMENT_FLAG, "server:git-harness"],
    )
    child = SimpleNamespace(pid=os.getpid(), create_time=lambda: 200.5, ppid=lambda: parent.pid)
    monkeypatch.setattr(binding, "_process", lambda pid: parent if pid == parent.pid else child)
    state = metadata.Observation(
        parent.pid, 100.5, "linux::fake", "fake-pin", workspace.work, SID, "idle"
    )

    def observe(home, pid, sid, cwd, timeout):
        if sid != state.session_id or pid != state.pid or cwd != state.cwd:
            raise metadata.MetadataUnknown("fake publication differs")
        return state

    monkeypatch.setattr(metadata, "observe", observe)
    return SimpleNamespace(parent=parent, child=child, env=env, state=state)


def test_capture_uses_direct_parent_environment_and_configured_target(
    facts, workspace, monkeypatch
):
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", "/untrusted-child-profile")
    captured = binding.capture(1)
    assert captured.home == Path(facts.env["CLAUDE_CONFIG_DIR"])
    assert captured.target.path == workspace.work / "selected/custom.json"
    assert not captured.target.path.parent.exists()
    facts.env[launch.REGISTRATION] = str(workspace.work / "exact.json")
    assert binding.capture(1).target.path == workspace.work / "exact.json"
    assert binding.capture(1).owned


@pytest.mark.parametrize(
    "change", ["parent-birth", "child-parent", "profile", "target", "sid", "uid"]
)
def test_captured_native_parent_revalidation_refuses_change(facts, workspace, monkeypatch, change):
    captured = binding.capture(1)
    if change == "parent-birth":
        facts.parent.create_time = lambda: 101.5
    elif change == "child-parent":
        facts.child.ppid = lambda: 999
    elif change == "profile":
        facts.env["CLAUDE_CONFIG_DIR"] = str(workspace.root / "other")
    elif change == "target":
        facts.env["GIT_HARNESS_FILE"] = "new.json"
    elif change == "sid":
        monkeypatch.setenv("CLAUDE_CODE_SESSION_ID", "20000000-0000-4000-8000-000000000002")
    else:
        facts.parent.uids = lambda: SimpleNamespace(real=os.geteuid() + 1)
    with pytest.raises((supervisor.OwnedUnknown, metadata.MetadataUnknown)):
        binding.revalidate(captured, 1)


@pytest.mark.parametrize("mode", ["platform", "layout", "changing-parent"])
def test_unsupported_or_changing_parent_capture_cannot_select_target(facts, monkeypatch, mode):
    if mode == "platform":
        monkeypatch.setattr(supervisor, "supported_platform", lambda: False)
    elif mode == "layout":
        facts.env["CLAUDE_CODE_PROJECT_DIR_NAME"] = "unsupported"
    else:
        values = iter([facts.env.copy(), {**facts.env, "GIT_HARNESS_FILE": "changed.json"}])
        facts.parent.environ = lambda: next(values)
    with pytest.raises(supervisor.OwnedUnknown):
        binding.capture(1)


@pytest.mark.parametrize(
    "url",
    [
        None,
        "https://example.com/",
        "http://127.0.0.1:1234/claude-channel/v1/1/0x0.0p+0/" + "1" * 32,
    ],
)
def test_unrecognized_endpoint_never_connects(url):
    with pytest.raises(ValueError):
        channel.endpoint(url)


@pytest.mark.parametrize(
    "arguments,selected",
    [
        (["claude"], False),
        (
            ["claude", binding.DEVELOPMENT_FLAG, "server:other", "--name", "server:git-harness"],
            False,
        ),
        (["claude", "--channels", "server:other"], False),
        (["claude", binding.DEVELOPMENT_FLAG, "server:other", "server:git-harness"], True),
        (["claude", binding.DEVELOPMENT_FLAG + "=server:git-harness"], True),
    ],
)
def test_native_channel_selection_uses_exact_flag_values(arguments, selected):
    assert binding.opted_in(arguments) is selected


def test_mcp_connection_without_native_optin_cannot_publish(facts):
    facts.parent.cmdline = lambda: ["claude", "--session-id", SID]
    with pytest.raises(supervisor.OwnedUnknown, match="did not select"):
        binding.capture(1)


@pytest.mark.parametrize(
    "arguments,selected",
    [
        (["claude", "--", binding.DEVELOPMENT_FLAG + "=server:git-harness"], False),
        (["claude", "--name", binding.DEVELOPMENT_FLAG + "=server:git-harness"], False),
        (
            ["claude", "--append-system-prompt", binding.DEVELOPMENT_FLAG, "server:git-harness"],
            False,
        ),
        (["claude", "literal prompt", binding.DEVELOPMENT_FLAG, "server:git-harness"], False),
        (["claude", "--session-id", binding.DEVELOPMENT_FLAG, "server:git-harness"], False),
        (["claude", "--resume"], False),
        (["claude", "--session-id", SID, binding.DEVELOPMENT_FLAG, "server:git-harness"], True),
        (["claude", "--resume", SID, binding.DEVELOPMENT_FLAG + "=server:git-harness"], True),
        (["claude", "-r", SID, binding.DEVELOPMENT_FLAG, "server:git-harness"], True),
    ],
)
def test_native_option_values_and_prompt_boundaries_cannot_invent_selection(arguments, selected):
    assert binding.opted_in(arguments) is selected


@pytest.fixture
def registered(workspace, monkeypatch, fake_clock, request):
    # These are functional ingress cases, not runner-speed/deadline tests.
    # Keep real loopback HTTP, but let logical time own the product budget.
    monkeypatch.setattr(activation, "time", SimpleNamespace(monotonic=fake_clock.monotonic))
    original_socket = socket.socket
    original_connection = channel.http.client.HTTPConnection

    class Socket(original_socket):
        def settimeout(self, timeout):
            super().settimeout(None)

    class Connection(original_connection):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **{**kwargs, "timeout": None})

        def connect(self):
            super().connect()
            self.sock = Socket(fileno=self.sock.detach())

    monkeypatch.setattr(
        channel,
        "http",
        SimpleNamespace(
            client=SimpleNamespace(
                HTTPConnection=Connection, HTTPException=channel.http.client.HTTPException
            )
        ),
    )
    monkeypatch.setattr(
        channel,
        "threading",
        SimpleNamespace(Timer=lambda timeout, callback: threading.Timer(None, callback)),
    )
    process = psutil.Process()
    parent = ProcessIdentity(process.pid, process.create_time())
    child = ProcessIdentity(4321, 456.5)
    target = Target(workspace.work / "agent.json", workspace.work)
    captured = binding.Binding(
        parent,
        child,
        SID,
        workspace.work,
        Path(workspace.environment["CLAUDE_CONFIG_DIR"]),
        target,
        False,
        parent.created_at,
        "linux::fake",
        getattr(request, "param", None),
    )
    monkeypatch.setattr(binding, "capture", lambda timeout: captured)
    monkeypatch.setattr(supervisor, "supported_platform", lambda: True)
    adapter = Adapter()
    protocol, stream = initialized()
    server = channel_server.Ingress(protocol)
    accept = server.get_request

    def get_request():
        connection, address = accept()
        return Socket(fileno=connection.detach()), address

    monkeypatch.setattr(server, "get_request", get_request)
    server.path = f"/claude-channel/v1/{child.pid}/{child.created_at.hex()}/" + "1" * 32
    server.url = f"http://127.0.0.1:{server.server_port}{server.path}"
    # This fixture publishes real files; it does not test a two-second IO limit.
    # Use the existing public operation budget, retaining dedicated timeout cases.
    from git_harness.defaults import DEFAULTS
    from git_harness.validation import duration

    native = binding.publish(
        captured, server.url, adapter, {"claude": adapter}, duration(DEFAULTS.timeout)
    )
    server.binding, server.native = captured, native
    state = metadata.Observation(
        parent.pid,
        parent.created_at,
        "linux::fake",
        "fake-pin",
        workspace.work,
        SID,
        "idle",
        client_version=captured.client_version,
    )
    monkeypatch.setattr(metadata, "observe", lambda *args: state)
    parent_process = SimpleNamespace(
        create_time=lambda: parent.created_at,
        uids=lambda: SimpleNamespace(real=os.geteuid()),
        cwd=lambda: str(workspace.work),
        environ=lambda: workspace.environment,
        cmdline=lambda: ["claude", binding.DEVELOPMENT_FLAG, "server:git-harness"],
    )
    child_process = SimpleNamespace(
        create_time=lambda: child.created_at,
        ppid=lambda: parent.pid,
        uids=lambda: SimpleNamespace(real=os.geteuid()),
    )
    monkeypatch.setattr(
        channel, "_process", lambda pid: parent_process if pid == parent.pid else child_process
    )
    stopped = threading.Event()

    def serve():
        while not stopped.is_set():
            server.handle_request()

    thread = threading.Thread(target=serve)
    thread.start()
    try:
        yield SimpleNamespace(
            binding=captured,
            native=native,
            server=server,
            wire=protocol,
            stream=stream,
            state=state,
            adapter=adapter,
            parent=parent_process,
            clock=fake_clock,
        )
    finally:
        stopped.set()
        thread.join()
        server.server_close()
        assert not thread.is_alive()


def test_product_core_channel_delivery_preserves_payload_and_never_claims_admission(registered):
    r = registered
    payload = message_payload("/世界\nline", r.binding.target)
    before = r.stream.getvalue()
    result = deliver(r.binding.target, payload, {"claude": r.adapter}, 2)
    assert result.status is DeliveryStatus.UNCERTAIN and result.transport == "native"
    sent = r.stream.getvalue()[len(before) :].splitlines()
    assert len(sent) == 1 and json.loads(sent[0])["params"] == {"content": payload}
    state = r.adapter.probe(ProbeRequest(r.native, 2, registration_path=r.binding.target.path))
    assert state.status is Activity.IDLE and not state.safe_queue and not state.safe_terminal


@pytest.mark.parametrize("registered", ["observed-release"], indirect=True)
def test_start_hook_preserves_published_ingress_context_and_idle_probe(registered, monkeypatch):
    from git_harness.harnesses.claude import observation

    r = registered
    target = r.binding.target
    published = r.native
    assert json.loads(published.history_context)["client_version"] == "observed-release"
    monkeypatch.setattr(r.parent, "pid", r.binding.parent.pid, raising=False)
    monkeypatch.setattr(binding, "_process", lambda _: r.parent)
    monkeypatch.setattr(binding.os, "getppid", lambda: r.binding.parent.pid)
    # Ordinary Channels is outside the renderer's tmux pane: failed ingress
    # cannot certify exact terminal input through the shared fallback.
    monkeypatch.setattr(observation, "capture_visible", lambda *a: None)
    request = ProbeRequest(published, 2, registration_path=target.path)
    assert r.adapter.probe(request).status is Activity.IDLE
    binding.starting(SID, r.binding.cwd, 2)
    current = native_session(target, read_registration(target))
    assert current.owner == published.owner and current.endpoints == published.endpoints
    result = r.adapter.probe(replace(request, session=current))
    assert result.available is True and result.status is Activity.IDLE
    assert current.history_context == published.history_context


def test_product_partial_write_disables_channel_without_retry_or_fallback(registered):
    r = registered
    writes = []

    def partial(raw, timeout):
        writes.append(raw[:4])
        raise GitHarnessError("uncertain_owner", "synthetic deadline after partial write")

    r.wire.output = partial
    result = deliver(
        r.binding.target,
        "one",
        {"claude": r.adapter},
        2,
        fallback=SimpleNamespace(send=lambda *args: pytest.fail("no fallback")),
    )
    assert result.status is DeliveryStatus.UNCERTAIN and len(writes) == 1
    assert not r.wire.ready.is_set()


def test_busy_refused_by_common_core_before_write(registered, monkeypatch):
    r = registered
    monkeypatch.setattr(metadata, "observe", lambda *args: replace(r.state, status="busy"))
    before = r.stream.getvalue()
    result = deliver(r.binding.target, "one", {"claude": r.adapter}, 2)
    assert result.status is DeliveryStatus.DEFERRED and r.stream.getvalue() == before


@pytest.mark.parametrize("change", ["owner", "endpoint", "parent-birth", "sid"])
def test_stale_scope_cannot_write(registered, monkeypatch, change):
    r = registered
    before = r.stream.getvalue()
    if change == "owner":
        request = SendRequest(r.native, "one", 2, replace(r.native.owner, agent_id="other"))
    else:
        request = SendRequest(r.native, "one", 2, r.native.owner)
        if change == "endpoint":
            fresh = replace(r.native, endpoints={"url": r.server.url + "changed"})
            register(r.binding.target, fresh, r.adapter, 2)
        elif change == "parent-birth":
            r.parent.create_time = lambda: r.native.owner.process.created_at + 1
        else:

            def stale(*args):
                raise metadata.MetadataUnknown("fake SID changed")

            monkeypatch.setattr(metadata, "observe", stale)
    assert r.adapter.send(request).status is DeliveryStatus.UNAVAILABLE
    assert r.stream.getvalue() == before


@pytest.mark.parametrize(
    "change", ["missing-owner", "scope", "boot", "oversize", "reply", "selection"]
)
def test_invalid_channel_selection_or_request_never_reports_admission(
    registered, monkeypatch, change
):
    r = registered
    before = r.stream.getvalue()
    native = r.native
    if change == "missing-owner":
        native = replace(native, owner=None)
    elif change in {"scope", "boot"}:
        value = json.loads(native.owner.runtime_id[len(binding.PREFIX) :])
        value["sid" if change == "scope" else "boot"] = "changed"
        native = replace(
            native, owner=replace(native.owner, runtime_id=binding.PREFIX + json.dumps(value))
        )
    if change == "selection":
        assert (
            channel.probe(
                ProbeRequest(
                    native, 1, registration_path=r.binding.target.path.parent / "other.json"
                )
            )
            is None
        )
    else:
        if change == "reply":
            received, replies = [], []
            decode = channel._json

            def malformed_reply(operation, body, timeout):
                received.append((operation, body))
                return "not-a-protocol-status"

            def decoded(raw):
                value = decode(raw)
                if isinstance(value, dict) and set(value) == {"status"}:
                    replies.append(value["status"])
                return value

            monkeypatch.setattr(r.server, "dispatch", malformed_reply)
            monkeypatch.setattr(channel, "_json", decoded)
        result = channel.send(
            SendRequest(
                native, "x" * wire.LIMIT if change == "oversize" else "one", 1, native.owner
            )
        )
        assert result.status is (
            DeliveryStatus.UNCERTAIN if change == "reply" else DeliveryStatus.UNAVAILABLE
        )
        if change == "reply":
            assert received == [
                (
                    "send",
                    {
                        "owner": asdict(native.owner),
                        "session_id": SID,
                        "target": str(r.binding.target.path),
                        "message": "one",
                    },
                )
            ]
            assert replies == ["not-a-protocol-status"]
    assert r.stream.getvalue() == before


def test_owned_child_cannot_publish_before_helper_registers(workspace, monkeypatch):
    parent = ProcessIdentity(os.getpid(), psutil.Process().create_time())
    captured = binding.Binding(
        parent,
        ProcessIdentity(4321, 456.5),
        SID,
        workspace.work,
        Path(workspace.environment["CLAUDE_CONFIG_DIR"]),
        Target(workspace.work / "agent.json", workspace.work),
        True,
        parent.created_at,
        "linux::fake",
    )
    monkeypatch.setattr(binding, "capture", lambda timeout: captured)
    with pytest.raises(supervisor.OwnedUnknown, match="has not registered"):
        binding.publish(
            captured, "http://127.0.0.1:1234/unused", Adapter(), {"claude": Adapter()}, 1
        )
    assert not captured.target.path.exists()


def test_ingress_budget_expiry_after_connect_prevents_request(registered, monkeypatch):
    r = registered
    before = r.stream.getvalue()
    verified, received = [], []
    verify = channel.verify

    def expire_after_connected_verification(native, timeout):
        result = verify(native, timeout)
        verified.append(result)
        if len(verified) == 2:
            r.clock.advance(1)
        return result

    monkeypatch.setattr(channel, "verify", expire_after_connected_verification)
    monkeypatch.setattr(r.server, "dispatch", lambda *args: received.append(args))
    result = channel.send(SendRequest(r.native, "one", 1, r.native.owner))
    assert len(verified) == 2 and r.clock.elapsed == 1
    assert result.status is DeliveryStatus.UNAVAILABLE
    assert not received and r.stream.getvalue() == before


def test_superseded_receiver_and_different_live_scope_refuse_before_write(registered, monkeypatch):
    r = registered
    before = r.stream.getvalue()
    body = {
        "owner": asdict(r.native.owner),
        "session_id": SID,
        "target": str(r.binding.target.path),
        "message": "one",
    }
    register(
        r.binding.target,
        replace(r.native, endpoints={"url": r.server.url + "changed"}),
        r.adapter,
        1,
    )
    assert r.server.dispatch("send", body, 1) == "unavailable"
    different = replace(r.binding, sid="20000000-0000-4000-8000-000000000002")
    monkeypatch.setattr(binding, "capture", lambda timeout: different)
    with pytest.raises(supervisor.OwnedUnknown, match="another current owner"):
        binding.publish(different, r.server.url, r.adapter, {"claude": r.adapter}, 1)
    assert r.stream.getvalue() == before


def test_same_parent_endpoint_refresh_preserves_label_and_history_context(registered):
    r = registered
    refreshed = binding.publish(r.binding, r.server.url, r.adapter, {"claude": r.adapter}, 2)
    assert refreshed == r.native
    assert read_context.home(refreshed) == r.binding.home


def test_owned_endpoint_publication_keeps_original_receipt_and_safe_fallback(
    workspace, monkeypatch
):
    """Real Core/owned scope; native helper/metadata/presentation facts are fake."""
    parent = ProcessIdentity(os.getpid(), psutil.Process().create_time())
    helper = ProcessIdentity(5432, 300.5)
    child = ProcessIdentity(4321, 456.5)
    target = Target(workspace.work / "agent.json", workspace.work)
    home = Path(workspace.environment["CLAUDE_CONFIG_DIR"])
    captured = binding.Binding(
        parent, child, SID, workspace.work, home, target, True, parent.created_at, "linux::fake"
    )
    owner = RuntimeOwner(
        "", parent, supervisor.runtime_id(target, workspace.work, home, SID, helper, parent)
    )
    native = NativeSession("claude", SID, workspace.work, {"tmux_pane_id": "%99"}, owner=owner)
    native = replace(native, history_context=read_context.encode(native, home))
    adapter = Adapter()
    data = register(target, native, adapter, 2)
    original = native_session(target, data)
    receipt = supervisor.Receipt(target, SID, original.owner)
    monkeypatch.setattr(binding, "capture", lambda timeout: captured)
    helper_checks = []
    monkeypatch.setattr(managed, "_owned", lambda native, value: helper_checks.append(native.owner))
    monkeypatch.setattr(supervisor, "supported_platform", lambda: True)
    state = metadata.Observation(
        parent.pid, parent.created_at, "linux::fake", "fake-pin", workspace.work, SID, "idle"
    )
    monkeypatch.setattr(metadata, "observe", lambda *args: state)
    # Close an allocated loopback endpoint: connection refusal is before bytes.
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.close()
    url = (
        f"http://127.0.0.1:{port}/claude-channel/v1/{child.pid}/{child.created_at.hex()}/"
        + "1" * 32
    )
    refreshed = binding.publish(captured, url, adapter, {"claude": adapter}, 2)
    assert refreshed.owner == receipt.owner and original.owner == receipt.owner
    assert refreshed.history_context == original.history_context
    assert refreshed.endpoints == {**original.endpoints, "url": url}
    assert helper_checks == [receipt.owner]
    parent_process = SimpleNamespace(
        create_time=lambda: parent.created_at,
        uids=lambda: SimpleNamespace(real=os.geteuid()),
        cwd=lambda: str(workspace.work),
        environ=lambda: workspace.environment,
        cmdline=lambda: ["claude", binding.DEVELOPMENT_FLAG, "server:git-harness"],
    )
    child_process = SimpleNamespace(
        create_time=lambda: child.created_at,
        ppid=lambda: parent.pid,
        uids=lambda: SimpleNamespace(real=os.geteuid()),
    )
    monkeypatch.setattr(
        channel, "_process", lambda pid: parent_process if pid == parent.pid else child_process
    )
    from git_harness.harnesses.claude.composer import VisibleInput
    from git_harness.harnesses.claude.observation import NativeView

    monkeypatch.setattr(
        managed.observation,
        "capture_visible",
        lambda *args: NativeView(receipt.owner, state, VisibleInput("")),
    )
    fallback = []
    result = deliver(
        target,
        "one",
        {"claude": adapter},
        2,
        fallback=SimpleNamespace(
            send=lambda *args: (
                fallback.append(args),
                DeliveryResult(DeliveryStatus.ACCEPTED, "spy", "tmux"),
            )[1]
        ),
    )
    assert result.status is DeliveryStatus.ACCEPTED and len(fallback) == 1
    assert read_registration(target)["agent_id"] == receipt.owner.agent_id


def test_http_deadline_bounds_dripping_peer(monkeypatch):
    timers = []

    def timer(timeout, callback):
        assert timeout == 0.04
        result = threading.Timer(None, callback)
        timers.append(result)
        return result

    monkeypatch.setattr(channel, "threading", SimpleNamespace(Timer=timer))
    first, second = socket.socketpair()
    try:
        with channel.connection_deadline(first, 0.04):
            assert len(timers) == 1
            timers[0].function()
            assert first.recv(1) == b""
    finally:
        first.close()
        second.close()


def test_ingress_validation_refuses_before_write_and_dispatch_failure_is_uncertain(
    registered, monkeypatch
):
    r = registered
    before = r.stream.getvalue()
    body = {
        "owner": asdict(r.native.owner),
        "session_id": SID,
        "target": str(r.binding.target.path),
        "message": "one",
    }
    assert r.server.dispatch("send", {**body, "owner": {}}, 1) == "unavailable"
    assert r.server.dispatch("send", {**body, "message": "x" * wire.LIMIT}, 1) == "unavailable"
    assert r.stream.getvalue() == before

    def failure_after_possible_write(operation, body, timeout):
        r.wire.channel(body["message"], timeout)
        raise OSError("synthetic response failure after native write")

    monkeypatch.setattr(r.server, "dispatch", failure_after_possible_write)
    result = r.adapter.send(SendRequest(r.native, "one", 1, r.native.owner))
    assert result.status is DeliveryStatus.UNCERTAIN
    assert len(r.stream.getvalue()[len(before) :].splitlines()) == 1


def test_lost_response_after_request_bytes_is_bounded_and_uncertain(registered, monkeypatch):
    from git_harness.defaults import DEFAULTS
    from git_harness.validation import duration

    r = registered
    received, closed_at = [], []
    timeout = duration(DEFAULTS.timeout)

    def lose_response(handler):
        raw = handler.rfile.read(int(handler.headers["Content-Length"]))
        received.append((handler.path, json.loads(raw)))
        closed_at.append(time.monotonic())
        handler.close_connection = True
        handler.connection.shutdown(socket.SHUT_RDWR)

    # Observe actual request bytes, then lose the reply. Setup/owner checks get
    # the normal budget; the dedicated short-total-deadline tests stay separate.
    monkeypatch.setattr(channel_server.Handler, "do_POST", lose_response)
    result = r.adapter.send(SendRequest(r.native, "one", timeout, r.native.owner))
    assert len(received) == 1
    assert received[0][0] == r.server.path + "/send" and received[0][1]["message"] == "one"
    assert result.status is DeliveryStatus.UNCERTAIN


def test_child_waits_for_native_publication_then_closes_only_its_ingress(registered, monkeypatch):
    r = registered
    stopped = threading.Event()
    captures, finalizations = [], []
    publish = binding.publish

    def capture(timeout):
        captures.append(timeout)
        if len(captures) == 1:
            raise metadata.MetadataUnknown("fake native PID publication is not ready yet")
        return r.binding

    def committed(*args):
        result = publish(*args)
        stopped.set()  # Native MCP disconnect; no claim that parent exited.
        return result

    monkeypatch.setattr(binding, "capture", capture)
    monkeypatch.setattr(binding, "publish", committed)
    monkeypatch.setattr(supervisor, "finalize", lambda *args: finalizations.append(args))
    channel_server.serve(r.wire, stopped)
    assert len(captures) >= 3 and not finalizations
    current = native_session(r.binding.target, read_registration(r.binding.target))
    assert current.owner == r.native.owner and current.history_context == r.native.history_context
    assert current.endpoints["url"] != r.server.url


@pytest.mark.parametrize("release", ["new-observed-release", None])
def test_release_observation_is_not_parent_authority_or_context_rewrite(
    registered, monkeypatch, release
):
    r = registered
    earlier = replace(r.binding, client_version="earlier-observed-release")
    changed = replace(earlier, client_version=release)
    monkeypatch.setattr(binding, "capture", lambda timeout: changed)
    binding.revalidate(earlier, 2)
    refreshed = binding.publish(changed, r.server.url, r.adapter, {"claude": r.adapter}, 2)
    assert refreshed.owner == r.native.owner
    assert refreshed.history_context == r.native.history_context


@pytest.mark.parametrize("change", ["home", "cwd", "malformed"])
def test_release_refresh_does_not_accept_wrong_or_malformed_captured_origin(
    registered, monkeypatch, change
):
    r = registered
    original = binding.native_session
    before = r.binding.target.path.read_bytes()
    value = json.loads(r.native.history_context)
    if change == "malformed":
        value["version"] = True
    else:
        value["home" if change == "home" else "launch_directory"] = "/wrong-origin"

    def altered(*args, **kwargs):
        return replace(original(*args, **kwargs), history_context=json.dumps(value))

    monkeypatch.setattr(binding, "native_session", altered)
    changed = replace(r.binding, client_version="new-observed-release")
    monkeypatch.setattr(binding, "capture", lambda timeout: changed)
    with pytest.raises((GitHarnessError, supervisor.OwnedUnknown)):
        binding.publish(changed, r.server.url, r.adapter, {"claude": r.adapter}, 2)
    assert r.binding.target.path.read_bytes() == before


def test_initial_channel_publication_cannot_capture_later_identical_generation(
    workspace, fake_harness, monkeypatch
):
    import psutil

    from git_harness import session

    process = psutil.Process()
    captured = SimpleNamespace(
        target=Target(workspace.work / "receipt.json", workspace.work),
        cwd=workspace.work,
        home=Path(workspace.environment["HOME"]),
        sid=SID,
        owned=False,
        parent=ProcessIdentity(process.pid, process.create_time()),
        client_version="synthetic",
    )
    fake_harness.name = "claude"
    monkeypatch.setattr(binding, "revalidate", lambda *args: None)
    real = binding.register
    owners = []

    def interleave(target, native, adapter, timeout, **kwargs):
        result = real(target, native, adapter, timeout, **kwargs)
        data = result.descriptor if isinstance(result, session.RegistrationReceipt) else result
        original = session.registered_owner(target, data)[0]
        real(target, native, adapter, timeout, **{**kwargs, "retired_owner": original})
        owners.extend([original, session.registered_owner(target, data)[0]])
        assert session.read_registration(target) == data
        return result

    monkeypatch.setattr(binding, "register", interleave)
    with pytest.raises(supervisor.OwnedUnknown, match="publication readback differs"):
        binding.publish(
            captured, "http://127.0.0.1:1234/fixture", fake_harness, {"claude": fake_harness}, 2
        )
    assert owners[0].process == owners[1].process and owners[0].generation != owners[1].generation
