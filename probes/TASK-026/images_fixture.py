"""Known synthetic PNGs in user/assistant/tool context; one fixed local Main response."""

import base64
import binascii
import hashlib
import struct
import zlib
from contextlib import contextmanager

import tools_fixture as base

KEY, SECOND, SECOND_REPLY = base.KEY, base.SECOND, base.SECOND_REPLY
SEED, REPLY, CALL_ID = base.SEED, base.REPLY, base.CALL_ID
TOOL_NAME, TOOL_INPUT, TOOL_OUTPUT = base.TOOL_NAME, base.TOOL_INPUT, base.TOOL_OUTPUT


def png(color):
    def chunk(kind, data):
        return (
            struct.pack(">I", len(data))
            + kind
            + data
            + struct.pack(">I", binascii.crc32(kind + data))
        )

    pixels = (b"\0" + bytes((*color, 255)) * 64) * 64
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", 64, 64, 8, 6, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(pixels))
        + chunk(b"IEND", b"")
    )


PICTURES = {
    "prior_user": png((255, 0, 0)),
    "prior_assistant": png((0, 255, 0)),
    "tool_result": png((0, 0, 255)),
}
IMAGE_HASHES = {hashlib.sha256(data).hexdigest(): label for label, data in PICTURES.items()}


def images(value):
    result = []
    contents = value.get("contents") if isinstance(value, dict) else None
    if not isinstance(contents, list):
        return result
    for index, content in enumerate(contents[:16]):
        parts = content.get("parts") if isinstance(content, dict) else None
        if not isinstance(parts, list):
            continue
        for part in parts[:32]:
            if not isinstance(part, dict):
                continue
            candidates = [(part, "content")]
            response = part.get("functionResponse")
            if isinstance(response, dict) and isinstance(response.get("parts"), list):
                candidates += [(p, "functionResponse") for p in response["parts"][:16]]
            for candidate, location in candidates:
                if not isinstance(candidate, dict) or "inlineData" not in candidate:
                    continue
                inline = candidate["inlineData"]
                facts = {
                    "content_index": index,
                    "location": location,
                    "role": content.get("role")
                    if content.get("role") in ("user", "model")
                    else "other",
                }
                if not isinstance(inline, dict):
                    facts["invalid"] = True
                    result.append(facts)
                    continue
                facts["mime_png"] = inline.get("mimeType") == "image/png"
                encoded = inline.get("data")
                try:
                    if not isinstance(encoded, str) or len(encoded) > 65536:
                        raise ValueError
                    data = base64.b64decode(encoded, validate=True)
                    facts.update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
                    facts["known_picture"] = IMAGE_HASHES.get(facts["sha256"])
                except (ValueError, UnicodeError, binascii.Error):
                    facts["invalid"] = True
                result.append(facts)
    return result


def validate(value):
    facts = base.validate(value)
    parts = images(value)
    if (
        [p.get("known_picture") for p in parts] != list(PICTURES)
        or any(not p.get("mime_png") or p.get("invalid") for p in parts)
        or [p["role"] for p in parts] != ["user", "model", "model"]
    ):
        raise ValueError("exact ordered imported images required")
    if parts[-1]["location"] != "functionResponse":
        raise ValueError("linked tool response image required")
    return {**facts, "ordered_user_assistant_tool_images": True, "images": parts}


def diagnostic(value, environment=None):
    return {**base.diagnostic(value, environment), "image_parts": images(value)}


class Handler(base.Handler):
    validator = staticmethod(validate)
    diagnose = staticmethod(diagnostic)


@contextmanager
def fixture():
    with base.fixture(handler=Handler) as server:
        yield server


def default_serializer_validate(value):
    """Exact supported images and the separately reported pinned planner omission."""
    facts = base.validate(value)
    parts = images(value)
    if (
        [p.get("known_picture") for p in parts] != ["prior_user", "tool_result"]
        or any(not p.get("mime_png") or p.get("invalid") for p in parts)
        or [p["role"] for p in parts] != ["user", "model"]
    ):
        raise ValueError("exact default-serializer user and tool images required")
    if parts[-1]["location"] != "functionResponse":
        raise ValueError("linked tool response image required")
    return {
        **facts,
        "ordered_user_tool_images": True,
        "assistant_image_absent_in_tested_default_context": True,
        "images": parts,
    }


class DefaultSerializerHandler(Handler):
    validator = staticmethod(default_serializer_validate)


@contextmanager
def default_serializer_fixture():
    with base.fixture(handler=DefaultSerializerHandler) as server:
        yield server
