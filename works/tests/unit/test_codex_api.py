"""Actual private UDS with a literal pinned-protocol metadata fixture, no harness."""

import base64
import contextlib
import hashlib
import json
import os
import socket
import struct
import subprocess
import sys
import threading
from pathlib import Path
from types import SimpleNamespace

import psutil
import pytest

from git_harness.harnesses.codex import api
from git_harness.processes import ProcessIdentity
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
                "historyMode": "paginated",
                "turns": [],
                "model": "receiving-model",
                "modelProvider": "receiving-provider",
            }
            row.update(overrides)
            state.row = row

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
                                result = {"thread": row}
                            elif method == "thread/loaded/list":
                                result = {
                                    "data": [] if mode in {"unloaded", "incomplete"} else [SID],
                                    "nextCursor": "next" if mode == "incomplete" else None,
                                }
                                if mode == "invalid_loaded_rows":
                                    result["data"] = [False]
                                elif mode == "invalid_loaded_cursor":
                                    result["nextCursor"] = ""
                            elif method == "thread/queue/list":
                                result = {"data": [], "nextCursor": None}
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


@pytest.mark.parametrize(
    "changes,expected",
    [
        ({}, True),
        ({"historyMode": "paginated"}, False),
        ({"historyMode": None}, False),
        ({"turns": [{}]}, False),
        ({"turns": None}, False),
        ({"parentThreadId": SID}, False),
        ({"ephemeral": True}, False),
        ({"sessionId": "foreign"}, False),
        ({"status": {"type": "active"}}, False),
    ],
)
def test_complete_empty_native_read_never_infers_missing_or_paginated_history(
    server, workspace, changes, expected
):
    fields = {"path": None, "historyMode": "legacy", "turns": [], **changes}
    with server(**fields) as (path, backend, state):
        with client(path, backend, workspace) as native:
            assert native.empty(SID, workspace.work) is expected
        assert state.calls[-1]["params"] == {"threadId": SID, "includeTurns": True}
        assert not any(call["method"].startswith("turn/") for call in state.calls)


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
    "mode,daemon_release,thread_release",
    [
        ("wrong_version", "0.1.0", "future-release"),
        ("missing_agent", None, None),
        ("missing_agent", None, {}),
    ],
)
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


@pytest.mark.usefixtures("codex_import_provider")
@pytest.mark.parametrize(
    "change",
    [
        "rewrite",
        "foreign-root",
        "foreign-source",
        "birth",
        "no-positive",
        "other-error",
        "postexit",
    ],
)
def test_completion_poll_reobserves_actual_api_and_rollout_after_owned_replacement(
    server, workspace, monkeypatch, processes, change
):
    """Actual completion/Adapter/codec/UDS; Native argv/probe context is controlled."""
    import ast
    from dataclasses import asdict, replace
    from uuid import UUID

    from git_harness.defaults import DEFAULTS
    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.base import (
        Activity,
        ProbeResult,
        ReadHistoryRequest,
        WriteHistoryRequest,
    )
    from git_harness.harnesses.codex import read_context, runtime, storage
    from git_harness.history import (
        EventKind,
        HistoryConflict,
        MessageContent,
        PortableEvent,
        ProjectionBoundary,
        Provenance,
        Role,
        event_record,
    )
    from git_harness.session import RuntimeOwner, process_alive
    from git_harness.validation import duration
    from tests.native.codex import protocol

    monkeypatch.setattr(storage.uuid, "uuid4", lambda: UUID(SID))
    marker = protocol.MARKERS[0]
    timeout = duration(DEFAULTS.timeout)
    events = tuple(
        PortableEvent(
            "source-" + role.value,
            Provenance("fake", "source", index),
            EventKind.MESSAGE,
            MessageContent(text),
            role,
            "2026-11-27T00:00:00Z",
        )
        for index, (role, text) in enumerate(
            [(Role.USER, marker), (Role.ASSISTANT, protocol.REPLIES[marker])]
        )
    )
    native = storage.materialize(
        WriteHistoryRequest(
            workspace.work,
            workspace.environment,
            events,
            ProjectionBoundary(1, 2, events[-1].event_id),
            10,
        )
    ).session
    captured_only = native
    rollout = native.history_path
    original = rollout.read_bytes()
    tree = ast.parse((Path(__file__).parents[1] / "native/codex/controller.py").read_text())
    completed = next(
        n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "completed"
    )
    durable = next(
        n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "read_with_caller"
    )
    view_type = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "View")
    wait = next(n for n in view_type.body if isinstance(n, ast.FunctionDef) and n.name == "wait")
    regular = storage._regular_file
    mutations = []
    primary = (
        ValueError("controlled non-history read failure")
        if change == "other-error"
        else subprocess.TimeoutExpired("existing outer completion case", 900)
    )
    cause = RuntimeError("controlled outer/read cause")
    primary.__cause__ = cause

    @contextlib.contextmanager
    def rewritten(path):
        if Path(path) == rollout and change == "other-error":
            raise primary
        with regular(path) as stream:

            class Reader:
                def fileno(self):
                    return stream.fileno()

                def read(self, count):
                    data = stream.read(count)
                    if Path(path) == rollout and (not mutations or change == "no-positive"):
                        replacement = rollout.with_suffix(".pending")
                        replacement.write_bytes(original)
                        replacement.replace(rollout)
                        mutations.append("same-content-new-inode")
                    return data

            yield Reader() if Path(path) == rollout else stream

    monkeypatch.setattr(storage, "_regular_file", rewritten)
    with (
        server(path=str(rollout)) as (endpoint, backend, state),
        client(endpoint, backend, workspace, timeout=10) as peer,
    ):
        native = replace(
            native,
            history_path=None,
            owner=RuntimeOwner("owned", backend),
            endpoints={"socket": str(endpoint)},
        )
        captures = []
        if change == "foreign-root":
            state.row["sessionId"] = "01900000-0000-7000-8000-000000000002"
        if change == "foreign-source":
            state.row["path"] = str(workspace.root / "outside-native-home.jsonl")
        if change == "birth":
            native = replace(
                native,
                owner=RuntimeOwner("owned", replace(backend, created_at=backend.created_at + 1)),
            )

        @contextlib.contextmanager
        def connection(selected, budget, **kwargs):
            # Actual local peer/protocol; only Native executable qualification is modeled.
            if selected.owner.process != backend or process_alive(backend) is not True:
                raise api.APIError("controlled changed native process")
            assert selected.session_id == SID and read_context.home(selected) == Path(
                workspace.environment["CODEX_HOME"]
            )
            captures.append(selected)
            yield peer

        monkeypatch.setattr(runtime, "connection", connection)
        view = SimpleNamespace(
            native=native,
            path=None,
            name="owned",
            cwd=workspace.work,
            status=None,
            probe=lambda: ProbeResult(True, Activity.IDLE, "owned"),
        )
        pumps = []

        def pump():
            pumps.append(None)
            if len(pumps) == 3:
                # Model the existing OUTER900 expiry, not a new local wait budget.
                raise primary

        view.pump = pump
        scope = dict(
            storage=storage,
            ADAPTER=HARNESSES["codex"],
            ReadHistoryRequest=ReadHistoryRequest,
            HistoryConflict=HistoryConflict,
            remaining=lambda cap=timeout: cap,
            DEFAULT_TIMEOUT=timeout,
            EventKind=EventKind,
            Role=Role,
            REPLIES=protocol.REPLIES,
            Activity=Activity,
            runtime=runtime,
            Budget=runtime.Budget,
            asdict=asdict,
            report={},
            OUT=workspace.root,
            event_record=event_record,
            json=json,
            os=os,
            checkpoint=lambda *a, **k: None,
            provider_state=lambda: {"unknown": []},
        )
        exec(
            compile(
                ast.Module(body=[completed, wait, durable], type_ignores=[]),
                "<actual completion>",
                "exec",
            ),
            scope,
        )
        if change == "postexit":
            child = processes.spawn(
                [
                    sys.executable,
                    "-I",
                    "-c",
                    "import sys;print('READY',flush=True);sys.stdin.read(1)",
                ]
            )
            assert child.stdout.readline() == b"READY\n"
            ended = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
            child.communicate(b"x", timeout=timeout)
            assert child.returncode == 0 and process_alive(ended) is False
            historical = replace(captured_only, owner=RuntimeOwner("owned", ended))
            with pytest.raises(HistoryConflict, match="replaced while reading"):
                scope["read_with_caller"](historical, workspace.environment)
            assert captures == [] and view.path is None
        elif change == "rewrite":
            scope["wait"](view, lambda: scope["completed"](view, [marker]))
            assert len(pumps) == 2 and len(captures) == 3
            assert mutations == ["same-content-new-inode"]
            assert view.path == rollout and rollout.read_bytes() == original
            assert (workspace.root / "owned-selected-events.json").is_file()
        else:
            with pytest.raises(type(primary)) as caught:
                scope["wait"](view, lambda: scope["completed"](view, [marker]))
            assert caught.value is primary and caught.value.__cause__ is cause
            assert view.path is None
            assert not (workspace.root / "owned-selected-events.json").exists()
        methods = [row["method"] for row in state.calls]
        if change == "rewrite":
            assert methods.count("thread/read") == 3 and methods.count("thread/queue/list") == 1
        else:
            assert "thread/queue/list" not in methods
        assert "thread/queue/add" not in methods
