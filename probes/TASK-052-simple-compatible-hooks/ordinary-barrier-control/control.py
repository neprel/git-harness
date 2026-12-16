"""One ordinary proof of actual capsule handlers and provider exception cleanup."""

import ast
import json
import socket
import sys
import threading
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

WORKS = Path.cwd()
sys.path.insert(0, str(WORKS))
from tests.support import offline_provider as support

RESULTS = []


@pytest.mark.parametrize(
    "capsule,method,function,gate",
    [
        ("claude/capsule.py", "_messages", "messages", "allow-response"),
        ("claude/import_capsule.py", "_messages", "messages", "allow-response"),
        ("pi/capsule.py", "_chat", "fixed_chat", "release-main-1"),
    ],
)
def test_original_exception_waits_for_unreleased_file_barrier(
    tmp_path, monkeypatch, capsule, method, function, gate
):
    path = WORKS / "tests/native" / capsule
    tree = ast.parse(path.read_text())
    node = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == function)
    entered, ready, fail, joining, closed = [threading.Event() for _ in range(5)]
    original_error = RuntimeError("controlled controller error before normal release")
    errors, handlers, providers = [], [], []
    request = {"model": "fixed", "messages": [{"role": "user", "content": "synthetic"}]}

    def sleep(seconds):
        entered.set()  # Actual handler reached its original held-file loop.
        time.sleep(min(seconds, 0.005))

    namespace = {
        "output": tmp_path,
        "out": tmp_path,
        "json": json,
        "time": SimpleNamespace(sleep=sleep),
        "classes": {},
        "fixture": {},
        "admit": lambda *_: "main",
        "verify_main": lambda body, sequence: body == request and sequence == 1,
        "report": {},
        "original_messages": support.Handler._messages,
        "original_chat": support.Handler._chat,
        "Step": support.Step,
        "FIXED": "synthetic fixed answer",
        "title_reply": lambda *_: "synthetic title",
        "reject": lambda handler, *args: handler.reject(*args),
    }
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(path), "exec"), namespace)
    actual = namespace[function]

    def callback(handler, *args):
        thread = threading.current_thread()
        original_join = thread.join

        def join(timeout=None):
            joining.set()  # Actual ThreadingHTTPServer context calls this join.
            return original_join(timeout)

        thread.join = join
        handlers.append((thread, original_join))
        return actual(handler, *args)

    monkeypatch.setattr(support.Handler, method, callback)

    def operation():
        try:
            with support.offline_provider((support.Step(),), max_requests=1) as provider:
                providers.append(provider)
                ready.set()
                assert fail.wait(5), "ordinary test owner did not inject its error"
                raise original_error
        except BaseException as error:
            errors.append(error)
        finally:
            closed.set()

    worker = threading.Thread(target=operation)
    worker.start()
    client = None
    try:
        assert ready.wait(5), "ordinary provider did not start"
        provider = providers[0]
        client = socket.create_connection(provider.server_address, timeout=5)
        data = json.dumps(request).encode()
        route = "/v1/messages" if method == "_messages" else "/v1/chat/completions"
        client.sendall(
            f"POST {route} HTTP/1.1\r\nHost: localhost\r\nContent-Type: application/json\r\nContent-Length: {len(data)}\r\n\r\n".encode()
            + data
        )
        assert entered.wait(5), "actual capsule handler did not reach its file barrier"
        assert not (tmp_path / gate).exists()
        fail.set()
        assert joining.wait(5), "existing provider teardown did not enter actual handler join"
        assert provider.release.is_set()  # The generic cleanup Event already fired.
        assert not closed.is_set() and worker.is_alive()
        assert len(handlers) == 1 and handlers[0][0].is_alive()
        assert not handlers[0][0].daemon
        assert not (tmp_path / gate).exists()
        before_release = {
            "generic_event_set": True,
            "actual_handler_join_entered": True,
            "file_gate_absent": True,
            "context_returned": False,
            "handler_alive": True,
        }
    finally:
        (tmp_path / gate).touch()  # Ordinary proof owner always releases its fixture.
        fail.set()
        if client is not None:
            client.close()
        worker.join(5)
        for thread, original_join in handlers:
            original_join(5)
        assert not worker.is_alive(), "ordinary diagnostic cleanup did not complete"
        assert all(not thread.is_alive() for thread, _ in handlers)
    assert errors == [original_error] and errors[0] is original_error
    assert closed.is_set() and not providers[0]._connections
    RESULTS.append(
        {
            "capsule": str(path.relative_to(WORKS)),
            "actual_callback_line": node.lineno,
            "held_gate": gate,
            "before_owner_release": before_release,
            "original_exception_propagated_by_identity_after_release": True,
            "all_owned_threads_and_connections_clean": True,
            "Native_executed": False,
        }
    )


def teardown_module():
    Path(__file__).with_name("actual-results.json").write_text(json.dumps(RESULTS, indent=2) + "\n")
