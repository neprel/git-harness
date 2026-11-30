"""Reproduce exact10ea5dac framing/oneof defects; Python loopback only, Native0.
Run from works/: uv run --locked python ../probes/TASK-026/review_configured_response.py
"""
import hashlib
import json
import runpy
import subprocess
import sys
import tempfile
import threading
import types
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from types import SimpleNamespace

import psutil
from pytest import MonkeyPatch
from git_harness.harnesses.antigravity import native, runtime

code = subprocess.check_output([
    "git", "show", "10ea5dac:works/src/git_harness/harnesses/antigravity/native.py"
], text=True)
old = types.ModuleType("git_harness.harnesses.antigravity.review_exact_native")
old.__package__ = "git_harness.harnesses.antigravity"
sys.modules[old.__name__] = old
exec(compile(code, "exact10ea5dac_native", "exec"), old.__dict__)
fixture = runpy.run_path("tests/unit/test_antigravity_native.py")["current"].__wrapped__
entry = old.bytes_field(1, old.text_field(21, "current-model") + old.bytes_field(
    2, old.integer_field(1, 777)))
seen = []

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass
    def do_POST(self):
        self.rfile.read(int(self.headers["Content-Length"]))
        seen.append(self.path)
        self.send_response(200)
        self.send_header("Content-Type", "application/proto")
        if self.path.endswith(old._MODEL_CONFIG):
            self.send_header("Content-Length", str(len(entry)))
            self.end_headers()
            self.wfile.write(entry)
        else:
            self.send_header("Content-Length", "1")
            self.send_header("Connection", "close")
            self.end_headers()
            self.close_connection = True  # EOF without the declared byte.

server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
thread = threading.Thread(target=server.serve_forever, daemon=True)
thread.start()
try:
    with tempfile.TemporaryDirectory(prefix="task026-framing-review-") as temporary:
        with MonkeyPatch.context() as patch:
            session, process, _, log, _ = fixture(Path(temporary).resolve(), patch)
            log.write_text(log.read_text().replace("12345 for HTTP", str(server.server_port) + " for HTTP"))
            process.net_connections = lambda **kw: [SimpleNamespace(
                status=psutil.CONN_LISTEN,
                laddr=SimpleNamespace(ip="127.0.0.1", port=server.server_port))]
            old.SUPPORTED, old.PIN, old._process = True, native.PIN, native._process
            patch.setattr(runtime, "selected_model", lambda *args: "current-model")
            outcome = old.send_configured(session, "synthetic exact text", session.owner, 1)
            assert outcome.started and outcome.confirmed and len(seen) == 2
finally:
    server.shutdown()
    server.server_close()
    thread.join()
choice = old.integer_field(1, 777) + old.integer_field(2, 0)
ambiguous = old.bytes_field(1, old.text_field(21, "current-model") + old.bytes_field(2, choice))
assert old._catalog_config(ambiguous, "current-model")
print(json.dumps({"exact_source": "10ea5dac", "native_executions": 0,
    "truncated_send_falsely_confirmed": True, "model_plus_alias_zero_accepted": True}))
