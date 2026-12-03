"""Ordinary actual Ingress counter: optional HTTP reverse lookup, fixed loopback."""

import http.client
import json
import socket
from http.server import HTTPServer
import sys
import threading
from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path.cwd()))
from git_harness import activation
from git_harness.harnesses.claude import channel_binding, channel_server


class OriginalIngress(channel_server.Ingress):
    server_bind = HTTPServer.server_bind


FixedIngress = channel_server.Ingress


rows = []
original = OriginalIngress
for kind in ("slow", "forbidden"):
    for server_type in (original, FixedIngress):
        clock, calls = [0], {"lookup": 0, "capture": 0, "publish": 0}
        stopped, ready = threading.Event(), threading.Event()
        ready.set()
        wire = SimpleNamespace(ready=ready, failed=False)

        def lookup(host):
            assert host == "127.0.0.1"
            calls["lookup"] += 1
            if kind == "forbidden":
                raise OSError("controlled lookup refused")
            clock[0] += 16
            return host

        def capture(timeout):
            assert timeout == 15
            calls["capture"] += 1
            return object()

        def publish(*args):
            calls["publish"] += 1
            stopped.set()
            return object()

        output = StringIO()
        with patch.object(activation.time, "monotonic", lambda: clock[0]), \
             patch.object(socket, "getfqdn", lookup), \
             patch.object(channel_server, "Ingress", server_type), \
             patch.object(channel_binding, "capture", capture), \
             patch.object(channel_binding, "publish", publish), redirect_stderr(output):
            channel_server.serve(wire, stopped)
        fixed = server_type is FixedIngress
        assert stopped.is_set() and wire.failed is not fixed
        assert calls == {"lookup": 0 if fixed else 1, "capture": int(fixed), "publish": int(fixed)}
        rows.append({"resolver": kind, "fixed_bind": fixed, "wire_failed": wire.failed,
                     "calls": calls, "same_publication_budget_seconds": 15,
                     "same_ready_and_total_caps": True})

with patch.object(socket, "getfqdn", side_effect=AssertionError("lookup unnecessary")):
    with FixedIngress(SimpleNamespace()) as server:
        assert server.server_name == "127.0.0.1" and server.server_port == server.server_address[1]
        assert server.server_address[0] == "127.0.0.1" and not server.allow_reuse_address
        worker = threading.Thread(target=server.handle_request)
        worker.start()
        connection = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=2)
        try:
            connection.request("POST", server.path + "/probe", "{}", {"Content-Type": "application/json"})
            response = connection.getresponse()
            assert response.status == 200 and json.loads(response.read()) == {"status": "unavailable"}
            assert response.getheader("Connection") == "close"
        finally:
            connection.close()
            worker.join(3)
            assert not worker.is_alive()
    assert server.socket.fileno() == -1
print(json.dumps({"observations": rows, "actual_Handler_HTTP_200_unavailable": True,
                  "loopback_port_path_binding_and_normal_close_preserved": True,
                  "native_invocations": 0,
                  "qualification": "ordinary actual Ingress/HTTP counter with controlled resolver; not hosted DNS timing proof"}, indent=2))
