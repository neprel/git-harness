"""Actual private UDS with a literal pinned-protocol metadata fixture, no harness."""

import base64
import contextlib
import hashlib
import json
import os
import socket
import struct
import threading
from pathlib import Path
from types import SimpleNamespace

import psutil
import pytest

from git_harness.harnesses.codex import api, launch, owned
from git_harness.history import HistoryConflict
from git_harness.processes import ProcessIdentity
from git_harness.runtime import Budget
from git_harness.session import Target
from tests.support.clock import FakeClock

pytestmark = pytest.mark.unit
SID = "01900000-0000-7000-8000-000000000001"


def exact(connection, count):
    result = bytearray()
    while len(result) < count:
        chunk = connection.recv(count - len(result))
        if not chunk:
            raise EOFError
        result.extend(chunk)
    return bytes(result)


def incoming(connection):
    first, second = exact(connection, 2)
    assert first & 128 and second & 128
    length = second & 127
    if length == 126:
        length = struct.unpack(">H", exact(connection, 2))[0]
    elif length == 127:
        length = struct.unpack(">Q", exact(connection, 8))[0]
    assert length < api.LIMIT
    mask, data = exact(connection, 4), exact(connection, length)
    return first & 15, bytes(value ^ mask[index % 4] for index, value in enumerate(data))


def frame(value, opcode=1, final=True):
    data = value if isinstance(value, bytes) else json.dumps(value).encode()
    length = len(data)
    header = (
        bytes([length])
        if length < 126
        else b"\x7e" + struct.pack(">H", length)
        if length < 65536
        else b"\x7f" + struct.pack(">Q", length)
    )
    return bytes([opcode | (128 if final else 0)]) + header + data


@pytest.fixture
def server(workspace, monkeypatch):
    # Both Linux and macOS exercise actual kernel peer credentials here.
    clock = FakeClock()
    monkeypatch.setattr(api, "time", SimpleNamespace(monotonic=clock.monotonic))
    original_remaining = api.Client._remaining

    def remaining(client):
        original_remaining(client)
        return None

    # Preserve logical-budget checks; actual protocol I/O has no fixture expiry.
    monkeypatch.setattr(api.Client, "_remaining", remaining)
    process = psutil.Process()
    backend = ProcessIdentity(process.pid, process.create_time())

    @contextlib.contextmanager
    def create(mode="normal", **overrides):
        # A short pathname avoids the native AF_UNIX pathname limit on macOS.
        import tempfile

        with tempfile.TemporaryDirectory(prefix="gh-codex-rpc-", dir="/tmp") as directory:
            path = Path(directory) / "rpc.sock"
            listener = socket.socket(socket.AF_UNIX)
            listener.bind(str(path))
            listener.listen()
            if mode == "preflight":
                listener.settimeout(2)
            state = SimpleNamespace(calls=[], errors=[], closed=False)
            row = {
                "id": SID,
                "sessionId": SID,
                "cliVersion": "0.165.0",
                "cwd": str(workspace.work),
                "status": {"type": "idle"},
                "path": str(Path(workspace.environment["CODEX_HOME"]) / "sessions/rollout.jsonl"),
                "parentThreadId": None,
                "ephemeral": False,
                "canAcceptDirectInput": True,
                "historyMode": "paginated", "turns": [],
                "model": "receiving-model", "modelProvider": "receiving-provider",
            }
            row.update({key: value for key, value in overrides.items() if key != "on_read"})

            def run():
                try:
                    if mode == "preflight":
                        with listener.accept()[0] as connection:
                            assert connection.recv(1) == b""
                    with listener.accept()[0] as connection:
                        header = bytearray()
                        while not header.endswith(b"\r\n\r\n"):
                            header.extend(exact(connection, 1))
                        assert header.startswith(b"GET /rpc HTTP/1.1\r\n")
                        key = next(
                            line.split(": ", 1)[1]
                            for line in header.decode().split("\r\n")
                            if line.startswith("Sec-WebSocket-Key:")
                        )
                        accept = base64.b64encode(
                            hashlib.sha1(
                                (key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()
                            ).digest()
                        ).decode()
                        if mode == "bad_handshake":
                            accept = "wrong"
                        handshake = (
                            "HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\n"
                            "Connection: keep-alive,Upgrade\r\nSec-WebSocket-Accept: "
                            + accept
                            + "\r\n\r\n"
                        ).encode()
                        if mode == "handshake_status":
                            handshake = handshake.replace(b"101", b"200", 1)
                        elif mode == "handshake_duplicate":
                            handshake = handshake.replace(
                                b"\r\n\r\n", b"\r\nUpgrade: websocket\r\n\r\n"
                            )
                        elif mode == "handshake_oversized":
                            handshake = b"HTTP/1.1 101 " + b"x" * 16384 + b"\r\n\r\n"
                        elif mode == "handshake_nonascii":
                            handshake = b"\xff" + handshake[1:]
                        connection.sendall(handshake)
                        while True:
                            opcode, data = incoming(connection)
                            if opcode == 10:
                                assert data == b"ping"
                                continue
                            request = json.loads(data)
                            state.calls.append(request)
                            method = request["method"]
                            if method == "initialized":
                                continue
                            if method == "initialize":
                                result = {
                                    "userAgent": "codex-tui/"
                                    + ("0.1.0" if mode == "wrong_version" else "0.165.0")
                                    + " (fixture)",
                                    "codexHome": workspace.environment["CODEX_HOME"],
                                }
                                if mode == "wrong_home":
                                    result["codexHome"] = "/tmp/unrequested"
                                elif mode == "missing_home":
                                    result.pop("codexHome")
                                elif mode == "missing_agent":
                                    result.pop("userAgent")
                            elif method == "config/read":
                                result = overrides.get(
                                    "configuration", {"config": {"model_provider": "configured"}}
                                )
                            elif method == "thread/read":
                                if mode == "read_drop":
                                    return
                                if overrides.get("on_read") is not None:
                                    overrides["on_read"](request, row)
                                result = {"thread": overrides.get("read_thread", row)}
                            elif method == "thread/start":
                                assert request["params"] == {"cwd": str(workspace.work)}
                                if mode == "start_drop":
                                    return
                                result = overrides.get("creation", {
                                    "thread": {"turns": [], **row},
                                    "cwd": str(workspace.work),
                                    "model": "receiving-model",
                                    "modelProvider": "receiving-provider",
                                })
                            elif method == "thread/loaded/list":
                                result = {
                                    "data": [] if mode in {"unloaded", "incomplete"} else [SID],
                                    "nextCursor": "next" if mode == "incomplete" else None,
                                }
                                if mode == "invalid_loaded_rows":
                                    result["data"] = [False]
                                elif mode == "invalid_loaded_cursor":
                                    result["nextCursor"] = ""
                            elif method == "thread/queue/add":
                                params = request["params"]
                                assert set(params) == {"threadId", "input", "clientUserMessageId"}
                                assert params["threadId"] == SID
                                assert len(params["input"]) == 1
                                assert set(params["input"][0]) == {"type", "text", "text_elements"}
                                assert params["input"][0]["type"] == "text"
                                assert params["input"][0]["text_elements"] == []
                                if mode == "queue_drop":
                                    return
                                if mode == "queue_timeout":
                                    clock.advance(2)
                                receipt = {
                                    "id": "queued-native-1",
                                    "input": params["input"],
                                    "clientUserMessageId": params["clientUserMessageId"],
                                }
                                if mode == "queue_wrong_client":
                                    receipt["clientUserMessageId"] = "other-client-message"
                                if mode == "queue_wrong_input":
                                    receipt["input"] = [{"type": "text", "text": "different"}]
                                if mode == "queue_missing_id":
                                    del receipt["id"]
                                result = {"queuedSubmission": receipt}
                            else:
                                raise AssertionError("unexpected RPC method")
                            response = {"id": request["id"], "result": result}
                            if mode == "start_wrong_id" and method == "thread/start":
                                response["id"] += 1
                            if (mode == "start_error" and method == "thread/start") or (
                                mode == "read_error" and method == "thread/read"
                            ):
                                response = {"id": request["id"], "error": {"code": -1}}
                            if mode == "read_wrong_id" and method == "thread/read":
                                response["id"] += 1
                            if mode == "wrong_id":
                                response["id"] += 1
                            if mode == "boolean_id":
                                response["id"] = True
                            if mode == "rpc_error":
                                response = {"id": request["id"], "error": {"code": -1}}
                            if mode == "bad_json":
                                connection.sendall(frame(b'{"id":1,"id":1}'))
                                continue
                            if mode == "oversized":
                                connection.sendall(b"\x81\x7f" + struct.pack(">Q", api.LIMIT + 1))
                                continue
                            if mode == "timeout":
                                clock.advance(2)
                                connection.sendall(frame(response))
                                continue
                            frames = {
                                "reserved_frame": b"\xc1\x00",
                                "continuation_first": b"\x80\x00",
                                "fragmented_control": frame(b"ping", 9, final=False),
                                "oversized_control": frame(b"x" * 126, 9),
                                "close_frame": frame(b"", 8),
                                "array_response": frame(b"[]"),
                                "frame_flood": frame(b"", 10) * 256,
                                "notice_flood": frame({"method": "fixture/notice"}) * 256,
                            }
                            if mode in frames:
                                connection.sendall(frames[mode])
                                continue
                            if mode == "pong":
                                connection.sendall(frame(b"", 10))
                            if mode == "fragmented":
                                raw = json.dumps(response).encode()
                                connection.sendall(frame({"method": "fixture/notice"}))
                                connection.sendall(
                                    frame(raw[:8], final=False)
                                    + frame(b"ping", 9)
                                    + frame(raw[8:], 0)
                                )
                            else:
                                connection.sendall(frame(response))
                except (EOFError, BrokenPipeError, ConnectionResetError):
                    state.closed = True
                except Exception as error:
                    state.errors.append(error)
                finally:
                    listener.close()

            thread = threading.Thread(target=run)
            thread.start()
            try:
                yield path, backend, state
            finally:
                thread.join()
                listener.close()
                assert not thread.is_alive() and not state.errors, state.errors

    return create


def client(path, backend, workspace, timeout=1):
    return api.Client(path, backend, Path(workspace.environment["CODEX_HOME"]), timeout)


def test_explicit_fresh_creation_uses_receiving_configuration_without_overrides(server, workspace):
    with server() as (path, backend, state):
        with client(path, backend, workspace) as native:
            assert native.start(workspace.work).session_id == SID
        assert state.calls[-2] == {
            "id": 2, "method": "thread/start", "params": {"cwd": str(workspace.work)}
        }
        assert state.calls[-1]["params"] == {"threadId": SID, "includeTurns": True}
        assert [call["method"] for call in state.calls] == [
            "initialize", "initialized", "thread/start", "thread/read"
        ]


@pytest.mark.parametrize("changes,expected", [
    ({}, True), ({"historyMode": "paginated"}, False), ({"historyMode": None}, False),
    ({"turns": [{}]}, False), ({"turns": None}, False),
    ({"parentThreadId": SID}, False), ({"ephemeral": True}, False),
    ({"sessionId": "foreign"}, False), ({"status": {"type": "active"}}, False),
])
def test_complete_empty_native_read_never_infers_missing_or_paginated_history(
    server, workspace, changes, expected
):
    fields = {"path": None, "historyMode": "legacy", "turns": [], **changes}
    with server(**fields) as (path, backend, state):
        with client(path, backend, workspace) as native:
            assert native.empty(SID, workspace.work) is expected
        assert state.calls[-1]["params"] == {"threadId": SID, "includeTurns": True}
        assert not any(call["method"].startswith("turn/") for call in state.calls)


@pytest.mark.parametrize("changes", [
    {"id": "invented"}, {"cwd": "/tmp/other"}, {"sessionId": "foreign"},
    {"parentThreadId": SID}, {"ephemeral": True}, {"canAcceptDirectInput": False},
    {"turns": [{}]}, {"status": {"type": "active"}},
])
def test_fresh_creation_refuses_unverified_root_without_retry(server, workspace, changes):
    with server(**changes) as (path, backend, state):
        with client(path, backend, workspace) as native, pytest.raises(api.APIError):
            native.start(workspace.work)
        assert sum(call["method"] == "thread/start" for call in state.calls) == 1


@pytest.mark.parametrize("mode,creation", [
    ("start_drop", None), ("normal", {}),
    ("normal", {"thread": []}),
    ("start_wrong_id", None), ("start_error", None),
])
def test_unknown_creation_never_retries_or_starts_turn(server, workspace, mode, creation):
    with server(mode, creation=creation) as (path, backend, state):
        with client(path, backend, workspace) as native, pytest.raises(api.APIError):
            native.start(workspace.work)
        assert [call["method"] for call in state.calls] == [
            "initialize", "initialized", "thread/start"
        ]


@pytest.mark.parametrize("fresh", [False, True])
@pytest.mark.parametrize("reported_version", ["0.165.0", "0.180.1", None, "", 0])
def test_native_lifetime_joins_real_peer_without_backend_cleanup(
    server, workspace, monkeypatch, fresh, reported_version
):
    home = Path(workspace.environment["CODEX_HOME"])
    address = home / "app-server-control/app-server-control.sock"
    address.parent.mkdir(parents=True)
    target = Target(workspace.work / "chosen.json", workspace.work)
    calls = []
    environment = {**workspace.environment, "FIXTURE_API_KEY": "fixture", "CODEX_CUSTOM": "kept"}
    monkeypatch.setattr(psutil.Process, "environ", lambda process: dict(environment))

    def verify(identity, endpoint, cwd, actual_home, budget, *, selected):
        assert identity.pid == os.getpid()
        assert (endpoint, cwd, actual_home, selected) == (
            address, workspace.work, home, target.path
        )
        calls.append("verify")

    monkeypatch.setattr(owned, "server", verify)

    def lifecycle(argv, **kwargs):
        assert argv == ("/chosen/codex", "app-server", "daemon", "start")
        assert kwargs["env"] == environment and kwargs["cwd"] == workspace.work
        calls.append("start")
        metadata = {"status": "alreadyRunning", "socketPath": str(address)}
        if reported_version is not None:
            metadata["appServerVersion"] = reported_version
        return SimpleNamespace(returncode=0, stdout=json.dumps(metadata).encode())

    monkeypatch.setattr(launch.subprocess, "run", lifecycle)
    monkeypatch.setattr(launch, "_stop", lambda *args: pytest.fail("shared backend stop"))
    monkeypatch.setattr(owned, "remove_endpoint", lambda *args: pytest.fail("socket removal"))
    with server("preflight") as (path, backend, state):
        monkeypatch.setattr(owned, "endpoint_identity", lambda endpoint: SimpleNamespace(
            physical=path
        ))
        address.symlink_to(path)
        with launch._native_backend(
            Path("/chosen/codex"), target, workspace.work, environment, Budget(10),
            endpoint=None if fresh else address,
        ) as (native, identity, selected_endpoint, selected_home):
            assert (identity, selected_endpoint, selected_home) == (backend, address, home)
            assert native.thread(SID, workspace.work).session_id == SID
        assert address.is_symlink()
    assert calls == (["start", "verify", "verify"] if fresh else ["verify", "verify"])


@pytest.mark.parametrize("result", [
    {"status": "restarted"}, {"status": "started", "socketPath": "/foreign"},
    {"status": "started", "socketPath": None}, {},
])
def test_daemon_unknown_result_does_not_retry_connect_or_stop(workspace, monkeypatch, result):
    calls = []
    def lifecycle(*args, **kwargs):
        calls.append("start")
        return SimpleNamespace(returncode=0, stdout=json.dumps(result).encode())
    monkeypatch.setattr(launch.subprocess, "run", lifecycle)
    monkeypatch.setattr(owned, "endpoint_identity", lambda *args: pytest.fail("unverified connect"))
    monkeypatch.setattr(launch, "_stop", lambda *args: pytest.fail("shared stop"))
    target = Target(workspace.work / "chosen.json", workspace.work)
    with pytest.raises(api.APIError), launch._native_backend(
        Path("/chosen/codex"), target, workspace.work, workspace.environment, Budget(10)
    ):
        pytest.fail("unknown startup accepted")
    assert calls == ["start"]


@pytest.mark.parametrize("change", [None, "key", "header", "unrelated-home", "bad-header"])
def test_warm_backend_provider_environment_is_preserved_or_refused_without_values(
    workspace, monkeypatch, capsys, change
):
    config = {"model_provider": "fixture", "model_providers": {"fixture": {
        "env_key": "FIXTURE_KEY", "env_http_headers": {"X-Fixture": "FIXTURE_HEADER"},
    }}}
    environment = {**workspace.environment, "FIXTURE_KEY": "private-key",
                   "FIXTURE_HEADER": "private-header"}
    actual = dict(environment)
    if change == "key":
        actual["FIXTURE_KEY"] = "other-private-key"
    elif change == "header":
        actual.pop("FIXTURE_HEADER")
    elif change == "unrelated-home":
        actual["HOME"] = "/foreign"
    elif change == "bad-header":
        config["model_providers"]["fixture"]["env_http_headers"]["X-Fixture"] = []
    monkeypatch.setattr(psutil.Process, "environ", lambda process: actual)
    backend = psutil.Process()
    identity = ProcessIdentity(backend.pid, backend.create_time())
    native = SimpleNamespace(configuration=lambda cwd: config)
    if change in {None, "unrelated-home"}:
        launch._provider_environment(native, identity, workspace.work, environment)
    else:
        with pytest.raises(api.APIError) as caught:
            launch._provider_environment(native, identity, workspace.work, environment)
        assert "private-" not in str(caught.value)
    captured = capsys.readouterr()
    assert captured.out == captured.err == ""


@pytest.mark.parametrize("mode", ["normal", "fragmented", "unloaded"])
def test_verified_read_uses_only_metadata_methods_and_closes(server, workspace, mode):
    with server(mode) as (path, backend, state):
        with client(path, backend, workspace) as native:
            result = native.thread(SID, workspace.work)
            assert result.session_id == SID and result.cwd == workspace.work
            assert result.status == "idle" and result.direct_input
            assert result.loaded is (mode != "unloaded")
        assert [item["method"] for item in state.calls] == [
            "initialize",
            "initialized",
            "thread/read",
            "thread/loaded/list",
        ]
        assert state.calls[2]["params"] == {"threadId": SID, "includeTurns": False}


@pytest.mark.parametrize(
    "mode,daemon_release", [("wrong_version", "0.1.0"), ("missing_agent", None)]
)
@pytest.mark.parametrize("thread_release", ["future-release", "old", None, {}])
def test_release_provenance_does_not_veto_verified_contracts(
    server, workspace, mode, daemon_release, thread_release
):
    with server(mode, cliVersion=thread_release) as (path, backend, state):
        with client(path, backend, workspace) as native:
            assert native.client_version == daemon_release
            row = native.thread(SID, workspace.work)
            assert row.client_version == (
                thread_release if isinstance(thread_release, str) else None
            )
            assert row.loaded and row.direct_input
        assert all(call["method"] != "thread/queue/add" for call in state.calls)


@pytest.mark.parametrize(
    "mode",
    [
        "bad_handshake",
        "wrong_home",
        "wrong_id",
        "boolean_id",
        "rpc_error",
        "bad_json",
        "oversized",
        "incomplete",
    ],
)
def test_unverified_native_responses_refuse(server, workspace, mode):
    with (
        server(mode) as (path, backend, _),
        pytest.raises(api.APIError),
        client(path, backend, workspace) as native,
    ):
        native.thread(SID, workspace.work)


@pytest.mark.parametrize(
    "changes",
    [
        {"id": "wrong"},
        {"sessionId": "wrong"},
        {"cwd": "/tmp/elsewhere"},
        {"status": None},
        {"status": {"type": "active", "activeFlags": [3]}},
        {"canAcceptDirectInput": "yes"},
        {"ephemeral": 0},
        {"parentThreadId": 3},
        {"path": "relative"},
    ],
)
def test_exact_thread_fields_are_checked_before_loaded_lookup(server, workspace, changes):
    with server(**changes) as (path, backend, state):
        with client(path, backend, workspace) as native, pytest.raises(api.APIError):
            native.thread(SID, workspace.work)
        assert "thread/loaded/list" not in [item["method"] for item in state.calls]


def test_native_duplicate_id_and_release_observations_can_be_absent(workspace, capsys):
    native = object.__new__(api.Client)
    row = {
        "id": SID,
        "cwd": str(workspace.work),
        "status": {"type": "idle"},
        "canAcceptDirectInput": True,
        "ephemeral": False,
        "parentThreadId": None,
        "futureField": "PRIVATE_NATIVE_VALUE",
    }
    native._request = lambda method, params: {"thread": row}
    native._loaded = lambda: ((SID,), None)
    native._current = lambda: None
    result = native.thread(SID, workspace.work)
    assert result.session_id == SID and result.client_version is None and result.path is None
    row["sessionId"] = "01900000-0000-7000-8000-000000000002"
    with pytest.raises(api.APIError, match="unverified"):
        native.thread(SID, workspace.work)
    del row["cwd"]
    with pytest.raises(api.APIError, match="requires native field cwd"):
        native.thread(SID, workspace.work)
    captured = capsys.readouterr()
    assert not captured.out and "warning:" not in captured.err
    assert captured.err == "error: Codex thread/read requires native field cwd\n"
    assert "PRIVATE_NATIVE_VALUE" not in captured.err


def test_extra_native_queue_receipt_field_warns_without_changing_admission(capsys):
    native = object.__new__(api.Client)
    native.sequence = 0
    native.thread = lambda *args: SimpleNamespace(
        loaded=True, direct_input=True, parent_id=None, ephemeral=False, status="idle"
    )
    native._current = lambda: None
    calls = []

    def request(method, params):
        calls.append(method)
        return {
            "queuedSubmission": {
                "id": "controlled-receipt",
                "input": params["input"],
                "clientUserMessageId": params["clientUserMessageId"],
                "futureReceiptField": "PRIVATE_NATIVE_VALUE",
            }
        }

    native._request = request
    assert native.queue(SID, Path.cwd(), "controlled input", "controlled-id") == api.QueueReceipt(
        "controlled-receipt", "controlled-id"
    )
    assert calls == ["thread/queue/add"]
    captured = capsys.readouterr()
    assert not captured.out and not captured.err
    assert "PRIVATE_NATIVE_VALUE" not in captured.err


def test_peer_identity_mismatch_refuses_before_native_rpc(server, workspace, monkeypatch):
    with server() as (path, backend, state):
        monkeypatch.setattr(
            api, "_peer", lambda connection: (backend.pid + 1, os.getuid(), os.getgid())
        )
        with pytest.raises(api.APIError):
            client(path, backend, workspace)
        assert not state.calls


def test_deadline_is_shared_with_handshake_and_response(server, workspace):
    with server("timeout") as (path, backend, _), pytest.raises((api.APIError, TimeoutError)):
        client(path, backend, workspace, 0.05)


def test_changed_daemon_after_read_is_not_verified(server, workspace, monkeypatch):
    observations = iter([True, True, False])
    monkeypatch.setattr(api, "process_alive", lambda backend: next(observations))
    with (
        server() as (path, backend, _),
        client(path, backend, workspace) as native,
        pytest.raises(api.APIError),
    ):
        native.thread(SID, workspace.work)


@pytest.mark.parametrize("timeout", [0, -1, float("inf"), float("nan"), "1"])
def test_invalid_time_budget_performs_no_socket_operation(workspace, monkeypatch, timeout):
    def unexpected(*args, **kwargs):
        raise AssertionError("invalid budget must not open a socket")

    monkeypatch.setattr(api.socket, "socket", unexpected)
    process = psutil.Process()
    with pytest.raises(api.APIError):
        client(
            workspace.work / "missing.sock",
            ProcessIdentity(process.pid, process.create_time()),
            workspace,
            timeout,
        )


@pytest.mark.parametrize("available", [False, None])
def test_ended_or_unknown_daemon_does_not_connect(workspace, monkeypatch, available):
    monkeypatch.setattr(api, "process_alive", lambda backend: available)
    process = psutil.Process()
    with pytest.raises(api.APIError):
        client(
            workspace.work / "missing.sock",
            ProcessIdentity(process.pid, process.create_time()),
            workspace,
        )


def test_peer_uid_mismatch_refuses_before_rpc(server, workspace, monkeypatch):
    with server() as (path, backend, state):
        monkeypatch.setattr(
            api, "_peer", lambda connection: (backend.pid, os.getuid() + 1, os.getgid())
        )
        with pytest.raises(api.APIError):
            client(path, backend, workspace)
        assert not state.calls


def test_missing_platform_peer_credentials_is_explicitly_unsupported(monkeypatch):
    monkeypatch.setattr(api.sys, "platform", "unsupported")
    monkeypatch.delattr(api.socket, "SO_PEERCRED", raising=False)
    with pytest.raises(api.APIError, match="unsupported"):
        api._peer(None)


@pytest.mark.parametrize("adapter", ["codex", "pi"])
def test_kernel_peer_identity_is_the_actual_python_server_child(processes, adapter):
    import select
    import sys
    import tempfile

    from git_harness.harnesses.pi import protocol

    peer = {"codex": api._peer, "pi": protocol.peer_identity}[adapter]
    program = (
        "import socket,sys;server=socket.socket(socket.AF_UNIX);"
        "server.bind(sys.argv[1]);server.listen(1);print('ready',flush=True);"
        "connection,_=server.accept();connection.recv(1);connection.close();server.close()"
    )
    with tempfile.TemporaryDirectory(prefix="gh-kernel-peer-", dir="/tmp") as directory:
        path = str(Path(directory) / "peer.sock")
        child = processes.spawn([sys.executable, "-I", "-B", "-c", program, path])
        assert select.select([child.stdout], [], [])[0]
        assert child.stdout.readline() == b"ready\n"
        with socket.socket(socket.AF_UNIX) as connection:
            connection.connect(path)
            actual = peer(connection)
            assert actual[:2] == (child.pid, os.getuid())
            assert actual[0] != os.getpid()
            connection.sendall(b".")
        assert child.wait() == 0


def test_active_thread_metadata_does_not_become_a_delivery_receipt(server, workspace):
    with (
        server(
            status={"type": "active", "activeFlags": ["waitingOnApproval"]},
            parentThreadId=SID,
            ephemeral=True,
        ) as (path, backend, _),
        client(path, backend, workspace) as native,
    ):
        row = native.thread(SID, workspace.work)
        assert row.status == "active" and row.active_flags == ("waitingOnApproval",)
        assert row.ephemeral and row.parent_id == SID
        assert not hasattr(row, "accepted")


@pytest.mark.parametrize("status", ["idle", "active"])
def test_queue_checks_exact_root_and_returns_echoed_admission_once(server, workspace, status):
    with server(status={"type": status}) as (path, backend, state):
        with client(path, backend, workspace) as native:
            result = native.queue(SID, workspace.work, "literal Ω\n世界", "client-message-1")
            assert result == api.QueueReceipt("queued-native-1", "client-message-1")
        methods = [r["method"] for r in state.calls]
        assert methods == [
            "initialize",
            "initialized",
            "thread/read",
            "thread/loaded/list",
            "thread/queue/add",
        ]
        assert state.calls[-1]["params"] == {
            "threadId": SID,
            "input": [{"type": "text", "text": "literal Ω\n世界", "text_elements": []}],
            "clientUserMessageId": "client-message-1",
        }


def test_completed_correlated_queue_response_survives_later_process_end(
    server, workspace, monkeypatch
):
    with server() as (path, backend, state):
        with client(path, backend, workspace) as native:
            request = native._request

            def received(method, params):
                result = request(method, params)
                if method == "thread/queue/add":
                    monkeypatch.setattr(api, "process_alive", lambda identity: False)
                return result

            monkeypatch.setattr(native, "_request", received)
            assert native.queue(SID, workspace.work, "one", "fixed-id") == api.QueueReceipt(
                "queued-native-1", "fixed-id"
            )
            with pytest.raises(api.APIError, match="daemon process is unverified"):
                native.thread(SID, workspace.work)
        assert sum(r["method"] == "thread/queue/add" for r in state.calls) == 1


@pytest.mark.parametrize(
    "mode", ["queue_wrong_client", "queue_wrong_input", "queue_missing_id", "queue_drop"]
)
def test_queue_uncertain_receipt_or_disconnect_never_retries(server, workspace, mode):
    with server(mode) as (path, backend, state):
        with (
            client(path, backend, workspace) as native,
            pytest.raises(api.AdmissionUncertain, match="do not retry"),
        ):
            native.queue(SID, workspace.work, "one message", "client-message-1")
        assert sum(r["method"] == "thread/queue/add" for r in state.calls) == 1


@pytest.mark.parametrize(
    "metadata",
    [
        {"status": {"type": "notLoaded"}},
        {"canAcceptDirectInput": False},
        {"ephemeral": True},
        {"parentThreadId": "01900000-0000-7000-8000-000000000002"},
    ],
)
def test_queue_refuses_unavailable_nondirect_or_subagent_before_admission(
    server, workspace, metadata
):
    with server(**metadata) as (path, backend, state):
        with client(path, backend, workspace) as native:
            with pytest.raises(api.APIError) as error:
                native.queue(SID, workspace.work, "one message", "client-message-1")
            assert not isinstance(error.value, api.AdmissionUncertain)
        assert not any(r["method"] == "thread/queue/add" for r in state.calls)


@pytest.mark.parametrize(
    "text,message_id", [("", "id"), ("   ", "id"), ("nul\x00", "id"), ("hello", "")]
)
def test_invalid_queue_input_is_definitely_before_admission(server, workspace, text, message_id):
    with server() as (path, backend, state):
        with client(path, backend, workspace) as native:
            with pytest.raises(api.APIError) as error:
                native.queue(SID, workspace.work, text, message_id)
            assert not isinstance(error.value, api.AdmissionUncertain)
        assert not any(r["method"] == "thread/queue/add" for r in state.calls)


def test_oversized_queue_is_rejected_before_native_metadata_or_admission(server, workspace):
    with server() as (path, backend, state):
        with (
            client(path, backend, workspace) as native,
            pytest.raises(api.APIError, match="oversized"),
        ):
            native.queue(SID, workspace.work, "x" * api.LIMIT, "client-message-1")
        assert not any(r["method"].startswith("thread/") for r in state.calls)


def test_complete_loaded_ids_without_starting_a_thread(server, workspace):
    with server() as (path, backend, state):
        with client(path, backend, workspace) as native:
            assert native.loaded() == (SID,)
        assert [r["method"] for r in state.calls] == [
            "initialize",
            "initialized",
            "thread/loaded/list",
        ]


def test_incomplete_loaded_page_is_not_a_startup_root_selection(server, workspace):
    with server("incomplete") as (path, backend, state):
        with (
            client(path, backend, workspace) as native,
            pytest.raises(api.APIError, match="incomplete"),
        ):
            native.loaded()
        assert not any(r["method"] == "thread/queue/add" for r in state.calls)


def test_queue_reply_timeout_is_uncertain_after_single_attempt(server, workspace):
    with server("queue_timeout") as (path, backend, state):
        with (
            client(path, backend, workspace, timeout=0.1) as native,
            pytest.raises(api.AdmissionUncertain),
        ):
            native.queue(SID, workspace.work, "one message", "client-message-1")
        assert sum(r["method"] == "thread/queue/add" for r in state.calls) == 1


@pytest.mark.parametrize(
    "config,expected",
    [
        ({"model_provider": "layered-provider"}, "layered-provider"),
        ({"model_provider": None}, "openai"),
        ({}, "openai"),
    ],
)
def test_native_effective_provider_query_has_cwd_and_no_thread_calls(
    server, workspace, config, expected
):
    with server(configuration={"config": config}) as (path, backend, state):
        with client(path, backend, workspace) as connection:
            assert connection.configured_provider(workspace.work) == expected
        assert [row["method"] for row in state.calls] == [
            "initialize",
            "initialized",
            "config/read",
        ]
        assert state.calls[-1]["params"] == {"cwd": str(workspace.work), "includeLayers": False}


@pytest.mark.parametrize(
    "configuration",
    [
        {},
        {"config": []},
        {"config": None},
        {"config": {"model_provider": ""}},
        {"config": {"model_provider": "bad\0provider"}},
        {"config": {"model_provider": 3}},
        {"config": {"model_provider": True}},
    ],
)
def test_native_effective_provider_refuses_unverified_shape(server, workspace, configuration):
    with server(configuration=configuration) as (path, backend, state):
        with client(path, backend, workspace) as connection, pytest.raises(api.APIError):
            connection.configured_provider(workspace.work)
        assert not any(row["method"].startswith("thread/") for row in state.calls)


@pytest.mark.parametrize(
    "mode",
    [
        "handshake_status",
        "handshake_duplicate",
        "handshake_oversized",
        "handshake_nonascii",
        "missing_home",
        "reserved_frame",
        "continuation_first",
        "fragmented_control",
        "oversized_control",
        "close_frame",
        "array_response",
        "frame_flood",
        "notice_flood",
        "invalid_loaded_rows",
        "invalid_loaded_cursor",
    ],
)
def test_invalid_or_unbounded_rpc_stream_closes_without_admission(server, workspace, mode):
    with server(mode) as (path, backend, state):
        with pytest.raises(api.APIError), client(path, backend, workspace) as native:
            native.thread(SID, workspace.work)
        assert not any(call["method"] == "thread/queue/add" for call in state.calls)
    assert state.closed


def test_native_pong_is_ignored_without_starting_or_mutating_a_thread(server, workspace):
    with server("pong") as (path, backend, state):
        with client(path, backend, workspace) as native:
            assert native.thread(SID, workspace.work).session_id == SID
        assert {call["method"] for call in state.calls} == {
            "initialize",
            "initialized",
            "thread/read",
            "thread/loaded/list",
        }


def test_large_unicode_message_preserves_exact_queue_echo_over_extended_frames(server, workspace):
    message = "Привет λ🙂\n" * 8000
    with server() as (path, backend, state):
        with client(path, backend, workspace) as native:
            receipt = native.queue(SID, workspace.work, message, "large-controlled-input")
        admitted = [call for call in state.calls if call["method"] == "thread/queue/add"]
        assert len(admitted) == 1
        assert admitted[0]["params"]["input"][0]["text"] == message
        assert receipt.client_message_id == "large-controlled-input"


def test_expired_shared_budget_prevents_another_metadata_request(server, workspace, monkeypatch):
    with server() as (path, backend, state), client(path, backend, workspace) as native:
        monkeypatch.setattr(api.time, "monotonic", lambda: native.deadline + 1)
        with pytest.raises(api.APIError, match="time budget"):
            native.thread(SID, workspace.work)
    assert [call["method"] for call in state.calls] == ["initialize", "initialized"]


@pytest.mark.parametrize("relative", ["socket", "home"])
def test_relative_rpc_origins_refuse_before_opening_a_socket(workspace, monkeypatch, relative):
    process = psutil.Process()
    backend = ProcessIdentity(process.pid, process.create_time())
    path = Path("relative.sock") if relative == "socket" else workspace.work / "rpc.sock"
    home = (
        Path("relative-home") if relative == "home" else Path(workspace.environment["CODEX_HOME"])
    )
    monkeypatch.setattr(api.socket, "socket", lambda *a: pytest.fail("relative origin connected"))
    with pytest.raises(api.APIError, match="identity is unsupported"):
        api.Client(path, backend, home, 1)


@pytest.mark.parametrize("mode", ["legacy", None, "future"])
def test_actual_nonpaginated_creation_never_changes_mode_or_retries(server, workspace, mode):
    with server(historyMode=mode) as (path, backend, state):
        with client(path, backend, workspace) as native, pytest.raises(api.APIError):
            native.start(workspace.work)
        assert [call["method"] for call in state.calls] == [
            "initialize", "initialized", "thread/start"
        ]


@pytest.mark.parametrize("change", [
    {"turns": None}, {"turns": [{}]}, {"historyMode": "legacy"},
    {"id": "foreign"}, {"sessionId": "foreign"}, {"cwd": "/foreign"},
    {"model": "other"}, {"modelProvider": "other"}, {"ephemeral": True},
    {"status": {"type": "active"}}, {"path": "relative"},
])
def test_created_root_requires_supported_complete_unchanged_read(server, workspace, change):
    complete = {"id": SID, "sessionId": SID, "cwd": str(workspace.work),
                "historyMode": "paginated", "parentThreadId": None, "ephemeral": False,
                "canAcceptDirectInput": True, "turns": [], "status": {"type": "idle"},
                "model": "receiving-model", "modelProvider": "receiving-provider", "path": None,
                **change}
    with server(read_thread=complete) as (path, backend, state):
        with client(path, backend, workspace) as native, pytest.raises(api.APIError):
            native.start(workspace.work)
        assert [call["method"] for call in state.calls].count("thread/start") == 1
        assert [call["method"] for call in state.calls].count("thread/read") == 1


@pytest.mark.parametrize("change", [
    None, "missing", "wrong-sid", "ordinal", "corrupt", "legacy",
    "event", "loss", "alias", "pending", "wrong-path", "valid-path",
])
def test_complete_read_native_persistence_precedes_exact_source_attach(
    server, workspace, change
):
    import sqlite3

    from git_harness.harnesses.base import ReadHistoryRequest
    from git_harness.harnesses.codex import storage
    from git_harness.session import NativeSession

    home = Path(workspace.environment["CODEX_HOME"])
    rollout = home / "sessions/2026/12/26" / ("rollout-2026-12-26T00-00-00-" + SID + ".jsonl")
    events = []

    def persist(request, row):
        assert request["params"] == {"threadId": SID, "includeTurns": True}
        events.append("complete-read")
        if change == "missing":
            return
        if change in {"wrong-path", "valid-path"}:
            row["path"] = str(rollout if change == "valid-path" else home / "different.jsonl")
        rollout.parent.mkdir(parents=True)
        metadata = {"type": "session_meta", "ordinal": 0,
                    "payload": {"id": SID, "cwd": str(workspace.work),
                                "history_mode": "paginated"}}
        if change == "wrong-sid":
            metadata["payload"]["id"] = "01900000-0000-7000-8000-000000000002"
        elif change == "ordinal":
            metadata["ordinal"] = 1
        elif change == "legacy":
            metadata.pop("ordinal")
            metadata["payload"]["history_mode"] = "legacy"
        raw = json.dumps(metadata) + "\n"
        if change in {"event", "loss"}:
            item = {"type": "item_completed", "thread_id": SID,
                    "item": {"type": "UserMessage", "content": [
                        {"type": "text", "text": "unexpected turn"}
                    ]}}
            raw += json.dumps({"type": "event_msg" if change == "event" else "unknown",
                               "ordinal": 1, "timestamp": "2026-12-26T00:00:00Z",
                               "payload": item}) + "\n"
        if change == "pending":
            raw += json.dumps({"type": "response_item", "ordinal": 1,
                               "payload": {"type": "function_call", "call_id": "pending",
                                           "name": "tool", "arguments": "{}"}}) + "\n"
        if change == "alias":
            actual = rollout.with_suffix(".private")
            actual.write_text(raw)
            rollout.symlink_to(actual)
        else:
            rollout.write_text("invalid\n" if change == "corrupt" else raw)
        with sqlite3.connect(home / "state_5.sqlite") as database:
            database.execute("CREATE TABLE threads(id TEXT,rollout_path TEXT,cwd TEXT)")
            database.execute("INSERT INTO threads VALUES(?,?,?)",
                             (SID, str(rollout), str(workspace.work)))
        events.append("native-persist")

    with server(on_read=persist, path=None) as (path, backend, state):
        with client(path, backend, workspace) as native:
            if change not in {None, "valid-path"}:
                with pytest.raises((api.APIError, HistoryConflict)):
                    launch._start_fresh(native, workspace.work, home, Budget(10))
            else:
                sid = launch._start_fresh(native, workspace.work, home, Budget(10))
                # An independent source consumer can reopen the exact root before any turn.
                reopened = storage.read(ReadHistoryRequest(
                    NativeSession("codex", sid, workspace.work), 1), workspace.environment)
                assert reopened.events == () and reopened.losses == ()
                assert reopened.cursor.record_count == 1
                assert reopened.session.history_path == rollout
                assert events == ["complete-read", "native-persist"]
        assert [call["method"] for call in state.calls] == [
            "initialize", "initialized", "thread/start", "thread/read"
        ]


@pytest.mark.parametrize("mode", ["read_drop", "read_error", "read_wrong_id"])
def test_fresh_persistence_response_unknown_never_retries_creation_or_read(server, workspace, mode):
    with server(mode) as (path, backend, state):
        with client(path, backend, workspace) as native, pytest.raises(api.APIError):
            native.start(workspace.work)
        assert [call["method"] for call in state.calls] == [
            "initialize", "initialized", "thread/start", "thread/read"
        ]


def test_fresh_observation_is_closed_active_only_and_cannot_change_primary(
    monkeypatch, capsys, server, workspace
):
    import io

    from git_harness import diagnostics

    private = {"historyMode": "PRIVATE_MODE", "path": "/PRIVATE_PATH",
               "turns": [{"PRIVATE": "BODY"}]}
    api._fresh_observation("start", private)
    captured = capsys.readouterr()
    assert captured.out == captured.err == ""
    output = io.StringIO()
    with monkeypatch.context() as patch:
        patch.setattr(api.sys, "stderr", diagnostics._Stream(output))
        api._fresh_observation("start", private)
        api._fresh_observation("read", {"historyMode": "paginated", "path": None, "turns": []})
    text = output.getvalue()
    assert "mode=unknown, path=absolute, turns=nonempty" in text
    assert "mode=paginated, path=null, turns=empty" in text
    assert "PRIVATE" not in text
    monkeypatch.setattr(api, "warn", lambda *args: (_ for _ in ()).throw(OSError("observer")))
    with server() as (path, backend, _), client(path, backend, workspace) as native:
        assert native.start(workspace.work).session_id == SID
    with (
        server(historyMode="legacy") as (path, backend, _),
        client(path, backend, workspace) as native,
        pytest.raises(api.APIError, match="configuration is unverified"),
    ):
        native.start(workspace.work)
