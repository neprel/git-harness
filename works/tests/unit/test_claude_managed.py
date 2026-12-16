"""Managed source candidate uses mocked process/native facts; never starts a client."""

import json
import os
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from git_harness.harnesses.base import Activity, DiscoverRequest, ProbeRequest, Unsupported
from git_harness.harnesses.claude import launch, managed, read_context, supervisor
from git_harness.harnesses.claude.adapter import Adapter
from git_harness.harnesses.claude.composer import VisibleInput
from git_harness.harnesses.claude.metadata import MetadataUnknown, Observation
from git_harness.harnesses.claude.observation import NativeView
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner, Target

pytestmark = pytest.mark.unit
SID = "10000000-0000-4000-8000-000000000000"


@pytest.fixture
def owned(workspace, monkeypatch):
    cwd = workspace.work.resolve()
    home = Path(workspace.environment["CLAUDE_CONFIG_DIR"]).resolve()
    target = Target((cwd / "agent.json").resolve(), cwd)
    client = cwd / "client"
    client.write_text("never executed")
    helper_id, child_id = ProcessIdentity(500, 100), ProcessIdentity(600, 200)
    owner = RuntimeOwner(
        "original", child_id, supervisor.runtime_id(target, cwd, home, SID, helper_id, child_id)
    )
    native = NativeSession("claude", SID, cwd, owner=owner)
    native = replace(native, history_context=read_context.encode(native, home))
    args = list(launch.helper_argv(target.path, cwd, client, SID, "new"))
    environment = {**workspace.environment, launch.REGISTRATION: str(target.path)}
    child = SimpleNamespace(
        pid=600,
        create_time=lambda: 200,
        ppid=lambda: 500,
        uids=lambda: SimpleNamespace(real=os.geteuid()),
        cwd=lambda: str(cwd),
        exe=lambda: str(client),
        environ=lambda: environment,
    )
    helper = SimpleNamespace(
        pid=500,
        create_time=lambda: 100,
        uids=lambda: SimpleNamespace(real=os.geteuid()),
        cmdline=lambda: args,
        exe=lambda: str(Path(args[0]).resolve()),
    )
    caller = SimpleNamespace(pid=700, create_time=lambda: 300, parents=lambda: [child, helper])
    monkeypatch.setattr(
        managed, "_process", lambda pid: child if pid == 600 else helper if pid == 500 else caller
    )
    monkeypatch.setattr(supervisor, "supported_platform", lambda: True)
    monkeypatch.setattr(managed, "process_alive", lambda identity: True)
    data = {"agent_id": "original", "harness": "claude", "claude": {"session_id": SID}}
    monkeypatch.setattr(managed, "read_registration", lambda selected: data)
    monkeypatch.setattr(managed, "registered_owner", lambda selected, current: (owner, True))
    monkeypatch.setattr(managed, "native_session", lambda *args: native)
    state = Observation(600, "native-start", "linux::fixture", "pinned-fixture", cwd, SID, "idle")
    monkeypatch.setattr(managed.metadata, "observe", lambda *args: state)
    captures = []

    def capture(request, transport=None):
        captures.append(request.expected_input)
        return NativeView(owner, state, VisibleInput(request.expected_input or ""))

    monkeypatch.setattr(managed.observation, "capture_visible", capture)
    return SimpleNamespace(
        request=ProbeRequest(native, 5),
        native=native,
        owner=owner,
        child=child,
        helper=helper,
        args=args,
        env=environment,
        data=data,
        state=state,
        captures=captures,
        target=target,
    )


def test_managed_exact_input_permission_depends_on_entire_owned_context(owned):
    state = managed.probe(owned.request)
    assert state.available is True and state.status == Activity.IDLE and state.safe_terminal
    text = "世界\nsecond line"
    assert managed.probe(replace(owned.request, expected_input=text)).safe_terminal
    assert owned.captures == [None, text]


@pytest.mark.parametrize(
    "change",
    [
        "parent",
        "helper-birth",
        "entry",
        "profile",
        "selection",
        "current-label",
        "unknown-view",
    ],
)
def test_changed_owner_profile_or_helper_never_grants_submission(owned, monkeypatch, change):
    if change == "parent":
        owned.child.ppid = lambda: 999
    elif change == "helper-birth":
        owned.helper.create_time = lambda: 101
    elif change == "entry":
        owned.args[4] = "unverified program"
    elif change == "profile":
        owned.env["CLAUDE_CONFIG_DIR"] = "/other-profile"
    elif change == "selection":
        owned.env[launch.REGISTRATION] = "/other-target"
    elif change == "current-label":
        monkeypatch.setattr(
            managed,
            "registered_owner",
            lambda *args: (replace(owned.owner, agent_id="newer"), True),
        )
    else:
        monkeypatch.setattr(managed.observation, "capture_visible", lambda *args: None)
    assert not managed.probe(owned.request).safe_terminal


def test_callback_owner_association_does_not_require_the_current_package_version(owned):
    owned.args[5] = "previous-compatible-version"
    assert managed.probe(owned.request).safe_terminal


def test_busy_and_unknown_metadata_do_not_capture_or_enter(owned, monkeypatch):
    monkeypatch.setattr(
        managed.metadata, "observe", lambda *args: replace(owned.state, status="busy")
    )
    state = managed.probe(owned.request)
    assert state.status == Activity.BUSY and state.available and not state.safe_terminal
    assert owned.captures == []

    def unknown(*args):
        raise MetadataUnknown("different current native SID")

    monkeypatch.setattr(managed.metadata, "observe", unknown)
    assert managed.probe(owned.request).available is None


def test_known_child_exit_is_offline_without_starting_any_service(owned, monkeypatch):
    monkeypatch.setattr(managed, "process_alive", lambda identity: False)
    state = managed.probe(owned.request)
    assert state.available is False and state.status == Activity.OFFLINE
    assert owned.captures == []


def test_same_requested_sid_return_keeps_original_legacy_scope_not_a_new_epoch(owned, monkeypatch):
    def other(*args):
        raise MetadataUnknown("current native SID differs")

    monkeypatch.setattr(managed.metadata, "observe", other)
    assert not managed.probe(owned.request).safe_terminal
    monkeypatch.setattr(managed.metadata, "observe", lambda *args: owned.state)
    assert managed.probe(owned.request).safe_terminal
    assert owned.request.session.owner.agent_id == "original"


def test_existing_owned_discovery_requires_actual_native_ancestry(owned):
    request = DiscoverRequest(
        owned.native.launch_directory,
        owned.env,
        hook_payload={
            "hook_event_name": "SessionStart",
            "session_id": SID,
            "cwd": str(owned.native.launch_directory),
        },
    )
    result = Adapter().discover(request)
    assert not isinstance(result, Unsupported) and result.session.owner == owned.owner
    assert isinstance(
        Adapter().discover(
            replace(request, hook_payload={**request.hook_payload, "hook_event_name": "SessionEnd"})
        ),
        Unsupported,
    )
    assert isinstance(Adapter().discover(replace(request, session_id="other")), Unsupported)


def test_context_cannot_be_mixed_with_another_sid_or_history_profile(owned):
    value = json.loads(owned.owner.runtime_id[len("claude-owned-v1:") :])
    value["session_id"] = "20000000-0000-4000-8000-000000000000"
    owner = replace(owned.owner, runtime_id="claude-owned-v1:" + json.dumps(value))
    assert not managed.probe(
        replace(owned.request, session=replace(owned.native, owner=owner))
    ).safe_terminal


def test_common_registration_delivery_uses_original_scope_and_exact_paste(owned, monkeypatch):
    from git_harness import session
    from git_harness.delivery import DeliveryStatus, deliver
    from git_harness.tmux import TmuxTransport

    monkeypatch.setattr(session, "process_alive", lambda identity: True)
    for name in ("read_registration", "registered_owner", "native_session"):
        monkeypatch.setattr(managed, name, getattr(session, name))
    adapter = Adapter()
    native = replace(
        owned.native, endpoints={"tmux_socket": "/private/socket", "tmux_pane_id": "%7"}
    )
    session.register(owned.target, native, adapter, 5)
    descriptor = session.read_registration(owned.target)
    original = session.registered_owner(owned.target, descriptor)[0]
    current = [""]
    calls = []
    buffer = []
    transport = TmuxTransport()
    monkeypatch.setattr(transport, "_foreground", lambda *args: True)

    def command(socket, args, timeout, data=None):
        calls.append(args[0])
        if args[0] == "display-message":
            return "%7\t600\t0\t0\t0\t/dev/tty-test\t/private/socket"
        if args[0] == "list-commands":
            return (
                "paste-buffer (pasteb) [-dprS] [-s separator] [-b buffer-name] [-t target-pane]\n"
            )
        if args[0] == "load-buffer":
            buffer.append(data)
        if args[0] == "paste-buffer":
            assert "-r" in args and "-p" not in args
            assert buffer[-1].startswith("\x1b[200~") and buffer[-1].endswith("\x1b[201~")
            current[0] = buffer[-1][6:-6]
        return ""

    def capture(request, transport=None):
        if current[0] != (request.expected_input or ""):
            return None
        return NativeView(request.session.owner, owned.state, VisibleInput(current[0]))

    monkeypatch.setattr(transport, "_run", command)
    monkeypatch.setattr(managed.observation, "capture_visible", capture)
    message = "世界\nexact second line"
    result = deliver(
        owned.target, message, {"claude": adapter}, 5, expected_owner=original, fallback=transport
    )
    assert result.status == DeliveryStatus.ACCEPTED and result.transport == "tmux"
    assert current[0] == message and calls.count("send-keys") == 1
    assert session.registered_owner(owned.target, descriptor)[0] == original
    # An unsent composer must prevent a subsequent load/paste/Enter.
    before = list(calls)
    assert (
        deliver(owned.target, "second", {"claude": adapter}, 5, fallback=transport).status
        != DeliveryStatus.ACCEPTED
    )
    assert calls == before


def test_history_wrapper_preserves_captured_origin_without_caller_profile(workspace, monkeypatch):
    from git_harness.harnesses.base import ReadHistoryRequest, WriteHistoryRequest
    from git_harness.history import (
        EventKind,
        MessageContent,
        PortableEvent,
        ProjectionBoundary,
        Provenance,
        Role,
    )

    monkeypatch.setattr(managed.supervisor, "verify_client", lambda *args: Path("/verified/client"))
    monkeypatch.setattr("shutil.which", lambda *args, **kwargs: "/verified/client")
    event = PortableEvent(
        "canonical-1",
        Provenance("fixture", "source", 0),
        EventKind.MESSAGE,
        MessageContent("captured 世界"),
        Role.USER,
        "2026-11-29T00:00:00Z",
    )
    request = WriteHistoryRequest(
        workspace.work.resolve(),
        workspace.environment,
        (event,),
        ProjectionBoundary(1, 1, event.event_id),
        5,
    )
    adapter = Adapter()
    written = adapter.write_history(request)
    captured = read_context.home(written.session)
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", "/wrong-sender-home")
    result = adapter.read_history(ReadHistoryRequest(written.session, 5))
    assert result.events[0].content.text == "captured 世界"
    assert captured == managed.storage.native_home(workspace.environment)
    assert result.projection == request.projection
