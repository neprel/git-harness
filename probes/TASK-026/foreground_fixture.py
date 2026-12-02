"""Bounded Gemini fixture; no inference/outbound client and no body/auth logs.

Response shape adapted from xhluca/session-migrate tests/offline_provider.py,
revision fefb719088dc0157b16f071065daa30434a0b980, copyright (c)2026 xhluca,
MIT. See upstream/LICENSE. Changes: exact model/routes/seed, one response cap,
content-free request evidence and refusal of unknown requests.
Busy-only variant: first Main is held<=5s for one external API send.
Existing-TUI send variant: two controlled turns with preserved prior context;
one exact observed synthetic auxiliary receives a fixed local title; all others reject.
"""

import hashlib
import json
import threading
import time
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

SEED = "TASK026_NATIVE_CONTEXT_SEED"
SECOND = "TASK026_BUSY_SEND_Привет\nλ🙂"
TITLE = "TASK026 local title"
AUX_HASH = "410ed28cd2579c45e888c43fd9def54c96ea7e28bb48ce3ececd6b219a826417"
SECOND_REPLY = "TASK026_NATIVE_SEND_REPLY"
REPLY = "TASK026_NATIVE_CONTEXT_REPLY"
SELECTOR = "gemini-3.1-pro-low"
MODEL = "gemini-3.1-pro-preview"
LABEL = "Gemini 3.1 Pro (Low)"
AUX = "/v1beta/models/gemini-3.1-flash-lite-preview:streamGenerateContent"
KEY = "task026-local-dummy"
PREFIX = "/v1beta/models/" + MODEL


def candidate(reply=REPLY):
    return {
        "candidates": [
            {
                "content": {"role": "model", "parts": [{"text": reply}]},
                "finishReason": "STOP",
                "index": 0,
            }
        ],
        "usageMetadata": {"promptTokenCount": 10, "candidatesTokenCount": 3, "totalTokenCount": 13},
        "modelVersion": MODEL,
        "responseId": "task026-fixed-response",
    }


def marker_count(value, marker):
    # Count decoded strings: JSON escaping changes literal Unicode/newline bytes.
    if isinstance(value, str):
        return value.count(marker)
    if isinstance(value, list):
        return sum(marker_count(item, marker) for item in value)
    if isinstance(value, dict):
        return sum(marker_count(item, marker) for item in value.values())
    return 0


def validate_seed(value, turn=0):
    from busy_probe import DRAFT
    from resume_fixture import validate_context

    if marker_count(value, DRAFT):
        raise ValueError("unsubmitted draft entered request")
    return validate_context(value, turn)


def classify(value):
    from busy_probe import DRAFT
    from resume_fixture import classify as current

    result = current(value)
    result["unsubmitted_draft_occurrences"] = marker_count(value, DRAFT)
    return result


class Handler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(2)

    def log_message(self, *args):
        pass

    def answer(self, status, value, content_type="application/json"):
        if status == 200 and self.path.startswith(PREFIX + ":") and self.server.main == 1:
            self.server.first_main_wait_started = time.monotonic()
            self.server.first_main_blocked.set()
            released = self.server.release_first_main.wait(5)
            self.server.first_main_blocked.clear()
            if not released:
                return self.reject("first Main release timeout")
        raw = value if isinstance(value, bytes) else json.dumps(value).encode()
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(raw)

    def reject(self, reason):
        if len(self.server.rejected) < 16:
            entry = {"method": self.command, "path": urlsplit(self.path).path, "reason": reason}
            diagnostic = getattr(self, "request_diagnostic", None)
            if diagnostic is not None:
                entry["diagnostic"] = diagnostic
            self.server.rejected.append(entry)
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
                        "displayName": LABEL,
                        "supportedGenerationMethods": ["generateContent", "streamGenerateContent"],
                    }
                ]
            },
        )

    def do_POST(self):
        if self.headers.get("Host") != f"127.0.0.1:{self.server.server_port}":
            return self.reject("wrong host")
        parts = urlsplit(self.path)
        auxiliary = parts.path == AUX and parts.query == "alt=sse"
        if not auxiliary and self.path not in (
            PREFIX + ":generateContent",
            PREFIX + ":streamGenerateContent?alt=sse",
        ):
            return self.reject("unknown path or query")
        if self.headers.get("x-goog-api-key") != KEY:
            return self.reject("wrong key or response budget exhausted")
        self.request_diagnostic = {"stage": "content_length"}
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 1024 * 1024:
                raise ValueError("finite request required")
            self.request_diagnostic["stage"] = "body_read"
            raw = self.rfile.read(length)
            if len(raw) != length:
                raise ValueError("short request")
            self.request_diagnostic.update(
                stage="json_parse", bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()
            )
            value = json.loads(raw)
            self.request_diagnostic["stage"] = "structure"
            structure = classify(value)
            self.request_diagnostic["structure"] = structure
            self.request_diagnostic["seed_occurrences"] = json.dumps(
                value, ensure_ascii=False
            ).count(SEED)
            if not auxiliary:
                self.request_diagnostic["stage"] = "semantic_seed_validation"
                turn = self.server.main
                validate_seed(value, turn)
        except (ValueError, UnicodeError, RecursionError) as error:
            reasons = {
                "contents required": "contents_required",
                "unique second user required": "unique_second_user",
                "prior context required": "prior_context",
                "finite initial contents required": "finite_initial_contents",
                "exact final synthetic user turn required": "exact_final_user_turn",
                "no prior assistant turn authorized": "prior_assistant_turn",
                "one seed occurrence required": "seed_count",
                "standard content role required": "content_role",
                "bounded standard parts required": "parts_bound",
                "standard part object required": "part_object",
                "text must be string": "text_type",
                "final user role required": "final_user_role",
                "unique seed in final user text required": "final_user_seed",
                "fixture reply forbidden in request": "fixture_reply",
            }
            self.request_diagnostic["condition"] = reasons.get(str(error), "parse_or_structure")
            return self.reject("request validation failed")
        if auxiliary:
            # Exact previously observed synthetic request, not wildcard/model work.
            if len(raw) != 847 or hashlib.sha256(raw).hexdigest() != AUX_HASH:
                return self.reject("unobserved auxiliary request")
            with self.server.budget:
                if self.server.auxiliary >= 1:
                    return self.reject("fixed title response budget exhausted")
                self.server.auxiliary += 1
            self.server.fixed_auxiliary.append(
                {
                    "method": "POST",
                    "path": parts.path,
                    "bytes": len(raw),
                    "sha256": hashlib.sha256(raw).hexdigest(),
                    "status": 200,
                    "purpose": "conversation_title_generation",
                    "received_at_ns": time.time_ns(),
                }
            )
            response = candidate(TITLE)
            response["modelVersion"] = "gemini-3.1-flash-lite-preview"
            if parts.query == "alt=sse":
                return self.answer(
                    200, ("data: " + json.dumps(response) + "\n\n").encode(), "text/event-stream"
                )
            return self.answer(200, response)
        if not self.server.main_ready.is_set():
            return self.reject("Main before verified composer submission")
        with self.server.budget:
            if self.server.main >= 2 or self.server.main != turn:
                return self.reject("response budget exhausted")
            if turn == 1 and not self.server.send_ready.is_set():
                return self.reject("second Main before owned send")
            self.server.main += 1
        self.server.requests.append(
            {
                "path": self.path,
                "bytes": len(raw),
                "sha256": hashlib.sha256(raw).hexdigest(),
                "structure": structure,
                "received_at_ns": time.time_ns(),
            }
        )
        response = candidate(REPLY if turn == 0 else SECOND_REPLY)
        if ":streamGenerateContent" in self.path:
            return self.answer(
                200, ("data: " + json.dumps(response) + "\n\n").encode(), "text/event-stream"
            )
        self.answer(200, response)

    def do_PUT(self):
        self.reject("method not allowed")

    do_HEAD = do_PATCH = do_DELETE = do_OPTIONS = do_PUT


@contextmanager
def fixture(handler=Handler):
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    server.main, server.discovery, server.requests, server.rejected = 0, 0, [], []
    server.auxiliary, server.fixed_auxiliary = 0, []
    server.first_main_blocked = threading.Event()
    server.release_first_main = threading.Event()
    server.release_first_main.set()
    server.send_ready = threading.Event()
    server.main_ready = threading.Event()
    server.refused = threading.Event()
    server.budget = threading.Lock()
    server.timeout = 2
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield server
    finally:
        server.release_first_main.set()
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)
