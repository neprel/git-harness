"""Existing deterministic provider envelopes with the cycle's strict context oracle."""

import json
import threading
from contextlib import contextmanager
from urllib.parse import urlsplit

from tests.native.antigravity import protocol as gemini
from tests.native.cycle_protocol import State
from tests.support.offline_provider import Handler, OfflineProvider, Step, strict_object


class CycleHandler(Handler):
    def do_GET(self):  # noqa: N802
        if self.path == "/v1beta/models":
            with self.server.lock:
                if self.server.discoveries or self.headers.get("x-goog-api-key") != "local-dummy":
                    return self.reject(400, "cycle_model_discovery_refused")
                self.server.discoveries += 1
            # Same one-model DTO as accepted TASK-026 identity fixture. It is
            # destination configuration, not model selection copied in history.
            return self.json(
                {
                    "models": [
                        {
                            "name": "models/" + gemini.MODEL,
                            "displayName": "Gemini 3.1 Pro (Low)",
                            "supportedGenerationMethods": [
                                "generateContent",
                                "streamGenerateContent",
                            ],
                        }
                    ]
                }
            )
        return super().do_GET()

    def reply(self, body, protocol, sequence):
        try:
            value = self.server.state.admit(body, protocol)
        except (ValueError, TypeError, KeyError, AttributeError):
            self.reject(400, "cycle_context_refused")
            return
        method = getattr(super(), "_" + protocol)
        method(body, Step(text=value), sequence)

    def _responses(self, body, step, sequence):
        self.reply(body, "responses", sequence)

    def _messages(self, body, step, sequence):
        self.reply(body, "messages", sequence)

    def _chat(self, body, step, sequence):
        self.reply(body, "chat", sequence)

    def do_POST(self):  # noqa: N802
        if self.path.startswith("/v1beta/"):
            return self.gemini()
        return super().do_POST()

    def gemini(self):
        try:
            if (
                self.headers.get("x-goog-api-key") != "local-dummy"
                or self.headers.get("Transfer-Encoding")
                or len(self.headers.get_all("Content-Length", [])) != 1
                or self.headers.get_content_type() != "application/json"
            ):
                raise ValueError
            length = int(self.headers["Content-Length"])
            if not 0 < length <= self.server.max_body:
                raise ValueError
            raw = self.rfile.read(length)
            if len(raw) != length:
                raise ValueError
            with self.server.lock:
                if len(self.server.requests) >= self.server.max_requests:
                    raise ValueError
                body = json.loads(raw, object_pairs_hook=strict_object)
                self.server.requests.append((self.path, body))
            if self.path == gemini.AUX + "?alt=sse":
                reply = self.server.state.admit_gemini_title(raw)
            elif self.path in (
                gemini.PREFIX + ":generateContent",
                gemini.PREFIX + ":streamGenerateContent?alt=sse",
            ):
                reply = self.server.state.admit(body, "gemini")
            else:
                raise ValueError
        except (ValueError, TypeError, KeyError, UnicodeError):
            self.reject(400, "cycle_gemini_refused")
            return
        value = gemini.candidate(reply)
        if urlsplit(self.path).query == "alt=sse":
            data = ("data: " + json.dumps(value) + "\n\n").encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        else:
            self.json(value)


@contextmanager
def provider():
    # Five receiving Main + four known bounded optional titles. Initial Codex
    # source loads its controlled fixture without a fabricated discovery turn.
    server = OfflineProvider((), 4 * 1024**2, 9)
    server.RequestHandlerClass = CycleHandler
    server.state = State()
    server.discoveries = 0
    thread = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.01})
    thread.start()
    try:
        yield server
    finally:
        server.release.set()
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)
        assert not thread.is_alive(), "cycle mock did not terminate"
