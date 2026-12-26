"""Explicit origins, bounded direct I/O, no retry and typed pinned API outcomes."""

import base64
import copy
import http.client
import json
import socket
import threading
import time
from contextlib import contextmanager, suppress
from dataclasses import replace
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from types import SimpleNamespace

import pytest

from git_harness.delivery import DeliveryStatus
from git_harness.harnesses.opencode import api
from git_harness.harnesses.opencode.api import APIError, Client, Endpoint
from git_harness.harnesses.opencode.history import VERSION
from git_harness.history import HistoryConflict
from tests.support.clock import FakeClock


def test_native_extra_envelope_fields_warn_but_missing_data_is_an_error(capsys):
    data = {"id": SID}
    assert api._data({"data": data, "futureField": "PRIVATE_NATIVE_VALUE"}) is data
    with pytest.raises(APIError, match="requires native field data"):
        api._data({"futureField": "PRIVATE_NATIVE_VALUE"})
    captured = capsys.readouterr()
    assert not captured.out and "warning:" not in captured.err
    assert "PRIVATE_NATIVE_VALUE" not in captured.err
    assert "requires native field data" in captured.err


def history_request():
    from git_harness.harnesses.base import ReadHistoryRequest
    from git_harness.processes import ProcessIdentity
    from git_harness.session import NativeSession, RuntimeOwner

    native = NativeSession(
        "opencode",
        SID,
        CWD,
        owner=RuntimeOwner("fixture-owner", ProcessIdentity(1111, 1.0)),
        runtime_context=json.dumps(
            {
                "version": 1,
                "target": "/fixture/agent.json",
                "session_id": SID,
                "launch_directory": str(CWD),
                "view": "/fixture/view.sock",
                "backend": {"pid": 1111, "created_at": 1.0},
                "url": "http://127.0.0.1:12345",
            }
        ),
    )
    return ReadHistoryRequest(native, 2)


@pytest.mark.parametrize("tested_platform", ["linux", "darwin"])
def test_bound_history_read_uses_real_export_prefix_and_propagates_conflict(
    monkeypatch, tested_platform
):
    from types import SimpleNamespace

    from git_harness.harnesses.opencode import adapter
    from git_harness.harnesses.opencode import read as operation

    request = history_request()
    with server() as (state, client):
        monkeypatch.setattr(operation, "native_client", lambda enrolled: (client, "backend-proof"))
        monkeypatch.setattr(operation, "process_alive", lambda backend: backend == "backend-proof")
        monkeypatch.setattr(adapter, "sys", SimpleNamespace(platform=tested_platform))
        first = adapter.Adapter().read_history(request)
        assert first.session == request.session and first.events and first.losses
        again = operation.read(replace(request, cursor=first.cursor))
        assert again.events == () and again.cursor == first.cursor
        changed = copy.deepcopy(PAYLOAD)
        changed["messages"][0]["text"] += " changed"
        state["overrides"][("GET", "/api/experimental/session/" + SID + "/export")] = (
            200,
            {"data": changed},
        )
        with pytest.raises(HistoryConflict, match="prefix changed"):
            operation.read(replace(request, cursor=first.cursor))
        assert all(method == "GET" for method, *_ in state["requests"])


def test_full_read_ignores_old_projection_and_explicit_legacy_prefix_stays_strict(monkeypatch):
    from git_harness.harnesses.base import ReadHistoryRequest
    from git_harness.harnesses.opencode import read as operation
    from git_harness.harnesses.opencode import read_context
    from git_harness.harnesses.opencode.history import decode
    from git_harness.history import ProjectionBoundary
    from git_harness.session import NativeSession

    with server() as (state, client):
        first = client.export(SID, CWD, 2)
        projection = ProjectionBoundary(1, len(first.events), first.events[-1].event_id)
        selected = {
            "version": 1,
            "mode": "managed",
            "service_file": "/fixture/service.json",
            "database": "/fixture/opencode.db",
        }
        context = read_context.encode(
            selected, CWD, imported_cursor=first.cursor, projection=projection
        )
        monkeypatch.setattr(
            operation.origin, "connect", lambda value, **options: (client, "verified-backend")
        )
        checks = []
        monkeypatch.setattr(
            operation.origin, "recheck", lambda value, backend, client: checks.append(value)
        )
        monkeypatch.setattr(
            operation, "process_alive", lambda backend: backend == "verified-backend"
        )
        request = ReadHistoryRequest(
            NativeSession("opencode", SID, Path("/different/caller"), history_context=context), 2
        )
        loaded = operation.read(request)
        assert loaded.projection is None and loaded.events == first.events
        assert (
            loaded.session.launch_directory == CWD
            and loaded.session.history_context == read_context.encode(selected, CWD)
        )
        changed = copy.deepcopy(PAYLOAD)
        appended = copy.deepcopy(changed["messages"][0])
        appended["id"] = "msg_appended"
        changed["messages"].append(appended)
        state["overrides"]["GET", "/api/experimental/session/" + SID + "/export"] = (
            200,
            {"data": changed},
        )
        delta = operation.read(replace(request, cursor=first.cursor))
        assert len(delta.events) == 1 and delta.projection is None
        assert operation.read(replace(request, cursor=delta.cursor)).events == ()
        assert len(checks) == 3
        # A matching newer cursor cannot excuse replacement of the imported prefix.
        changed["messages"][0]["text"] += " replaced"
        newer = decode(json.dumps(changed).encode(), SID, CWD, native_version=VERSION)
        with pytest.raises(HistoryConflict, match="prefix changed"):
            client.export(SID, CWD, 2, cursor=newer.cursor, imported_cursor=first.cursor)
        assert all(method == "GET" for method, *_ in state["requests"])


def test_v2_bound_read_returns_noncredential_context_without_changing_runtime_locator(monkeypatch):
    from git_harness.harnesses.opencode import read as operation
    from git_harness.harnesses.opencode import read_context

    request = history_request()
    selected = {
        "version": 1,
        "mode": "managed",
        "service_file": "/fixture/service.json",
        "database": "/fixture/opencode.db",
    }
    metadata = json.loads(request.session.runtime_context)
    metadata.update(version=2, origin=selected)
    captured = json.dumps(metadata)
    request = replace(request, session=replace(request.session, runtime_context=captured))
    with server() as (_, client):
        monkeypatch.setattr(
            operation, "native_client", lambda enrolled: (client, "verified-backend")
        )
        monkeypatch.setattr(
            operation, "process_alive", lambda backend: backend == "verified-backend"
        )
        monkeypatch.setattr(operation.origin, "recheck", lambda *args: None)
        result = operation.read(request)
        parsed = read_context.parse(result.session.history_context, SID)
        assert parsed.origin == selected and parsed.launch_directory == CWD
        assert result.session.runtime_context == captured and result.projection is None
        assert "password" not in result.session.history_context


@pytest.mark.parametrize("change", ["missing", "sid", "cwd", "harness"])
def test_history_read_unknown_context_never_borrows_endpoint_or_calls_api(monkeypatch, change):
    from git_harness.errors import GitHarnessError
    from git_harness.harnesses.opencode import read as operation

    request = history_request()
    native = request.session
    native = replace(
        native,
        **{
            "missing": {"runtime_context": None},
            "sid": {"session_id": "ses_other"},
            "cwd": {"launch_directory": Path("/elsewhere")},
            "harness": {"harness": "other"},
        }[change],
    )
    calls = []
    monkeypatch.setattr(operation, "native_client", lambda enrolled: calls.append(enrolled))
    with pytest.raises(GitHarnessError) as error:
        operation.read(replace(request, session=native))
    assert error.value.exit_code == 5 and not calls


@pytest.mark.parametrize("failure", ["http404", "backend-gone"])
def test_history_read_does_not_attest_missing_from_unverified_export(monkeypatch, failure):
    from git_harness.errors import GitHarnessError
    from git_harness.harnesses.opencode import read as operation

    with server() as (state, client):
        monkeypatch.setattr(operation, "native_client", lambda enrolled: (client, "backend-proof"))
        monkeypatch.setattr(operation, "process_alive", lambda backend: failure != "backend-gone")
        if failure == "http404":
            state["overrides"][("GET", "/api/experimental/session/" + SID + "/export")] = (
                404,
                {"error": "not found"},
            )
        with pytest.raises(GitHarnessError) as error:
            operation.read(history_request())
        assert error.value.exit_code == 5


CWD = Path("/fixture/work")
PAYLOAD = json.loads(
    (Path(__file__).parents[1] / "fixtures/opencode-2.0.23/rich-before.json").read_bytes()
)
SID = PAYLOAD["info"]["id"]


@contextmanager
def server(*, accept_imports=False):
    state = {"requests": [], "overrides": {}, "info_count": 0, "sessions": {SID: PAYLOAD}}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            self.respond()

        def do_POST(self):
            self.respond()

        def respond(self):
            raw = self.rfile.read(int(self.headers.get("Content-Length", "0")))
            body = json.loads(raw) if raw else None
            state["requests"].append((self.command, self.path, body, dict(self.headers)))
            override = state["overrides"].get((self.command, self.path))
            if callable(override):
                override(self)
                return
            status = 200
            if override is not None:
                status, data = override
            elif self.path == "/api/info":
                state["info_count"] += 1
                data = {"version": VERSION, "pid": 5151}
            elif self.path == "/api/session/active":
                data = {"data": {SID: {"type": "running"}} if state.get("busy") else {}}
            elif self.path == "/api/experimental/session/import":
                imported = body["info"]["id"] if accept_imports else SID
                if accept_imports and imported in state["sessions"]:
                    status, data = 409, {}
                else:
                    if accept_imports:
                        state["sessions"][imported] = {
                            "info": copy.deepcopy(body["info"]),
                            "messages": copy.deepcopy(body["messages"]),
                        }
                    data = {"data": {"id": imported}}
            elif self.path.startswith("/api/experimental/session/") and self.path.endswith(
                "/export"
            ):
                value = state["sessions"].get(self.path.split("/")[-2])
                status, data = (200, {"data": copy.deepcopy(value)}) if value else (404, {})
            elif (
                self.path.startswith("/api/session/")
                and self.path.split("/")[-1] in state["sessions"]
            ):
                data = {"data": copy.deepcopy(state["sessions"][self.path.split("/")[-1]]["info"])}
            elif self.path == "/api/session/" + SID + "/prompt":
                data = {
                    "data": {
                        "id": "msg_admitted",
                        "sessionID": SID,
                        "type": "user",
                        "payload": {"text": body["text"]},
                        "delivery": "queue",
                        "time": {"created": 1700000000000},
                    }
                }
            else:
                status, data = 404, {"error": "not found"}
            raw = data if isinstance(data, bytes) else json.dumps(data).encode()
            self.send_response(status)
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            with suppress(OSError):
                self.wfile.write(raw)

    # Ordinary protocol cases await real I/O, with logical time under test control.
    # None keeps socket/Timer waits from introducing a wall-clock fixture expiry.
    clock = FakeClock()
    patch = pytest.MonkeyPatch()
    original_remaining = api._remaining

    def remaining(deadline):
        original_remaining(deadline)
        return None

    state["clock"] = clock
    instance = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    instance.daemon_threads = True
    thread = threading.Thread(target=instance.serve_forever, kwargs={"poll_interval": 0.01})
    thread.start()
    try:
        patch.setattr(api, "time", SimpleNamespace(monotonic=clock.monotonic))
        patch.setattr(api, "_remaining", remaining)
        endpoint = Endpoint("http://127.0.0.1:" + str(instance.server_port), password="local-dummy")
        yield state, Client(endpoint, 5151)
    finally:
        instance.shutdown()
        instance.server_close()
        thread.join()
        patch.undo()


@pytest.mark.parametrize(
    "url",
    [
        "https://127.0.0.1:99",
        "http://example.com:99",
        "http://localhost:99",
        "http://192.0.2.1:99",
        "http://[2001:db8::1]:99",
        "http://127.0.0.1",
        "http://127.0.0.1:0",
        "http://u:p@127.0.0.1:99",
        "http://127.0.0.1:99/a",
        "http://127.0.0.1:99/?query",
        "http://127.0.0.1:99/#frag",
        "http://127.0.0.1:99999",
        "http://127.0.0.1:99\n",
        None,
    ],
)
def test_endpoint_rejects_nonliteral_ambiguous_or_nonlocal_origins(url):
    with pytest.raises(APIError):
        Endpoint(url)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"username": "bad:user"},
        {"username": None},
        {"password": 1},
        {"password": "\0"},
        {"password": "\ud800"},
    ],
)
def test_credentials_are_explicit_and_not_printed(kwargs):
    with pytest.raises(APIError):
        Endpoint("http://127.0.0.1:99", **kwargs)
    assert "local-dummy" not in repr(Endpoint("http://[::1]:99", password="local-dummy"))


@pytest.mark.parametrize("pid", [True, 0, -1, "1"])
def test_peer_reference_requires_an_explicit_positive_pid(pid):
    with pytest.raises(APIError):
        Client(Endpoint("http://127.0.0.1:99"), pid)


@pytest.mark.parametrize("busy", [True, False])
def test_native_activity_is_independent_of_frontend_witness_and_checks_peer_twice(
    busy, monkeypatch
):
    with server() as (state, client):
        state["busy"] = busy
        monkeypatch.setenv("HTTP_PROXY", "http://192.0.2.1:9")
        assert client.busy(SID, CWD, 1) is busy
        assert state["info_count"] == 2
        expected = "Basic " + base64.b64encode(b"opencode:local-dummy").decode()
        assert all(row[3]["Authorization"] == expected for row in state["requests"])
        assert [row[0] for row in state["requests"]] == ["GET"] * 4


def test_export_uses_official_endpoint_and_stable_cursor():
    with server() as (state, client):
        initial = client.export(SID, CWD, 1)
        assert len(initial.events) == 10
        assert not client.export(SID, CWD, 1, cursor=initial.cursor).events
        assert any(
            row[1] == "/api/experimental/session/" + SID + "/export" for row in state["requests"]
        )
        assert all(row[0] == "GET" for row in state["requests"])


@pytest.mark.parametrize("field,value", [("pid", 5152), ("pid", True), ("pid", "5151")])
def test_peer_mismatch_prevents_queue_and_import(field, value):
    with server() as (state, client):
        info = {"version": VERSION, "pid": 5151, field: value}
        state["overrides"]["GET", "/api/info"] = (200, info)
        assert client.queue(SID, CWD, "hello", 1).status == DeliveryStatus.UNCERTAIN
        with pytest.raises(APIError):
            client.import_history(json.dumps(PAYLOAD).encode(), CWD, 1)
        assert all(row[0] == "GET" for row in state["requests"])


def test_matching_acknowledgement_is_admitted_once_with_queue_body():
    with server() as (state, client):
        assert client.queue(SID, CWD, "hello", 1).status == DeliveryStatus.ACCEPTED
        posts = [row for row in state["requests"] if row[0] == "POST"]
        assert len(posts) == 1 and posts[0][2] == {"text": "hello", "delivery": "queue"}
        assert state["info_count"] == 1


def test_queue_receipt_timestamp_is_optional_but_admission_identity_is_not(capsys):
    with server() as (state, client):
        path = "/api/session/" + SID + "/prompt"
        receipt = {
            "id": "msg_11111111111141118111111111111111",
            "sessionID": SID,
            "type": "user",
            "delivery": "queue",
            "payload": {"text": "hello"},
            "futureField": "PRIVATE_NATIVE_VALUE",
        }
        state["overrides"]["POST", path] = (200, {"data": receipt})
        assert client.queue(SID, CWD, "hello", 1).status == DeliveryStatus.ACCEPTED
        del receipt["sessionID"]
        assert client.queue(SID, CWD, "hello", 1).status == DeliveryStatus.UNCERTAIN
        assert sum(row[0] == "POST" for row in state["requests"]) == 2
    captured = capsys.readouterr()
    assert not captured.out and "warning:" not in captured.err
    assert captured.err == "error: OpenCode queue requires native field sessionID\n"
    assert "PRIVATE_NATIVE_VALUE" not in captured.err


@pytest.mark.parametrize(
    "reply", [b'{"data":{}}', b'{"data":null}', b'{"data":{},"data":{}}', b"{", b"\xff"]
)
def test_unverified_admission_is_uncertain_and_never_retried(reply):
    with server() as (state, client):
        state["overrides"]["POST", "/api/session/" + SID + "/prompt"] = (200, reply)
        assert client.queue(SID, CWD, "hello", 1).status == DeliveryStatus.UNCERTAIN
        assert sum(row[0] == "POST" for row in state["requests"]) == 1


@pytest.mark.parametrize("status", [301, 302, 307, 401, 404, 409, 500])
def test_http_refusal_never_redirects_or_retries(status):
    with server() as (state, client):
        state["overrides"]["POST", "/api/session/" + SID + "/prompt"] = (
            status,
            {"error": "PRIVATE_ERROR_SENTINEL"},
        )
        result = client.queue(SID, CWD, "hello", 1)
        assert result.status == DeliveryStatus.UNCERTAIN and "PRIVATE_" not in result.reason
        assert sum(row[0] == "POST" for row in state["requests"]) == 1


def test_official_import_has_explicit_location_and_exact_readback():
    with server() as (state, client):
        result = client.import_history(json.dumps(PAYLOAD).encode(), CWD, 1)
        assert len(result.events) == 10
        posts = [row for row in state["requests"] if row[0] == "POST"]
        assert len(posts) == 1 and posts[0][1] == "/api/experimental/session/import"
        assert posts[0][2]["location"] == {"directory": str(CWD)}
        assert posts[0][2]["messages"] == PAYLOAD["messages"]


def test_duplicate_import_conflict_is_not_retried_or_overwritten():
    with server() as (state, client):
        state["overrides"]["POST", "/api/experimental/session/import"] = (409, {})
        with pytest.raises(APIError) as found:
            client.import_history(json.dumps(PAYLOAD).encode(), CWD, 1)
        assert found.value.status == 409 and found.value.ambiguous
        assert sum(row[0] == "POST" for row in state["requests"]) == 1


def test_import_readback_mutation_is_ambiguous_without_cleanup_or_retry():
    with server() as (state, client):
        altered = copy.deepcopy(PAYLOAD)
        altered["messages"][0]["text"] = "changed"
        state["overrides"]["GET", "/api/experimental/session/" + SID + "/export"] = (
            200,
            {"data": altered},
        )
        with pytest.raises(APIError) as found:
            client.import_history(json.dumps(PAYLOAD).encode(), CWD, 1)
        assert found.value.ambiguous
        assert sum(row[0] == "POST" for row in state["requests"]) == 1


@pytest.mark.parametrize(
    "reply", [None, [], {SID: []}, {SID: {"type": "future"}}, {"invalid-id": {"type": "running"}}]
)
def test_malformed_activity_cannot_attest_idle(reply):
    with server() as (state, client):
        state["overrides"]["GET", "/api/session/active"] = (200, {"data": reply})
        with pytest.raises((APIError, HistoryConflict)):
            client.busy(SID, CWD, 1)


@pytest.mark.parametrize("timeout", [True, 0, -1, float("nan"), float("inf")])
def test_invalid_budget_never_connects(timeout):
    with server() as (state, client):
        with pytest.raises(APIError):
            client.busy(SID, CWD, timeout)
        assert not state["requests"]


def test_socket_disconnect_after_post_is_uncertain_without_retry():
    def disconnect(handler):
        handler.connection.shutdown(socket.SHUT_RDWR)
        handler.connection.close()

    with server() as (state, client):
        state["overrides"]["POST", "/api/session/" + SID + "/prompt"] = disconnect
        assert client.queue(SID, CWD, "hello", 1).status == DeliveryStatus.UNCERTAIN
        assert sum(row[0] == "POST" for row in state["requests"]) == 1


def test_total_deadline_stops_partial_headers_and_closes_owned_socket(monkeypatch):
    clock = FakeClock()
    first, second = socket.socketpair()
    timers = []

    class Timer:
        def __init__(self, interval, callback):
            assert interval == pytest.approx(0.15)
            self.callback = callback
            self.cancelled = self.joined = False
            timers.append(self)

        def start(self):
            pass

        def cancel(self):
            self.cancelled = True

        def join(self):
            self.joined = True

    class Connection:
        def __init__(self, host, port, *, timeout):
            assert timeout == pytest.approx(0.15)
            self.sock = first

        def connect(self):
            pass

        def request(self, method, path, **kwargs):
            assert method == "GET" and path == "/api/info"

        def getresponse(self):
            # Real partial-header I/O precedes the controlled total-deadline event.
            second.sendall(b"HTTP/1.0")
            assert first.recv(8) == b"HTTP/1.0"
            clock.advance(0.15)
            timers[0].callback()
            assert second.recv(1) == b""
            raise OSError("owned socket closed at controlled total deadline")

        def close(self):
            first.close()

    monkeypatch.setattr(api, "time", SimpleNamespace(monotonic=clock.monotonic))
    monkeypatch.setattr(api, "threading", SimpleNamespace(Timer=Timer))
    monkeypatch.setattr(
        api,
        "http",
        SimpleNamespace(
            client=SimpleNamespace(
                HTTPConnection=Connection, HTTPException=http.client.HTTPException
            )
        ),
    )
    try:
        with pytest.raises(APIError):
            Client(Endpoint("http://127.0.0.1:99"), 5151).busy(SID, CWD, 0.15)
        assert len(timers) == 1 and timers[0].cancelled and timers[0].joined
        assert first.fileno() == -1
    finally:
        first.close()
        second.close()


def test_size_bound_refuses_large_response(monkeypatch):
    with server() as (state, client):
        monkeypatch.setattr(api, "_MAX_RESPONSE", 10)
        with pytest.raises(APIError):
            client.busy(SID, CWD, 1)
        assert len(state["requests"]) == 1


@pytest.mark.parametrize("change", ["sid", "type", "delivery", "text", "id", "clock"])
def test_acknowledgement_fields_cannot_claim_acceptance(change):
    value = {
        "id": "msg_receipt",
        "sessionID": SID,
        "type": "user",
        "payload": {"text": "hello"},
        "delivery": "queue",
        "time": {"created": 1700000000000},
    }
    if change == "sid":
        value["sessionID"] = "ses_other"
    elif change == "type":
        value["type"] = "synthetic"
    elif change == "delivery":
        value["delivery"] = "steer"
    elif change == "text":
        value["payload"]["text"] = "changed"
    elif change == "id":
        value["id"] = "not-native"
    else:
        value["time"]["created"] = True
    with server() as (state, client):
        state["overrides"]["POST", "/api/session/" + SID + "/prompt"] = (200, {"data": value})
        assert client.queue(SID, CWD, "hello", 1).status == DeliveryStatus.UNCERTAIN
        assert sum(row[0] == "POST" for row in state["requests"]) == 1


def test_changed_peer_after_complete_queue_does_not_erase_success_and_next_read_refuses():
    def info(handler):
        state["info_count"] += 1
        raw = json.dumps(
            {"version": VERSION, "pid": 5151 if state["info_count"] == 1 else 5152}
        ).encode()
        handler.send_response(200)
        handler.send_header("Content-Length", str(len(raw)))
        handler.end_headers()
        handler.wfile.write(raw)

    with server() as (state, client):
        state["overrides"]["GET", "/api/info"] = info
        assert client.queue(SID, CWD, "hello", 1).status == DeliveryStatus.ACCEPTED
        assert sum(row[0] == "POST" for row in state["requests"]) == 1
        with pytest.raises(APIError, match="peer PID changed"):
            client.busy(SID, CWD, 1)


@pytest.mark.parametrize("change", ["json", "pending", "wrong-cwd"])
def test_invalid_import_never_contacts_server(change):
    payload = copy.deepcopy(PAYLOAD)
    cwd = CWD
    if change == "pending":
        payload["messages"][0] = {
            "id": "msg_pending",
            "type": "assistant",
            "time": {"created": 1},
            "content": [],
        }
    if change == "wrong-cwd":
        cwd = Path("/wrong")
    raw = b"{" if change == "json" else json.dumps(payload).encode()
    with server() as (state, client):
        with pytest.raises((APIError, HistoryConflict)):
            client.import_history(raw, cwd, 1)
        assert not state["requests"]


def test_wrong_import_acknowledgement_leaves_ambiguity():
    with server() as (state, client):
        state["overrides"]["POST", "/api/experimental/session/import"] = (
            200,
            {"data": {"id": "ses_other"}},
        )
        with pytest.raises(APIError) as found:
            client.import_history(json.dumps(PAYLOAD).encode(), CWD, 1)
        assert found.value.ambiguous and sum(row[0] == "POST" for row in state["requests"]) == 1


def test_mismatched_native_location_prevents_queue():
    with server() as (state, client):
        assert client.queue(SID, Path("/wrong"), "hello", 1).status == DeliveryStatus.UNCERTAIN
        assert all(row[0] == "GET" for row in state["requests"])


def test_size_bound_refuses_post_before_connect(monkeypatch):
    with server() as (state, client):
        monkeypatch.setattr(api, "_MAX_RESPONSE", 10)
        with pytest.raises(APIError) as found:
            client._request(
                "/api/experimental/session/import", time.monotonic() + 1, {"text": "too long"}
            )
        assert not found.value.ambiguous and not state["requests"]


def test_connection_refusal_is_unknown_and_never_launches_a_service(monkeypatch):
    import subprocess

    with socket.socket() as reservation:
        reservation.bind(("127.0.0.1", 0))
        port = reservation.getsockname()[1]

    def forbidden(*args, **kwargs):
        raise AssertionError("API protocol must never launch a subprocess")

    monkeypatch.setattr(subprocess, "Popen", forbidden)
    client = Client(Endpoint("http://127.0.0.1:" + str(port)), 5151)
    with pytest.raises(APIError):
        client.busy(SID, CWD, 0.2)
    assert client.queue(SID, CWD, "hello", 0.2).status == DeliveryStatus.UNCERTAIN


@pytest.mark.parametrize("release", ["2.0.24", "99.0.0", None])
def test_future_or_unknown_release_keeps_required_api_and_single_admission(release):
    with server() as (state, client):
        state["overrides"]["GET", "/api/info"] = (200, {"version": release, "pid": 5151})
        assert client.export(SID, CWD, 1).events
        assert client.queue(SID, CWD, "hello", 1).status == DeliveryStatus.ACCEPTED
        assert len([row for row in state["requests"] if row[0] == "POST"]) == 1


@pytest.mark.parametrize("interrupted", [False, True])
def test_interrupt_is_one_bodyless_post_with_resume_false_and_bare_boolean_ack(interrupted):
    with server() as (state, client):
        route = "/api/session/" + SID + "/interrupt?resume=false"
        state["overrides"][("POST", route)] = (200, {"interrupted": interrupted})
        assert client.interrupt(SID, CWD, 2) is interrupted
        posts = [row for row in state["requests"] if row[0] == "POST"]
        assert len(posts) == 1 and posts[0][1] == route and posts[0][2] is None
        assert state["requests"][0][1] == state["requests"][-1][1] == "/api/info"
        assert not any("/remove" in row[1] or "/abort" in row[1] for row in state["requests"])


@pytest.mark.parametrize(
    "ack", [{}, {"data": {"interrupted": True}}, {"interrupted": 1}, [], "PRIVATE_SYNTHETIC"]
)
def test_interrupt_unverified_ack_is_ambiguous_and_never_retried(ack):
    with server() as (state, client):
        route = "/api/session/" + SID + "/interrupt?resume=false"
        state["overrides"][("POST", route)] = (200, ack)
        with pytest.raises(APIError, match="acknowledgement") as found:
            client.interrupt(SID, CWD, 2)
        assert found.value.ambiguous
        assert sum(row[0] == "POST" for row in state["requests"]) == 1
        assert "PRIVATE_SYNTHETIC" not in str(found.value)


def test_interrupt_missing_session_or_wrong_peer_never_sends_mutation():
    for before in ["session", "peer"]:
        with server() as (state, client):
            if before == "session":
                state["overrides"][("GET", "/api/session/" + SID)] = (404, {})
            else:
                state["overrides"][("GET", "/api/info")] = (200, {"pid": 999999})
            with pytest.raises(APIError) as found:
                client.interrupt(SID, CWD, 2)
            assert not found.value.ambiguous
            assert all(row[0] == "GET" for row in state["requests"])


@pytest.mark.parametrize("mode", ["complete", "wrong-sid", "primary-error"])
def test_queue_http_cleanup_cannot_replace_valid_response_or_primary(monkeypatch, mode):
    original = api.http.client.HTTPConnection

    class CloseFailsAfterBody(original):
        completed_body = False
        mutation = False

        def request(self, method, *args, **kwargs):
            self.mutation = method == "POST"
            return super().request(method, *args, **kwargs)

        def getresponse(self):
            response = super().getresponse()
            read = response.read

            def complete(*args, **kwargs):
                value = read(*args, **kwargs)
                self.completed_body = True
                return value

            response.read = complete
            return response

        def close(self):
            super().close()
            if self.mutation and self.completed_body:
                raise OSError("controlled post-response close failure")

    monkeypatch.setattr(api.http.client, "HTTPConnection", CloseFailsAfterBody)
    with server() as (state, client):
        if mode == "wrong-sid":
            state["overrides"]["POST", "/api/session/" + SID + "/prompt"] = (
                200,
                {
                    "data": {
                        "id": "msg_known",
                        "sessionID": "ses_foreign",
                        "type": "user",
                        "delivery": "queue",
                        "payload": {"text": "hello"},
                    }
                },
            )
        if mode == "primary-error":
            primary = APIError("controlled validation error")
            parse = api._load

            def invalid(raw):
                value = parse(raw)
                if (
                    isinstance(value, dict)
                    and isinstance(value.get("data"), dict)
                    and value["data"].get("type") == "user"
                ):
                    raise primary
                return value

            monkeypatch.setattr(api, "_load", invalid)
            with pytest.raises(APIError) as caught:
                client._request(
                    "/api/session/" + SID + "/prompt",
                    api._deadline(1),
                    {"text": "hello", "delivery": "queue"},
                )
            assert caught.value is primary and primary.ambiguous
        else:
            result = client.queue(SID, CWD, "hello", 1)
            assert result.status is (
                DeliveryStatus.ACCEPTED if mode == "complete" else DeliveryStatus.UNCERTAIN
            )
        assert sum(row[0] == "POST" for row in state["requests"]) == 1
