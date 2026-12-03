"""One bounded callback; main-thread PTY service with Pi error/join precedence."""

import threading
from types import SimpleNamespace

import pytest

from tests.native.claude.controller import _with_pty_pump


@pytest.mark.parametrize(
    "callback_fails,pump_fails", [(False, False), (True, False), (False, True), (True, True)]
)
def test_callback_once_on_worker_pump_on_main_original_errors_and_join(callback_fails, pump_fails):
    main = threading.current_thread()
    workers, calls = [], []
    pumped = threading.Event()
    callback_error, pump_error = KeyboardInterrupt("callback"), ValueError("pump")
    value = object()

    def callback(argument):
        workers.append(threading.current_thread())
        calls.append(argument)
        assert pumped.wait(2)
        if callback_fails:
            raise callback_error
        return value

    def pump():
        assert threading.current_thread() is main
        pumped.set()
        if pump_fails:
            raise pump_error

    view = SimpleNamespace(status=None, master=1, pump=pump)
    if callback_fails or pump_fails:
        expected = callback_error if callback_fails else pump_error
        with pytest.raises(type(expected)) as caught:
            _with_pty_pump(view, callback, value)
        assert caught.value is expected
    else:
        assert _with_pty_pump(view, callback, value) is value
    assert calls == [value] and workers[0] is not main and not workers[0].is_alive()


def test_no_view_preserves_direct_callback_thread():
    main = threading.current_thread()
    assert _with_pty_pump(None, threading.current_thread) is main


@pytest.mark.parametrize("status,master", [(0, 1), (None, -1)])
def test_inactive_view_never_pumped_and_callback_joined(status, master):
    workers = []

    def callback():
        workers.append(threading.current_thread())
        return 7

    view = SimpleNamespace(status=status, master=master, pump=lambda: pytest.fail("inactive pump"))
    assert _with_pty_pump(view, callback) == 7
    assert not workers[0].is_alive()
