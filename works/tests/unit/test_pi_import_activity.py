"""Copied history never supplies current SDK availability or SEND authority."""

import pytest

from git_harness.delivery import DeliveryStatus
from git_harness.harnesses.base import Activity, ProbeRequest, SendRequest
from git_harness.harnesses.pi import managed, native, protocol, storage
from git_harness.history import HistoryConflict
from tests.unit.test_pi_storage import incoming as incoming


@pytest.mark.parametrize("file_state", ["complete", "missing", "extended"])
def test_import_history_is_not_sdk_or_send_authority(incoming, monkeypatch, file_state):
    written = storage.materialize(incoming)
    selected = written.session
    path = selected.history_path
    if file_state == "missing":
        path.unlink()
    elif file_state == "extended":
        path.write_bytes(path.read_bytes() + b"\n")
    before = path.read_bytes() if path.exists() else None
    monkeypatch.setattr(native, "supported_platform", lambda: True)

    def unavailable(*args):
        raise HistoryConflict("synthetic SDK is not current")

    monkeypatch.setattr(managed, "current", unavailable)
    monkeypatch.setattr(storage, "read_checkpoint", lambda *args: pytest.fail("history probe"))
    state = managed.ManagedAdapter().probe(ProbeRequest(selected, 2))
    assert state.available is None and state.status is Activity.UNKNOWN
    assert not state.safe_queue and not state.safe_terminal
    monkeypatch.setattr(protocol.socket, "socket", lambda *args: pytest.fail("candidate SDK write"))
    result = managed.ManagedAdapter().send(SendRequest(selected, "literal", 2, None))
    assert result.status is DeliveryStatus.UNAVAILABLE
    assert (path.read_bytes() if path.exists() else None) == before
