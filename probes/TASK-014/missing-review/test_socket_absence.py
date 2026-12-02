"""Reviewer regression: socket absence is not native history absence."""
import errno
from git_harness.harnesses.base import ReadHistoryRequest, MissingHistory
from git_harness.harnesses.pi import managed, protocol, storage
from tests.unit.test_pi_managed import scope as scope


def test_socket_loss_then_owner_exit_cannot_report_existing_history_missing(scope, monkeypatch):
    session, _, native_file, _ = scope
    alive = iter([True, False])
    monkeypatch.setattr(storage, "process_alive", lambda identity: next(alive))
    def vanished_socket(*args, **kwargs):
        raise FileNotFoundError(errno.ENOENT, "socket retired during shutdown", session.endpoints["socket"])
    monkeypatch.setattr(protocol, "exchange", vanished_socket)
    result = managed.ManagedAdapter().read_history(ReadHistoryRequest(session, 2))
    assert native_file.is_file()
    assert not isinstance(result, MissingHistory), "existing transcript misclassified as missing after socket loss and owner exit"
