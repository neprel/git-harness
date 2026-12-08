"""Conservative Codex 0.165 rollout codecs.

Adapted from xhluca/session-migrate formats/codex.py at
fefb719088dc0157b16f071065daa30434a0b980, copyright (c) 2026 xhluca,
MIT; see THIRD_PARTY_NOTICES.md. Changes: typed portable content, one canonical
message plane per mode, strict prefix cursors, completed tools only, no private
reasoning or runtime context, and no text-based identity or deduplication.
"""

from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from uuid import UUID

from ...errors import GitHarnessError
from ...history import (
    CompactionContent,
    EventKind,
    HistoryConflict,
    Image,
    LossCounter,
    MessageContent,
    NativeCursor,
    PortableEvent,
    Provenance,
    Role,
    ToolCallContent,
    ToolResultContent,
    canonical_event_id,
    encode_event,
)

VERSION = "0.165.0"
# Internal codec identifiers remain stable across native application updates.
FORMATS = {mode: f"codex-{VERSION}-{mode}-v1" for mode in ("legacy", "paginated")}


def release(value):
    """Observed application provenance only, never compatibility authority."""
    return value if isinstance(value, str) and value and "\0" not in value else None


def _warn_fields(value, known, optional=(), *, operation="read_history"):
    for field in sorted(set(value) - set(known)):
        print(f"warning: Codex {operation}: additional native field {field!a:.80}", file=sys.stderr)
    for field in optional:
        if field not in value:
            print(
                f"warning: Codex {operation}: missing optional native field {field}",
                file=sys.stderr,
            )


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate native field")
        result[key] = value
    return result


def _constant(value):
    raise ValueError("non-finite native number")


def _json(raw):
    return json.loads(raw, object_pairs_hook=_pairs, parse_constant=_constant)


def _dump(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":"))


def _text(value):
    if not isinstance(value, str) or "\0" in value:
        raise HistoryConflict("Codex history contains an invalid text field")
    return value


def _timestamp(value):
    if not isinstance(value, str) or "T" not in value:
        raise HistoryConflict("Codex history has an invalid timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            raise ValueError
    except ValueError as error:
        raise HistoryConflict("Codex history has an invalid timestamp") from error
    return value


def session_id(value):
    try:
        if not isinstance(value, str) or str(UUID(value)) != value:
            raise ValueError
    except (ValueError, AttributeError) as error:
        raise HistoryConflict("Codex history has an invalid session identity") from error
    return value


def _image(url, losses):
    if not isinstance(url, str) or not url.startswith("data:image/") or ";base64," not in url:
        losses["codex.unsupported_image"] += 1
        return None
    header, data = url.split(";base64,", 1)
    if header[5:] not in {"image/png", "image/jpeg", "image/gif", "image/webp"}:
        losses["codex.unsupported_image"] += 1
        return None
    image = Image(header[5:], data)
    # The shared event validator checks allowed MIME, canonical base64 and UTF-8.
    return image


@dataclass(frozen=True)
class Snapshot:
    events: tuple[PortableEvent, ...]
    cursor: NativeCursor
    losses: tuple[LossCounter, ...]


def decode(raw: bytes, native_id: str, cwd: Path, cursor: NativeCursor | None = None) -> Snapshot:
    """Read a complete immutable prefix; hold the cursor before unfinished tools."""
    session_id(native_id)
    if not raw or not raw.endswith(b"\n"):
        raise HistoryConflict("Codex rollout has an empty or incomplete record")
    lines = raw.splitlines(keepends=True)
    try:
        records = [_json(line) for line in lines]
    except (ValueError, UnicodeError, RecursionError) as error:
        raise HistoryConflict("Codex rollout contains malformed JSON") from error
    if any(
        not isinstance(record, dict) or not isinstance(record.get("payload"), dict)
        for record in records
    ):
        raise HistoryConflict("Codex rollout contains an invalid envelope")
    first = records[0]
    meta = first["payload"]
    _warn_fields(
        meta,
        {
            "id",
            "session_id",
            "cwd",
            "timestamp",
            "history_mode",
            "history_base",
            "subagent_history_start_ordinal",
            "originator",
            "cli_version",
            "source",
            "model_provider",
            "git",
            "instructions",
            "base_instructions",
            "agent_path",
            "session_source",
            "forked_from_id",
        },
        ("cli_version", "history_mode"),
    )
    if "id" not in meta and "session_id" not in meta:
        raise HistoryConflict("Codex read_history requires native field session_meta.id/session_id")
    if "cwd" not in meta:
        raise HistoryConflict("Codex read_history requires native field session_meta.cwd")
    mode = meta.get("history_mode", "legacy")
    if (
        first.get("type") != "session_meta"
        or meta.get("id", meta.get("session_id")) != native_id
        or meta.get("session_id", native_id) != native_id
        or mode not in {"legacy", "paginated"}
        or meta.get("history_base") is not None
        or meta.get("subagent_history_start_ordinal") is not None
        or not isinstance(meta.get("cwd"), str)
        or not Path(meta["cwd"]).is_absolute()
        or Path(meta["cwd"]).resolve() != cwd.resolve()
    ):
        raise HistoryConflict("Codex rollout root, version or launch identity is unsupported")
    for index, record in enumerate(records):
        _warn_fields(record, {"type", "payload", "timestamp", "ordinal"}, ("timestamp",))
        if index and record.get("type") == "session_meta":
            raise HistoryConflict("Codex rollout contains another session root")
        if mode == "paginated" and (
            type(record.get("ordinal")) is not int or record["ordinal"] != index
        ):
            raise HistoryConflict("Codex paginated ordinals are not contiguous from zero")
        if mode == "legacy" and "ordinal" in record:
            raise HistoryConflict("Codex legacy rollout mixes ordinal formats")
    format_version = FORMATS[mode]
    start = 0
    if cursor is not None:
        start = cursor.record_count
        if type(start) is not int or not 0 <= start <= len(lines):
            raise HistoryConflict("Codex native cursor position is invalid")
        prefix = b"".join(lines[:start])
        if (
            cursor.harness != "codex"
            or cursor.session_id != native_id
            or cursor.format_version != format_version
            or type(start) is not int
            or not 0 <= start <= len(lines)
            or cursor.last_record_id is not None
            or cursor.branch_head is not None
            or cursor.byte_offset != len(prefix)
            or cursor.prefix_sha256 != hashlib.sha256(prefix).hexdigest()
        ):
            raise HistoryConflict("Codex native prefix was replaced, rewound or changed")

    events = []
    losses = Counter()
    pending = {}
    seen_calls = set()
    omitted_calls = set()

    def loss(reason, index, count=1):
        if index >= start:
            losses[reason] += count

    def emit(index, kind, content, role=None, block=None):
        provenance = Provenance("codex", native_id, index, block_index=block)
        event = PortableEvent(
            canonical_event_id(provenance),
            provenance,
            kind,
            content,
            role,
            _timestamp(records[index]["timestamp"]) if "timestamp" in records[index] else None,
        )
        try:
            encode_event(event)
        except GitHarnessError as error:
            raise HistoryConflict("Codex portable content could not be validated") from error
        events.append(event)

    def message(index, role, text, urls=(), block=None):
        images = tuple(image for url in urls if (image := _image(url, Counter())) is not None)
        loss("codex.unsupported_image", index, len(urls) - len(images))
        emit(index, EventKind.MESSAGE, MessageContent(_text(text), images), role, block)

    for index, record in enumerate(records):
        kind, payload = record.get("type"), record["payload"]
        if kind != "session_meta":
            _warn_fields(
                payload,
                {
                    "type",
                    "message",
                    "images",
                    "local_images",
                    "content",
                    "role",
                    "call_id",
                    "name",
                    "arguments",
                    "input",
                    "output",
                    "item",
                    "thread_id",
                    "replacement_history",
                    "phase",
                    "end_turn",
                    "encrypted_content",
                },
            )
        item_type = payload.get("type")
        if kind == "session_meta":
            continue
        if kind == "compacted":
            if payload.get("replacement_history") is not None or (
                cursor is not None and index >= start and mode != "legacy"
            ):
                raise HistoryConflict("Codex compaction continuity is not proved")
            emit(index, EventKind.COMPACTION, CompactionContent(_text(payload.get("message"))))
        elif kind == "event_msg":
            if mode == "legacy" and item_type in {"user_message", "agent_message"}:
                role = Role.USER if item_type == "user_message" else Role.ASSISTANT
                urls = payload.get("images", [])
                if not isinstance(urls, list):
                    raise HistoryConflict("Codex message image list is invalid")
                message(index, role, payload.get("message"), urls)
                loss("codex.local_image", index, len(payload.get("local_images", [])))
            elif mode == "paginated" and item_type == "item_completed":
                item = payload.get("item")
                if not isinstance(item, dict) or payload.get("thread_id") != native_id:
                    raise HistoryConflict("Codex completed item has another native identity")
                native_kind = item.get("type")
                if native_kind not in {"UserMessage", "AgentMessage"}:
                    loss("codex.unsupported_completed_item", index)
                    continue
                blocks = item.get("content")
                if not isinstance(blocks, list):
                    raise HistoryConflict("Codex completed message has invalid content")
                role = Role.USER if native_kind == "UserMessage" else Role.ASSISTANT
                # Preserve native block order as positional portable events,
                # following the upstream completed-item mapping.
                for block_index, block in enumerate(blocks):
                    if not isinstance(block, dict):
                        raise HistoryConflict("Codex completed message has invalid block")
                    _warn_fields(block, {"type", "text", "image_url"})
                    if block.get("type") in {"text", "Text"}:
                        message(index, role, block.get("text"), block=block_index)
                    elif block.get("type") == "image" and role == Role.USER:
                        message(index, role, "", [block.get("image_url")], block=block_index)
                    else:
                        loss("codex.unsupported_message_block", index)
            elif item_type in {"agent_reasoning", "agent_reasoning_raw_content"}:
                loss("codex.private_reasoning", index)
            elif item_type not in {
                "task_started",
                "task_complete",
                "token_count",
                "thread_settings_applied",
                "thread_name_updated",
            }:
                loss("codex.unsupported_event", index)
        elif kind == "response_item":
            if item_type == "message":
                # Legacy UI messages are authoritative. Never migrate synthetic
                # user/developer/system provider context or deduplicate by text.
                # An image-only user provider message is a separate native item.
                blocks = payload.get("content")
                if isinstance(blocks, list):
                    for block in blocks:
                        if isinstance(block, dict):
                            _warn_fields(block, {"type", "text", "image_url"})
                if (
                    mode == "legacy"
                    and payload.get("role") == "user"
                    and isinstance(blocks, list)
                    and blocks
                    and all(
                        isinstance(block, dict) and block.get("type") == "input_image"
                        for block in blocks
                    )
                ):
                    message(index, Role.USER, "", [block.get("image_url") for block in blocks])
                continue
            if item_type in {"function_call", "custom_tool_call"}:
                call = _text(payload.get("call_id"))
                if not call or call in seen_calls:
                    raise HistoryConflict("Codex native tool identity is reused")
                seen_calls.add(call)
                pending[call] = index
                try:
                    arguments = _json(payload.get("arguments", payload.get("input")))
                except (ValueError, TypeError, RecursionError):
                    arguments = None
                if not isinstance(arguments, dict) or not isinstance(payload.get("name"), str):
                    omitted_calls.add(call)
                    loss("codex.unsupported_tool_call", index)
                else:
                    emit(
                        index,
                        EventKind.TOOL_CALL,
                        ToolCallContent(call, payload["name"], arguments),
                        Role.ASSISTANT,
                    )
            elif item_type in {"function_call_output", "custom_tool_call_output"}:
                call = _text(payload.get("call_id"))
                if call not in pending:
                    raise HistoryConflict("Codex tool result has no pending call")
                del pending[call]
                output = payload.get("output")
                if call in omitted_calls:
                    loss("codex.unsupported_tool_result", index)
                elif isinstance(output, str):
                    emit(index, EventKind.TOOL_RESULT, ToolResultContent(call, output), Role.TOOL)
                else:
                    # No guessed flattening of structured/private native blocks.
                    raise HistoryConflict("Codex structured tool result is unsupported")
            elif item_type == "reasoning":
                loss("codex.private_reasoning", index)
            else:
                loss("codex.unsupported_response_item", index)
        elif kind not in {"turn_context", "world_state", "token_usage_record"}:
            loss("codex.unsupported_record", index)

    end = min(pending.values(), default=len(lines))
    if end < start:
        raise HistoryConflict("Codex cursor crossed an unfinished tool")
    prefix = b"".join(lines[:end])
    # Losses only cover the published prefix, not a pending tool's later tail.
    if end != len(lines):
        return decode(prefix, native_id, cwd, cursor)
    return Snapshot(
        tuple(event for event in events if start <= event.provenance.record_index < end),
        NativeCursor(
            "codex",
            native_id,
            format_version,
            end,
            hashlib.sha256(prefix).hexdigest(),
            byte_offset=len(prefix),
        ),
        tuple(LossCounter(reason, count) for reason, count in sorted(losses.items()) if count),
    )


def serialize(
    events: tuple[PortableEvent, ...],
    native_id: str,
    cwd: Path,
    timestamp: str,
    *,
    model_provider: str = "openai",
    client_version: str | None = None,
) -> tuple[bytes, tuple[LossCounter, ...]]:
    """Create a fresh legacy projection; publication is the adapter's job."""
    session_id(native_id)
    _timestamp(timestamp)
    if not isinstance(model_provider, str) or not model_provider or "\0" in model_provider:
        raise HistoryConflict("Codex import provider is invalid")
    records = [
        {
            "timestamp": timestamp,
            "type": "session_meta",
            "payload": {
                "session_id": native_id,
                "id": native_id,
                "timestamp": timestamp,
                "cwd": str(cwd),
                "originator": "git-harness",
                "cli_version": release(client_version),
                "source": "cli",
                "model_provider": model_provider,
                "history_mode": "legacy",
            },
        }
    ]
    losses = Counter()
    pending, complete, used_ids = {}, set(), set()
    for event in events:
        encode_event(event)
        when = event.timestamp or timestamp
        if event.timestamp is None and (
            not isinstance(event.content, CompactionContent) or event.content.summary
        ):
            losses["codex.added_timestamp"] += 1
        content = event.content

        def append(kind, payload, when=when):
            records.append({"timestamp": when, "type": kind, "payload": payload})

        if isinstance(content, MessageContent):
            role = str(event.role)
            images = content.images if event.role == Role.USER else ()
            losses["codex.assistant_image"] += len(content.images) - len(images)
            urls = [f"data:{image.mime_type};base64,{image.data_base64}" for image in images]
            append(
                "event_msg",
                {
                    "type": "user_message" if event.role == Role.USER else "agent_message",
                    "message": content.text,
                    "images": urls,
                },
            )
            blocks = [
                {
                    "type": "input_text" if event.role == Role.USER else "output_text",
                    "text": content.text,
                }
            ]
            blocks.extend({"type": "input_image", "image_url": url} for url in urls)
            append("response_item", {"type": "message", "role": role, "content": blocks})
        elif isinstance(content, ToolCallContent):
            source_key = (event.provenance.harness, event.provenance.session_id, content.call_id)
            if source_key in pending or source_key in complete:
                raise HistoryConflict("portable tool identity is reused")
            projected_id = content.call_id
            if projected_id in used_ids:
                projected_id = (
                    "call_gh_" + hashlib.sha256(_dump(source_key).encode()).hexdigest()[:32]
                )
                while projected_id in used_ids:
                    projected_id += "_"
                losses["codex.renamed_tool_identity"] += 1
            used_ids.add(projected_id)
            pending[source_key] = projected_id
            losses["codex.normalized_tool_role"] += event.role != Role.ASSISTANT
            append(
                "response_item",
                {
                    "type": "function_call",
                    "name": content.name,
                    "arguments": _dump(content.arguments),
                    "call_id": projected_id,
                },
            )
        elif isinstance(content, ToolResultContent):
            source_key = (event.provenance.harness, event.provenance.session_id, content.call_id)
            if source_key not in pending:
                raise HistoryConflict("portable tool result has no pending call")
            projected_id = pending.pop(source_key)
            complete.add(source_key)
            losses["codex.renamed_tool_identity"] += projected_id != content.call_id
            losses["codex.normalized_tool_role"] += event.role != Role.TOOL
            losses["codex.tool_result_image"] += len(content.images)
            losses["codex.tool_error_flag"] += content.is_error
            append(
                "response_item",
                {
                    "type": "function_call_output",
                    "call_id": projected_id,
                    "output": content.text,
                },
            )
        elif content.summary:
            losses["codex.normalized_compaction_role"] += event.role is not None
            append("compacted", {"message": content.summary})
        else:
            losses["codex.empty_compaction"] += 1
    if pending:
        raise HistoryConflict("portable projection contains unfinished tools")
    raw = ("\n".join(_dump(record) for record in records) + "\n").encode("utf-8")
    return raw, tuple(
        LossCounter(reason, count) for reason, count in sorted(losses.items()) if count
    )
