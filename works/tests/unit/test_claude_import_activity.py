"""History/import data cannot grant current Native action authority."""

from dataclasses import replace

import pytest

from git_harness.delivery import DeliveryStatus
from git_harness.harnesses.base import ProbeRequest, SendRequest, WriteHistoryRequest
from git_harness.harnesses.claude import managed, metadata, storage
from git_harness.history import (
    EventKind,
    MessageContent,
    PortableEvent,
    ProjectionBoundary,
    Provenance,
    Role,
)
from git_harness.processes import ProcessIdentity
from git_harness.session import RuntimeOwner

pytestmark = pytest.mark.unit


@pytest.mark.parametrize("legacy", ["absent", "sidecar", "corrupt", "native-metadata"])
@pytest.mark.parametrize("address", [False, True])
def test_ownerless_history_never_grants_activity_or_submission(
    workspace, monkeypatch, legacy, address
):
    event = PortableEvent(
        "import-1",
        Provenance("fixture", "source", 0),
        EventKind.MESSAGE,
        MessageContent("exact 世界\nsecond line"),
        Role.USER,
    )
    written = storage.materialize(
        WriteHistoryRequest(
            workspace.work,
            workspace.environment,
            (event,),
            ProjectionBoundary(1, 1, "import-1"),
            5,
        )
    )
    assert written.verified and written.imported_events
    native = replace(
        written.session, endpoints={"socket": "/unverified/ordinary.sock"} if address else {}
    )
    home = storage.native_home(workspace.environment)
    if legacy in {"sidecar", "corrupt"}:
        sidecar = storage._sidecar_path(home, native.session_id)
        sidecar.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        sidecar.write_bytes(b"{corrupt old prefix" if legacy == "corrupt" else b'{"version":1}')
    elif legacy == "native-metadata":
        directory = home / "sessions"
        directory.mkdir(mode=0o700)
        (directory / "123.json").write_bytes(b'{"sessionId":"not-current-evidence"}')
    before = {
        path: (path.read_bytes(), path.stat().st_mtime_ns)
        for path in home.rglob("*")
        if path.is_file()
    }
    monkeypatch.setattr(managed.supervisor, "supported_platform", lambda: True)
    for module, name in (
        (storage, "read"),
        (storage, "_sidecar"),
        (metadata, "observe"),
        (managed, "read_registration"),
        (managed.inbox.socket, "socket"),
    ):
        monkeypatch.setattr(module, name, lambda *a, **k: pytest.fail("ownerless action lookup"))
    probe = managed.probe(ProbeRequest(native, 5))
    assert probe.available is None and probe.status == "unknown"
    assert not probe.safe_queue and not probe.safe_terminal
    expected = RuntimeOwner("different", ProcessIdentity(123, 1))
    result = managed.ManagedAdapter().send(SendRequest(native, "literal", 5, expected))
    assert result.status == DeliveryStatus.UNAVAILABLE
    assert {
        path: (path.read_bytes(), path.stat().st_mtime_ns)
        for path in home.rglob("*")
        if path.is_file()
    } == before
