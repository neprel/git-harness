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

pytestmark = pytest.mark.integration


def test_public_probe_read_and_uncertain_send_use_existing_view(scope):
    session, _, _, calls = scope
    adapter = HARNESSES["pi"]
    assert adapter.probe(ProbeRequest(session, 2)).available is True
    assert adapter.read_history(ReadHistoryRequest(session, 2)).events
    result = adapter.send(SendRequest(session, "literal /hello 世界\nline", 2, session.owner))
    assert result.status is DeliveryStatus.UNCERTAIN
    assert sum(call[1] == "send" for call in calls) == 1
    assert bool(adapter.capabilities.supported) == (
        (platform.system(), platform.machine()) in {("Linux", "aarch64"), ("Darwin", "x86_64")}
    )


def test_public_configuration_and_launch_plan_are_concrete(candidate, workspace):
    request, _, _, _ = candidate
    adapter = HARNESSES["pi"]
    result = adapter.configure(
        ConfigureRequest(
            workspace.work, workspace.work, workspace.environment, installed_invocation()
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


def test_public_discovery_uses_existing_registered_parent(scope, workspace, monkeypatch):
    import os

    from git_harness.session import Target, register

    session, _, _, calls = scope
    adapter = HARNESSES["pi"]
    target = Target(workspace.work / "selected.json", workspace.work)
    register(target, session, adapter, 2)
    monkeypatch.setattr(os, "getppid", os.getpid)
    request = DiscoverRequest(
        workspace.work, {**workspace.environment, native.REGISTRATION: str(target.path)}
    )
    result = adapter.discover(request)
    assert result.session.session_id == session.session_id
    assert result.session.owner.process == session.owner.process
    assert len(calls) == 1 and calls[0][1] == "probe"
    assert isinstance(adapter.discover(replace(request, hook_payload={})), Unsupported)
