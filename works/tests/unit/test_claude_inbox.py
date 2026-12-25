"""Real local sockets exercise framing, once-only writes and no receipt dependency."""

import json
import socket
import threading
from dataclasses import replace
from types import SimpleNamespace

import pytest

from git_harness.delivery import DeliveryStatus, delivery_exit
from git_harness.harnesses.base import Activity, ProbeRequest, SendRequest
from git_harness.harnesses.claude import inbox, managed, metadata
from tests.unit.test_claude_managed import owned as owned_fixture

owned = owned_fixture

pytestmark = pytest.mark.unit


@pytest.fixture
def recipient(request, tmp_path, monkeypatch):
    owned = request.getfixturevalue("owned")
    # Keep Unix paths short independently of the per-test workspace layout.
    import tempfile
    from pathlib import Path

    with tempfile.TemporaryDirectory(prefix="gh-inbox-") as temporary:
        path = Path(temporary) / "native.sock"
        server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        server.bind(str(path))
        server.listen()
        server.settimeout(2)
        native = replace(owned.native, endpoints={"socket": str(path)})
        monkeypatch.setattr(inbox, "native_session", lambda *args: native)
        monkeypatch.setattr(inbox, "read_registration", lambda *args: owned.data)
        monkeypatch.setattr(inbox, "registered_owner", lambda *args: (owned.owner, True))
        yield SimpleNamespace(
            native=native,
            path=path,
            server=server,
            owned=owned,
            request=SendRequest(
                native, '{"from":"/sender/agent.json","message":"世界\\nline"}', 1, owned.owner
            ),
        )
        server.close()


def test_real_socket_one_exact_unicode_frame_without_response_or_ack(recipient):
    received = []

    def consume():
        with recipient.server.accept()[0] as peer:
            peer.settimeout(2)
            received.append(b"")
            while part := peer.recv(4096):
                received[0] += part
            # No application response at all.

    thread = threading.Thread(target=consume)
    thread.start()
    result = inbox.send(recipient.request)
    thread.join(timeout=3)
    assert not thread.is_alive()
    assert result.status == DeliveryStatus.ACCEPTED and delivery_exit(result.status) == 0
    assert received == [
        (
            json.dumps(
                {
                    "type": "user",
                    "message": {"role": "user", "content": recipient.request.message},
                },
                ensure_ascii=False,
                separators=(",", ":"),
            )
            + "\n"
        ).encode()
    ]
    assert "auth" not in json.loads(received[0]) and "from" not in json.loads(received[0])


@pytest.mark.parametrize("busy", [False, True])
def test_native_policy_gets_submission_without_terminal_permission(recipient, monkeypatch, busy):
    monkeypatch.setattr(
        metadata,
        "observe",
        lambda *args: replace(
            recipient.owned.state,
            status="busy" if busy else "idle",
        ),
    )
    probe = inbox.probe(ProbeRequest(recipient.native, 1))
    assert probe.available is True and probe.status == (Activity.BUSY if busy else Activity.IDLE)
    assert probe.safe_queue and not probe.safe_terminal
    assert not inbox.probe(ProbeRequest(recipient.native, 1, "draft")).safe_terminal


@pytest.mark.parametrize("change", ["owner", "sid", "birth", "target", "metadata"])
def test_foreign_or_unknown_current_association_never_connects(recipient, monkeypatch, change):
    if change == "owner":
        monkeypatch.setattr(inbox, "registered_owner", lambda *a: (None, None))
    elif change == "sid":
        monkeypatch.setattr(
            inbox, "native_session", lambda *a: replace(recipient.native, session_id="other")
        )
    elif change == "birth":
        monkeypatch.setattr(
            metadata, "observe", lambda *a: replace(recipient.owned.state, created_at=1)
        )
    elif change == "target":
        recipient.owned.env[managed.launch.REGISTRATION] = "/different/agent.json"
    else:

        def unknown(*args):
            raise metadata.MetadataUnknown("not current")

        monkeypatch.setattr(metadata, "observe", unknown)
    monkeypatch.setattr(inbox.socket, "socket", lambda *a: pytest.fail("connected"))
    assert inbox.send(recipient.request).status == DeliveryStatus.UNAVAILABLE


def test_connected_socket_replacement_refuses_before_any_write(recipient, monkeypatch):
    verify = inbox.verify
    calls = []

    def changing(*args):
        result = verify(*args)
        calls.append(result)
        if len(calls) == 2:
            return ((result[0][0], (0, 0)), *result[1:])
        return result

    monkeypatch.setattr(inbox, "verify", changing)
    assert inbox.send(recipient.request).status == DeliveryStatus.UNAVAILABLE
    with recipient.server.accept()[0] as peer:
        assert peer.recv(1) == b""
    assert len(calls) == 2


def test_partial_write_is_unknown_five_and_never_retried(recipient, monkeypatch):
    calls = []

    class Partial:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def settimeout(self, value):
            assert value > 0

        def connect(self, address):
            calls.append("connect")

        def sendall(self, frame):
            calls.append(frame)
            raise TimeoutError("some bytes may have reached Native")

    monkeypatch.setattr(inbox.socket, "socket", lambda *a: Partial())
    result = inbox.send(recipient.request)
    assert result.status == DeliveryStatus.UNCERTAIN and delivery_exit(result.status) == 5
    assert len(calls) == 2 and calls[0] == "connect"


def test_connect_refusal_is_known_unavailable_not_accepted(recipient):
    recipient.server.close()
    assert inbox.send(recipient.request).status == DeliveryStatus.UNAVAILABLE


@pytest.mark.parametrize("value", ["", "relative.sock", "/tmp/a\0b"])
def test_unknown_address_refuses_without_lookup(value):
    with pytest.raises(ValueError):
        inbox.endpoint(value)


def test_non_socket_and_symlink_refuse(tmp_path):
    regular = tmp_path / "file"
    regular.write_text("not an endpoint")
    alias = tmp_path / "alias"
    alias.symlink_to(regular)
    for value in [regular, alias]:
        with pytest.raises(ValueError):
            inbox.endpoint(str(value))


def test_missing_hook_socket_is_not_a_synthetic_ingress():
    assert inbox.hook_endpoint({}) == {}
    assert inbox.probe(ProbeRequest(SimpleNamespace(endpoints={}), 1)) is None


@pytest.mark.parametrize("message", ["", " ", "nul\0text", "x" * inbox.LIMIT])
def test_invalid_or_oversized_message_never_opens_socket(recipient, monkeypatch, message):
    monkeypatch.setattr(inbox.socket, "socket", lambda *a: pytest.fail("connected"))
    assert (
        inbox.send(replace(recipient.request, message=message)).status == DeliveryStatus.UNAVAILABLE
    )


def test_native_user_text_remains_literal_without_peer_envelope_heuristics():
    from git_harness.harnesses.claude.history import decode
    from tests.unit.test_claude_history import CWD, SID, raw, records

    rows = records()
    literal = 'Native peer text\n{"from":"/sender/agent.json","message":"世界"}\nNative suffix'
    rows[0]["message"]["content"] = literal
    before = decode(raw(rows), SID, CWD)
    assert before.events[0].content.text == literal
    assert not decode(raw(rows), SID, CWD, before.cursor).events
    rows[0]["message"]["content"] += " changed"
    from git_harness.history import HistoryConflict

    with pytest.raises(HistoryConflict, match="prefix"):
        decode(raw(rows), SID, CWD, before.cursor)
