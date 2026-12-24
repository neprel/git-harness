"""Private candidate codec: isolated SQLite, observed schema, no Native process."""

import json
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

import pytest

from git_harness.diagnostics import run_with_diagnostics
from git_harness.harnesses.antigravity import history, wire
from git_harness.history import (
    EventKind,
    HistoryConflict,
    MessageContent,
    PortableEvent,
    Provenance,
    Role,
    canonical_event_id,
)
from git_harness.session import Target

SID = "11111111-1111-4111-8111-111111111111"
TRAJECTORY = "22222222-2222-4222-8222-222222222222"
CWD = Path("/private/generated-workspace")
TIME = "2026-11-30T00:00:00Z"


def event(index, text, role=Role.USER):
    provenance = Provenance("codex", "source", index)
    return PortableEvent(
        canonical_event_id(provenance), provenance, EventKind.MESSAGE, MessageContent(text), role
    )


def candidate(events=None):
    if events is None:
        events = (
            event(0, "TASK026_NATIVE_CONTEXT_SEED"),
            event(1, "TASK026_NATIVE_CONTEXT_REPLY", Role.ASSISTANT),
        )
    return history.serialize_candidate(events, SID, TRAJECTORY, CWD, TIME)[0]


def edited(raw, sql, parameters=()):
    with sqlite3.connect(":memory:") as db:
        db.deserialize(raw)
        db.execute(sql, parameters)
        db.commit()
        return db.serialize()


def test_candidate_matches_captured_native_column_layout_and_ordered_text():
    fixture = json.loads(
        (Path(__file__).parents[1] / "fixtures/antigravity/native-1.5.20-schema.json").read_text()
    )
    raw = candidate()
    with sqlite3.connect(":memory:") as db:
        db.deserialize(raw)
        # Existing Native .db loading refuses version zero before reading steps.
        assert db.execute("PRAGMA user_version").fetchone()[0] == 1
        for name, columns in fixture["tables"].items():
            assert [list(row) for row in db.execute(f'PRAGMA table_info("{name}")')] == columns
    snapshot = history.decode(raw, SID)
    assert [(x.role.value, x.content.text) for x in snapshot.events] == [
        (x["synthetic"][0]["role"], x["synthetic"][0]["text"]) for x in fixture["observed_steps"]
    ]
    # This is a reconstructed fixture, not a claim to have retained original DB bytes.
    assert "not raw native database bytes" in fixture["provenance"]["kind"]


def test_version_initialization_does_not_reject_previously_readable_histories():
    original = candidate()
    previous = edited(original, "PRAGMA user_version=0")
    before, after = history.decode(previous, SID), history.decode(original, SID)
    assert before.events == after.events
    assert before.cursor == after.cursor
    assert history.decode(original, SID, before.cursor).events == ()


def test_candidate_is_deterministic_and_repeated_unicode_messages_keep_distinct_identity():
    events = (event(0, "Привет\nλ🙂"), event(1, "Привет\nλ🙂"), event(2, "完了", Role.ASSISTANT))
    raw = candidate(events)
    assert candidate(events) == raw
    snapshot = history.decode(raw, SID)
    assert [x.content.text for x in snapshot.events] == ["Привет\nλ🙂", "Привет\nλ🙂", "完了"]
    assert len({x.event_id for x in snapshot.events}) == 3
    assert history.decode(raw, SID, snapshot.cursor).events == ()


def test_append_cursor_is_exact_native_row_prefix_not_text_deduplication():
    original = candidate()
    cursor = history.decode(original, SID).cursor
    extended = candidate(
        (
            event(0, "TASK026_NATIVE_CONTEXT_SEED"),
            event(1, "TASK026_NATIVE_CONTEXT_REPLY", Role.ASSISTANT),
            event(2, "new"),
        )
    )
    assert [x.content.text for x in history.decode(extended, SID, cursor).events] == ["new"]
    mutated = edited(
        original, "UPDATE steps SET metadata=? WHERE idx=0", (b"changed-opaque-metadata",)
    )
    with pytest.raises(HistoryConflict, match="prefix changed"):
        history.decode(mutated, SID, cursor)
    rewind = edited(original, "DELETE FROM steps WHERE idx=1")
    with pytest.raises(HistoryConflict, match="prefix changed"):
        history.decode(rewind, SID, cursor)


def test_pending_step_does_not_advance_checkpoint():
    raw = candidate()
    pending = edited(raw, "UPDATE steps SET status=2 WHERE idx=1")
    snapshot = history.decode(pending, SID)
    assert snapshot.cursor.record_count == 1 and len(snapshot.events) == 1
    resumed = history.decode(raw, SID, snapshot.cursor)
    assert len(resumed.events) == 1 and resumed.events[0].role == Role.ASSISTANT


def test_real_wal_backup_decodes_committed_pages_without_mutating_native_files(tmp_path):
    from contextlib import closing

    path = tmp_path / "native.db"
    path.write_bytes(candidate())
    text = "Привет\nλ🙂"
    envelope = wire.integer_field(1, 14) + wire.integer_field(4, 3)
    envelope += wire.bytes_field(19, wire.text_field(2, text))
    with closing(sqlite3.connect(path)) as source:
        assert source.execute("PRAGMA journal_mode=WAL").fetchone() == ("wal",)
        source.execute("UPDATE steps SET step_payload=? WHERE idx=0", (envelope,))
        source.commit()
        with closing(sqlite3.connect(":memory:")) as backup:
            source.backup(backup)
            raw = backup.serialize()
        assert raw[18:20] == b"\x02\x02"
        before_db, before_wal = path.read_bytes(), Path(str(path) + "-wal").read_bytes()
        # Verify the actual SQLite limitation, not a fabricated decoder exception.
        with closing(sqlite3.connect(":memory:")) as unnormalized:
            unnormalized.deserialize(raw)
            with pytest.raises(sqlite3.OperationalError) as caught:
                unnormalized.execute("PRAGMA integrity_check")
            assert caught.value.sqlite_errorname == "SQLITE_CANTOPEN"
        result = history.decode(raw, SID)
        assert result.events[0].content.text == text
        assert history.decode(raw, SID, result.cursor).events == ()
        normalized = raw[:18] + b"\x01\x01" + raw[20:]
        assert history.decode(normalized, SID).cursor == result.cursor
        assert raw[18:20] == b"\x02\x02"
        assert path.read_bytes() == before_db
        assert Path(str(path) + "-wal").read_bytes() == before_wal


@pytest.mark.parametrize("version", [b"\x03\x03", b"\x01\x02"])
def test_unknown_sqlite_header_format_is_not_silently_normalized(version):
    raw = candidate()
    with pytest.raises(HistoryConflict, match="file format is unsupported"):
        history.decode(raw[:18] + version + raw[20:], SID)


def test_sqlite_failure_keeps_result_name_and_original_cause():
    raw = candidate()
    corrupt = raw[:16] + b"\x00\x00" + raw[18:]
    with pytest.raises(HistoryConflict, match="SQLITE_") as caught:
        history.decode(corrupt, SID)
    assert isinstance(caught.value.__cause__, sqlite3.Error)
    assert caught.value.__cause__.sqlite_errorname in str(caught.value)


@pytest.mark.parametrize(
    "sql,args",
    [
        ("UPDATE steps SET step_type=15 WHERE idx=0", ()),
        ("UPDATE steps SET idx=3 WHERE idx=1", ()),
        ("UPDATE steps SET has_subtrajectory=1 WHERE idx=0", ()),
        ("UPDATE steps SET step_format=1 WHERE idx=0", ()),
        ("UPDATE steps SET metadata=? WHERE idx=0", ("not-a-blob",)),
        ("UPDATE trajectory_meta SET cascade_id=?", (TRAJECTORY,)),
    ],
)
def test_unverified_storage_identity_schema_or_envelope_is_conflict(sql, args):
    with pytest.raises(HistoryConflict):
        history.decode(edited(candidate(), sql, args), SID)


def test_native_schema_metadata_is_optional_but_content_and_prefix_are_not(capsys, tmp_path):
    source = candidate()
    before = history.decode(source, SID)
    extra = edited(source, "ALTER TABLE steps ADD COLUMN futureField TEXT")
    extra = edited(extra, "UPDATE steps SET futureField='PRIVATE_NATIVE_VALUE'")
    extra = edited(extra, "ALTER TABLE steps DROP COLUMN render_info")
    extra = edited(extra, "DROP TABLE gen_metadata")
    assert history.decode(extra, SID).cursor == before.cursor
    assert history.decode(extra, SID, before.cursor).events == ()
    with sqlite3.connect(":memory:") as db:
        db.deserialize(extra)
        old = db.execute("SELECT step_payload FROM steps WHERE idx=0").fetchone()[0]
    extra = edited(
        extra,
        "UPDATE steps SET step_payload=? WHERE idx=0",
        (old + wire.text_field(255, "PRIVATE_NATIVE_VALUE"),),
    )
    after = history.decode(extra, SID)
    assert after.events == before.events
    assert history.decode(extra, SID, after.cursor).events == ()
    with pytest.raises(HistoryConflict, match="prefix"):
        history.decode(extra, SID, before.cursor)
    changed = edited(extra, "UPDATE steps SET metadata=? WHERE idx=0", (b"different",))
    with pytest.raises(HistoryConflict, match="prefix"):
        history.decode(changed, SID, after.cursor)
    populated = edited(source, "UPDATE steps SET render_info=? WHERE idx=0", (b"observed",))
    sealed = history.decode(populated, SID).cursor
    removed = edited(populated, "ALTER TABLE steps DROP COLUMN render_info")
    with pytest.raises(HistoryConflict, match="prefix"):
        history.decode(removed, SID, sealed)
    target = Target(tmp_path / "selected.json", tmp_path)
    run_with_diagnostics(target, lambda: history.decode(extra, SID))
    diagnostic = (target.runtime_directory / "diagnostics.log").read_text()
    warning = capsys.readouterr()
    assert not warning.out and not warning.err
    assert "Antigravity read_history" in diagnostic
    assert "futureField" in diagnostic and "render_info" in diagnostic
    assert "gen_metadata" in diagnostic and "PRIVATE_NATIVE_VALUE" not in diagnostic
    assert "255" in diagnostic


def test_missing_native_step_payload_is_a_read_command_error():
    changed = edited(candidate(), "ALTER TABLE steps DROP COLUMN step_payload")
    with pytest.raises(HistoryConflict, match="requires native field steps.step_payload"):
        history.decode(changed, SID)


@pytest.mark.parametrize("index,number,role", [(0, 19, "user"), (1, 20, "assistant")])
def test_nested_native_message_payload_addition_warns_without_content_loss(
    capsys, index, number, role, tmp_path
):
    source = candidate()
    before = history.decode(source, SID)
    with closing(sqlite3.connect(":memory:")) as db:
        db.deserialize(source)
        payload = db.execute("SELECT step_payload FROM steps WHERE idx=?", (index,)).fetchone()[0]
    parts = []
    for field, kind, value in wire.fields(payload):
        if (field, kind) == (number, 2):
            value += wire.text_field(255, "PRIVATE_NATIVE_VALUE")
        parts.append(
            wire.integer_field(field, value) if kind == 0 else wire.bytes_field(field, value)
        )
    changed = edited(
        source, "UPDATE steps SET step_payload=? WHERE idx=?", (b"".join(parts), index)
    )
    capsys.readouterr()
    after = history.decode(changed, SID)
    assert after.events == before.events
    assert history.decode(changed, SID, after.cursor).events == ()
    with pytest.raises(HistoryConflict, match="prefix"):
        history.decode(changed, SID, before.cursor)
    target = Target(tmp_path / "selected.json", tmp_path)
    run_with_diagnostics(target, lambda: history.decode(changed, SID))
    diagnostic = (target.runtime_directory / "diagnostics.log").read_text()
    captured = capsys.readouterr()
    assert not captured.out and not captured.err
    assert f"Antigravity read_history {role}-step payload" in diagnostic
    assert "255" in diagnostic and "PRIVATE_NATIVE_VALUE" not in diagnostic


def test_unknown_completed_step_is_omitted_with_loss_and_no_private_flattening():
    raw = edited(
        candidate(),
        "UPDATE steps SET step_type=999,step_payload=? WHERE idx=1",
        (b"PRIVATE_UNSUPPORTED_BYTES",),
    )
    snapshot = history.decode(raw, SID)
    assert len(snapshot.events) == 1 and snapshot.cursor.record_count == 2
    assert any(x.reason == "antigravity.unsupported_step" and x.count == 1 for x in snapshot.losses)
    assert "PRIVATE" not in repr(snapshot)


def test_private_response_fields_are_counted_not_portable_text():
    message = wire.text_field(1, "public") + wire.text_field(3, "PRIVATE_THINKING")
    envelope = wire.integer_field(1, 15) + wire.integer_field(4, 3) + wire.bytes_field(20, message)
    raw = edited(candidate(), "UPDATE steps SET step_payload=? WHERE idx=1", (envelope,))
    snapshot = history.decode(raw, SID)
    assert snapshot.events[-1].content.text == "public"
    assert any(x.reason == "antigravity.omitted_message_fields" for x in snapshot.losses)
    assert "PRIVATE_THINKING" not in repr(snapshot)


def external_input(system, index=0, raw=None):
    # Reconstructed from pinned descriptors, NOT retained native SEND body bytes.
    envelope = wire.integer_field(1, 101) + wire.integer_field(4, 3)
    envelope += wire.bytes_field(114, system)
    return edited(
        candidate() if raw is None else raw,
        "UPDATE steps SET step_type=101,step_payload=? WHERE idx=?",
        (envelope, index),
    )


@pytest.mark.parametrize("position", ["system", "agent"])
def test_existing_external_input_structural_metadata_warns_without_changing_text(
    position, capsys, tmp_path
):
    agent = wire.text_field(4, "controlled external input")
    source = external_input(wire.bytes_field(4, agent))
    before = history.decode(source, SID)
    extra = wire.text_field(255, "PRIVATE_NATIVE_VALUE")
    system = (
        wire.bytes_field(4, agent + extra)
        if position == "agent"
        else wire.bytes_field(4, agent) + extra
    )
    capsys.readouterr()
    changed = external_input(system)
    after = history.decode(changed, SID)
    assert after.events == before.events and history.decode(changed, SID, after.cursor).events == ()
    with pytest.raises(HistoryConflict, match="prefix"):
        history.decode(changed, SID, before.cursor)
    target = Target(tmp_path / "selected.json", tmp_path)
    run_with_diagnostics(target, lambda: history.decode(changed, SID))
    diagnostic = (target.runtime_directory / "diagnostics.log").read_text()
    captured = capsys.readouterr()
    assert not captured.out and not captured.err
    assert "255" in diagnostic and "Antigravity read_history" in diagnostic
    assert "PRIVATE_NATIVE_VALUE" not in diagnostic


def test_external_input_text_preserves_unicode_envelope_and_native_provenance():
    text = '{"from":"sender/1","message":"Привет\\nλ🙂"}'
    agent = wire.text_field(4, text) + wire.text_field(3, "native-sender")
    agent += wire.integer_field(11, 1)
    system = wire.text_field(1, "PRIVATE_SYSTEM_WRAPPER") + wire.bytes_field(4, agent)
    raw = external_input(system)
    snapshot = history.decode(raw, SID)
    message = snapshot.events[0]
    assert (message.role, message.content.text) == (Role.USER, text)
    assert message.provenance == Provenance("antigravity", SID, 0, f"{TRAJECTORY}:0")
    assert "PRIVATE_SYSTEM_WRAPPER" not in repr(snapshot)
    counts = {loss.reason: loss.count for loss in snapshot.losses}
    assert counts["antigravity.omitted_system_message_fields"] == 1
    assert counts["antigravity.omitted_agent_message_fields"] == 2
    assert history.decode(raw, SID, snapshot.cursor).losses == snapshot.losses
    # Identical content at another native index remains a distinct portable event.
    repeated = external_input(system, index=1, raw=raw)
    events = history.decode(repeated, SID).events
    assert events[0].content == events[1].content and events[0].event_id != events[1].event_id


@pytest.mark.parametrize(
    "system",
    [
        wire.text_field(1, "PRIVATE_SYSTEM_ONLY"),
        wire.bytes_field(4, wire.bytes_field(9, b"PRIVATE_EMBEDDED_STEP")),
        wire.bytes_field(4, wire.text_field(3, "PRIVATE_SENDER_ONLY")),
    ],
)
def test_system_only_or_embedded_step_is_omitted_with_loss(system):
    snapshot = history.decode(external_input(system), SID)
    assert len(snapshot.events) == 1 and snapshot.cursor.record_count == 2
    assert snapshot.events[0].role == Role.ASSISTANT
    assert "PRIVATE" not in repr(snapshot)
    assert any(x.reason == "antigravity.missing_message_text" for x in snapshot.losses)


@pytest.mark.parametrize(
    "system",
    [
        wire.bytes_field(4, wire.text_field(4, "a") + wire.text_field(4, "b")),
        wire.bytes_field(4, wire.text_field(4, "a") + wire.bytes_field(9, b"step")),
        wire.bytes_field(4, b"") + wire.bytes_field(4, b""),
        wire.integer_field(4, 1),
        wire.bytes_field(4, wire.integer_field(4, 1)),
        wire.bytes_field(4, wire.bytes_field(4, b"\xff")),
    ],
)
def test_external_input_ambiguous_wrong_wire_or_invalid_utf8_is_conflict(system):
    with pytest.raises(HistoryConflict):
        history.decode(external_input(system), SID)


@pytest.mark.parametrize("old_version", [1, 2, 3, 4, 5])
def test_external_input_append_cursor_and_old_omission_cursor_refusal(old_version):
    from dataclasses import replace

    raw = external_input(wire.bytes_field(4, wire.text_field(4, "external")))
    prefix = edited(raw, "DELETE FROM steps WHERE idx=1")
    cursor = history.decode(prefix, SID).cursor
    assert history.decode(raw, SID, cursor).events[0].role == Role.ASSISTANT
    old = replace(cursor, format_version=f"antigravity-1.5.20-sqlite-step-prefix-v{old_version}")
    with pytest.raises(HistoryConflict, match="prefix changed"):
        history.decode(raw, SID, old)
    changed = external_input(wire.bytes_field(4, wire.text_field(4, "changed")), raw=raw)
    with pytest.raises(HistoryConflict, match="prefix changed"):
        history.decode(changed, SID, cursor)


@pytest.mark.parametrize(
    "raw", [b"\x08\x80\x00", b"\x0a\x05x", b"\x00", b"\x0b", b"\x08" + b"\xff" * 9 + b"\x02"]
)
def test_malformed_or_noncanonical_wire_is_rejected(raw):
    with pytest.raises(HistoryConflict):
        wire.fields(raw)


def test_duplicate_singular_text_is_not_silently_chosen():
    message = wire.text_field(2, "first") + wire.text_field(2, "second")
    envelope = wire.integer_field(1, 14) + wire.integer_field(4, 3) + wire.bytes_field(19, message)
    raw = edited(candidate(), "UPDATE steps SET step_payload=? WHERE idx=0", (envelope,))
    with pytest.raises(HistoryConflict, match="ambiguous"):
        history.decode(raw, SID)


def test_invalid_database_is_conflict_not_absent_history():
    with pytest.raises(HistoryConflict):
        history.decode(b"not-a-database", SID)


def test_writer_preserves_tools_images_and_reports_timestamp_loss_without_source_mutation():
    from dataclasses import replace

    from git_harness.history import Image, ToolCallContent, ToolResultContent

    user = replace(
        event(0, "user"),
        content=MessageContent("user", (Image("image/png", "eA=="),)),
        timestamp=TIME,
    )
    call_source = Provenance("codex", "source", 1)
    result_source = Provenance("codex", "source", 2)
    call = PortableEvent(
        canonical_event_id(call_source),
        call_source,
        EventKind.TOOL_CALL,
        ToolCallContent("call", "tool", {}),
        Role.ASSISTANT,
    )
    result = PortableEvent(
        canonical_event_id(result_source),
        result_source,
        EventKind.TOOL_RESULT,
        ToolResultContent("call", "result"),
        Role.TOOL,
    )
    source = (user, call, result)
    data, losses = history.serialize_candidate(source, SID, TRAJECTORY, CWD, TIME)
    counts = {x.reason: x.count for x in losses}
    assert "antigravity.omitted_images" not in counts
    assert counts["antigravity.omitted_timestamp"] == 1
    assert "antigravity.unsupported_event" not in counts
    assert [value.kind for value in history.decode(data, SID).events] == [
        EventKind.MESSAGE,
        EventKind.TOOL_CALL,
        EventKind.TOOL_RESULT,
    ]
    assert history.decode(data, SID).events[0].content == user.content
    assert user.content.images and user.timestamp == TIME


def test_candidate_bytes_are_not_an_installer_or_an_advertised_native_capability():
    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.base import Capability

    assert (Capability.WRITE_HISTORY in HARNESSES["antigravity"].capabilities.supported) is (
        sys.platform in {"linux", "darwin"}
    )
    with pytest.raises(HistoryConflict):
        history.serialize_candidate((event(0, "user"),), SID, SID, CWD, TIME)
    with pytest.raises(HistoryConflict):
        history.serialize_candidate((event(0, "user"),), SID, TRAJECTORY, Path("relative"), TIME)


@pytest.mark.parametrize(
    "sender,hidden,omitted", [("system", 1, True), ("system", 0, False), ("external", 1, False)]
)
def test_only_hidden_system_runtime_note_is_omitted_with_loss_and_validated_prefix(
    sender, hidden, omitted
):
    agent = wire.text_field(3, sender) + wire.integer_field(11, hidden)
    agent += wire.text_field(4, "synthetic runtime context")
    raw = external_input(wire.bytes_field(4, agent))
    result = history.decode(raw, SID)
    assert len(result.events) == (1 if omitted else 2)
    assert result.cursor.record_count == 2
    losses = {x.reason: x.count for x in result.losses}
    assert losses.get("antigravity.omitted_runtime_system_message", 0) == int(omitted)
    assert "antigravity.missing_message_text" not in losses
    assert history.decode(raw, SID, result.cursor).events == ()
    changed = external_input(wire.bytes_field(4, agent + wire.text_field(6, "changed")), raw=raw)
    with pytest.raises(HistoryConflict, match="prefix changed"):
        history.decode(changed, SID, result.cursor)


def test_incremental_events_retain_full_validated_prefix_loss_totals_on_auxiliary_growth():
    raw = candidate()
    before = history.decode(raw, SID)
    changed = edited(
        raw, "INSERT INTO gen_metadata(idx,data,size) VALUES(?,?,?)", (37, b"synthetic", 9)
    )
    full = history.decode(changed, SID)
    incremental = history.decode(changed, SID, before.cursor)
    assert incremental.events == () and incremental.cursor == before.cursor == full.cursor
    assert incremental.losses == full.losses
    assert {value.reason: value.count for value in full.losses}[
        "antigravity.omitted_auxiliary_records"
    ] == 2
