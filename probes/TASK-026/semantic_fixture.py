"""Bounded Gemini fixture; no inference/outbound client and no body/auth logs.

Response shape adapted from xhluca/session-migrate tests/offline_provider.py,
revision fefb719088dc0157b16f071065daa30434a0b980, copyright (c)2026 xhluca,
MIT. See upstream/LICENSE. Changes: exact model/routes/seed, one response cap,
content-free request evidence and refusal of unknown requests.
Semantic variant: standard Gemini text extraction and bounded rejection evidence.
Composer-first variant: normal catalog model; one negative-only known auxiliary.
"""

import hashlib
import json
import threading
import time
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

SEED = "TASK026_NATIVE_CONTEXT_SEED"
REPLY = "TASK026_NATIVE_CONTEXT_REPLY"
SELECTOR = "gemini-3.8-flash-low"
MODEL = "gemini-3.8-flash"
LABEL = "Gemini 3.8 Flash (Low)"
AUX = "/v1beta/models/gemini-3.1-flash-lite-preview:streamGenerateContent"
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
    """Normalize standard Gemini text parts; bind only our unique final user seed.

    Content/parts traversal adapts upstream tests/test_antigravity_native.py
    (same MIT revision/notice above); never serialize private text into evidence.
    """
    if not isinstance(value, dict) or not isinstance(value.get("contents"), list):
        raise ValueError("contents required")
    contents = value["contents"]
    if not 1 <= len(contents) <= 8:
        raise ValueError("finite initial contents required")
    for content in contents:
        if not isinstance(content, dict) or content.get("role", "user") not in (
            "",
            "user",
            "model",
        ):
            raise ValueError("standard content role required")
        parts = content.get("parts")
        if not isinstance(parts, list) or not 1 <= len(parts) <= 64:
            raise ValueError("bounded standard parts required")
        for part in parts:
            if not isinstance(part, dict) or not part:
                raise ValueError("standard part object required")
            if "text" in part and not isinstance(part["text"], str):
                raise ValueError("text must be string")
    if contents[-1].get("role", "user") not in ("", "user"):
        raise ValueError("final user role required")
    final_text = "\n".join(part["text"] for part in contents[-1]["parts"] if "text" in part)
    if final_text.count(SEED) != 1:
        raise ValueError("unique seed in final user text required")
    encoded = json.dumps(value, ensure_ascii=False)
    if encoded.count(SEED) != 1:
        raise ValueError("one seed occurrence required")
    if REPLY in encoded:
        raise ValueError("fixture reply forbidden in request")


def classify(value):
    """Only fixed vocabulary, counts, hashes and exact controlled-token presence."""
    if not isinstance(value, dict):
        raise ValueError("object required")
    known = {
        "contents",
        "systemInstruction",
        "generationConfig",
        "tools",
        "toolConfig",
        "safetySettings",
    }
    rows = value.get("contents", [])
    if not isinstance(rows, list) or len(rows) > 64:
        raise ValueError("bounded contents required")
    result = []
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("content object required")
        parts = row.get("parts", [])
        if (
            not isinstance(parts, list)
            or len(parts) > 64
            or not all(isinstance(x, dict) for x in parts)
        ):
            raise ValueError("bounded parts required")
        role = row.get("role")
        result.append(
            {
                "role": role if role in ("user", "model", "system") else "other",
                "parts": [
                    {"text": isinstance(x.get("text"), str), "fields": len(x)} for x in parts
                ],
            }
        )
    encoded = json.dumps(value, ensure_ascii=False)
    return {
        "top_keys": sorted(known.intersection(value)),
        "other_top_keys": len(set(value) - known),
        "contents": result,
        "has_seed": SEED in encoded,
        "has_reply": REPLY in encoded,
    }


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
        auxiliary = parts.path == AUX and parts.query in ("", "alt=sse")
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
                validate_seed(value)
        except (ValueError, UnicodeError, RecursionError) as error:
            reasons = {
                "contents required": "contents_required",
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
            with self.server.budget:
                if self.server.auxiliary:
                    return self.reject("duplicate known negative request")
                self.server.auxiliary += 1
            self.server.negative.append(
                {
                    "method": "POST",
                    "path": parts.path,
                    "query_keys": sorted(parse_qs(parts.query)),
                    "bytes": len(raw),
                    "sha256": hashlib.sha256(raw).hexdigest(),
                    "structure": structure,
                    "status": 400,
                    "received_at_ns": time.time_ns(),
                    "purpose": "unknown",
                }
            )
            return self.answer(
                400,
                {
                    "error": {
                        "code": 400,
                        "message": "TASK026 known negative fixture",
                        "status": "INVALID_ARGUMENT",
                    }
                },
            )
        if not self.server.main_ready.is_set():
            return self.reject("Main before verified composer submission")
        with self.server.budget:
            if self.server.main:
                return self.reject("response budget exhausted")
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
    server.auxiliary, server.negative = 0, []
    server.main_ready = threading.Event()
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
