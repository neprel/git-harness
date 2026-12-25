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
    read_context,
)
from git_harness.processes import ProcessIdentity
from git_harness.session import RuntimeOwner, native_session, read_registration
from tests.unit.test_claude_start_hook import native as native_fixture

native = native_fixture
pytestmark = pytest.mark.unit


@pytest.fixture
def address(native, monkeypatch):
    with tempfile.TemporaryDirectory(prefix="gh-inbox-hook-") as directory:
        path = Path(directory) / "native.sock"
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as listener:
            listener.bind(str(path))
            def bind(selected, value, timeout):
                assert selected.owner.process.pid == native.process.pid
                assert Path(value).resolve() == path.resolve() and timeout > 0
                return {"socket": str(path.resolve())}
            monkeypatch.setattr(inbox, "bind_endpoint", bind)
            yield str(path)


def current(case):
    data = read_registration(case.target)
    return native_session(case.target, data, RuntimeOwner(
        data["agent_id"], ProcessIdentity(case.process.pid, case.process.create_time())
    ))


def test_direct_hook_captures_socket_without_channel_or_native_send(native, address, monkeypatch):
    monkeypatch.setenv(inbox.SOCKET_ENV, address)
    monkeypatch.setattr(inbox.socket, "socket", lambda *a: pytest.fail("hook sent a message"))
    hooks.handle(json.dumps(native.payload).encode())
    first = current(native)
    assert first.endpoints == {"socket": str(Path(address).resolve())}
    assert first.session_id == native.payload["session_id"]
    hooks.handle(json.dumps(native.payload).encode())
    assert current(native) == first
    assert read_context.home(first) == native.home


@pytest.mark.parametrize("with_socket", [False, True])
def test_managed_hook_and_later_supervisor_preserve_checkpoint_context(
    native, address, monkeypatch, with_socket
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
    if with_socket:
        monkeypatch.setenv(inbox.SOCKET_ENV, address)
    else:
        monkeypatch.delenv(inbox.SOCKET_ENV, raising=False)
    hooks.handle(json.dumps(native.payload).encode())
    registered = current(native)
    assert registered.owner.process.pid == native.process.pid
    assert registered.endpoints == ({"socket": str(Path(address).resolve())} if with_socket else {})
    from git_harness import history
    from git_harness.harnesses import HARNESSES
    from git_harness.session import register

    source = history.SourceIdentity("claude", registered.session_id)
    sync = object.__new__(history._Synchronization)
    sync.store = SimpleNamespace(target=native.target)
    sync.writer = SimpleNamespace(
        snapshot=SimpleNamespace(
            sessions={
                source.key: SimpleNamespace(history_context=registered.history_context),
            }
        )
    )
    sync.current = source
    sync.request = history.SyncRequest(1)
    sync.adapters, sync.environment = {}, {}
    sync.data = read_registration(native.target)
    assert sync.native(source).history_context == registered.history_context
    pending = replace(
        registered,
        endpoints={"tmux_pane_id": "%0"},
        history_context=read_context.encode(registered, native.home, client_version="2.1.358"),
    )
    assert pending.history_context != registered.history_context
    from git_harness.harnesses.base import DiscoverResult
    monkeypatch.setattr(inbox, "discover", lambda request: DiscoverResult(
        registered, ("synthetic same actual Native peer",)
    ))
    register(
        native.target,
        pending,
        HARNESSES["claude"],
        1,
        _prepare_session=lambda selected: inbox.preserve_endpoint(selected, native.target),
    )
    sync.data = read_registration(native.target)
    selected = sync.native(source)  # The actual checkpoint source-context guard.
    assert selected.history_context == registered.history_context
    assert selected.endpoints["tmux_pane_id"] == "%0"
    expected_socket = str(Path(address).resolve()) if with_socket else None
    assert selected.endpoints.get("socket") == expected_socket
    assert selected.owner is None  # Read origins never revive process authority.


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
    monkeypatch.setenv(inbox.SOCKET_ENV, address)
    hooks.handle(json.dumps(native.payload).encode())
    old = current(native)
    next_sid = "22222222-2222-4222-8222-222222222222"
    native.publish(next_sid)
    payload = {**native.payload, "session_id": next_sid, "source": "clear"}
    hooks.handle(json.dumps(payload).encode())
    new = current(native)
    assert new.session_id == next_sid and new.endpoints == {"socket": str(Path(address).resolve())}
    assert new.owner.agent_id == old.owner.agent_id and new.owner == old.owner
    monkeypatch.setattr(inbox.socket, "socket", lambda *a: pytest.fail("sent to changed SID"))
    assert inbox.send(SendRequest(old, "stale", 1, old.owner)).status == DeliveryStatus.UNAVAILABLE


@pytest.mark.parametrize("source", [None, "clear", "compact", "unknown", {}])
def test_unconfirmed_old_addressing_is_not_guessed_fresh_without_native_startup_source(
    native, monkeypatch, source,
):
    before = native.target.path.read_bytes()
    payload = {**native.payload, "source": source}
    from git_harness.errors import GitHarnessError
    with pytest.raises(GitHarnessError, match="another selected frontend"):
        hooks.handle(json.dumps(payload).encode())
    assert native.target.path.read_bytes() == before


def test_real_native_startup_does_not_take_over_confirmed_other_live_session(native, monkeypatch):
    from git_harness.errors import GitHarnessError
    from git_harness.session import NativeSession

    other = NativeSession("codex", "open", native.target.launch_directory,
                          owner=RuntimeOwner("selected", ProcessIdentity(1, 1)))
    monkeypatch.setattr(channel_binding, "current_session", lambda *a, **kw: other)
    before = native.target.path.read_bytes()
    with pytest.raises(GitHarnessError, match="already open"):
        hooks.handle(json.dumps(native.payload).encode())
    assert native.target.path.read_bytes() == before


def test_new_selection_during_native_startup_observation_is_not_adopted(native, monkeypatch):
    from git_harness.errors import GitHarnessError
    from git_harness.session import atomic_json

    def changed(*args, **kwargs):
        data = read_registration(native.target)
        atomic_json(native.target.path, {**data, "codex": {"session_id": "successor"}})
        raise GitHarnessError("unavailable", "synthetic unavailable observation")
    monkeypatch.setattr(channel_binding, "current_session", changed)
    with pytest.raises(GitHarnessError, match="changed during Native startup"):
        hooks.handle(json.dumps(native.payload).encode())
    assert read_registration(native.target)["codex"]["session_id"] == "successor"


def test_hook_cannot_publish_another_process_socket_even_for_its_own_sid(native, monkeypatch):
    with tempfile.TemporaryDirectory(prefix="gh-hook-peer-") as directory:
        path = Path(directory) / "foreign.sock"
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as listener:
            listener.bind(str(path))
            listener.listen()
            monkeypatch.setenv(inbox.SOCKET_ENV, str(path))
            before = native.target.path.read_bytes()
            with pytest.raises(inbox.ERRORS):
                hooks.handle(json.dumps(native.payload).encode())
            assert native.target.path.read_bytes() == before
