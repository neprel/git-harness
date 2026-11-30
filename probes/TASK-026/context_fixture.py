"""Bounded Gemini fixture; no inference/outbound client and no body/auth logs.

Response shape adapted from xhluca/session-migrate tests/offline_provider.py,
revision fefb719088dc0157b16f071065daa30434a0b980, copyright (c)2026 xhluca,
MIT. See upstream/LICENSE. Changes: exact model/routes/seed, one response cap,
content-free request evidence and refusal of unknown requests.
"""

import hashlib
import json
import threading
import time
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

SEED = "TASK026_NATIVE_CONTEXT_SEED"
REPLY = "TASK026_NATIVE_CONTEXT_REPLY"
MODEL = "task026-fixture"
KEY = "task026-local-dummy"
PREFIX = "/v1beta/models/" + MODEL


def candidate():
    return {
        "candidates": [
            {
                "content": {"role": "model", "parts": [{"text": REPLY}]},
                "finishReason": "STOP",
                "index": 0,
            }
        ],
        "usageMetadata": {"promptTokenCount": 10, "candidatesTokenCount": 3, "totalTokenCount": 13},
        "modelVersion": MODEL,
        "responseId": "task026-fixed-response",
    }


def validate_seed(value):
    if not isinstance(value, dict) or not isinstance(value.get("contents"), list):
        raise ValueError("contents required")
    contents = value["contents"]
    if not contents or len(contents) > 8:
        raise ValueError("finite initial contents required")
    if contents[-1] != {"role": "user", "parts": [{"text": SEED}]}:
        raise ValueError("exact final synthetic user turn required")
    for row in contents[:-1]:
        if not isinstance(row, dict) or row.get("role") == "model":
            raise ValueError("no prior assistant turn authorized")
    if json.dumps(contents, ensure_ascii=False).count(SEED) != 1:
        raise ValueError("one seed occurrence required")


class Handler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(2)

    def log_message(self, *args):
        pass

    def answer(self, status, value, content_type="application/json"):
        raw = value if isinstance(value, bytes) else json.dumps(value).encode()
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(raw)

    def reject(self, reason):
        if len(self.server.rejected) < 16:
            self.server.rejected.append(
                {"method": self.command, "path": urlsplit(self.path).path, "reason": reason}
            )
        self.server.refused.set()
        self.answer(400, {"error": "unexpected fixture request"})

    def do_GET(self):
        if self.headers.get("Host") != f"127.0.0.1:{self.server.server_port}":
            return self.reject("wrong host")
        if self.path != "/v1beta/models":
            return self.reject("unknown or duplicate discovery")
        if self.headers.get("x-goog-api-key") != KEY:
            return self.reject("wrong synthetic key")
        with self.server.budget:
            if self.server.discovery:
                return self.reject("duplicate discovery")
            self.server.discovery += 1
        self.answer(
            200,
            {
                "models": [
                    {
                        "name": "models/" + MODEL,
                        "displayName": "TASK026 Fixture",
                        "supportedGenerationMethods": ["generateContent", "streamGenerateContent"],
                    }
                ]
            },
        )

    def do_POST(self):
        if self.headers.get("Host") != f"127.0.0.1:{self.server.server_port}":
            return self.reject("wrong host")
        if self.path not in (
            PREFIX + ":generateContent",
            PREFIX + ":streamGenerateContent?alt=sse",
        ):
            return self.reject("unknown path or query")
        if self.headers.get("x-goog-api-key") != KEY:
            return self.reject("wrong key or response budget exhausted")
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 1024 * 1024:
                raise ValueError("finite request required")
            raw = self.rfile.read(length)
            if len(raw) != length:
                raise ValueError("short request")
            value = json.loads(raw)
            validate_seed(value)
        except (ValueError, UnicodeError):
            return self.reject("request validation failed")
        with self.server.budget:
            if self.server.main:
                return self.reject("response budget exhausted")
            self.server.main += 1
        self.server.requests.append(
            {
                "path": self.path,
                "bytes": len(raw),
                "sha256": hashlib.sha256(raw).hexdigest(),
                "top_keys": sorted(value),
                "received_at_ns": time.time_ns(),
            }
        )
        response = candidate()
        if ":streamGenerateContent" in self.path:
            return self.answer(
                200, ("data: " + json.dumps(response) + "\n\n").encode(), "text/event-stream"
            )
        self.answer(200, response)

    def do_PUT(self):
        self.reject("method not allowed")

    do_HEAD = do_PATCH = do_DELETE = do_OPTIONS = do_PUT


@contextmanager
def fixture():
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    server.main, server.discovery, server.requests, server.rejected = 0, 0, [], []
    server.refused = threading.Event()
    server.budget = threading.Lock()
    server.timeout = 2
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield server
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)
