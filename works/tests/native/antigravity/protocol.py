"""Finite Gemini replies for current-runtime Antigravity acceptance.

Response envelope adapted from session-migrate offline_provider.py at
fefb719088dc0157b16f071065daa30434a0b980 (MIT; tests/support/LICENSE.session-migrate).
Accepted TASK-026 from/trigger/summary recipes are combined without historic code.
"""

import hashlib
import json
import re
import threading
import time
from contextlib import contextmanager
from datetime import UTC, datetime
from http.server import BaseHTTPRequestHandler
from urllib.parse import urlsplit

from tests.support.offline_provider import OfflineProvider

SEED = "TASK026_NATIVE_CONTEXT_SEED"
REPLY = "TASK026_NATIVE_CONTEXT_REPLY"
SEND = "TASK026_BUSY_SEND_Привет\nλ🙂"
SEND_REPLY = "TASK026_NATIVE_SEND_REPLY"
IDLE = "TASK026_CURRENT_IDLE_WAKE"
IDLE_REPLY = "TASK026_CURRENT_IDLE_REPLY"
WATCH = "TASK026_WATCH_Привет λ🙂"
WATCH_REPLY = "TASK026_WATCH_NATIVE_REPLY"
TIMER = "TASK026_TIMER_Привет λ🙂"
TIMER_REPLY = "TASK026_TIMER_NATIVE_REPLY"
SUMMARY = "TASK026_CURRENT_IMPORTED_SUMMARY"
RECEIVE = "TASK026_CURRENT_RECEIVING_NEW_TURN"
RECEIVE_REPLY = "TASK026_CURRENT_RECEIVING_REPLY"
SELECTOR = "gemini-3.1-pro-low"
MODEL_LABEL = "Gemini 3.1 Pro (Low)"
MODEL = "gemini-3.1-pro-preview"
KEY = "task026-local-dummy"
PREFIX = "/v1beta/models/" + MODEL
AUX = "/v1beta/models/gemini-3.1-flash-lite-preview:streamGenerateContent"
# Exact fixed title-request bodies observed through the owned mock provider.
AUX_SHA256_BY_LENGTH = {
    847: "410ed28cd2579c45e888c43fd9def54c96ea7e28bb48ce3ececd6b219a826417",
    2468: "b174163a21237c7da179f411939b8537e6a46a4d3c264cf7bdf2f7796a41b35b",
}


def auxiliary_route(path):
    """Same fixed auxiliary operation; model naming is not its integrity proof."""
    return (
        path != PREFIX + ":streamGenerateContent?alt=sse"
        and re.fullmatch(
            r"/v1beta/models/[A-Za-z0-9][A-Za-z0-9._-]*:streamGenerateContent\?alt=sse", path
        )
        is not None
    )


def count(value, marker):
    if isinstance(value, str):
        return value.count(marker)
    if isinstance(value, list):
        return sum(count(item, marker) for item in value)
    if isinstance(value, dict):
        return sum(count(item, marker) for item in value.values())
    return 0


def candidate(text):
    return {
        "candidates": [
            {
                "content": {"role": "model", "parts": [{"text": text}]},
                "finishReason": "STOP",
                "index": 0,
            }
        ],
        "usageMetadata": {"promptTokenCount": 10, "candidatesTokenCount": 3, "totalTokenCount": 13},
        "modelVersion": MODEL,
        "responseId": "git-harness-fixed-local-response",
    }


def notification(final, event, marker):
    found = []
    for part in final.get("parts", []):
        text = part.get("text", "") if isinstance(part, dict) else ""
        if not isinstance(text, str) or marker not in text:
            continue
        for i, char in enumerate(text):
            if char != "{":
                continue
            try:
                value, _ = json.JSONDecoder().raw_decode(text[i:])
            except ValueError:
                continue
            if isinstance(value, dict) and value.get("event") == event:
                found.append(value)
    if len(found) != 1 or found[0].get("message") != marker:
        raise ValueError("one exact notification required")
    return found[0]


def validate(body, turn, sender, timer_started):
    contents = body.get("contents") if isinstance(body, dict) else None
    if not isinstance(contents, list) or not 1 <= len(contents) <= 16 or turn not in range(6):
        raise ValueError("finite known conversation required")
    final = contents[-1]
    if not isinstance(final, dict) or final.get("role") != "user":
        raise ValueError("final native user input required")
    wire = json.dumps({"from": sender, "message": SEND}, ensure_ascii=False)
    stages = [SEED, REPLY, wire, SEND_REPLY, IDLE, IDLE_REPLY, WATCH, WATCH_REPLY, TIMER]
    expected = stages[: 2 * turn + 1] if turn < 5 else [SEED, SUMMARY, RECEIVE]
    if turn == 5 and any(count(contents, marker) for marker in (REPLY, wire, IDLE, WATCH, TIMER)):
        raise ValueError("receiver must use imported summary, not prior native conversation")
    positions = []
    for i, marker in enumerate(expected):
        matches = [(j, item) for j, item in enumerate(contents) if count(item, marker)]
        if len(matches) != 1 or count(contents, marker) != 1:
            raise ValueError("exact original context required once")
        j, item = matches[0]
        if item.get("role") != ("user" if i % 2 == 0 else "model"):
            raise ValueError("native context role changed")
        positions.append(j)
    if positions != sorted(set(positions)):
        raise ValueError("native context order changed")
    marker = (SEED, wire, IDLE, WATCH, TIMER, RECEIVE)[turn]
    if count(final, marker) != 1:
        raise ValueError("new input must occur once in final user")
    result = {"turn": turn, "original_user_occurrences": count(contents, SEED)}
    if turn == 1:
        result["sender_envelope_once"] = True
    if turn == 3:
        value = notification(final, "fs.changed", WATCH)
        if value != {
            "event": "fs.changed",
            "changes": [{"type": "created", "path": "trigger.watched"}],
            "message": WATCH,
        }:
            raise ValueError("exact actual file-created notification required")
        result["notification"] = value
    if turn == 4:
        value = notification(final, "timer.tick", TIMER)
        if (
            set(value) != {"event", "timestamp", "message"}
            or not isinstance(value["timestamp"], str)
            or not value["timestamp"].endswith("Z")
        ):
            raise ValueError("UTC timer schema required")
        instant = datetime.fromisoformat(value["timestamp"][:-1] + "+00:00")
        if instant.tzinfo != UTC or not timer_started <= instant.timestamp() <= time.time() + 1:
            raise ValueError("scheduled instant outside timer lifetime")
        result["notification"] = value
    if turn == 5:
        result.update(imported_summary_once=True, original_model_text_omitted=True)
    return result


def validate_checkpoint(body, turn, sender, timer_started):
    if turn in (0, 2):
        facts = validate(body, 0, sender, timer_started)
        return {**facts, "turn": turn}
    if turn not in (1, 3) or not isinstance(body, dict):
        raise ValueError("finite completed-turn context required")
    contents = body.get("contents")
    if not isinstance(contents, list) or not 3 <= len(contents) <= 16:
        raise ValueError("prior Native context required")
    positions = []
    for role, marker in (("user", SEED), ("model", REPLY), ("user", IDLE)):
        matches = [(i, item) for i, item in enumerate(contents) if count(item, marker)]
        if count(contents, marker) != 1 or len(matches) != 1 or matches[0][1].get("role") != role:
            raise ValueError("exact original context and new user turn required")
        positions.append(matches[0][0])
    if positions != sorted(set(positions)) or positions[-1] != len(contents) - 1:
        raise ValueError("completed-turn context order changed")
    return {"turn": turn, "original_user_occurrences": 1}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def answer(self, status, value, kind="application/json"):
        raw = value if isinstance(value, bytes) else json.dumps(value).encode()
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(raw)

    def reject(self, reason):
        path = urlsplit(self.path).path
        route = (
            2
            if auxiliary_route(self.path)
            else {
                PREFIX + ":generateContent": 1,
                PREFIX + ":streamGenerateContent": 1,
                "/v1beta/models": 3,
            }.get(path, 4)
        )
        self.server.last_refusal = {
            "route": route,
            "guard": getattr(self, "refusal_guard", 0),
            "bytes": getattr(self, "request_bytes", None),
            "main": self.server.main,
            "aux": self.server.aux,
            "allowed": self.server.allowed,
            "limit": self.server.main_limit,
            "aux_length_match": (
                self.request_bytes in AUX_SHA256_BY_LENGTH
                if route == 2 and hasattr(self, "request_bytes")
                else None
            ),
            "aux_hash_match": getattr(self, "aux_hash_match", None) if route == 2 else None,
        }
        if len(self.server.rejected) < 16:
            self.server.rejected.append(
                {"method": self.command, "path": urlsplit(self.path).path, "reason": reason}
            )
        self.server.refused.set()
        self.answer(400, {"error": "unexpected fixed local request"})

    def authority(self):
        return (
            self.headers.get("Host") == f"127.0.0.1:{self.server.server_port}"
            and self.headers.get("x-goog-api-key") == KEY
        )

    def do_GET(self):
        self.refusal_guard = 8  # Existing discovery/authority check.
        if not self.authority() or self.path != "/v1beta/models" or self.server.discovery:
            return self.reject("unknown discovery")
        self.server.discovery += 1
        self.answer(
            200,
            {
                "models": [
                    {
                        "name": "models/" + MODEL,
                        "displayName": "Gemini 3.1 Pro (Low)",
                        "supportedGenerationMethods": ["generateContent", "streamGenerateContent"],
                    }
                ]
            },
        )

    def do_POST(self):
        self.refusal_guard = 7  # Existing authority check.
        if not self.authority():
            return self.reject("unknown authority")
        main_turn = None
        try:
            self.refusal_guard = 1  # Existing bounded complete-body checks.
            length = int(self.headers.get("Content-Length", "0"))
            self.request_bytes = length if 0 <= length <= 1024**2 else None
            if not 0 < length <= 1024**2:
                raise ValueError
            raw = self.rfile.read(length)
            if len(raw) != length:
                raise ValueError
            sha = hashlib.sha256(raw).hexdigest()
            self.aux_hash_match = sha == AUX_SHA256_BY_LENGTH.get(length)
            if auxiliary_route(self.path):
                self.refusal_guard = 2  # Existing auxiliary shape/hash/budget check.
                if not self.aux_hash_match or self.server.aux >= 2:
                    raise ValueError
                self.server.aux += 1
                reply = candidate("TASK026 local title")
            elif self.path in (
                PREFIX + ":generateContent",
                PREFIX + ":streamGenerateContent?alt=sse",
            ):
                with self.server.budget:
                    turn = self.server.main
                    self.refusal_guard = 3  # Existing main request limit.
                    if turn >= self.server.main_limit:
                        raise ValueError
                    validator = validate_checkpoint if self.server.checkpoint_only else validate
                    self.refusal_guard = 4  # Existing context/schema validation.
                    facts = validator(
                        json.loads(raw), turn, self.server.sender, self.server.timer_started
                    )
                    self.refusal_guard = 5  # Existing controller admission step.
                    if self.server.allowed != turn:
                        raise ValueError
                    self.server.main += 1
                    self.server.requests.append({"bytes": length, "sha256": sha, "facts": facts})
                    main_turn = turn
                if turn == 0 and not self.server.checkpoint_only:
                    self.server.first_blocked.set()
                    self.server.release_first.wait()
                    self.server.first_blocked.clear()
                replies = (
                    (REPLY, IDLE_REPLY, REPLY, IDLE_REPLY)
                    if self.server.checkpoint_only
                    else (REPLY, SEND_REPLY, IDLE_REPLY, WATCH_REPLY, TIMER_REPLY, RECEIVE_REPLY)
                )
                reply = candidate(replies[turn])
            else:
                self.refusal_guard = 6  # Existing route refusal.
                raise ValueError
        except (ValueError, TypeError, KeyError, UnicodeError, RecursionError):
            return self.reject("route, context or response budget refused")
        try:
            if urlsplit(self.path).query == "alt=sse":
                self.answer(
                    200, ("data: " + json.dumps(reply) + "\n\n").encode(), "text/event-stream"
                )
            else:
                self.answer(200, reply)
        except OSError:
            if main_turn is not None:
                with self.server.budget:
                    self.server.failed_writes.add(main_turn)
            raise
        else:
            if main_turn is not None:
                with self.server.budget:
                    self.server.written_turns.add(main_turn)


@contextmanager
def fixture(sender, *, checkpoint_only=False, delivery_only=False):
    assert not (checkpoint_only and delivery_only)
    server = OfflineProvider((), max_body=1024**2, max_requests=8)
    server.RequestHandlerClass = Handler
    server.checkpoint_only = checkpoint_only
    server.main_limit = 4 if checkpoint_only else 5 if delivery_only else 6
    server.budget = threading.Lock()
    server.written_turns, server.failed_writes = set(), set()
    server.sender, server.main, server.discovery, server.aux = sender, 0, 0, 0
    server.allowed, server.timer_started = 0, float("inf")
    server.requests, server.rejected = [], []
    server.last_refusal = {}
    server.refused, server.first_blocked = threading.Event(), threading.Event()
    server.release_first = threading.Event()
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield server
    finally:
        server.release_first.set()
        server.shutdown()
        server.server_close()
        thread.join()
