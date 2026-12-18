"""Fixture-only recognition from saved DTO and pinned MIT-licensed title source.

Prompt/schema: openai/codex360319, see LICENSE.openai and THIRD_PARTY_NOTICES.md.
No product authority or native behavior is inferred by this test-only classifier.
"""

import json

MARKERS = (
    "TASK011_CORE_IDLE",
    "TASK011_CORE_BUSY",
    "TASK011_CORE_QUEUED",
    "TASK011_CORE_UNCERTAIN",
    "TASK011_CORE_RESUME",
    "TASK011_CORE_IMPORTED",
    "TASK068_ORDINARY",
)
REPLIES = {marker: marker + "_REPLY" for marker in MARKERS}
ORDINARY_TEXT = "TASK068_ORDINARY 世界\nliteral second line"


def user_text(marker, target):
    if marker == "TASK068_ORDINARY":
        if target is None:
            return None
        return json.dumps({"from": str(target), "message": ORDINARY_TEXT}, ensure_ascii=False)
    return marker


TITLE_PREFIX = (
    "Generate a concise, single-line task title of at most 36 characters "
    "and under five words where possible. "
    "Start with an imperative verb. Capitalize only the first word unless the user's language, "
    "proper nouns, acronyms, or code terms require otherwise. "
    "Preserve ticket references exactly. Write in the user's language. "
    "Do not use quotes, markdown, or trailing punctuation. "
    "Do not answer the request.\n\nUser prompt:\n"
)
TITLE_FORMAT = {
    "format": {
        "type": "json_schema",
        "strict": True,
        "schema": {
            "type": "object",
            "properties": {"title": {"type": "string", "minLength": 1, "maxLength": 36}},
            "required": ["title"],
            "additionalProperties": False,
        },
        "name": "codex_output_schema",
    }
}
TITLE_REPLY = json.dumps({"title": "Verify fixture context"}, separators=(",", ":"))


def recognize(body, active_root):
    """Exact current-user text/metadata/schema. This is no native authority proof."""
    if (
        not isinstance(body, dict)
        or body.get("model") != "fixture-model"
        or body.get("stream") is not True
    ):
        raise ValueError("unexpected fixture model/stream/body")
    inputs = body.get("input")
    if (
        not isinstance(inputs, list)
        or not inputs
        or any(not isinstance(item, dict) for item in inputs)
    ):
        raise ValueError("unrecognized input shape")
    users = [item for item in inputs if item.get("role") == "user"]
    if not users:
        raise ValueError("missing last user")
    last = users[-1]
    content = last.get("content")
    if last.get("type") != "message" or not isinstance(content, list) or len(content) != 1:
        raise ValueError("unrecognized last user message")
    block = content[0]
    if (
        not isinstance(block, dict)
        or block.get("type") != "input_text"
        or not isinstance(block.get("text"), str)
    ):
        raise ValueError("unrecognized last user content")
    text = block["text"]
    metadata = body.get("client_metadata")
    if not isinstance(metadata, dict):
        raise ValueError("missing client metadata")
    try:
        turn = json.loads(metadata["x-codex-turn-metadata"])
        sid = metadata["thread_id"]
        if not isinstance(sid, str) or not sid or metadata["session_id"] != sid:
            raise ValueError("inconsistent request identity")
        if (
            turn["thread_id"] != sid
            or turn["session_id"] != sid
            or turn["turn_id"] != metadata["turn_id"]
            or turn["request_kind"] != "turn"
        ):
            raise ValueError("inconsistent turn metadata")
    except (KeyError, TypeError, json.JSONDecodeError) as error:
        raise ValueError("unrecognized turn metadata") from error
    if not isinstance(active_root, dict) or not active_root.get("sid"):
        raise ValueError("no current fixture root captured")
    marker = next(
        (item for item in MARKERS if text == user_text(item, active_root.get("target"))), None
    )
    if (
        (
            turn.get("thread_source") == "user"
            or (
                "thread_source" not in turn
                and active_root.get("sealed_import_sid") == sid
                and text == "TASK011_CORE_IMPORTED"
            )
        )
        and sid == active_root["sid"]
        and marker is not None
        and body.get("text") is None
    ):
        return {
            "kind": "main",
            "marker": marker,
            "sid": sid,
            "turn_id": turn["turn_id"],
            "last_user_text": text,
            "reply": REPLIES[marker],
        }
    if (
        turn.get("thread_source") == "thread_title"
        and sid != active_root["sid"]
        and json.dumps(body.get("text"), sort_keys=True) == json.dumps(TITLE_FORMAT, sort_keys=True)
        and text.startswith(TITLE_PREFIX)
    ):
        marker = next(
            (
                item
                for item in MARKERS
                if text[len(TITLE_PREFIX) :] == user_text(item, active_root.get("target"))
            ),
            None,
        )
        if marker is not None:
            return {
                "kind": "title",
                "marker": marker,
                "sid": sid,
                "turn_id": turn["turn_id"],
                "last_user_text": text,
                "reply": TITLE_REPLY,
            }
    raise ValueError("unknown current-user/source/schema/root combination")
