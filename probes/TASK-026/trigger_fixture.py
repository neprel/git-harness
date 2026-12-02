"""Three fixed Native turns for actual public watcher/timer trigger composition.

HTTP/envelope scaffold reuses foreground_fixture's retained upstream MIT notice.
"""

import hashlib
import json
import threading
import time
from contextlib import contextmanager
from datetime import UTC, datetime
from urllib.parse import urlsplit

import foreground_fixture as base
from semantic_fixture import validate_seed

KEY, SELECTOR, LABEL, SEED, REPLY = base.KEY, base.SELECTOR, base.LABEL, base.SEED, base.REPLY
WATCH_MESSAGE = "TASK026_WATCH_Привет λ🙂"
TIMER_MESSAGE = "TASK026_TIMER_Привет λ🙂"
WATCH_REPLY = "TASK026_WATCH_NATIVE_REPLY"
TIMER_REPLY = "TASK026_TIMER_NATIVE_REPLY"


def payload(final, event, message):
    if not isinstance(final, dict) or final.get("role") != "user":
        raise ValueError("actual final user required")
    parts = final.get("parts")
    if not isinstance(parts, list):
        raise ValueError("text parts required")
    found = []
    for part in parts:
        text = part.get("text") if isinstance(part, dict) else None
        if not isinstance(text, str) or message not in text:
            continue
        for index, char in enumerate(text):
            if char != "{":
                continue
            try:
                item, _ = json.JSONDecoder().raw_decode(text[index:])
            except ValueError:
                continue
            if isinstance(item, dict) and item.get("event") == event:
                found.append(item)
    if len(found) != 1 or found[0].get("message") != message:
        raise ValueError("exact unique worker payload required")
    return found[0]


def validate(value, turn):
    if turn == 0:
        validate_seed(value)
        return {}
    contents = value.get("contents") if isinstance(value, dict) else None
    if turn not in (1, 2) or not isinstance(contents, list) or not 3 <= len(contents) <= 16:
        raise ValueError("finite worker context required")
    expected = [SEED, REPLY, WATCH_MESSAGE] + ([WATCH_REPLY, TIMER_MESSAGE] if turn == 2 else [])
    if any(base.marker_count(contents, marker) != 1 for marker in expected):
        raise ValueError("original worker context required once")
    if turn == 1:
        result = payload(contents[-1], "fs.changed", WATCH_MESSAGE)
        if result != {
            "event": "fs.changed",
            "changes": [{"type": "created", "path": "trigger.watched"}],
            "message": WATCH_MESSAGE,
        }:
            raise ValueError("exact real created notification required")
    else:
        result = payload(contents[-1], "timer.tick", TIMER_MESSAGE)
        if set(result) != {"event", "timestamp", "message"}:
            raise ValueError("exact timer schema required")
        stamp = result["timestamp"]
        if not isinstance(stamp, str) or not stamp.endswith("Z"):
            raise ValueError("UTC timer instant required")
        parsed = datetime.fromisoformat(stamp[:-1] + "+00:00")
        if parsed.tzinfo != UTC:
            raise ValueError("UTC timer instant required")
    return result


class Handler(base.Handler):
    def do_POST(self):
        parts = urlsplit(self.path)
        if parts.path == base.AUX:
            return super().do_POST()
        if (
            self.headers.get("Host") != f"127.0.0.1:{self.server.server_port}"
            or self.headers.get("x-goog-api-key") != KEY
            or self.path
            not in (
                base.PREFIX + ":generateContent",
                base.PREFIX + ":streamGenerateContent?alt=sse",
            )
        ):
            return self.reject("unknown worker fixture route")
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 1024 * 1024:
                raise ValueError("finite request required")
            raw = self.rfile.read(length)
            if len(raw) != length:
                raise ValueError("short request")
            value = json.loads(raw)
            turn = self.server.main
            notification = validate(value, turn)
            facts = {
                "turn": turn,
                "notification": notification,
                "original_user_occurrences": base.marker_count(value, SEED),
            }
            if turn == 2:
                stamp = datetime.fromisoformat(
                    notification["timestamp"][:-1] + "+00:00"
                ).timestamp()
                if not self.server.timer_started_at <= stamp <= time.time() + 1:
                    raise ValueError("scheduled instant outside actual timer lifetime")
        except (ValueError, UnicodeError, RecursionError):
            return self.reject("worker context refused")
        with self.server.budget:
            if (
                not self.server.main_ready.is_set()
                or self.server.main != turn
                or turn == 1
                and not self.server.watch_ready.is_set()
                or turn == 2
                and not self.server.timer_ready.is_set()
            ):
                return self.reject("worker response before owned trigger")
            self.server.main += 1
        self.server.requests.append(
            {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(), "structure": facts}
        )
        response = base.candidate((REPLY, WATCH_REPLY, TIMER_REPLY)[turn])
        if parts.query == "alt=sse":
            return self.answer(
                200, ("data: " + json.dumps(response) + "\n\n").encode(), "text/event-stream"
            )
        return self.answer(200, response)


@contextmanager
def fixture():
    with base.fixture(handler=Handler) as server:
        server.watch_ready = threading.Event()
        server.timer_ready = threading.Event()
        server.timer_started_at = float("inf")
        yield server
