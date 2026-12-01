"""One exact public compaction summary in the ordinary receiving model context."""

from contextlib import contextmanager

import tools_fixture as base

KEY, SECOND, SECOND_REPLY = base.KEY, base.SECOND, base.SECOND_REPLY
SEED, REPLY = base.SEED, base.REPLY
SUMMARY = "TASK026_PUBLIC_COMPACTION_SUMMARY_λ世界"


def validate(value):
    if not isinstance(value, dict) or not isinstance(value.get("contents"), list):
        raise ValueError("contents required")
    contents = value["contents"]
    if not 2 <= len(contents) <= 16:
        raise ValueError("bounded summary context required")
    logical = []
    for content in contents:
        if not isinstance(content, dict) or content.get("role") not in ("user", "model"):
            raise ValueError("standard role required")
        parts = content.get("parts")
        if not isinstance(parts, list) or not 1 <= len(parts) <= 32:
            raise ValueError("bounded parts required")
        for part in parts:
            if not isinstance(part, dict) or not isinstance(part.get("text"), str):
                raise ValueError("text-only imported summary context required")
            for marker in (SEED, REPLY, SUMMARY, SECOND):
                if marker in part["text"]:
                    if marker == SECOND and part["text"] != SECOND:
                        raise ValueError("exact new user text required")
                    logical.append((marker, content["role"]))
    if logical != [(SUMMARY, "user"), (SECOND, "user")]:
        raise ValueError("ordered imported public summary required")
    if any(base.base.marker_count(value, marker) != 1 for marker in (SUMMARY, SECOND)) or any(
        base.base.marker_count(value, marker) for marker in (SEED, REPLY, SECOND_REPLY)
    ):
        raise ValueError("exact imported public summary required")
    return {
        "contents": len(contents),
        "public_summary_exact_once": True,
        "ordered_compacted_summary_context": True,
        "new_user_exact": True,
    }


def diagnostic(value, environment=None):
    return {
        **base.diagnostic(value, environment),
        "public_summary_occurrences": base.base.marker_count(value, SUMMARY),
    }


class Handler(base.Handler):
    validator = staticmethod(validate)
    diagnose = staticmethod(diagnostic)


@contextmanager
def fixture():
    with base.fixture(handler=Handler) as server:
        yield server
