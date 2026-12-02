"""One receiving tool-context Main; source-verified route and existing strict title budget."""

import hashlib
import json
import time
from contextlib import contextmanager
from urllib.parse import urlsplit

import foreground_fixture as base

SEED, REPLY, SECOND, SECOND_REPLY = base.SEED, base.REPLY, base.SECOND, base.SECOND_REPLY
KEY, MODEL, PREFIX = base.KEY, base.MODEL, base.PREFIX
CALL_ID = "task026-import-call"
TOOL_NAME = "echo_marker"
TOOL_INPUT = "TASK026_TOOL_INPUT_λ世界"
TOOL_OUTPUT = "TASK026_TOOL_RESULT"
ERROR_PREFIX = "Encountered error in tool execution: "


def validate(value):
    if not isinstance(value, dict) or not isinstance(value.get("contents"), list):
        raise ValueError("contents required")
    contents = value["contents"]
    if not 3 <= len(contents) <= 16:
        raise ValueError("bounded prior tool context required")
    logical = []
    for content in contents:
        if not isinstance(content, dict) or content.get("role", "user") not in (
            "",
            "user",
            "model",
        ):
            raise ValueError("standard content role required")
        parts = content.get("parts")
        if not isinstance(parts, list) or not 1 <= len(parts) <= 32:
            raise ValueError("bounded parts required")
        for part in parts:
            if not isinstance(part, dict) or not part:
                raise ValueError("standard part required")
            if "text" in part:
                if not isinstance(part["text"], str):
                    raise ValueError("text type")
                for marker in (SEED, REPLY, SECOND, SECOND_REPLY):
                    if marker in part["text"]:
                        logical.append(("text", marker))
            if "functionCall" in part:
                call = part["functionCall"]
                if (
                    not isinstance(call, dict)
                    or call.get("name") != TOOL_NAME
                    or call.get("args") != {"text": TOOL_INPUT}
                ):
                    raise ValueError("exact imported tool call required")
                logical.append(("call", TOOL_NAME))
            if "functionResponse" in part:
                result = part["functionResponse"]
                if (
                    not isinstance(result, dict)
                    or result.get("name") != TOOL_NAME
                    or not isinstance(result.get("response"), dict)
                ):
                    raise ValueError("imported tool response required")
                response = result["response"]
                error = response.get("error")
                if (
                    not isinstance(error, str)
                    or error.count(TOOL_OUTPUT) != 1
                    or base.marker_count(response, TOOL_OUTPUT) != 1
                ):
                    raise ValueError("exact imported tool error result required")
                logical.append(("result", TOOL_NAME))
    expected = [
        ("text", SEED),
        ("text", REPLY),
        ("call", TOOL_NAME),
        ("result", TOOL_NAME),
        ("text", SECOND),
    ]
    if (
        logical != expected
        or any(
            base.marker_count(value, marker) != 1
            for marker in (SEED, REPLY, SECOND, TOOL_INPUT, TOOL_OUTPUT)
        )
        or base.marker_count(value, SECOND_REPLY)
    ):
        raise ValueError("ordered imported tool context required")
    return {
        "contents": len(contents),
        "ordered_tool_context": True,
        "call_name_exact": True,
        "call_arguments_exact": True,
        "result_marker_exact": True,
        "new_user_exact": True,
    }


def diagnostic(value, environment=None):
    """Named synthetic counts and <=512-byte isolated Native error, with known secrets redacted."""
    markers = dict(
        zip(
            (
                "prior_user",
                "prior_assistant",
                "new_user",
                "new_assistant",
                "tool_call_input",
                "tool_result_text",
            ),
            (SEED, REPLY, SECOND, SECOND_REPLY, TOOL_INPUT, TOOL_OUTPUT),
            strict=True,
        )
    )

    def counts(item):
        return {name: base.marker_count(item, marker) for name, marker in markers.items()}

    result = {"marker_counts": counts(value), "contents": []}
    contents = value.get("contents") if isinstance(value, dict) else None
    if not isinstance(contents, list):
        return result
    result["contents_count"] = len(contents)
    for content in contents[:16]:
        if not isinstance(content, dict):
            result["contents"].append({"object": False})
            continue
        role = content.get("role")
        row = {
            "role": role if role in ("user", "model", "tool", "assistant", "") else "other",
            "parts": [],
        }
        parts = content.get("parts")
        if not isinstance(parts, list):
            result["contents"].append(row)
            continue
        row["parts_count"] = len(parts)
        for part in parts[:32]:
            if not isinstance(part, dict):
                row["parts"].append({"object": False})
                continue
            item = {
                "marker_counts": counts(part),
                "part_kinds": [
                    k
                    for k in ("text", "functionCall", "functionResponse", "inlineData", "thought")
                    if k in part
                ],
                "other_fields": len(
                    set(part)
                    - {"text", "functionCall", "functionResponse", "inlineData", "thought"}
                ),
            }
            for key in ("functionCall", "functionResponse"):
                tool = part.get(key)
                if not isinstance(tool, dict):
                    continue
                name = tool.get("name")
                info = {"expected_name": name == TOOL_NAME, "display_name": name == "EchoMarker"}
                if isinstance(name, str):
                    info.update(
                        name_bytes=len(name.encode()),
                        name_sha256=hashlib.sha256(name.encode()).hexdigest(),
                    )
                arguments = tool.get("args")
                info["expected_arguments"] = arguments == {"text": TOOL_INPUT}
                response = tool.get("response")
                info["response_type"] = type(response).__name__
                info["response_marker_counts"] = counts(response)
                error = response.get("error") if isinstance(response, dict) else None
                info["error_type"] = type(error).__name__
                if isinstance(error, str):
                    info["error_bytes"] = len(error.encode())
                    info["error_sha256"] = hashlib.sha256(error.encode()).hexdigest()
                    if len(error.encode()) <= 512:
                        from git_harness.harnesses.antigravity.native import _redact

                        redacted = _redact(error, environment or {})
                        if len(redacted.encode()) <= 512:
                            info["isolated_native_error_value"] = redacted
                info["response_known_keys"] = [
                    k
                    for k in ("output", "result", "error", "text", "content")
                    if isinstance(response, dict) and k in response
                ]
                item[key] = info
            row["parts"].append(item)
        result["contents"].append(row)
    return result


class Handler(base.Handler):
    validator = staticmethod(validate)
    diagnose = staticmethod(diagnostic)

    def do_POST(self):
        if self.headers.get("Host") != f"127.0.0.1:{self.server.server_port}":
            return self.reject("wrong host")
        parts = urlsplit(self.path)
        if parts.path == base.AUX:
            return super().do_POST()
        if (
            parts.scheme
            or parts.netloc
            or parts.path not in {PREFIX + ":generateContent", PREFIX + ":streamGenerateContent"}
            or parts.query not in ("", "alt=sse")
            or self.headers.get("x-goog-api-key") != KEY
        ):
            return self.reject("unknown main route or key")
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 1024 * 1024:
                raise ValueError
            raw = self.rfile.read(length)
            if len(raw) != length:
                raise ValueError
            value = json.loads(raw)
            self.request_diagnostic = self.diagnose(value, self.server.redaction_environment)
            self.request_diagnostic.update(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
            facts = self.validator(value)
        except (ValueError, UnicodeError, RecursionError) as error:
            if hasattr(self, "request_diagnostic"):
                # validate() raises fixed local conditions; parse errors are not exported.
                self.request_diagnostic["condition"] = (
                    str(error) if type(error) is ValueError else "parse"
                )
            return self.reject("tool context validation failed")
        with self.server.budget:
            if self.server.main >= 1 or not self.server.send_ready.is_set():
                return self.reject("Main before owned send or budget exhausted")
            self.server.main += 1
        self.server.requests.append(
            {
                "path": self.path,
                "bytes": len(raw),
                "sha256": hashlib.sha256(raw).hexdigest(),
                "structure": facts,
                "diagnostic": self.request_diagnostic,
                "received_at_ns": time.time_ns(),
            }
        )
        response = base.candidate(SECOND_REPLY)
        if parts.query == "alt=sse":
            return self.answer(
                200, ("data: " + json.dumps(response) + "\n\n").encode(), "text/event-stream"
            )
        return self.answer(200, response)


@contextmanager
def fixture(handler=Handler):
    with base.fixture(handler=handler) as server:
        server.redaction_environment = {}
        yield server
