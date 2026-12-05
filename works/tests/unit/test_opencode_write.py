"""Fresh writer orchestration reuses the tested native codec/API/context helpers."""

import json
import os
from dataclasses import replace
from types import SimpleNamespace

import psutil
import pytest

from git_harness import activation
from git_harness.errors import GitHarnessError
from git_harness.harnesses.base import Unsupported, WriteHistoryRequest
from git_harness.harnesses.opencode import adapter, origin, read_context
from git_harness.harnesses.opencode.api import APIError
from git_harness.harnesses.opencode.history import VERSION, decode
from git_harness.history import (
    EventKind,
    MessageContent,
    PortableEvent,
    ProjectionBoundary,
    Provenance,
    Role,
)
from git_harness.processes import ProcessIdentity


@pytest.fixture(params=["linux", "darwin"])
def writer(request, workspace, monkeypatch, fake_clock):
    monkeypatch.setattr(activation, "time", SimpleNamespace(monotonic=fake_clock.monotonic))
    events = (
        PortableEvent(
            "original",
            Provenance("fixture", "A", 0),
            EventKind.MESSAGE,
            MessageContent("same 世界\nportable context"),
            Role.USER,
        ),
    )
    tested_platform = request.param
    request = WriteHistoryRequest(
        workspace.work, workspace.environment, events, ProjectionBoundary(1, 1, "original"), 1
    )
    backend = ProcessIdentity(os.getpid(), psutil.Process().create_time())
    selected = {
        "version": 1,
        "mode": "managed",
        "service_file": str(workspace.work / "service.json"),
        "database": str(workspace.work / "opencode.db"),
    }
    attempts = []

    class Client:
        def import_history(self, payload, cwd, timeout):
            value = json.loads(payload)
            assert cwd == request.launch_directory and timeout > 0
            attempts.append(value)
            return decode(payload, value["info"]["id"], cwd, native_version=VERSION)

    client = Client()
    seen = []
    monkeypatch.setattr(
        origin,
        "destination",
        lambda environment: (seen.append(dict(environment)), (selected, client, backend))[1],
    )
    checks = []
    monkeypatch.setattr(origin, "recheck", lambda *args: checks.append(args))
    monkeypatch.setattr(adapter, "sys", SimpleNamespace(platform=tested_platform))
    monkeypatch.setattr(adapter.platform, "machine", lambda: "x86_64")
    return request, selected, backend, client, attempts, seen, checks


def test_public_writer_returns_fresh_native_id_exact_projection_and_read_context(writer):
    request, selected, backend, _, attempts, seen, checks = writer
    first = adapter.Adapter().write_history(request)
    second = adapter.Adapter().write_history(request)
    assert first.verified and first.projection == request.projection
    assert first.session.session_id != second.session.session_id
    assert first.session.launch_directory == request.launch_directory
    assert first.session.owner is None and first.session.enrollment is None
    context = read_context.parse(first.session.history_context, first.session.session_id)
    assert context.origin == selected and context.projection == request.projection
    assert context.imported_cursor.record_count == 1
    assert context.imported_cursor.session_id == first.session.session_id
    assert len(attempts) == len(seen) == len(checks) == 2
    assert attempts[0]["messages"][0]["text"] == request.events[0].content.text
    assert any(loss.reason == "opencode.added_timestamp" for loss in first.losses)
    assert seen == [dict(request.environment)] * 2
    assert "password" not in first.session.history_context


@pytest.mark.parametrize("mode", ["preview", "unrepresentable", "no-profile"])
def test_no_write_cases_return_defined_unsupported_before_api_attempt(writer, monkeypatch, mode):
    request, _, _, _, attempts, seen, _ = writer
    if mode == "preview":
        request = replace(request, dry_run=True)
    elif mode == "unrepresentable":
        request = replace(request, events=())
    else:
        monkeypatch.setattr(
            origin, "destination", lambda environment: (_ for _ in ()).throw(FileNotFoundError())
        )
    result = adapter.Adapter().write_history(request)
    assert isinstance(result, Unsupported) and not attempts
    assert not seen


@pytest.mark.parametrize("mode", ["api", "post-origin", "deadline"])
def test_unknown_write_result_is_uncertain_and_never_retried(writer, monkeypatch, mode, fake_clock):
    request, _, _, client, attempts, _, _ = writer
    original = client.import_history

    def import_history(*args):
        result = original(*args)
        if mode == "api":
            raise APIError("synthetic ambiguous native result", ambiguous=True)
        if mode == "deadline":
            fake_clock.advance(0.03)
        return result

    monkeypatch.setattr(client, "import_history", import_history)
    if mode == "post-origin":
        monkeypatch.setattr(
            origin,
            "recheck",
            lambda *args: (_ for _ in ()).throw(APIError("changed native origin")),
        )
    if mode == "deadline":
        request = replace(request, timeout=0.01)
    with pytest.raises(GitHarnessError) as error:
        adapter.Adapter().write_history(request)
    assert error.value.exit_code == 5 and len(attempts) == 1


def test_memory_writer_context_retains_actual_live_backend_instance(writer):
    request, selected, backend, _, _, _, _ = writer
    selected["database"] = ":memory:"
    result = adapter.Adapter().write_history(request)
    assert (
        read_context.parse(result.session.history_context, result.session.session_id).instance
        == backend
    )
