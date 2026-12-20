"""Actual mock-owned I/O cancellation and original-error preservation, no Native."""

import errno
import json
import socket
import subprocess
import threading
from types import SimpleNamespace

import pytest

from tests.support import offline_provider as support

pytestmark = pytest.mark.unit


def capture_server_thread(monkeypatch):
    threads = []

    def start(*args, **kwargs):
        thread = threading.Thread(*args, **kwargs)
        threads.append(thread)
        return thread

    monkeypatch.setattr(
        support,
        "threading",
        SimpleNamespace(Thread=start, Lock=threading.Lock, Event=threading.Event),
    )
    return threads


@pytest.mark.parametrize("provider_kind", ["ordinary", "cycle"])
@pytest.mark.parametrize("mode", ["idle", "partial_line", "partial_body", "pending_reply"])
def test_context_closes_only_its_accepted_io_and_joins_non_daemon_handlers(
    monkeypatch, tmp_path, mode, provider_kind
):
    from tests.native import cycle_provider

    server_threads = capture_server_thread(monkeypatch)
    accepted, replying, stop = threading.Event(), threading.Event(), threading.Event()
    handlers, errors = [], []
    original_setup = support.Handler.setup

    def setup(handler):
        original_setup(handler)
        assert handler.connection.gettimeout() is None
        handlers.append(threading.current_thread())
        accepted.set()

    monkeypatch.setattr(support.Handler, "setup", setup)
    if mode == "pending_reply":

        def pending(handler, *_):
            replying.set()
            assert handler.server.release.wait()

        handler = cycle_provider.CycleHandler if provider_kind == "cycle" else support.Handler
        monkeypatch.setattr(handler, "_chat", pending)
    progress = tmp_path / "cycle.json"
    context = (
        cycle_provider.provider(progress_report=progress)
        if provider_kind == "cycle"
        else support.offline_provider()
    )
    provider = context.__enter__()
    provider.handle_error = lambda *_: None  # Expected EOF during fixture cleanup.
    client = socket.create_connection(provider.server_address)
    feeder = None
    teardown = None
    closed = threading.Event()
    try:
        assert accepted.wait()
        if mode == "pending_reply":
            data = b'{"model":"fixture","messages":[{"role":"user","content":"fixed"}]}'
            client.sendall(
                b"POST /v1/chat/completions HTTP/1.1\r\nHost: localhost\r\n"
                b"Content-Type: application/json\r\nContent-Length: "
                + str(len(data)).encode()
                + b"\r\n\r\n"
                + data
            )
            assert replying.wait()
        elif mode == "partial_body":
            client.sendall(
                b"POST /v1/chat/completions HTTP/1.1\r\nHost: localhost\r\n"
                b"Content-Type: application/json\r\nContent-Length: 1024\r\n\r\n{"
            )
        elif mode == "partial_line":
            client.sendall(b"G")

        def feed():
            while not stop.wait(0.02):
                try:
                    client.sendall(b"x")
                except OSError:
                    return  # The mock can cancel its own pending I/O at teardown.

        if mode in {"partial_line", "partial_body"}:
            feeder = threading.Thread(target=feed)
            feeder.start()

        def close():
            try:
                context.__exit__(None, None, None)
            except BaseException as error:
                errors.append(error)
            finally:
                closed.set()

        teardown = threading.Thread(target=close)
        teardown.start()
        closed.wait()
        completed_without_client_release = True
    finally:
        stop.set()
        if feeder is not None:
            feeder.join()
        try:
            client.shutdown(socket.SHUT_RDWR)
        except OSError as error:
            assert error.errno == errno.ENOTCONN
        finally:
            client.close()
        if teardown is not None:
            teardown.join()
        else:
            context.__exit__(None, None, None)
        for handler in handlers:
            handler.join()
    assert completed_without_client_release and not errors
    assert len(server_threads) == len(handlers) == 1
    assert not server_threads[0].is_alive() and not handlers[0].is_alive()
    assert not handlers[0].daemon and provider.daemon_threads is False
    assert not provider._connections
    provider.server_close()  # A completed close is repeatable.
    if provider_kind == "cycle":
        assert json.loads(progress.read_text()) == {
            "result": "incomplete",
            "case": "shared-cycle",
            "phase": "provider-closed",
        }


@pytest.mark.parametrize("error_number", [None, errno.EBADF, errno.ENOTCONN, errno.EIO])
def test_owned_socket_snapshot_handles_finish_race_and_reports_real_errors(
    monkeypatch, error_number
):
    provider = support.OfflineProvider((), 1024, 2)
    failure = OSError(error_number, "private synthetic detail") if error_number else None
    calls = []

    class Connection:
        def __init__(self, name):
            self.name = name

        def shutdown(self, how):
            assert how == socket.SHUT_RDWR
            calls.append(self.name)
            # A handler finishes while server_close iterates its snapshot.
            with provider._connection_lock:
                provider._connections.discard(self)
            if self.name == "first" and failure is not None:
                raise failure

    first, second, foreign = [Connection(name) for name in ("first", "second", "foreign")]
    provider._connections.update((first, second))
    if error_number == errno.EIO:
        with pytest.raises(OSError) as caught:
            provider.server_close()
        assert caught.value is failure
    else:
        provider.server_close()
    assert sorted(calls) == ["first", "second"] and foreign not in provider._connections
    assert not provider._connections and provider.socket.fileno() == -1
    provider.server_close()


def test_constructor_bind_failure_keeps_original_error_and_closes_socket(monkeypatch):
    failure = OSError(errno.EADDRINUSE, "synthetic listener failure")
    sockets = []

    def fail(provider):
        sockets.append(provider.socket)
        raise failure

    monkeypatch.setattr(support.ThreadingHTTPServer, "server_bind", fail)
    with pytest.raises(OSError) as caught:
        support.OfflineProvider((), 1024, 2)
    assert caught.value is failure and sockets[0].fileno() == -1


@pytest.mark.parametrize("provider_kind", ["ordinary", "cycle"])
@pytest.mark.parametrize(
    "primary",
    [
        None,
        pytest.param(lambda: subprocess.TimeoutExpired(["ordinary-fixture"], 0.2), id="timeout"),
        pytest.param(lambda: RuntimeError("original failure"), id="runtime"),
        pytest.param(KeyboardInterrupt, id="interrupt"),
    ],
)
def test_cleanup_error_is_failure_and_cannot_replace_existing_exception(
    monkeypatch, tmp_path, primary, provider_kind
):
    from tests.native import cycle_provider

    primary = primary() if primary is not None else None
    server_threads = capture_server_thread(monkeypatch)
    original = support.OfflineProvider.server_close
    failure = OSError(errno.EIO, "private cleanup detail")

    def close(provider):
        original(provider)
        raise failure

    monkeypatch.setattr(support.OfflineProvider, "server_close", close)
    expected = failure if primary is None else primary
    progress = tmp_path / "cycle.json"
    context = (
        cycle_provider.provider(progress_report=progress)
        if provider_kind == "cycle"
        else support.offline_provider()
    )
    with pytest.raises(type(expected)) as caught, context:
        if primary is not None:
            raise primary
    assert caught.value is expected
    assert len(server_threads) == 1 and not server_threads[0].is_alive()
    if provider_kind == "cycle":
        assert json.loads(progress.read_text())["phase"] == "provider-join"
    if primary is not None:
        assert caught.value.__notes__ == ["Mock cleanup also raised OSError"]
        assert "private cleanup detail" not in caught.value.__notes__[0]
