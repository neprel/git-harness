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
        ("from", "peer\0value"),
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
    suffix[0]["origin"].pop("verifiedPeerPid")
    suffix[0]["origin"].pop("verifiedPeerProcStart")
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


@pytest.mark.parametrize("corruption", [None, "uuid", "foreign-branch", "tool"])
def test_optional_peer_hints_preserve_graph_and_tool_validation(tmp_path, corruption):
    from tests.unit.test_claude_history import SID as tool_sid
    from tests.unit.test_claude_history import records as tool_records

    rows = tool_records()
    for row in rows:
        row["cwd"] = str(tmp_path)
    rows[0].update(
        isMeta=True,
        origin={"kind": "peer", "from": "unknown"},
        turnOrigin="peer",
        promptSource="system",
    )
    rows[0]["message"]["content"] = TEXT
    if corruption == "uuid":
        rows[0]["uuid"] = "not-a-uuid"
    elif corruption == "foreign-branch":
        rows[0]["parentUuid"] = "30000000-0000-4000-8000-000000000000"
    elif corruption == "tool":
        rows[2]["message"]["content"][0]["tool_use_id"] = "missing"
    if corruption:
        with pytest.raises(HistoryConflict):
            codec.decode(raw(rows), tool_sid, tmp_path)
        return
    snapshot = codec.decode(raw(rows), tool_sid, tmp_path)
    assert snapshot.events[0].role.value == "user"
    assert snapshot.events[0].content.text == TEXT
    calls = [event.content.call_id for event in snapshot.events if event.kind.value == "tool_call"]
    results = [
        event.content.call_id for event in snapshot.events if event.kind.value == "tool_result"
    ]
    assert calls == results == ["toolu_fixture_1"]


def test_incomplete_physical_tail_does_not_advance_then_complete_suffix(tmp_path):
    initial = raw(ordinary(tmp_path))
    previous = v3(initial, tmp_path)
    addition = raw(inbox(tmp_path, parent=ASSISTANT, suffix=True))
    with pytest.raises(HistoryConflict, match="incomplete"):
        codec.decode(initial + addition[:-5], SID, tmp_path, previous)
    assert len(codec.decode(initial + addition, SID, tmp_path, previous).events) == 2


@pytest.mark.parametrize("shape", ["absent", "pid-only", "start-only", "unusable", "near-family"])
def test_real_core_full_unread_inbox_union_reload_and_repeat(workspace, shape):
    adapter, store, path, _ = core_source(workspace)
    initial = raw(ordinary(workspace.work))
    path.write_bytes(initial)
    source = SourceIdentity("claude", SID)
    with store.writer(create=True) as writer:
        writer.collect(source, codec.decode(initial, SID, workspace.work).events)
    before = store.snapshot()
    rows = inbox(workspace.work, parent=ASSISTANT, suffix=True)
    hints = {
        "absent": {},
        "pid-only": {"verifiedPeerPid": 12},
        "start-only": {"verifiedPeerProcStart": "native-start"},
        "unusable": {"verifiedPeerPid": False, "verifiedPeerProcStart": {"diagnostic": None}},
        "near-family": {},
    }[shape]
    rows[0]["origin"] = {
        key: value
        for key, value in rows[0]["origin"].items()
        if key not in {"verifiedPeerPid", "verifiedPeerProcStart"}
    }
    rows[0]["origin"].update(hints)
    if shape == "near-family":
        rows[0]["origin"]["kind"] = "other"
    promoted = shape != "near-family"
    content = initial + raw(rows)
    path.write_bytes(content)
    decoded = codec.decode(content, SID, workspace.work)
    result = synchronize(store, {"claude": adapter}, workspace.environment, SyncRequest(2))
    assert result.added_count == (2 if promoted else 1)
    after = HistoryStore(store.target).snapshot()
    assert after.events == decoded.events
    assert after.events[:2] == before.events
    if promoted:
        assert after.losses == before.losses
        assert after.events[2].role.value == "user" and after.events[2].content.text == TEXT
        assert after.events[2].provenance.source_id == rows[0]["uuid"]
    else:
        assert all(event.role.value != "user" for event in after.events[2:])
        assert after.losses and all(loss in after.losses for loss in before.losses)
    assert after.sessions == {} and "cursor" not in store.index_path.read_text()
    assert (
        synchronize(store, {"claude": adapter}, workspace.environment, SyncRequest(2)).added_count
        == 0
    )
    assert store.snapshot() == after and path.read_bytes() == content


def test_old_completed_checkpoint_rescan_recovers_recognized_inbox_by_id(workspace):
    from dataclasses import asdict

    from git_harness import history

    adapter, store, path, _ = core_source(workspace)
    content = raw(inbox(workspace.work))
    path.write_bytes(content)
    full = codec.decode(content, SID, workspace.work)
    old = codec._all(content, SID, workspace.work, inbox=False)
    source = SourceIdentity("claude", SID)
    loss = codec.LossCounter("claude.native_metadata", 1)
    with store.writer(create=True) as writer:
        saved = writer.collect(source, old.events, losses=(loss,))
    # Actual completed v1 index bytes: old cursor is conversion data, not new admission.
    index = history._empty_index()
    index.update(
        revision=1,
        event_count=len(old.events),
        source=asdict(source),
        sessions={
            source.key: history._checkpoint_record(
                history.SessionCheckpoint(
                    source,
                    replace(full.cursor, format_version=codec._CHANNEL_FORMAT),
                    saved.boundary,
                    generation=1,
                    source_losses=(loss,),
                )
            )
        },
        segments=[asdict(segment) for segment in saved.segments],
        identities={event.event_id: history._payload_digest(event) for event in old.events},
        losses=[asdict(loss)],
        last_date=saved.segments[-1].name[:10],
    )
    store.index_path.write_bytes(history._encode(index) + b"\n")
    previous = tuple(old.events)
    result = synchronize(store, {"claude": adapter}, workspace.environment, SyncRequest(2))
    assert result.added_count == 1
    after = HistoryStore(store.target).snapshot()
    assert after.events == full.events and after.losses == (loss,)
    assert all(event in after.events for event in previous)
    assert (
        synchronize(store, {"claude": adapter}, workspace.environment, SyncRequest(2)).added_count
        == 0
    )
    assert HistoryStore(store.target).snapshot() == after and path.read_bytes() == content


def test_original_import_identity_survives_full_inbox_collection_reload(workspace):
    import json

    from git_harness import history, history_origins
    from git_harness.session import atomic_json, read_registration

    adapter, store, path, _ = core_source(workspace)
    content = raw(ordinary(workspace.work))
    path.write_bytes(content)
    full = codec.decode(content, SID, workspace.work)
    source = SourceIdentity("claude", SID)
    original_sid = "50000000-0000-4000-8000-000000000001"
    events = tuple(
        replace(event, provenance=replace(event.provenance, session_id=original_sid))
        for event in full.events
    )
    events = tuple(
        replace(event, event_id=history.canonical_event_id(event.provenance)) for event in events
    )
    with store.writer(create=True) as writer:
        writer.collect(SourceIdentity("claude", original_sid), events)
    data = read_registration(store.target)
    location = {"cwd": str(workspace.work), "context": None, "path": str(path)}
    identity = {
        "canonical": [event.event_id for event in events],
        "native": {event.event_id: history._payload_digest(event) for event in full.events},
        "location": location,
    }
    data["claude"].update(
        history_cwd=str(workspace.work),
        history_path=str(path),
        history_import=json.dumps({"imports": {SID: identity}, "unresolved": None}),
    )
    atomic_json(store.target.path, data)
    content += raw(inbox(workspace.work, parent=ASSISTANT, suffix=True))
    path.write_bytes(content)
    request = SyncRequest(2, expected_source=source)
    assert synchronize(store, {"claude": adapter}, workspace.environment, request).added_count == 2
    after = HistoryStore(store.target).snapshot()
    assert len(after.events) == 4 and all(event in after.events for event in events)
    copied_ids = {event.event_id for event in events}
    assert [event.role.value for event in after.events if event.event_id not in copied_ids] == [
        "user",
        "assistant",
    ]
    assert (
        history_origins.import_identity(read_registration(store.target)["claude"], SID) == identity
    )
    assert (
        synchronize(
            HistoryStore(store.target), {"claude": adapter}, workspace.environment, request
        ).added_count
        == 0
    )
    assert HistoryStore(store.target).snapshot() == after and path.read_bytes() == content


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
