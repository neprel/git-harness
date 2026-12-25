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
    session.atomic_json(target.path, {
        "agent_id": "original", "harness": "pi", "pi": {
            "session_id": selected.session_id, "socket": str(path),
        },
    })
    identity = ProcessIdentity(os.getpid(), psutil.Process().create_time())
    environment = {native.REGISTRATION: str(target.path)}
    observations = []
    def observe(value, process, cwd):
        assert process.pid == identity.pid and cwd == selected.launch_directory
        observations.append(value)
        return identity, environment
    monkeypatch.setattr(native, "observe", observe)
    for name in ("registered_owner", "native_session"):
        monkeypatch.setattr(managed, name, lambda *a: pytest.fail("old owner lookup"))
    return SimpleNamespace(
        request=DiscoverRequest(
            selected.launch_directory, {}, selected.session_id, {"socket": str(path)},
            history_context="unusable old process-proof context", registration_path=target.path,
            timeout=1,
        ), value=value, environment=environment, server=server, calls=calls,
        identity=identity, observations=observations,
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
    current, monkeypatch, change,
):
    if change == "sid":
        current.value["session_id"] = "20000000-0000-4000-8000-000000000001"
    elif change == "target":
        current.environment[native.REGISTRATION] += ".other"
    else:
        monkeypatch.setattr(native, "observe", lambda *a: (
            replace(current.identity, created_at=current.identity.created_at + 1),
            current.environment,
        ))
    with pytest.raises(HistoryConflict, match="changed"):
        managed.discover_current(current.request)
    assert all(call[1] == "probe" for call in current.calls)
