"""Peer discovery and current SDK source data replace the saved-owner lookup."""

import os
from dataclasses import replace
from types import SimpleNamespace

import psutil
import pytest

from git_harness import session
from git_harness.harnesses.base import DiscoverRequest
from git_harness.harnesses.pi import managed, native
from git_harness.history import HistoryConflict
from git_harness.processes import ProcessIdentity
from tests.unit.test_pi_managed import scope as scope_fixture
from tests.unit.test_pi_protocol import endpoint as endpoint_fixture

scope = scope_fixture
endpoint = endpoint_fixture
pytestmark = pytest.mark.unit


@pytest.fixture
def current(scope, endpoint, monkeypatch):
    selected, value, _, calls = scope
    server, _, path = endpoint
    target = session.Target(selected.launch_directory / "chosen.json", selected.launch_directory)
    session.atomic_json(
        target.path,
        {
            "agent_id": "original",
            "harness": "pi",
            "pi": {
                "session_id": selected.session_id,
                "socket": str(path),
            },
        },
    )
    identity = ProcessIdentity(os.getpid(), psutil.Process().create_time())
    environment = {native.REGISTRATION: str(target.path)}
    observations = []

    def observe(value, process, cwd):
        assert process.pid == identity.pid and cwd == selected.launch_directory
        observations.append(value)
        return identity, environment

    monkeypatch.setattr(native, "observe", observe)
    for name in ("registered_owner", "native_session"):
        monkeypatch.setattr(
            session, name, lambda *a: pytest.fail("old owner lookup"), raising=False
        )
    return SimpleNamespace(
        request=DiscoverRequest(
            selected.launch_directory,
            {},
            selected.session_id,
            {"socket": str(path)},
            history_context="unusable old process-proof context",
            registration_path=target.path,
            timeout=1,
        ),
        value=value,
        environment=environment,
        server=server,
        calls=calls,
        identity=identity,
        observations=observations,
    )


def test_current_sdk_lookup_ignores_legacy_proof_and_uses_actual_peer(current):
    result = managed.discover_current(current.request)
    assert result.session.owner.process == current.identity
    assert result.session.owner.agent_id == "original"
    assert result.session.runtime_context is None
    assert '"backend"' not in result.session.history_context
    assert native.read_context.decode(result.session)["session_file"] == (
        native.read_context.path(current.value["session_file"])
    )
    assert len(current.observations) == 1
    assert len(current.calls) == 1 and current.calls[0][1] == "probe"
    with current.server.accept()[0] as connection:
        assert connection.recv(1) == b""


@pytest.mark.parametrize("change", ["sid", "target", "birth"])
def test_changed_native_current_association_refuses_without_recovery_or_send(
    current,
    monkeypatch,
    change,
):
    if change == "sid":
        current.value["session_id"] = "20000000-0000-4000-8000-000000000001"
    elif change == "target":
        current.environment[native.REGISTRATION] += ".other"
    else:
        monkeypatch.setattr(
            native,
            "observe",
            lambda *a: (
                replace(current.identity, created_at=current.identity.created_at + 1),
                current.environment,
            ),
        )
    with pytest.raises(HistoryConflict, match="changed"):
        managed.discover_current(current.request)
    assert all(call[1] == "probe" for call in current.calls)


@pytest.fixture
def launched(current, monkeypatch):
    from git_harness import runtime
    from git_harness.harnesses.pi import protocol

    request = replace(
        current.request, session_id=None, endpoints=None, launch_process=current.identity
    )
    endpoint = current.request.endpoints["socket"]
    monkeypatch.setattr(
        runtime,
        "child_sockets",
        lambda child, budget, **kw: ((current.identity, native.read_context.path(endpoint)),),
    )
    inspections = []

    def inspect(path, identity, timeout):
        assert path == endpoint and identity == current.identity and timeout > 0
        inspections.append(path)
        return {"status": "current", "native": current.value.copy()}

    monkeypatch.setattr(protocol, "inspect", inspect)
    # Parent discovery must not depend on canonical history validation/admission.
    monkeypatch.setattr(
        "git_harness.history.HistoryStore.snapshot",
        lambda *a: pytest.fail("canonical history admission"),
    )
    return current, request, inspections


def test_unpublished_sdk_is_observed_without_selected_descriptor(launched):
    current, request, inspections = launched
    request.registration_path.unlink()
    result = managed.discover_launch(request)
    assert result.session.session_id == current.value["session_id"]
    assert result.session.owner.process == current.identity
    assert result.session.owner.agent_id == ""
    assert result.session.runtime_context is None
    assert inspections and not request.registration_path.exists()


@pytest.mark.parametrize("change", ["closing", "sid", "target", "birth", "not-ready"])
def test_launch_discovery_refuses_changed_native_context(launched, monkeypatch, change):
    from git_harness.harnesses.pi import protocol

    current, request, _ = launched
    if change == "closing":
        current.value["closing"] = True
    elif change == "sid":
        request = replace(request, session_id="20000000-0000-4000-8000-000000000001")
    elif change == "target":
        current.environment[native.REGISTRATION] += ".other"
    elif change == "birth":
        monkeypatch.setattr(
            native,
            "observe",
            lambda *a: (
                replace(current.identity, created_at=current.identity.created_at + 1),
                current.environment,
            ),
        )
    else:
        monkeypatch.setattr(protocol, "inspect", lambda *a: {"status": "unknown"})
    with pytest.raises(HistoryConflict):
        managed.discover_launch(request)


@pytest.mark.parametrize("count", [0, 2])
def test_launch_discovery_does_not_choose_between_missing_or_multiple_sdk_peers(
    launched,
    monkeypatch,
    count,
):
    from git_harness import runtime

    current, request, inspections = launched
    monkeypatch.setattr(
        runtime,
        "child_sockets",
        lambda *a, **kw: (
            ((current.identity, native.read_context.path(current.request.endpoints["socket"])),)
            * count
        ),
    )
    with pytest.raises(HistoryConflict, match="ambiguous"):
        managed.discover_launch(request)
    assert inspections == []


def test_current_sdk_availability_does_not_depend_on_canonical_history_admission(
    current,
    monkeypatch,
):
    from git_harness.errors import GitHarnessError
    from git_harness.harnesses.base import Activity, ProbeRequest

    selected = managed.discover_current(current.request).session

    def broken(*args, **kwargs):
        raise GitHarnessError("invalid_history", "synthetic unrelated canonical error")

    monkeypatch.setattr("git_harness.history.HistoryStore.snapshot", broken)
    result = managed.ManagedAdapter().probe(
        ProbeRequest(
            selected,
            1,
            registration_path=current.request.registration_path,
        )
    )
    assert result.available is True and result.status is Activity.IDLE and result.safe_queue


def test_selection_change_while_sdk_probe_returns_cannot_be_reported_ready(current, monkeypatch):
    from git_harness.harnesses.base import ProbeRequest
    from git_harness.harnesses.pi import protocol

    selected = managed.discover_current(current.request).session
    current.calls.clear()
    original = protocol.exchange

    def changed(*args, **kwargs):
        data = session.read_registration(
            session.Target(
                current.request.registration_path,
                current.request.launch_directory,
            )
        )
        data["pi"]["session_id"] = "20000000-0000-4000-8000-000000000001"
        session.atomic_json(current.request.registration_path, data)
        return original(*args, **kwargs)

    monkeypatch.setattr(protocol, "exchange", changed)
    result = managed.ManagedAdapter().probe(
        ProbeRequest(
            selected,
            1,
            registration_path=current.request.registration_path,
        )
    )
    assert result.available is None and not result.safe_queue
    assert len(current.calls) == 1 and current.calls[0][1] == "probe"


def test_sdk_refresh_uses_actual_context_without_copying_old_progress(current, scope):
    historical = scope[0].history_context
    assert native.read_context.decode(scope[0])["client_version"] is None
    assert current.value["client_version"] == "0.80.6"
    result = managed.discover_current(replace(current.request, history_context=historical))
    assert native.read_context.decode(result.session)["client_version"] == "0.80.6"
    assert native.read_context.data_only(result.session).history_context == historical


def test_direct_native_caller_discovers_sdk_without_core_publication(launched, monkeypatch):
    current, launch_request, inspections = launched
    launch_request.registration_path.unlink()
    caller = SimpleNamespace(
        pid=current.identity.pid,
        create_time=lambda: current.identity.created_at,
        uids=lambda: SimpleNamespace(real=os.getuid()),
        cwd=lambda: str(launch_request.launch_directory),
        cmdline=lambda: ["pi"],
        parents=lambda: [],
    )
    monkeypatch.setattr(managed.psutil, "Process", lambda *args: caller)
    result = managed.ManagedAdapter().discover(
        replace(
            launch_request,
            registration_path=None,
            launch_process=None,
            history_context=None,
            environment=current.environment,
        )
    )
    assert result.session.owner.process == current.identity and result.session.owner.agent_id == ""
    assert result.session.session_id == current.value["session_id"]
    assert inspections and not launch_request.registration_path.exists()
    assert current.calls == []


@pytest.mark.parametrize(
    "change",
    ["uid", "cwd", "command", "missing", "ambiguous", "descendant", "target"],
)
def test_direct_native_caller_refuses_unassociated_or_ambiguous_sdk(launched, monkeypatch, change):
    from git_harness import runtime
    from git_harness.harnesses.base import Unsupported

    current, launch_request, inspections = launched
    caller = SimpleNamespace(
        pid=current.identity.pid,
        create_time=lambda: current.identity.created_at,
        uids=lambda: SimpleNamespace(real=os.getuid() + (change == "uid")),
        cwd=lambda: str(launch_request.launch_directory) + ("/other" if change == "cwd" else ""),
        cmdline=lambda: ["unrelated"] if change == "command" else ["pi"],
        parents=lambda: [],
    )
    monkeypatch.setattr(managed.psutil, "Process", lambda *args: caller)
    if change in {"missing", "ambiguous"}:
        count = 0 if change == "missing" else 2
        monkeypatch.setattr(
            runtime,
            "child_sockets",
            lambda *args, **kwargs: (
                ((current.identity, native.read_context.path(current.request.endpoints["socket"])),)
                * count
            ),
        )
    if change == "descendant":
        monkeypatch.setattr(
            runtime,
            "child_sockets",
            lambda *args, **kwargs: (
                (
                    replace(current.identity, pid=current.identity.pid + 1),
                    native.read_context.path(current.request.endpoints["socket"]),
                ),
            ),
        )
    environment = current.environment.copy()
    if change == "target":
        environment[native.REGISTRATION] += ".different"
    result = managed.ManagedAdapter().discover(
        replace(
            launch_request,
            registration_path=None,
            launch_process=None,
            history_context=None,
            environment=environment,
        )
    )
    assert isinstance(result, Unsupported) and current.calls == []
    if change != "target":
        assert not inspections
