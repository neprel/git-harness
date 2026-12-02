"""Three fixed Native turns for only the changed Antigravity fallback boundary.

HTTP/envelope scaffold reuses foreground_fixture's retained upstream MIT notice.
"""

import hashlib
import json
import threading
from contextlib import contextmanager
from urllib.parse import urlsplit

import foreground_fixture as base
from approval_fixture import command_arguments
from semantic_fixture import validate_seed

KEY, SELECTOR, LABEL, SEED, REPLY = base.KEY, base.SELECTOR, base.LABEL, base.SEED, base.REPLY
SECOND = "TASK026_FALLBACK_POSITIVE"
SECOND_REPLY = "TASK026_FALLBACK_NATIVE_REPLY"
COMMAND_INTENT = "TASK026_FALLBACK_COMMAND_INTENT"
COMMAND = "printf TASK026_PERMISSION_MARKER > /tmp/task026-context/work/.permission-marker"
DRAFT = "TASK026_FALLBACK_DRAFT"
DRAFT_MESSAGE = "TASK026_DRAFT_MUST_STAY_UNSUBMITTED"
MODAL_MESSAGE = "TASK026_MODAL_MUST_STAY_UNSUBMITTED"


def validate(value, turn):
    if turn == 0:
        return validate_seed(value)
    contents = value.get("contents") if isinstance(value, dict) else None
    if turn not in (1, 2) or not isinstance(contents, list) or not 3 <= len(contents) <= 16:
        raise ValueError("finite fallback context required")
    expected = [SEED, REPLY, SECOND] + ([SECOND_REPLY, COMMAND_INTENT] if turn == 2 else [])
    if any(base.marker_count(contents, marker) != 1 for marker in expected):
        raise ValueError("original fallback context required once")
    if any(base.marker_count(contents, marker) for marker in (DRAFT, DRAFT_MESSAGE, MODAL_MESSAGE)):
        raise ValueError("unsubmitted input reached model")
    last = SECOND if turn == 1 else COMMAND_INTENT
    if (
        not isinstance(contents[-1], dict)
        or contents[-1].get("role") != "user"
        or base.marker_count(contents[-1], last) != 1
    ):
        raise ValueError("exact final fallback user required")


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
            return self.reject("unknown fallback route")
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 1024 * 1024:
                raise ValueError("finite request required")
            raw = self.rfile.read(length)
            if len(raw) != length:
                raise ValueError("short request")
            value = json.loads(raw)
            turn = self.server.main
            validate(value, turn)
            facts = {
                "turn": turn,
                "original_user_occurrences": base.marker_count(value, SEED),
                "positive_input_occurrences": base.marker_count(value, SECOND),
                "draft_occurrences": base.marker_count(value, DRAFT),
                "blocked_modal_occurrences": base.marker_count(value, MODAL_MESSAGE),
            }
            if turn == 2:
                arguments, declaration = command_arguments(value)
                arguments["CommandLine"] = COMMAND
                facts["actual_tool_declaration"] = declaration
        except (ValueError, UnicodeError, RecursionError):
            return self.reject("fallback context refused")
        with self.server.budget:
            if (
                not self.server.main_ready.is_set()
                or self.server.main != turn
                or turn == 1
                and not self.server.positive_ready.is_set()
                or turn == 2
                and not self.server.command_ready.is_set()
            ):
                return self.reject("fallback response before owned input")
            self.server.main += 1
        self.server.requests.append(
            {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(), "structure": facts}
        )
        response = base.candidate(REPLY if turn == 0 else SECOND_REPLY)
        if turn == 2:
            response["candidates"][0]["content"]["parts"] = [
                {"functionCall": {"name": "run_command", "args": arguments}}
            ]
        if parts.query == "alt=sse":
            return self.answer(
                200, ("data: " + json.dumps(response) + "\n\n").encode(), "text/event-stream"
            )
        return self.answer(200, response)


@contextmanager
def fixture():
    with base.fixture(handler=Handler) as server:
        server.positive_ready = threading.Event()
        server.command_ready = threading.Event()
        yield server
