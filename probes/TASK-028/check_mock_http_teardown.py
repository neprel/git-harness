"""Ordinary known-client mock teardown controls, not a hosted Native diagnosis."""

import ast
import errno
import inspect
import json
import socket
import sys
import threading
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

assert Path.cwd().name == "works"
after = sys.argv[1:] == ["--after"]
assert not sys.argv[1:] or after
sys.path.insert(0, str(Path.cwd()))
from tests.native.codex import capsule  # noqa: E402
from tests.support.offline_provider import Handler, offline_provider  # noqa: E402

tree = ast.parse(inspect.getsource(capsule.exercise))
proxy_class = next(
    node for node in ast.walk(tree) if isinstance(node, ast.ClassDef) and node.name == "RejectProxy"
)
scope = {"BaseHTTPRequestHandler": BaseHTTPRequestHandler, "proxy_requests": []}
exec(compile(ast.Module(body=[proxy_class], type_ignores=[]), "actual-proxy-class", "exec"), scope)
Proxy = scope["RejectProxy"]
cleanup = []
for node in ast.walk(tree):
    if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
        call = node.value.func
        if (
            isinstance(call, ast.Attribute)
            and isinstance(call.value, ast.Name)
            and (call.value.id, call.attr)
            in {("proxy", "shutdown"), ("proxy", "server_close"), ("proxy_thread", "join")}
        ):
            cleanup.append(node)
assert len(cleanup) == 3


@contextmanager
def actual_proxy():
    proxy = ThreadingHTTPServer(("127.0.0.1", 0), Proxy)
    proxy_thread = threading.Thread(target=proxy.serve_forever)
    proxy_thread.start()
    try:
        yield proxy
    finally:
        exec(
            compile(ast.Module(body=cleanup, type_ignores=[]), "actual-proxy-cleanup", "exec"),
            {"proxy": proxy, "proxy_thread": proxy_thread},
        )
        assert not proxy_thread.is_alive()


def exercise(mode):
    accepted, stop_feed, closing = threading.Event(), threading.Event(), threading.Event()
    first_sent = threading.Event()
    handlers, failures, sent = [], [], []
    handler = Proxy if mode == "proxy_idle" else Handler
    original_setup = handler.setup

    def setup(self):
        original_setup(self)
        handlers.append(threading.current_thread())
        accepted.set()

    with patch.object(handler, "setup", setup):
        context = actual_proxy() if mode == "proxy_idle" else offline_provider()
        server = context.__enter__()
        # EOF after the controlled client release can cause a BrokenPipeError;
        # suppress only that diagnostic print, without changing thread cleanup.
        server.handle_error = lambda *_: None
        client = socket.create_connection(server.server_address, timeout=1)
        client.settimeout(1)
        feeder = None
        assert accepted.wait(2) and len(handlers) == 1

        def feed():
            while not stop_feed.is_set():
                try:
                    client.sendall(b"G")
                except OSError as error:
                    assert after and error.errno in {errno.EPIPE, errno.ECONNRESET, errno.ENOTCONN}
                    return
                sent.append(True)
                first_sent.set()
                stop_feed.wait(0.05)

        if mode == "provider_partial_line":
            feeder = threading.Thread(target=feed)
            feeder.start()
            assert first_sent.wait(1)

        def close():
            closing.set()
            try:
                context.__exit__(None, None, None)
            except BaseException as error:
                failures.append(type(error).__name__)

        teardown = threading.Thread(target=close)
        teardown.start()
        assert closing.wait(1)
        teardown.join(1.4)
        blocked = teardown.is_alive()
        handler_alive = handlers[0].is_alive()
        try:
            if mode == "provider_partial_line":
                if after:
                    assert not blocked and not handler_alive
                else:
                    assert blocked and handler_alive and len(sent) >= 10
            elif mode == "provider_idle":
                assert not blocked and not handler_alive
            else:
                assert not blocked and handler_alive and handlers[0].daemon
        finally:
            stop_feed.set()
            if feeder is not None:
                feeder.join(1)
                assert not feeder.is_alive()
            try:
                client.shutdown(socket.SHUT_RDWR)
            except OSError as error:
                assert error.errno == errno.ENOTCONN
            finally:
                client.close()
            teardown.join(2)
            handlers[0].join(2)
        assert not failures and not teardown.is_alive() and not handlers[0].is_alive()
        return {
            "mode": mode,
            "handler_daemon": handlers[0].daemon,
            "teardown_blocked_after_socket_timeout_window": blocked,
            "handler_alive_at_observation": handler_alive,
            "controlled_client_release_joins_every_known_thread": True,
        }


results = [exercise(mode) for mode in ("proxy_idle", "provider_idle", "provider_partial_line")]

print(
    json.dumps(
        {
            "controls": results,
            "owned_connection_fix": after,
            "proxy_source_class_and_cleanup_executed": True,
            "existing_provider_read_timeout_seconds": 1,
            "native_client_invocations": 0,
            "hosted_failure_cause_established": False,
        },
        indent=2,
    )
)
