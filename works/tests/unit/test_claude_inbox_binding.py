"""Native hook endpoint publication with owned Python process stand-ins, not Claude."""

import json
import socket
import tempfile
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from git_harness.harnesses.claude import (
    channel_binding,
    hooks,
    inbox,
    launch,
    managed,
    read_context,
)
from git_harness.session import native_session, read_registration, registered_owner
from tests.unit.test_claude_start_hook import native as native_fixture

native = native_fixture
pytestmark = pytest.mark.unit


@pytest.fixture
def address():
    with tempfile.TemporaryDirectory(prefix="gh-inbox-hook-") as directory:
        path = Path(directory) / "native.sock"
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as listener:
            listener.bind(str(path))
            yield str(path)


def current(case):
    data = read_registration(case.target)
    return native_session(case.target, data, registered_owner(case.target, data)[0])


def test_direct_hook_captures_socket_without_channel_or_native_send(native, address, monkeypatch):
    monkeypatch.setenv(inbox.SOCKET_ENV, address)
    monkeypatch.setattr(inbox.socket, "socket", lambda *a: pytest.fail("hook sent a message"))
    hooks.handle(json.dumps(native.payload).encode())
    first = current(native)
    assert first.endpoints == {"socket": address}
    assert first.session_id == native.payload["session_id"]
    hooks.handle(json.dumps(native.payload).encode())
    assert current(native) == first
    assert read_context.home(first) == native.home


def test_managed_hook_and_later_supervisor_share_endpoint_without_new_receipt(
    native, address, monkeypatch
):
    parent = native.process
    environment = {**parent.environ(), launch.REGISTRATION: str(native.target.path)}
    proxy = SimpleNamespace(
        pid=parent.pid,
        create_time=parent.create_time,
        ppid=parent.ppid,
        uids=parent.uids,
        cwd=parent.cwd,
        environ=lambda: dict(environment),
    )
    original = channel_binding._process
    monkeypatch.setattr(
        channel_binding, "_process", lambda pid: proxy if pid == parent.pid else original(pid)
    )
    monkeypatch.setenv(inbox.SOCKET_ENV, address)
    hooks.handle(json.dumps(native.payload).encode())
    registered = current(native)
    scope = managed.scope(registered)
    assert scope["target"] == native.target.path and scope["child"] == registered.owner.process
    assert registered.endpoints == {"socket": address}
    pending = replace(registered, endpoints={"tmux_pane_id": "%0"})
    merged = inbox.preserve_endpoint(pending, native.target)
    assert merged.endpoints == {"socket": address, "tmux_pane_id": "%0"}
    assert merged.owner is pending.owner
    assert merged.history_context == pending.history_context
    hooks.handle(json.dumps(native.payload).encode())
    assert current(native).owner == registered.owner


@pytest.mark.parametrize("foreign", ["sid", "process", "profile"])
def test_supervisor_never_borrows_different_sessions_endpoint(
    native, address, monkeypatch, foreign
):
    monkeypatch.setenv(inbox.SOCKET_ENV, address)
    hooks.handle(json.dumps(native.payload).encode())
    selected = current(native)
    # Use the actual existing direct runtime context: endpoint merge first requires
    # exact process/runtime/SID/directory/profile, independently of receipt labels.
    pending = replace(selected, endpoints={})
    if foreign == "sid":
        pending = replace(pending, session_id="22222222-2222-4222-8222-222222222222")
    elif foreign == "process":
        pending = replace(
            pending, owner=replace(pending.owner, process=replace(pending.owner.process, pid=1))
        )
    else:
        home = native.home.parent / "other"
        home.mkdir()
        pending = replace(pending, history_context=read_context.encode(pending, home))
    assert inbox.preserve_endpoint(pending, native.target) is pending


def test_invalid_hook_address_preserves_prior_selection(native, monkeypatch):
    before = native.target.path.read_bytes()
    monkeypatch.setenv(inbox.SOCKET_ENV, str(native.path))  # PID JSON is not a socket.
    with pytest.raises(ValueError):
        hooks.handle(json.dumps(native.payload).encode())
    assert native.target.path.read_bytes() == before


@pytest.mark.parametrize("managed_launch", [False, True])
def test_observed_clear_updates_sid_but_old_sender_cannot_use_socket(
    native, address, monkeypatch, managed_launch
):
    from git_harness.delivery import DeliveryStatus
    from git_harness.harnesses.base import SendRequest

    if managed_launch:
        parent = native.process
        environment = {**parent.environ(), launch.REGISTRATION: str(native.target.path)}
        proxy = SimpleNamespace(
            pid=parent.pid,
            create_time=parent.create_time,
            ppid=parent.ppid,
            uids=parent.uids,
            cwd=parent.cwd,
            environ=lambda: dict(environment),
        )
        original = channel_binding._process

        def selected(pid):
            return proxy if pid == parent.pid else original(pid)

        monkeypatch.setattr(channel_binding, "_process", selected)
        monkeypatch.setattr(managed, "_process", selected)
    monkeypatch.setenv(inbox.SOCKET_ENV, address)
    hooks.handle(json.dumps(native.payload).encode())
    old = current(native)
    next_sid = "22222222-2222-4222-8222-222222222222"
    native.publish(next_sid)
    payload = {**native.payload, "session_id": next_sid}
    hooks.handle(json.dumps(payload).encode())
    new = current(native)
    assert new.session_id == next_sid and new.endpoints == {"socket": address}
    assert new.owner.agent_id == old.owner.agent_id and new.owner != old.owner
    monkeypatch.setattr(inbox.socket, "socket", lambda *a: pytest.fail("sent to changed SID"))
    assert inbox.send(SendRequest(old, "stale", 1, old.owner)).status == DeliveryStatus.UNAVAILABLE
