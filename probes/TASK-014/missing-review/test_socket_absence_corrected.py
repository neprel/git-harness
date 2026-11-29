"""Corrected boundary: socket loss cannot hide existing transcript bytes."""
import errno
import pytest
from git_harness.harnesses.base import ReadHistoryRequest
from git_harness.harnesses.pi import managed, protocol, storage
from git_harness.history import HistoryConflict
from tests.unit.test_pi_managed import scope as scope

def test_socket_loss_then_owner_exit_preserves_existing_history_as_uncertain(scope, monkeypatch):
    session, _, native_file, _ = scope
    original = native_file.read_bytes()
    alive = iter([True, False])
    monkeypatch.setattr(storage, "process_alive", lambda identity: next(alive))
    def vanished_socket(*args, **kwargs):
        raise FileNotFoundError(errno.ENOENT, "socket retired during shutdown", session.endpoints["socket"])
    monkeypatch.setattr(protocol, "exchange", vanished_socket)
    with pytest.raises(HistoryConflict, match="transcript absence"):
        managed.ManagedAdapter().read_history(ReadHistoryRequest(session, 2))
    assert native_file.is_file() and native_file.read_bytes() == original
