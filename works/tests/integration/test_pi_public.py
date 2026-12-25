"""Public registry composition with private files and synthetic SDK; no native CLI."""

import platform
from dataclasses import replace

import pytest

from git_harness.delivery import DeliveryStatus
from git_harness.harnesses import HARNESSES
from git_harness.harnesses.base import (
    ConfigureRequest,
    DiscoverRequest,
    ProbeRequest,
    ReadHistoryRequest,
    SendRequest,
    Unsupported,
    WriteHistoryRequest,
)
from git_harness.harnesses.pi import native
from git_harness.history import ProjectionBoundary
from git_harness.invocation import installed_invocation
from tests.unit.test_pi_launch import candidate as candidate
from tests.unit.test_pi_managed import scope as scope
from tests.unit.test_pi_native_discovery import current as current
from tests.unit.test_pi_native_discovery import endpoint as endpoint
from tests.unit.test_pi_native_discovery import launched as launched

pytestmark = pytest.mark.integration


def test_public_probe_read_and_uncertain_send_use_existing_view(scope):
    session, _, _, calls = scope
    adapter = HARNESSES["pi"]
    assert adapter.probe(ProbeRequest(session, 2)).available is True
    assert adapter.read_history(ReadHistoryRequest(session, 2)).events
    result = adapter.send(SendRequest(session, "literal /hello 世界\nline", 2, session.owner))
    assert result.status is DeliveryStatus.UNCERTAIN
    assert sum(call[1] == "send" for call in calls) == 1
    assert bool(adapter.capabilities.supported) == (platform.system() in {"Linux", "Darwin"})


def test_public_configuration_and_launch_plan_are_concrete(candidate, workspace):
    request, _, _, _ = candidate
    adapter = HARNESSES["pi"]
    result = adapter.configure(
        ConfigureRequest(
            workspace.work,
            workspace.work,
            workspace.environment,
            installed_invocation(module="git_harness"),
        )
    )
    assert result.changes
    plan = adapter.launch(request)
    assert plan.cwd == workspace.work
    assert plan.environment[native.REGISTRATION] == str(request.registration_path)
    assert "--extension" in plan.argv
    assert request.environment[native.REGISTRATION] == "/unrelated/inherited.json"


def test_public_unverified_discovery_and_platform_write_do_not_create_files(workspace, monkeypatch):
    adapter = HARNESSES["pi"]
    monkeypatch.setattr(native, "supported_platform", lambda: False)
    before = set(workspace.root.rglob("*"))
    assert isinstance(
        adapter.discover(DiscoverRequest(workspace.work, workspace.environment)), Unsupported
    )
    request = WriteHistoryRequest(
        workspace.work, workspace.environment, (), ProjectionBoundary(0, 0, None), 2
    )
    assert isinstance(adapter.write_history(request), Unsupported)
    assert set(workspace.root.rglob("*")) == before
    assert adapter.capabilities.identity_environment == (native.REGISTRATION,)


def test_public_discovery_uses_actual_native_caller_without_saved_parent(launched, monkeypatch):
    import os
    from types import SimpleNamespace

    from git_harness.harnesses.pi import managed

    current, request, inspections = launched
    request.registration_path.unlink()
    caller = SimpleNamespace(
        pid=current.identity.pid,
        create_time=lambda: current.identity.created_at,
        uids=lambda: SimpleNamespace(real=os.getuid()),
        cwd=lambda: str(request.launch_directory),
        cmdline=lambda: ["pi"],
        parents=lambda: [],
    )
    monkeypatch.setattr(managed.psutil, "Process", lambda *args: caller)
    request = replace(
        request,
        registration_path=None,
        launch_process=None,
        history_context=None,
        environment=current.environment,
    )
    result = HARNESSES["pi"].discover(request)
    assert result.session.session_id == current.value["session_id"]
    assert result.session.owner.process == current.identity
    assert inspections and current.calls == []
    assert isinstance(HARNESSES["pi"].discover(replace(request, hook_payload={})), Unsupported)
