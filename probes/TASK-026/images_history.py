"""Actual codec witness with content-free conflict reasons and complete row facts."""

import base64
import hashlib
import sqlite3
from contextlib import closing
from dataclasses import asdict

from images_fixture import (
    CALL_ID,
    REPLY,
    SECOND,
    SECOND_REPLY,
    SEED,
    TOOL_INPUT,
    TOOL_NAME,
    TOOL_OUTPUT,
)
from send_history import snapshot as row_snapshot

from git_harness.harnesses.antigravity.history import decode
from git_harness.history import (
    EventKind,
    HistoryConflict,
    Image,
    NativeCursor,
    ToolCallContent,
    ToolResultContent,
    event_record,
)


def snapshot(path, prefix=None):
    report = row_snapshot(path)
    with (
        closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as source,
        closing(sqlite3.connect(":memory:")) as backup,
    ):
        source.backup(backup)
        backup.row_factory = sqlite3.Row
        rows = backup.execute("SELECT * FROM steps ORDER BY idx LIMIT 65").fetchall()
        assert len(rows) <= 64
        report["native_rows"] = []
        for row in rows:
            facts = {}
            for key in row.keys():  # noqa: SIM118 - sqlite3.Row iterates values, not keys
                value = row[key]
                if isinstance(value, bytes):
                    facts[key] = {"bytes": len(value), "sha256": hashlib.sha256(value).hexdigest()}
                else:
                    assert value is None or type(value) is int, (
                        "unexpected native scalar; no export"
                    )
                    facts[key] = value
            report["native_rows"].append(facts)
        raw = backup.serialize()
    report["sqlite_header_versions"] = list(raw[18:20])
    try:
        current = decode(raw, path.stem)
        if prefix is not None:
            decode(raw, path.stem, NativeCursor(**prefix))
    except HistoryConflict as error:
        # These are bounded static product-code messages, never opaque payload text.
        report["codec_error"] = {"type": type(error).__name__, "reason": str(error)[:256]}
        return report
    allowed = {SEED, REPLY, SECOND, SECOND_REPLY}
    from images_fixture import PICTURES

    pictures = {
        name: (Image("image/png", base64.b64encode(data).decode()),)
        for name, data in PICTURES.items()
    }
    events = []
    for event in current.events:
        if event.kind is EventKind.MESSAGE:
            assert event.content.text in allowed, "unexpected text"
            expected = (
                pictures["prior_user"]
                if event.content.text == SEED
                else pictures["prior_assistant"]
                if event.content.text == REPLY
                else ()
            )
            assert event.content.images == expected, "unexpected Native image; no export"
        elif event.kind is EventKind.TOOL_CALL:
            assert event.content == ToolCallContent(CALL_ID, TOOL_NAME, {"text": TOOL_INPUT})
        elif event.kind is EventKind.TOOL_RESULT:
            assert event.content == ToolResultContent(
                CALL_ID, TOOL_OUTPUT, pictures["tool_result"], is_error=True
            )
        else:
            raise ValueError("unexpected native event; no export")
        events.append(event_record(event))
    report["codec"] = {
        "events": events,
        "event_provenance": [
            {**asdict(event.provenance), "event_id": event.event_id} for event in current.events
        ],
        "record_count": current.cursor.record_count,
        "cursor": asdict(current.cursor),
        "provided_prefix_verified": prefix is not None,
        "backup_sha256": hashlib.sha256(raw).hexdigest(),
        "losses": [{"reason": loss.reason, "count": loss.count} for loss in current.losses],
    }
    return report
