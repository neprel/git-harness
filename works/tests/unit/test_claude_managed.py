"""Managed source candidate uses mocked process/native facts; never starts a client."""

import os
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from git_harness.harnesses.base import Activity, DiscoverRequest, ProbeRequest, Unsupported
from git_harness.harnesses.claude import launch, managed, observation, read_context, supervisor
from git_harness.harnesses.claude.adapter import Adapter
from git_harness.harnesses.claude.metadata import MetadataUnknown, Observation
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
    child_id = ProcessIdentity(600, 200)
    owner = RuntimeOwner("original", child_id)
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
    caller = SimpleNamespace(
        pid=700,
        create_time=lambda: 300,
        parents=lambda: [child, helper],
        environ=lambda: environment,
        cwd=lambda: str(cwd),
        uids=lambda: SimpleNamespace(real=os.geteuid()),
    )
    monkeypatch.setattr(
        managed, "_process", lambda pid: child if pid == 600 else helper if pid == 500 else caller
    )
    monkeypatch.setattr(supervisor, "supported_platform", lambda: True)
    monkeypatch.setattr(managed, "process_alive", lambda identity: True)
    data = {"agent_id": "original", "harness": "claude", "claude": {"session_id": SID}}
    monkeypatch.setattr(managed, "read_registration", lambda selected: data)
    for name in ("registered_owner", "native_session"):
        monkeypatch.setattr(
            "git_harness.session." + name,
            lambda *a: pytest.fail("legacy owner lookup"),
            raising=False,
        )
    state = Observation(600, 200.0, "linux::fixture", "pinned-fixture", cwd, SID, "idle")
    monkeypatch.setattr(managed.metadata, "observe", lambda *args: state)
    captures = []

    def capture(*args, **kwargs):
        captures.append(args)
        pytest.fail("Claude readiness must not inspect the terminal")

    monkeypatch.setattr(observation, "capture_visible", capture)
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


def test_missing_channel_never_grants_terminal_permission(owned):
    state = managed.probe(owned.request)
    assert state.available is True and state.status is Activity.UNKNOWN
    assert "Inbox Socket" in state.reason and not state.safe_terminal
    assert not managed.probe(
        replace(owned.request, expected_input="世界\nsecond line")
    ).safe_terminal
    assert owned.captures == []


@pytest.mark.parametrize(
    "change",
    [
        "parent",
        "helper-birth",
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
    elif change == "profile":
        owned.env["CLAUDE_CONFIG_DIR"] = "/other-profile"
    elif change == "selection":
        owned.env[launch.REGISTRATION] = "/other-target"
    elif change == "current-label":
        monkeypatch.setattr(
            managed,
            "read_registration",
            lambda *args: {**owned.data, "agent_id": "newer"},
        )
    else:
        monkeypatch.setattr(
            managed.metadata, "observe", lambda *args: replace(owned.state, status="unknown")
        )
    assert not managed.probe(owned.request).safe_terminal


def test_callback_owner_association_does_not_require_the_current_package_version(owned):
    owned.args[5] = "previous-compatible-version"
    assert managed.probe(owned.request).status is Activity.UNKNOWN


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
    assert managed.probe(owned.request).status is Activity.UNKNOWN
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
    assert not isinstance(result, Unsupported)
    assert result.session.owner.process == owned.owner.process
    assert result.session.owner.agent_id == "" and result.session.runtime_context is None
    assert isinstance(
        Adapter().discover(
            replace(request, hook_payload={**request.hook_payload, "hook_event_name": "SessionEnd"})
        ),
        Unsupported,
    )
    assert isinstance(Adapter().discover(replace(request, session_id="other")), Unsupported)


def test_context_cannot_be_mixed_with_another_native_sid(owned):
    changed = replace(owned.native, session_id="20000000-0000-4000-8000-000000000000")
    state = managed.probe(replace(owned.request, session=changed))
    assert state.available is None and not state.safe_queue and not state.safe_terminal


def test_common_registration_without_channel_never_contacts_terminal(owned, monkeypatch):
    from git_harness import session
    from git_harness.delivery import DeliveryStatus, deliver
    from git_harness.tmux import TmuxTransport

    monkeypatch.setattr(session, "process_alive", lambda identity: True)
    monkeypatch.setattr(managed, "read_registration", session.read_registration)
    native = replace(
        owned.native, endpoints={"tmux_socket": "/private/socket", "tmux_pane_id": "%7"}
    )
    adapter = Adapter()
    session.register(owned.target, native, adapter, 5)
    monkeypatch.setattr(
        TmuxTransport, "_run", lambda *a, **k: pytest.fail("terminal command attempted")
    )
    result = deliver(owned.target, "世界\nexact second line", {"claude": adapter}, 5)
    assert result.status is DeliveryStatus.DEFERRED
    assert "Inbox Socket" in result.reason and owned.captures == []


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
    assert result.projection is None and written.projection == request.projection
    assert result.events == written.imported_events
