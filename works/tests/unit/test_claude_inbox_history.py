"""Reduced Native peer graphs; private actual captures stay outside the repository."""

import copy
from dataclasses import replace

import pytest

from git_harness.harnesses.claude import history as codec
from git_harness.history import (
    HistoryConflict,
    HistoryStore,
    SourceIdentity,
    SyncRequest,
    encode_event,
    synchronize,
)
from tests.unit.test_claude_channel_history import ASSISTANT, SID, core_source, raw, records

TEXT = "Complete Native peer decoration\nExact literal 世界\nKept without normalization"


def inbox(cwd, *, parent=None, suffix=False):
    rows = records(cwd)
    rows[0].update(
        parentUuid=parent,
        isSidechain=False,
        version="2.1.358",
        origin={
            "kind": "peer",
            "from": "unknown",
            "verifiedPeerPid": 999999,
            "verifiedPeerProcStart": "1234",
        },
        turnOrigin="peer",
        promptSource="system",
    )
    rows[0]["message"]["content"] = TEXT
    rows[1]["message"]["stop_reason"] = "end_turn"
    if suffix:
        rows[0]["uuid"] = "30000000-0000-4000-8000-000000000001"
        rows[1].update(uuid="30000000-0000-4000-8000-000000000002", parentUuid=rows[0]["uuid"])
    return rows


def ordinary(cwd):
    rows = records(cwd)
    rows[0]["isMeta"] = False
    rows[0]["message"]["content"] = "Ordinary prior context"
    return rows


def v3(raw_bytes, cwd):
    return replace(codec.decode(raw_bytes, SID, cwd).cursor, format_version=codec._CHANNEL_FORMAT)


def test_full_inbox_literal_provenance_and_repeat_without_live_peer(tmp_path):
    content = raw(inbox(tmp_path))
    snapshot = codec.decode(content, SID, tmp_path)
    assert [(x.role.value, x.content.text) for x in snapshot.events] == [
        ("user", TEXT),
        ("assistant", "TASK027_FIXED_CHANNEL_REPLY"),
    ]
    assert snapshot.events[0].provenance.source_id == inbox(tmp_path)[0]["uuid"]
    assert snapshot.cursor.format_version == codec.FORMAT and not snapshot.losses
    repeat = codec.decode(content, SID, tmp_path, snapshot.cursor)
    assert not repeat.events and not repeat.losses and repeat.cursor == snapshot.cursor


@pytest.mark.parametrize(
    "field,value",
    [
        ("isMeta", False),
        ("isSidechain", True),
        ("isCompactSummary", True),
        ("isVisibleInTranscriptOnly", True),
        ("turnOrigin", "other"),
        ("promptSource", "user"),
        ("origin", {}),
        ("origin", {"kind": "peer"}),
        ("message", {"role": "assistant", "content": TEXT}),
        ("message", {"role": "user", "content": [{"type": "text", "text": TEXT}]}),
        ("message", {"role": "user", "content": " "}),
    ],
)
def test_only_supported_native_peer_family_is_promoted(tmp_path, field, value):
    rows = inbox(tmp_path)
    rows[0][field] = value
    assert codec._inbox_user(rows[0]) is False
    if field == "isMeta":
        return  # An ordinary USER keeps its existing non-meta interpretation.
    try:
        snapshot = codec.decode(raw(rows), SID, tmp_path)
    except HistoryConflict:
        pass
    else:
        assert all(event.role.value != "user" for event in snapshot.events)


@pytest.mark.parametrize(
    "field,value",
    [
        ("kind", "channel"),
        ("from", ""),
        ("from", None),
        ("verifiedPeerPid", True),
        ("verifiedPeerPid", 0),
        ("verifiedPeerProcStart", 1234),
        ("verifiedPeerProcStart", "unknown"),
        ("verifiedPeerProcStart", "１２３"),
    ],
)
def test_malformed_peer_origin_remains_metadata(tmp_path, field, value):
    rows = inbox(tmp_path)
    rows[0]["origin"][field] = value
    snapshot = codec.decode(raw(rows), SID, tmp_path)
    assert [x.role.value for x in snapshot.events] == ["assistant"]
    assert snapshot.losses


@pytest.mark.parametrize("channel", [False, True])
def test_v3_unchanged_prefix_then_unread_inbox_transitions_once(tmp_path, channel):
    initial = raw(records(tmp_path) if channel else ordinary(tmp_path))
    previous = v3(initial, tmp_path)
    assert codec.decode(initial, SID, tmp_path, previous).cursor == previous
    content = initial + raw(inbox(tmp_path, parent=ASSISTANT, suffix=True))
    suffix = codec.decode(content, SID, tmp_path, previous)
    assert [x.role.value for x in suffix.events] == ["user", "assistant"]
    assert suffix.cursor.format_version == codec.FORMAT
    assert codec.cursor_lineage(previous, suffix.cursor) is True
    full = codec.decode(content, SID, tmp_path)
    assert tuple(map(encode_event, full.events[-2:])) == tuple(map(encode_event, suffix.events))
    assert not codec.decode(content, SID, tmp_path, suffix.cursor).events
    with pytest.raises(HistoryConflict, match="prefix"):
        codec.decode(content.replace(b'"isMeta":', b'"isMeta": '), SID, tmp_path, previous)


def test_v3_consumed_omission_and_v2_unread_inbox_refuse(tmp_path):
    consumed = raw(inbox(tmp_path))
    with pytest.raises(HistoryConflict, match="consumed incompatible Inbox"):
        codec.decode(consumed, SID, tmp_path, v3(consumed, tmp_path))
    initial = raw(ordinary(tmp_path))
    previous = replace(v3(initial, tmp_path), format_version=codec._PREVIOUS_FORMAT)
    with pytest.raises(HistoryConflict, match="graph-v2"):
        codec.decode(
            initial + raw(inbox(tmp_path, parent=ASSISTANT, suffix=True)), SID, tmp_path, previous
        )


def test_inactive_inbox_does_not_change_v3_or_loss_accounting(tmp_path):
    rows = [*ordinary(tmp_path), *inbox(tmp_path, suffix=True)]
    rows.append({"type": "last-prompt", "leafUuid": ASSISTANT})
    content = raw(rows)
    previous = v3(content, tmp_path)
    result = codec.decode(content, SID, tmp_path, previous)
    assert not result.events and not result.losses and result.cursor == previous


def test_supported_inbox_continuation_reuses_branch_completion_guards(tmp_path):
    initial = raw([*ordinary(tmp_path), {"type": "last-prompt", "leafUuid": ASSISTANT}])
    previous = v3(initial, tmp_path)
    suffix = inbox(tmp_path, parent=ASSISTANT, suffix=True)
    result = codec.decode(initial + raw(suffix), SID, tmp_path, previous)
    assert [x.role.value for x in result.events] == ["user", "assistant"]
    fork = copy.deepcopy(suffix)
    fork[0]["uuid"] = "40000000-0000-4000-8000-000000000001"
    fork[1].update(uuid="40000000-0000-4000-8000-000000000002", parentUuid=fork[0]["uuid"])
    with pytest.raises(HistoryConflict, match="competing"):
        codec.decode(initial + raw([*suffix, *fork]), SID, tmp_path, previous)
    suffix[1]["message"].pop("stop_reason")
    held = codec.decode(initial + raw(suffix), SID, tmp_path, previous)
    assert not held.events and held.cursor == previous


def test_incomplete_physical_tail_does_not_advance_then_complete_suffix(tmp_path):
    initial = raw(ordinary(tmp_path))
    previous = v3(initial, tmp_path)
    addition = raw(inbox(tmp_path, parent=ASSISTANT, suffix=True))
    with pytest.raises(HistoryConflict, match="incomplete"):
        codec.decode(initial + addition[:-5], SID, tmp_path, previous)
    assert len(codec.decode(initial + addition, SID, tmp_path, previous).events) == 2


def test_real_core_v3_unread_transition_reload_and_repeat(workspace):
    adapter, store, path, _ = core_source(workspace)
    initial = raw(ordinary(workspace.work))
    path.write_bytes(initial)
    old = v3(initial, workspace.work)
    source = SourceIdentity("claude", SID)
    with store.writer(create=True) as writer:
        writer.checkpoint(source, codec.decode(initial, SID, workspace.work).events, old)
    before = store.snapshot()
    content = initial + raw(inbox(workspace.work, parent=ASSISTANT, suffix=True))
    path.write_bytes(content)
    result = synchronize(store, {"claude": adapter}, workspace.environment, SyncRequest(2))
    assert result.added_count == 2
    after = HistoryStore(store.target).snapshot()
    assert after.events[:2] == before.events and after.losses == before.losses
    assert after.sessions[source.key].cursor.format_version == codec.FORMAT
    assert (
        synchronize(store, {"claude": adapter}, workspace.environment, SyncRequest(2)).added_count
        == 0
    )
    assert store.snapshot() == after and path.read_bytes() == content


def test_core_consumed_inbox_refusal_keeps_canonical_and_native(workspace):
    adapter, store, path, _ = core_source(workspace)
    content = raw(inbox(workspace.work))
    path.write_bytes(content)
    current = codec.decode(content, SID, workspace.work)
    old = codec._all(content, SID, workspace.work, inbox=False)
    source = SourceIdentity("claude", SID)
    with store.writer(create=True) as writer:
        writer.checkpoint(
            source,
            old.events,
            replace(current.cursor, format_version=codec._CHANNEL_FORMAT),
            losses=(codec.LossCounter("claude.native_metadata", 1),),
        )
    before = store.snapshot()
    with pytest.raises(HistoryConflict, match="consumed incompatible Inbox"):
        synchronize(store, {"claude": adapter}, workspace.environment, SyncRequest(2))
    assert store.snapshot() == before and path.read_bytes() == content


def test_core_original_imported_v3_boundary_survives_transition_reload(workspace):
    adapter, store, path, _ = core_source(workspace)
    content = raw(ordinary(workspace.work))
    path.write_bytes(content)
    snapshot = codec.decode(content, SID, workspace.work)
    old = v3(content, workspace.work)
    source = SourceIdentity("claude", SID)
    original = SourceIdentity("claude", "50000000-0000-4000-8000-000000000001")
    with store.writer(create=True) as writer:
        events = tuple(
            replace(x, provenance=replace(x.provenance, session_id=original.session_id))
            for x in snapshot.events
        )
        writer.checkpoint(original, events, replace(old, session_id=original.session_id))
        intent = writer.begin_import("claude")
        writer.complete_import(intent["id"], source, old, writer.snapshot.boundary, verified=True)
    before = store.snapshot()
    imported = before.sessions[source.key]
    content += raw(inbox(workspace.work, parent=ASSISTANT, suffix=True))
    path.write_bytes(content)
    request = SyncRequest(2, expected_source=source)
    assert synchronize(store, {"claude": adapter}, workspace.environment, request).added_count == 2
    after = HistoryStore(store.target).snapshot()
    current = after.sessions[source.key]
    assert current.imported_cursor == imported.imported_cursor == old
    assert current.projection == imported.projection
    assert current.import_id == imported.import_id
    assert current.cursor.format_version == codec.FORMAT
    assert after.events[:2] == before.events
    assert (
        synchronize(
            HistoryStore(store.target), {"claude": adapter}, workspace.environment, request
        ).added_count
        == 0
    )
    assert HistoryStore(store.target).snapshot() == after and path.read_bytes() == content


@pytest.mark.parametrize("change", ["unknown", "reverse", "v2", "same_position", "other_adapter"])
def test_core_default_or_unqualified_format_change_refuses(workspace, change):
    _, store, _, _ = core_source(workspace)
    initial = raw(ordinary(workspace.work))
    decoded = codec.decode(initial, SID, workspace.work)
    old = replace(decoded.cursor, format_version=codec._CHANNEL_FORMAT)
    new = replace(
        decoded.cursor,
        record_count=decoded.cursor.record_count + 1,
        byte_offset=decoded.cursor.byte_offset + 10,
    )
    source = SourceIdentity("claude", SID)
    events = decoded.events
    if change == "unknown":
        new = replace(new, format_version="unknown")
    elif change == "reverse":
        old, new = (
            replace(old, format_version=codec.FORMAT),
            replace(new, format_version=codec._CHANNEL_FORMAT),
        )
    elif change == "v2":
        old = replace(old, format_version=codec._PREVIOUS_FORMAT)
    elif change == "same_position":
        new = decoded.cursor
    elif change == "other_adapter":
        source = SourceIdentity("other", SID)
        old, new = replace(old, harness="other"), replace(new, harness="other")
        events = tuple(
            replace(x, provenance=replace(x.provenance, harness="other")) for x in events
        )
    with store.writer(create=True) as writer:
        writer.checkpoint(source, events, old)
    before = store.snapshot()
    with store.writer() as writer, pytest.raises(HistoryConflict, match="lineage"):
        writer.checkpoint(source, (), new, validated_from=old)
    assert store.snapshot() == before


@pytest.mark.parametrize("change", ["selection", "context"])
def test_core_transition_rechecks_selection_and_context_before_publication(
    workspace,
    monkeypatch,
    change,
):
    from git_harness.harnesses.claude import read_context, storage
    from git_harness.session import atomic_json, read_registration

    adapter, store, path, _ = core_source(workspace)
    path.write_bytes(raw(ordinary(workspace.work)))
    actual_read = adapter.read_history

    def old_reader(request):
        result = actual_read(request)
        return replace(
            result,
            cursor=replace(result.cursor, format_version=codec._CHANNEL_FORMAT),
            session=replace(
                result.session,
                history_context=read_context.encode(
                    result.session,
                    storage.native_home(workspace.environment),
                    client_version="2.1.358",
                ),
            ),
        )

    monkeypatch.setattr(adapter, "read_history", old_reader)
    assert (
        synchronize(store, {"claude": adapter}, workspace.environment, SyncRequest(2)).added_count
        == 2
    )
    before = store.snapshot()
    content = path.read_bytes() + raw(inbox(workspace.work, parent=ASSISTANT, suffix=True))
    path.write_bytes(content)

    def interrupted(request):
        result = actual_read(request)
        if change == "selection":
            data = read_registration(store.target)
            data["claude"]["session_id"] = "60000000-0000-4000-8000-000000000001"
            atomic_json(store.target.path, data)
        else:
            result = replace(result, session=replace(result.session, history_context="foreign"))
        return result

    monkeypatch.setattr(adapter, "read_history", interrupted)
    with pytest.raises(HistoryConflict):
        synchronize(store, {"claude": adapter}, workspace.environment, SyncRequest(2))
    after = store.snapshot()
    assert after.events == before.events and path.read_bytes() == content
    assert after == before


def test_complete_user_prefix_then_assistant_has_same_identity_as_full_read(tmp_path):
    rows = inbox(tmp_path)
    first = codec.decode(raw(rows[:1]), SID, tmp_path)
    suffix = codec.decode(raw(rows), SID, tmp_path, first.cursor)
    full = codec.decode(raw(rows), SID, tmp_path)
    assert [x.role.value for x in first.events] == ["user"]
    assert [x.role.value for x in suffix.events] == ["assistant"]
    assert tuple(map(encode_event, (*first.events, *suffix.events))) == tuple(
        map(encode_event, full.events)
    )
