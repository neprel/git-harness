"""Bounded Gemini fixture; no inference/outbound client and no body/auth logs.

Response shape adapted from xhluca/session-migrate tests/offline_provider.py,
revision fefb719088dc0157b16f071065daa30434a0b980, copyright (c)2026 xhluca,
MIT. See upstream/LICENSE. Changes: exact model/routes/seed, one response cap,
content-free request evidence and refusal of unknown requests.
Busy/partial-input variant: first Main is held<=5s for one external send.
Existing-TUI send variant: two controlled turns with preserved prior context;
known negative auxiliary up to2 per controlled turn/4total, purpose unknown.
"""

import hashlib
import json
import threading
import time
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

SEED = "TASK026_NATIVE_CONTEXT_SEED"
SECOND = "TASK026_BUSY_SEND_Привет\nλ🙂"
DRAFT = "TASK026_UNSUBMITTED_DRAFT"
SECOND_REPLY = "TASK026_NATIVE_SEND_REPLY"
REPLY = "TASK026_NATIVE_CONTEXT_REPLY"
SELECTOR = "gemini-3.8-flash-low"
MODEL = "gemini-3.8-flash"
LABEL = "Gemini 3.8 Flash (Low)"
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
    # Reuse captured standard Content/Parts validation for the first turn.
    import semantic_fixture as first

    if turn == 0:
        return first.validate_seed(value)
    if turn != 1:
        raise ValueError("response budget exhausted")
    # Validate the same shape without treating the preserved prior reply as an error.
    if not isinstance(value, dict) or not isinstance(value.get("contents"), list):
        raise ValueError("contents required")
    contents = value["contents"]
    if not 3 <= len(contents) <= 8:
        raise ValueError("prior context required")
    for content in contents:
        if (
            not isinstance(content, dict)
            or content.get("role", "user") not in ("", "user", "model")
            or not isinstance(content.get("parts"), list)
            or not 1 <= len(content["parts"]) <= 64
        ):
            raise ValueError("bounded standard parts required")
        for part in content["parts"]:
            if (
                not isinstance(part, dict)
                or not part
                or ("text" in part and not isinstance(part["text"], str))
            ):
                raise ValueError("standard part object required")

    def text(content):
        return "\n".join(part["text"] for part in content["parts"] if "text" in part)

    encoded = json.dumps(value, ensure_ascii=False)
    if (
        contents[-1].get("role", "user") not in ("", "user")
        or text(contents[-1]).count(SECOND) != 1
        or marker_count(value, SECOND) != 1
        or SECOND_REPLY in encoded
    ):
        raise ValueError("unique second user required")
    prior_user = any(
        row.get("role", "user") in ("", "user") and text(row).count(SEED) == 1
        for row in contents[:-1]
    )
    prior_model = any(
        row.get("role") == "model" and text(row).count(REPLY) == 1 for row in contents[:-1]
    )
    if not prior_user or not prior_model or encoded.count(SEED) != 1 or encoded.count(REPLY) != 1:
        raise ValueError("prior context required")


def auxiliary_turn(value):
    marker = SECOND if marker_count(value, SECOND) else SEED
    if marker_count(value, marker) != 1:
        raise ValueError("controlled auxiliary marker required")
    return int(marker == SECOND)


def classify(value):
    """Only fixed vocabulary, counts, hashes and exact controlled-token presence."""
    if not isinstance(value, dict):
        raise ValueError("object required")
    if marker_count(value, DRAFT):
        raise ValueError("unsubmitted draft reached provider")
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
                turn = self.server.main
                validate_seed(value, turn)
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
                try:
                    bucket = auxiliary_turn(value)
                except ValueError:
                    return self.reject("unbound auxiliary request")
                if self.server.auxiliary >= 4 or self.server.auxiliary_turns[bucket] >= 2:
                    return self.reject("known negative budget exhausted")
                self.server.auxiliary += 1
                self.server.auxiliary_turns[bucket] += 1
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
                    "controlled_turn": bucket,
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
def fixture():
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    server.main, server.discovery, server.requests, server.rejected = 0, 0, [], []
    server.auxiliary, server.negative = 0, []
    server.auxiliary_turns = [0, 0]
    server.first_main_blocked = threading.Event()
    server.release_first_main = threading.Event()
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
