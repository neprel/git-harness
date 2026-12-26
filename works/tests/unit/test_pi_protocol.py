"""Real local framing/socket checks with fake Pi facts; never execute Pi."""

import json
import os
import socket
import struct
import tempfile
import threading
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import psutil
import pytest

from git_harness import runtime as activation
from git_harness.errors import GitHarnessError
from git_harness.harnesses.pi import protocol
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner

pytestmark = pytest.mark.unit
SID = "10000000-0000-4000-8000-000000000000"


@pytest.fixture
def endpoint(monkeypatch, fake_clock):
    monkeypatch.setattr(activation, "time", SimpleNamespace(monotonic=fake_clock.monotonic))
    original_budget = protocol.Budget

    class Budget(original_budget):
        def remaining(self):
            super().remaining()
            return None

    # Logical expiry remains test-controlled; socket I/O awaits its actual result.
    monkeypatch.setattr(protocol, "Budget", Budget)
    with tempfile.TemporaryDirectory(prefix="gh-pi-wire-", dir="/tmp") as directory:
        root = Path(directory).resolve()
        root.chmod(0o700)
        path = root / "rpc.sock"
        listener = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        listener.bind(str(path))
        path.chmod(0o600)
        listener.listen(1)
        process = ProcessIdentity(os.getpid(), psutil.Process().create_time())
        owner = RuntimeOwner("fixture-agent", process)
        native = NativeSession("pi", SID, root, {"socket": str(path)}, owner=owner)
        # Both Linux and macOS use actual kernel PID credentials.
        yield listener, native, path
        listener.close()


def serve(listener, change=lambda value: value, *, status="current", chunks=False):
    errors = []
    observed = []

    def run():
        try:
            connection, _ = listener.accept()
            with connection:
                pending = bytearray()
                while b"\n" not in pending:
                    piece = connection.recv(4096)
                    if not piece:
                        return
                    pending.extend(piece)
                request = json.loads(pending)
                observed.append(request)
                reply = {k: v for k, v in request.items() if k != "message"}
                reply.update(status=status, native={"pid": os.getpid(), "idle": True})
                value = change(reply)
                raw = (
                    value
                    if isinstance(value, bytes)
                    else json.dumps(value, separators=(",", ":")).encode() + b"\n"
                )
                if chunks:
                    for offset in range(0, len(raw), 7):
                        connection.sendall(raw[offset : offset + 7])
                else:
                    connection.sendall(raw)
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception as error:
            errors.append(error)

    thread = threading.Thread(target=run)
    thread.start()
    return thread, observed, errors


def test_current_read_is_bound_to_actual_peer_and_logical_target(endpoint):
    listener, native, path = endpoint
    before = path.stat().st_ino, path.stat().st_mtime_ns
    thread, observed, errors = serve(listener, chunks=True)
    try:
        reply = protocol.exchange(native, "probe", 1)
    finally:
        thread.join()
    assert not thread.is_alive() and errors == []
    assert reply["status"] == "current" and reply["agent_id"] == "fixture-agent"
    assert len(observed) == 1
    assert "owner" not in observed[0] and "challenge" not in observed[0]
    assert "message" not in observed[0]
    assert (path.stat().st_ino, path.stat().st_mtime_ns) == before


def test_unicode_multiline_mutator_returns_only_uncertainty(endpoint):
    listener, native, _ = endpoint
    thread, observed, errors = serve(listener, status="uncertain")
    try:
        reply = protocol.exchange(native, "send", 1, message="/literal 世界\nsecond line")
    finally:
        thread.join()
    assert reply["status"] == "uncertain" and errors == []
    assert observed[0]["message"] == "/literal 世界\nsecond line"


@pytest.mark.parametrize(
    "change",
    [
        "extra",
        "agent",
        "session",
        "version",
        "status",
        "duplicate",
        "two-frames",
        "incomplete",
        "oversized",
    ],
)
def test_wrong_or_malformed_reply_cannot_authorize_action(endpoint, change):
    listener, native, _ = endpoint

    def mutate(reply):
        if change == "extra":
            reply["unexpected"] = "wrong"
        elif change == "agent":
            reply["agent_id"] = "successor"
        elif change == "session":
            reply["session_id"] = "other"
        elif change == "version":
            reply["version"] = True
        elif change == "status":
            reply["status"] = "accepted"
        elif change == "duplicate":
            return b'{"version":1,"version":1}\n'
        elif change == "two-frames":
            return json.dumps(reply).encode() + b"\n{}\n"
        elif change == "incomplete":
            return b"{}"
        else:
            return b"x" * (protocol.MAX_FRAME + 1)
        return reply

    thread, _, _ = serve(listener, mutate)
    try:
        with pytest.raises((protocol.ProtocolError, ValueError, GitHarnessError)):
            protocol.exchange(native, "probe", 1)
    finally:
        thread.join()
    assert not thread.is_alive()


def test_void_mutation_cannot_be_reported_as_current_or_accepted(endpoint):
    listener, native, _ = endpoint
    thread, _, _ = serve(listener)
    try:
        with pytest.raises(protocol.SubmissionUnknown, match="outcome"):
            protocol.exchange(native, "send", 1, message="literal")
    finally:
        thread.join()


@pytest.mark.parametrize(
    "where", ["socket", "directory", "missing-owner", "dead-owner", "wrong-harness"]
)
def test_unverified_endpoint_or_runtime_fails_before_request(endpoint, monkeypatch, where):
    listener, native, path = endpoint
    if where == "socket":
        path.chmod(0o666)
    elif where == "directory":
        path.parent.chmod(0o777)
    elif where == "missing-owner":
        native = replace(native, owner=None)
    elif where == "dead-owner":
        monkeypatch.setattr(protocol, "process_alive", lambda identity: False)
    else:
        native = replace(native, harness="other")
    with pytest.raises(protocol.ProtocolError):
        protocol.exchange(native, "probe", 1)
    listener.setblocking(False)
    with pytest.raises(BlockingIOError):
        listener.accept()


def test_wrong_kernel_peer_refuses_before_send(endpoint, monkeypatch):
    _, native, _ = endpoint
    monkeypatch.setattr(
        protocol, "peer_identity", lambda connection: (native.owner.process.pid + 1, os.geteuid())
    )
    with pytest.raises(protocol.ProtocolError, match="peer differs"):
        protocol.exchange(native, "send", 1, message="literal")


def test_linux_peer_credential_decoding(monkeypatch):
    from git_harness import runtime

    monkeypatch.setattr(runtime.sys, "platform", "linux")
    monkeypatch.setattr(socket, "SO_PEERCRED", 17, raising=False)

    class Connection:
        def getsockopt(self, level, option, size):
            assert (level, option, size) == (socket.SOL_SOCKET, 17, 12)
            return struct.pack("3i", 123, 456, 789)

    assert protocol.peer_identity(Connection()) == (123, 456)


def test_known_path_replacement_during_reply_is_unknown(endpoint):
    listener, native, path = endpoint
    replacement = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)

    def replace_path(reply):
        path.unlink()
        replacement.bind(str(path))
        path.chmod(0o600)
        replacement.listen(1)
        return reply

    thread, _, _ = serve(listener, replace_path)
    try:
        with pytest.raises(protocol.ProtocolError, match="changed during request"):
            protocol.exchange(native, "probe", 1)
        assert path.exists()  # The client never deletes a replacement endpoint.
    finally:
        thread.join()
        replacement.close()


def test_total_deadline_has_no_automatic_retry(endpoint, fake_clock):

    listener, native, _ = endpoint

    def delayed(reply):
        fake_clock.advance(0.04)
        return reply

    thread, observed, _ = serve(listener, delayed)
    try:
        with pytest.raises(protocol.SubmissionUnknown):
            protocol.exchange(native, "send", 0.03, message="literal")
    finally:
        thread.join()
    assert len(observed) == 1


def test_oversized_message_is_not_sent(endpoint):
    listener, native, _ = endpoint
    with pytest.raises(protocol.ProtocolError, match="request exceeds"):
        protocol.exchange(native, "send", 1, message="界" * protocol.MAX_FRAME)
    listener.setblocking(False)
    with pytest.raises(BlockingIOError):
        listener.accept()


def test_completed_native_api_submission_needs_no_private_receipt(endpoint):
    listener, native, _ = endpoint
    thread, observed, errors = serve(listener, status="submitted")
    try:
        reply = protocol.exchange(native, "send", 1, message="literal")
    finally:
        thread.join()
    assert reply["status"] == "submitted" and not errors
    assert observed == [
        {
            "version": 1,
            "operation": "send",
            "agent_id": native.owner.agent_id,
            "session_id": SID,
            "message": "literal",
        }
    ]


def test_known_completed_call_stays_submitted_when_its_endpoint_closes(endpoint):
    listener, native, path = endpoint

    def closed(reply):
        path.unlink()
        return reply

    thread, _, errors = serve(listener, closed, status="submitted")
    try:
        reply = protocol.exchange(native, "send", 1, message="literal")
    finally:
        thread.join()
    assert reply["status"] == "submitted" and not errors


def test_readonly_sdk_probe_has_no_core_identity_or_activation_fields(endpoint):
    listener, native, path = endpoint
    thread, observed, errors = serve(listener)
    try:
        reply = protocol.inspect(str(path), native.owner.process, 1)
    finally:
        thread.join()
    assert not errors and reply["status"] == "current"
    assert observed == [{"version": 1, "operation": "probe"}]


def test_readonly_sdk_probe_never_accepts_submission_result(endpoint):
    listener, native, path = endpoint
    thread, observed, errors = serve(listener, status="submitted")
    try:
        with pytest.raises(protocol.ProtocolError):
            protocol.inspect(str(path), native.owner.process, 1)
    finally:
        thread.join()
    assert not errors and observed == [{"version": 1, "operation": "probe"}]
