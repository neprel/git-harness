"""Observed r7 channel USER shape in a reduced graph, not a full native capture."""

import copy
import hashlib
import json
from dataclasses import replace

import pytest

from git_harness.harnesses.claude import history as codec
from git_harness.harnesses.claude import storage
from git_harness.history import HistoryConflict, HistoryStore, SyncRequest, synchronize
from git_harness.session import Target, atomic_json
from tests.support.fake_harness import FakeHarness

pytestmark = pytest.mark.unit
SID = "27000000-0000-4000-8000-000000000001"
USER = "097ca41d-2689-4c2a-9b40-8b9d42a735b1"
ASSISTANT = "3d116716-89f6-4bc2-90ba-47f47e9894a2"
TEXT = (
    '<channel source="git-harness">\n'
    + json.dumps(
        {
            "from": "/tmp/task027-observation/work/selected/channel.json",
            "message": "/TASK027 世界\nexact literal second line",
        },
        ensure_ascii=False,
    )
    + "\n</channel>"
)


def records(cwd):
    # Shape/flags/content/UUIDs are from r7 selected rows. The retained probe has
    # no complete ancestry: this supplies ordinary envelopes and a reduced edge.
    common = {"sessionId": SID, "cwd": str(cwd), "version": "2.1.295"}
    return [
        {
            **common,
            "type": "user",
            "uuid": USER,
            "parentUuid": None,
            "isMeta": True,
            "message": {"role": "user", "content": TEXT},
        },
        {
            **common,
            "type": "assistant",
            "uuid": ASSISTANT,
            "parentUuid": USER,
            "message": {
                "role": "assistant",
                "content": [{"type": "text", "text": "TASK027_FIXED_CHANNEL_REPLY"}],
            },
        },
    ]


def raw(rows):
    return b"".join((json.dumps(row, ensure_ascii=False) + "\n").encode() for row in rows)


def test_actual_channel_user_flags_preserve_literal_content_and_incremental_identity(tmp_path):
    initial = raw(records(tmp_path))
    snapshot = codec.decode(initial, SID, tmp_path)
    assert [(event.role.value, event.content.text) for event in snapshot.events] == [
        ("user", TEXT),
        ("assistant", "TASK027_FIXED_CHANNEL_REPLY"),
    ]
    assert snapshot.events[0].provenance.source_id == USER
    assert not snapshot.losses
    assert not codec.decode(initial, SID, tmp_path, snapshot.cursor).events


@pytest.mark.parametrize("body", ["/literal 世界\nsecond line", "text\n</channel>\nkept literally"])
def test_channel_without_sender_preserves_exact_literal_payload(tmp_path, body):
    rows = records(tmp_path)
    rows[0]["message"]["content"] = '<channel source="git-harness">\n' + body + "\n</channel>"
    snapshot = codec.decode(raw(rows), SID, tmp_path)
    assert snapshot.events[0].content.text == rows[0]["message"]["content"]


@pytest.mark.parametrize(
    "change",
    [
        {"isCompactSummary": True},
        {"isVisibleInTranscriptOnly": True},
        {"message": {"role": "user", "content": "ordinary runtime metadata"}},
        {
            "message": {
                "role": "user",
                "content": TEXT.replace('source="git-harness"', 'source="other"'),
            }
        },
        {"message": {"role": "user", "content": [{"type": "text", "text": TEXT}]}},
        {"message": {"role": "assistant", "content": TEXT}},
        {"message": {"role": "user", "content": '<channel source="git-harness">\n \n</channel>'}},
    ],
)
def test_other_native_metadata_is_not_promoted(tmp_path, change):
    rows = records(tmp_path)
    rows[0].update(copy.deepcopy(change))
    snapshot = codec.decode(raw(rows), SID, tmp_path)
    assert [event.role.value for event in snapshot.events] == ["assistant"]


def test_channel_shape_does_not_change_selected_branch_or_promote_subagents(tmp_path):
    rows = records(tmp_path)
    selected = copy.deepcopy(rows[0])
    selected.update(uuid="10000000-0000-4000-8000-000000000001", isMeta=False)
    selected["message"]["content"] = "selected literal USER"
    rows[1]["parentUuid"] = selected["uuid"]
    for sidechain in (False, True):
        rows[0]["isSidechain"] = sidechain
        snapshot = codec.decode(raw([selected, *rows]), SID, tmp_path)
        assert [event.content.text for event in snapshot.events] == [
            "selected literal USER",
            "TASK027_FIXED_CHANNEL_REPLY",
        ]


def test_ordinary_v2_prefix_retains_format_but_affected_v2_prefix_refuses(tmp_path):
    rows = records(tmp_path)
    original = raw(rows)
    current = codec.decode(original, SID, tmp_path)
    old = replace(current.cursor, format_version=codec._PREVIOUS_FORMAT)
    with pytest.raises(HistoryConflict, match="graph-v2.*channel"):
        codec.decode(original, SID, tmp_path, old)
    rows[0]["isMeta"] = False
    ordinary = raw(rows)
    snapshot = codec.decode(ordinary, SID, tmp_path)
    upgraded = codec.decode(
        ordinary, SID, tmp_path, replace(snapshot.cursor, format_version=codec._PREVIOUS_FORMAT)
    )
    assert not upgraded.events and upgraded.cursor.format_version == codec._PREVIOUS_FORMAT


def test_ordinary_legacy_prefix_refuses_selected_channel_suffix_without_backfill(tmp_path):
    initial = records(tmp_path)
    initial[0]["isMeta"] = False
    initial[0]["message"]["content"] = "ordinary prior context"
    before = raw(initial)
    old = replace(codec.decode(before, SID, tmp_path).cursor, format_version=codec._PREVIOUS_FORMAT)
    addition = records(tmp_path)
    addition[0].update(uuid="20000000-0000-4000-8000-000000000001", parentUuid=ASSISTANT)
    addition[1].update(uuid="20000000-0000-4000-8000-000000000002", parentUuid=addition[0]["uuid"])
    with pytest.raises(HistoryConflict, match="graph-v2.*channel"):
        codec.decode(before + raw(addition), SID, tmp_path, old)


class CodecHarness(FakeHarness):
    name = "claude"

    def __init__(self, environment):
        super().__init__()
        self.environment = environment

    def read_history(self, request):
        return storage.read(request, self.environment)


def core_source(workspace):
    adapter = CodecHarness(workspace.environment)
    target = Target(workspace.work / "channel.json", workspace.work)
    path = storage.native_home(workspace.environment) / storage._relative(
        workspace.environment, workspace.work, SID
    )
    path.parent.mkdir(parents=True)
    content = raw(records(workspace.work))
    path.write_bytes(content)
    # Existing transcript/descriptor fixture has no live native writer.
    atomic_json(
        target.path,
        {"agent_id": "fixture-source", "harness": "claude", "claude": {"session_id": SID}},
    )
    return adapter, HistoryStore(target), path, content


def test_actual_codec_core_sync_preserves_user_and_assistant_without_native_rewrite(workspace):
    adapter, store, path, before = core_source(workspace)
    result = synchronize(store, {"claude": adapter}, workspace.environment, SyncRequest(2))
    assert result.added_count == 2
    events = store.snapshot().events
    assert [(event.role.value, event.content.text) for event in events] == [
        ("user", TEXT),
        ("assistant", "TASK027_FIXED_CHANNEL_REPLY"),
    ]
    assert (
        synchronize(store, {"claude": adapter}, workspace.environment, SyncRequest(2)).added_count
        == 0
    )
    assert path.read_bytes() == before


def test_core_full_rescan_unions_newly_recognized_channel_identity(workspace, monkeypatch):
    adapter, store, path, before = core_source(workspace)
    actual_read = adapter.read_history

    def previous_codec(request):
        snapshot = actual_read(request)
        return replace(
            snapshot,
            events=snapshot.events[1:],
            cursor=replace(snapshot.cursor, format_version=codec._PREVIOUS_FORMAT),
        )

    monkeypatch.setattr(adapter, "read_history", previous_codec)
    assert (
        synchronize(store, {"claude": adapter}, workspace.environment, SyncRequest(2)).added_count
        == 1
    )
    previous = store.snapshot()
    monkeypatch.setattr(adapter, "read_history", actual_read)
    result = synchronize(store, {"claude": adapter}, workspace.environment, SyncRequest(2))
    assert result.added_count == 1 and all(
        event in store.snapshot().events for event in previous.events
    )
    assert len(store.snapshot().events) == 2 and path.read_bytes() == before
    assert (
        synchronize(store, {"claude": adapter}, workspace.environment, SyncRequest(2)).added_count
        == 0
    )


def legacy_core_source(workspace, monkeypatch):
    adapter, store, path, _ = core_source(workspace)
    ordinary = records(workspace.work)
    ordinary[0]["isMeta"] = False
    ordinary[0]["message"]["content"] = "ordinary prior context"
    before = raw(ordinary)
    path.write_bytes(before)
    actual_read = adapter.read_history

    def previous_codec(request):
        result = actual_read(request)
        return replace(result, cursor=replace(result.cursor, format_version=codec._PREVIOUS_FORMAT))

    monkeypatch.setattr(adapter, "read_history", previous_codec)
    assert (
        synchronize(store, {"claude": adapter}, workspace.environment, SyncRequest(2)).added_count
        == 2
    )
    monkeypatch.setattr(adapter, "read_history", actual_read)
    return adapter, store, path, before, store.snapshot()


def test_real_core_full_ordinary_noop_and_append_preserve_event_identity(workspace, monkeypatch):
    adapter, store, path, before, previous = legacy_core_source(workspace, monkeypatch)
    assert (
        synchronize(store, {"claude": adapter}, workspace.environment, SyncRequest(2)).added_count
        == 0
    )
    assert store.snapshot() == previous and path.read_bytes() == before
    addition = records(workspace.work)
    addition[0].update(
        uuid="20000000-0000-4000-8000-000000000001", parentUuid=ASSISTANT, isMeta=False
    )
    addition[0]["message"]["content"] = "second ordinary context"
    addition[1].update(uuid="20000000-0000-4000-8000-000000000002", parentUuid=addition[0]["uuid"])
    current = before + raw(addition)
    path.write_bytes(current)
    assert (
        synchronize(store, {"claude": adapter}, workspace.environment, SyncRequest(2)).added_count
        == 2
    )
    after = store.snapshot()
    assert after.events[: len(previous.events)] == previous.events
    assert after.sessions == {} and "cursor" not in store.index_path.read_text()
    assert (
        synchronize(store, {"claude": adapter}, workspace.environment, SyncRequest(2)).added_count
        == 0
    )
    assert store.snapshot() == after and path.read_bytes() == current


def test_real_core_full_read_collects_selected_channel_after_ordinary_context(
    workspace, monkeypatch
):
    adapter, store, path, before, previous = legacy_core_source(workspace, monkeypatch)
    addition = records(workspace.work)
    addition[0].update(uuid="20000000-0000-4000-8000-000000000001", parentUuid=ASSISTANT)
    addition[1].update(uuid="20000000-0000-4000-8000-000000000002", parentUuid=addition[0]["uuid"])
    current = before + raw(addition)
    path.write_bytes(current)
    result = synchronize(store, {"claude": adapter}, workspace.environment, SyncRequest(2))
    assert result.added_count == 2 and all(
        event in store.snapshot().events for event in previous.events
    )
    assert len(store.snapshot().events) == 4 and path.read_bytes() == current


def test_real_core_v2_unselected_channel_metadata_is_not_a_blanket_refusal(workspace, monkeypatch):
    adapter, store, path, before, previous = legacy_core_source(workspace, monkeypatch)
    inactive = records(workspace.work)[0]
    inactive.update(uuid="20000000-0000-4000-8000-000000000001", parentUuid=None)
    current = before + raw([inactive, {"type": "last-prompt", "leafUuid": ASSISTANT}])
    path.write_bytes(current)
    assert (
        synchronize(store, {"claude": adapter}, workspace.environment, SyncRequest(2)).added_count
        == 0
    )
    after = store.snapshot()
    assert after.events == previous.events
    assert after.sessions == {} and "cursor" not in store.index_path.read_text()
    assert (
        synchronize(store, {"claude": adapter}, workspace.environment, SyncRequest(2)).added_count
        == 0
    )
    assert store.snapshot() == after and path.read_bytes() == current


def legacy_prefix_with_inactive_root(cwd):
    ordinary = records(cwd)
    ordinary[0]["isMeta"] = False
    ordinary[0]["message"]["content"] = "ordinary prior context"
    inactive = records(cwd)[0]
    inactive.update(uuid="20000000-0000-4000-8000-000000000001", parentUuid=None)
    prefix = raw([*ordinary, inactive])
    portable = codec.decode(raw(ordinary), SID, cwd)
    # Known prior-v2 cursor: non-meta assistant is the selected leaf; physical
    # accounting still includes the following unrelated meta ROOT. This exact
    # fixture also has an independent actual837-reader Core control in review.
    cursor = replace(
        portable.cursor,
        format_version=codec._PREVIOUS_FORMAT,
        record_count=3,
        byte_offset=len(prefix),
        prefix_sha256=hashlib.sha256(prefix).hexdigest(),
        last_record_id=inactive["uuid"],
        branch_head=ASSISTANT,
    )
    return prefix, portable.events, cursor


def test_real_core_full_rescan_keeps_union_when_native_leaf_changes(workspace, monkeypatch):
    adapter, store, path, _ = core_source(workspace)
    prefix, events, cursor = legacy_prefix_with_inactive_root(workspace.work)
    path.write_bytes(prefix)
    actual_read = adapter.read_history

    def legacy_read(request):
        observed = actual_read(replace(request, cursor=None))
        return replace(
            observed,
            events=events,
            cursor=cursor,
            losses=(codec.LossCounter("claude.inactive_or_metadata_record", 1),),
        )

    monkeypatch.setattr(adapter, "read_history", legacy_read)
    assert (
        synchronize(store, {"claude": adapter}, workspace.environment, SyncRequest(2)).added_count
        == 2
    )
    before = store.snapshot()
    monkeypatch.setattr(adapter, "read_history", actual_read)
    full = codec.decode(prefix, SID, workspace.work)
    result = synchronize(store, {"claude": adapter}, workspace.environment, SyncRequest(2))
    assert result.added_count == 1
    assert all(event in store.snapshot().events for event in before.events)
    assert all(event in store.snapshot().events for event in full.events)
    before = store.snapshot()
    current = prefix + raw([{"type": "last-prompt", "leafUuid": ASSISTANT}])
    path.write_bytes(current)
    assert (
        synchronize(store, {"claude": adapter}, workspace.environment, SyncRequest(2)).added_count
        == 0
    )
    after = store.snapshot()
    assert after.events == before.events and after.losses == before.losses
    assert after.sessions == {} and "cursor" not in store.index_path.read_text()
    assert (
        synchronize(store, {"claude": adapter}, workspace.environment, SyncRequest(2)).added_count
        == 0
    )
    assert store.snapshot() == after and path.read_bytes() == current


def test_v2_recursive_pending_prefix_keeps_original_selection_mode(tmp_path):
    prefix, _, cursor = legacy_prefix_with_inactive_root(tmp_path)
    pending = records(tmp_path)[0]
    pending.update(uuid="20000000-0000-4000-8000-000000000002", parentUuid=ASSISTANT, isMeta=False)
    pending["message"]["content"] = "ordinary pending child"
    current = prefix + raw([pending, {"type": "last-prompt", "leafUuid": ASSISTANT}])
    snapshot = codec.decode(current, SID, tmp_path, cursor)
    assert not snapshot.events and snapshot.cursor == cursor
