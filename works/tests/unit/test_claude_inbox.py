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
        import os

        import psutil

        from git_harness.harnesses.claude import read_context
        from git_harness.processes import ProcessIdentity

        identity = ProcessIdentity(os.getpid(), psutil.Process().create_time())
        owned.owner = replace(owned.owner, process=identity)
        owned.state = replace(owned.state, pid=identity.pid, created_at=identity.created_at)
        native = replace(owned.native, owner=owned.owner, endpoints={"socket": str(path)})
        owned.data["claude"]["socket"] = str(path)
        monkeypatch.setattr(inbox, "read_registration", lambda *args: owned.data)
        monkeypatch.setattr(metadata, "observe", lambda *args: owned.state)
        monkeypatch.setattr(
            inbox,
            "_process",
            lambda pid: SimpleNamespace(
                create_time=lambda: identity.created_at,
                environ=lambda: owned.env,
            ),
        )
        assert read_context.home(native).is_dir()
        for name in ("native_session", "registered_owner"):
            monkeypatch.setattr(
                "git_harness.session." + name, lambda *args: pytest.fail("saved owner lookup")
            )
        yield SimpleNamespace(
            native=native,
            path=path,
            server=server,
            owned=owned,
            request=SendRequest(
                native,
                '{"from":"/sender/agent.json","message":"世界\\nline"}',
                1,
                owned.owner,
                owned.target.path,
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


@pytest.mark.parametrize("change", ["owner", "sid", "birth", "target", "agent", "metadata"])
def test_foreign_or_unknown_current_association_never_connects(recipient, monkeypatch, change):
    if change == "owner":
        monkeypatch.setattr(metadata, "observe", lambda *a: replace(recipient.owned.state, pid=-1))
    elif change == "sid":
        monkeypatch.setattr(
            metadata, "observe", lambda *a: replace(recipient.owned.state, session_id="other")
        )
    elif change == "birth":
        monkeypatch.setattr(
            metadata, "observe", lambda *a: replace(recipient.owned.state, created_at=1)
        )
    elif change == "agent":
        recipient.owned.data["agent_id"] = "other target"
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

    def changing(*args, **kwargs):
        result = verify(*args, **kwargs)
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

    import os

    monkeypatch.setattr(
        inbox, "peer_identity", lambda _: (recipient.native.owner.process.pid, os.geteuid())
    )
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


@pytest.fixture
def fresh_native(tmp_path, monkeypatch):
    import os
    import tempfile
    from pathlib import Path

    import psutil

    from git_harness.harnesses.base import DiscoverRequest
    from git_harness.harnesses.claude import read_context
    from git_harness.processes import ProcessIdentity
    from git_harness.session import NativeSession

    identity = ProcessIdentity(os.getpid(), psutil.Process().create_time())
    home = tmp_path.resolve()
    sid = "10000000-0000-4000-8000-000000000001"
    with tempfile.TemporaryDirectory(prefix="gh-discover-") as directory:
        path = Path(directory) / "inbox.sock"
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as server:
            server.bind(str(path))
            server.listen()
            native = NativeSession("claude", sid, home, {"socket": str(path)})
            context = read_context.encode(native, home, client_version="2.1.358")
            request = DiscoverRequest(home, {}, sid, native.endpoints, history_context=context)
            process = SimpleNamespace(
                create_time=lambda: identity.created_at,
                environ=lambda: {"CLAUDE_CONFIG_DIR": str(home)},
            )
            monkeypatch.setattr(inbox, "_process", lambda pid: process)
            monkeypatch.setattr(
                metadata,
                "observe",
                lambda *args: SimpleNamespace(
                    created_at=identity.created_at, client_version="2.1.358"
                ),
            )
            for name in ("registered_owner", "native_session", "read_registration"):
                if name == "read_registration":
                    monkeypatch.setattr(
                        inbox, name, lambda *a: pytest.fail("saved descriptor lookup")
                    )
                else:
                    monkeypatch.setattr(
                        "git_harness.session." + name,
                        lambda *a: pytest.fail("saved proof lookup"),
                        raising=False,
                    )
            yield SimpleNamespace(
                request=request,
                process=process,
                identity=identity,
                server=server,
                path=path,
            )


def test_discovery_uses_real_peer_and_native_metadata_without_owner_ledger(fresh_native):
    result = inbox.discover(fresh_native.request)
    assert result.session.owner.process == fresh_native.identity
    assert result.session.owner.agent_id == ""
    assert result.session.history_context == fresh_native.request.history_context
    assert result.session.runtime_context is None
    with fresh_native.server.accept()[0] as connection:
        assert connection.recv(1) == b""  # Discovery submits nothing, waits for no receipt.


@pytest.mark.parametrize("change", ["uid", "profile", "birth", "metadata", "socket"])
def test_native_discovery_refuses_unverified_current_association(fresh_native, monkeypatch, change):
    import os

    if change == "uid":
        monkeypatch.setattr(
            inbox, "peer_identity", lambda _: (fresh_native.identity.pid, os.geteuid() + 1)
        )
    elif change == "profile":
        fresh_native.process.environ = lambda: {"CLAUDE_CONFIG_DIR": "/other/profile"}
    elif change == "birth":
        monkeypatch.setattr(metadata, "observe", lambda *args: SimpleNamespace(created_at=1))
    elif change == "metadata":

        def unknown(*args):
            raise metadata.MetadataUnknown("selected SID cannot be observed")

        monkeypatch.setattr(metadata, "observe", unknown)
    else:
        original = inbox.endpoint
        calls = []

        def changed(value):
            result = original(value)
            calls.append(value)
            return result if len(calls) == 1 else (result[0], (-1, -1))

        monkeypatch.setattr(inbox, "endpoint", changed)
    with pytest.raises(inbox.ERRORS):
        inbox.discover(fresh_native.request)


@pytest.mark.parametrize("timeout", [0, -1])
def test_native_discovery_exhausted_budget_never_connects(fresh_native, monkeypatch, timeout):
    from git_harness.errors import GitHarnessError

    monkeypatch.setattr(inbox.socket, "socket", lambda *args: pytest.fail("connected"))
    with pytest.raises(GitHarnessError, match="time budget"):
        inbox.discover(replace(fresh_native.request, timeout=timeout))


@pytest.mark.parametrize("saved_origin", [True, False])
def test_current_discovery_probe_and_submission_ignore_unusable_legacy_authority(
    recipient,
    monkeypatch,
    saved_origin,
):
    from git_harness import history_origins, session

    target = recipient.owned.target
    target.path.parent.mkdir(parents=True, exist_ok=True)
    session.atomic_json(target.path, recipient.owned.data)
    with session.mutation_lock(target, 1):
        if saved_origin:
            history_origins.preserve(target, recipient.native)
    legacy = target.runtime_directory / "owners.json"
    legacy.parent.mkdir(mode=0o700, exist_ok=True)
    raw = json.dumps(
        {
            "version": 2,
            "target": str(target.path),
            "bindings": [],
            "current": {"entry": {"owner": {"invalid old proof": True}}},
            "launch": {"old boot": "unknown"},
        }
    ).encode()
    if not saved_origin:
        raw = b"unreadable legacy owner JSON; no Native action authority"
    legacy.write_bytes(raw)
    for name in ("registered_owner", "_proofs", "owner_from_entry"):
        monkeypatch.setattr(
            session, name, lambda *a: pytest.fail("old admission authority"), raising=False
        )
    received = []

    def consume():
        for _ in range(3):
            with recipient.server.accept()[0] as peer:
                peer.settimeout(2)
                raw = bytearray()
                while part := peer.recv(4096):
                    raw.extend(part)
                received.append(bytes(raw))

    thread = threading.Thread(target=consume)
    thread.start()
    adapter = managed.ManagedAdapter()
    try:
        from git_harness.delivery import deliver

        result = deliver(target, "literal current message", {"claude": adapter}, 1)
        assert result.status == DeliveryStatus.ACCEPTED
    finally:
        thread.join(timeout=3)
    assert not thread.is_alive()
    assert received[:2] == [b"", b""]
    assert json.loads(received[2]) == {
        "type": "user",
        "message": {"role": "user", "content": "literal current message"},
    }
    assert legacy.read_bytes() == raw


def test_native_metadata_address_binds_actual_child_without_hook_publication(
    recipient,
    monkeypatch,
):
    observed = replace(recipient.owned.state, messaging_socket=str(recipient.path))
    monkeypatch.setattr(metadata, "observe", lambda *a: observed)
    result = inbox.metadata_endpoint(recipient.native, observed, 1)
    assert result == {"socket": str(recipient.path.resolve())}
    with recipient.server.accept()[0] as peer:
        assert peer.recv(1) == b""  # No user turn, handshake or receipt.


def test_absent_native_messaging_field_never_inherits_old_endpoint_or_connects(
    recipient,
    monkeypatch,
):
    observed = replace(recipient.owned.state, messaging_socket=None)
    monkeypatch.setattr(inbox.socket, "socket", lambda *a: pytest.fail("missing field connected"))
    assert inbox.metadata_endpoint(recipient.native, observed, 1) == {}


@pytest.mark.parametrize("change", ["pid", "birth", "sid", "cwd", "peer", "publication"])
def test_native_messaging_address_cannot_select_another_child(recipient, monkeypatch, change):
    observed = replace(recipient.owned.state, messaging_socket=str(recipient.path))
    monkeypatch.setattr(metadata, "observe", lambda *a: observed)
    if change in {"pid", "birth", "sid", "cwd"}:
        changes = {
            "pid": {"pid": observed.pid + 1},
            "birth": {"created_at": observed.created_at + 1},
            "sid": {"session_id": "another-SID"},
            "cwd": {"cwd": observed.cwd.parent},
        }
        observed = replace(observed, **changes[change])
    elif change == "peer":
        import os

        monkeypatch.setattr(inbox, "peer_identity", lambda peer: (observed.pid + 1, os.getuid()))
    else:
        monkeypatch.setattr(
            metadata, "observe", lambda *a: replace(observed, messaging_socket=None)
        )
    with pytest.raises(inbox.ERRORS):
        inbox.metadata_endpoint(recipient.native, observed, 1)
