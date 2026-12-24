"""Selected Channel ancestry after an older Native last-prompt bookmark."""

import copy
import hashlib
import json
from dataclasses import replace

import pytest

from git_harness.harnesses.claude import history as codec
from git_harness.history import HistoryConflict, encode_event

pytestmark = pytest.mark.unit
SID = "39000000-0000-4000-8000-000000000001"


def identity(number):
    return f"39000000-0000-4000-8000-{number:012d}"


def raw(rows):
    return b"".join((json.dumps(row) + "\n").encode() for row in rows)


def turn(cwd, first, parent):
    common = {"sessionId": SID, "cwd": str(cwd), "version": "2.1.358"}
    user = {
        **common,
        "type": "user",
        "uuid": identity(first),
        "parentUuid": parent,
        "isMeta": True,
        "message": {
            "role": "user",
            "content": '<channel source="git-harness">\nsynthetic notification\n</channel>',
        },
    }
    assistant = {
        **common,
        "type": "assistant",
        "uuid": identity(first + 1),
        "parentUuid": user["uuid"],
        "message": {
            "role": "assistant",
            "content": [{"type": "text", "text": "synthetic reply"}],
            "stop_reason": "end_turn",
        },
    }
    duration = {
        **common,
        "type": "system",
        "subtype": "turn_duration",
        "uuid": identity(first + 2),
        "parentUuid": assistant["uuid"],
    }
    return [user, assistant, duration]


def graph(cwd):
    prefix = turn(cwd, 10, None)
    prefix.append({"type": "last-prompt", "sessionId": SID, "leafUuid": identity(12)})
    return prefix, turn(cwd, 20, identity(12))


def test_completed_channel_continuation_full_incremental_repeat_and_later_live(tmp_path):
    prefix, addition = graph(tmp_path)
    before = codec.decode(raw(prefix), SID, tmp_path)
    source = raw(prefix + addition)
    full = codec.decode(source, SID, tmp_path)
    suffix = codec.decode(source, SID, tmp_path, before.cursor)
    assert len(full.events) == 4 and len(suffix.events) == 2
    assert full.events[:2] == before.events and full.events[2:] == suffix.events
    assert full.cursor == suffix.cursor and full.cursor.record_count == 7
    assert not codec.decode(source, SID, tmp_path, full.cursor).events
    later = source + raw(turn(tmp_path, 30, identity(22)))
    resumed = codec.decode(later, SID, tmp_path, full.cursor)
    assert len(resumed.events) == 2
    assert codec.decode(later, SID, tmp_path).events == (*full.events, *resumed.events)
    assert not codec.decode(later, SID, tmp_path, resumed.cursor).events


def test_completed_prefix_can_advance_while_next_user_remains_pending(tmp_path):
    prefix, addition = graph(tmp_path)
    before = codec.decode(raw(prefix), SID, tmp_path)
    pending = turn(tmp_path, 30, identity(22))[0]
    observed = codec.decode(raw(prefix + addition + [pending]), SID, tmp_path, before.cursor)
    assert len(observed.events) == 2 and observed.cursor.record_count == 7


@pytest.mark.parametrize("completion", [None, "tool_use", "max_tokens", "unknown"])
def test_unverified_completion_keeps_original_stable_prefix(tmp_path, completion):
    prefix, addition = graph(tmp_path)
    addition[1]["message"]["stop_reason"] = completion
    old = codec.decode(raw(prefix), SID, tmp_path)
    held = codec.decode(raw(prefix + addition), SID, tmp_path, old.cursor)
    assert not held.events and held.cursor == old.cursor


def test_pending_tool_is_not_published_and_complete_tool_pair_is_preserved(tmp_path):
    prefix, addition = graph(tmp_path)
    old = codec.decode(raw(prefix), SID, tmp_path)
    call = copy.deepcopy(addition[1])
    call["message"] = {
        "role": "assistant",
        "stop_reason": "tool_use",
        "content": [{"type": "tool_use", "id": "synthetic_call", "name": "read", "input": {}}],
    }
    pending = prefix + [addition[0], call]
    assert not codec.decode(raw(pending), SID, tmp_path, old.cursor).events
    result = copy.deepcopy(addition[0])
    result.update(uuid=identity(24), parentUuid=call["uuid"], isMeta=False)
    result["message"] = {
        "role": "user",
        "content": [
            {"type": "tool_result", "tool_use_id": "synthetic_call", "content": "synthetic result"}
        ],
    }
    final = copy.deepcopy(addition[1])
    final.update(uuid=identity(25), parentUuid=result["uuid"])
    observed = codec.decode(raw(pending + [result, final]), SID, tmp_path, old.cursor)
    assert [event.kind.value for event in observed.events] == [
        "message",
        "tool_call",
        "tool_result",
        "message",
    ]
    assert observed.events[1].content.call_id == observed.events[2].content.call_id


@pytest.mark.parametrize("ordinary", [False, True])
def test_competing_new_mainline_never_chooses_latest_file_leaf(tmp_path, ordinary):
    prefix, addition = graph(tmp_path)
    fork = turn(tmp_path, 30, identity(12))
    if ordinary:
        fork[0]["isMeta"] = False
    with pytest.raises(HistoryConflict):
        codec.decode(raw(prefix + addition + fork), SID, tmp_path)


def test_newer_explicit_selection_wins_and_checkpoint_rewind_refuses(tmp_path):
    prefix, addition = graph(tmp_path)
    old = codec.decode(raw(prefix), SID, tmp_path)
    before_rewind = codec.decode(raw(prefix + addition), SID, tmp_path)
    rewind = raw(prefix + addition + [prefix[-1]])
    assert codec.decode(rewind, SID, tmp_path).events == old.events
    with pytest.raises(HistoryConflict):
        codec.decode(rewind, SID, tmp_path, before_rewind.cursor)


def test_explicit_selection_still_supports_ordinary_append_without_new_inference(tmp_path):
    prefix, addition = graph(tmp_path)
    addition[0]["isMeta"] = False
    before = codec.decode(raw(prefix), SID, tmp_path)
    assert not codec.decode(raw(prefix + addition), SID, tmp_path, before.cursor).events
    marker = {"type": "last-prompt", "sessionId": SID, "leafUuid": identity(22)}
    assert (
        len(codec.decode(raw(prefix + addition + [marker]), SID, tmp_path, before.cursor).events)
        == 2
    )


@pytest.mark.parametrize("flag", ["isSidechain", "isCompactSummary", "isVisibleInTranscriptOnly"])
def test_nonportable_user_flags_are_not_channel_continuations(tmp_path, flag):
    prefix, addition = graph(tmp_path)
    addition[0][flag] = True
    before = codec.decode(raw(prefix), SID, tmp_path)
    assert not codec.decode(raw(prefix + addition), SID, tmp_path, before.cursor).events


@pytest.mark.parametrize("change", ["sid", "cwd", "physical_prefix", "partial_record"])
def test_source_and_physical_prefix_guards_stay_strict(tmp_path, change):
    prefix, addition = graph(tmp_path)
    before = codec.decode(raw(prefix), SID, tmp_path)
    if change == "sid":
        addition[0]["sessionId"] = identity(99)
    elif change == "cwd":
        addition[0]["cwd"] = str(tmp_path / "foreign")
    elif change == "physical_prefix":
        prefix[0]["message"]["content"] += "changed"
    source = raw(prefix + addition)
    if change == "partial_record":
        source = source[:-1]
    with pytest.raises(HistoryConflict):
        codec.decode(source, SID, tmp_path, before.cursor)


def test_cursor_cannot_claim_previously_consumed_channel_metadata(tmp_path):
    prefix, addition = graph(tmp_path)
    before = codec.decode(raw(prefix), SID, tmp_path)
    source = raw(prefix + addition)
    forged = replace(
        before.cursor,
        record_count=7,
        byte_offset=len(source),
        prefix_sha256=hashlib.sha256(source).hexdigest(),
        last_record_id=identity(22),
    )
    with pytest.raises(HistoryConflict):
        codec.decode(source, SID, tmp_path, forged)


def test_compaction_between_anchor_and_channel_is_not_inferred(tmp_path):
    prefix, addition = graph(tmp_path)
    compact = {
        "type": "system",
        "subtype": "compact_boundary",
        "sessionId": SID,
        "cwd": str(tmp_path),
        "uuid": identity(90),
        "parentUuid": None,
        "logicalParentUuid": identity(12),
        "compactMetadata": {},
    }
    addition[0]["parentUuid"] = compact["uuid"]
    before = codec.decode(raw(prefix), SID, tmp_path)
    with pytest.raises(HistoryConflict):
        codec.decode(raw(prefix + [compact] + addition), SID, tmp_path, before.cursor)


def test_event_identity_preserves_repeated_literals(tmp_path):
    prefix, addition = graph(tmp_path)
    events = codec.decode(raw(prefix + addition), SID, tmp_path).events
    assert len(events) == 4 and len({event.event_id for event in events}) == 4
    assert events[0].content == events[2].content
    assert encode_event(events[0]) != encode_event(events[2])


def test_channel_inference_does_not_promote_later_ordinary_user_turn(tmp_path):
    prefix, addition = graph(tmp_path)
    ordinary = turn(tmp_path, 30, identity(22))
    ordinary[0]["isMeta"] = False
    before = codec.decode(raw(prefix), SID, tmp_path)
    observed = codec.decode(raw(prefix + addition + ordinary), SID, tmp_path, before.cursor)
    assert len(observed.events) == 2 and observed.cursor.record_count == len(prefix + addition)


@pytest.mark.parametrize("change", ["missing_sid", "foreign_cwd", "meta", "duplicate"])
def test_terminal_metadata_must_be_exact_and_unambiguous(tmp_path, change):
    prefix, addition = graph(tmp_path)
    if change == "missing_sid":
        addition[-1].pop("sessionId")
    elif change == "foreign_cwd":
        addition[-1]["cwd"] = str(tmp_path / "foreign")
    elif change == "meta":
        addition[-1]["isMeta"] = True
    else:
        duplicate = copy.deepcopy(addition[-1])
        duplicate["uuid"] = identity(99)
        addition.append(duplicate)
    with pytest.raises(HistoryConflict):
        codec.decode(raw(prefix + addition), SID, tmp_path)


def test_core_metadata_cursor_then_channel_preview_checkpoint_and_noop(workspace):
    from git_harness.harnesses.claude import storage
    from git_harness.history import HistoryStore, SyncRequest, synchronize
    from git_harness.session import Target, atomic_json
    from tests.unit.test_claude_channel_history import CodecHarness

    adapter = CodecHarness(workspace.environment)
    target = Target(workspace.work / "selected.json", workspace.work)
    store = HistoryStore(target)
    path = storage.native_home(workspace.environment) / storage._relative({}, workspace.work, SID)
    path.parent.mkdir(parents=True)
    prefix, addition = graph(workspace.work)
    path.write_bytes(raw(prefix))
    atomic_json(
        target.path,
        {"agent_id": "synthetic-source", "harness": "claude", "claude": {"session_id": SID}},
    )
    adapters = {"claude": adapter}
    assert synchronize(store, adapters, workspace.environment, SyncRequest(2)).added_count == 2
    metadata = [{"type": "custom-title", "sessionId": SID, "customTitle": "synthetic"}] * 2
    path.write_bytes(raw(prefix + metadata))
    assert synchronize(store, adapters, workspace.environment, SyncRequest(2)).added_count == 0
    previous = store.snapshot()
    native = raw(prefix + metadata + addition)
    path.write_bytes(native)
    preview = synchronize(store, adapters, workspace.environment, SyncRequest(2, dry_run=True))
    assert preview.added_count == 2 and store.snapshot() == previous
    assert path.read_bytes() == native
    assert synchronize(store, adapters, workspace.environment, SyncRequest(2)).added_count == 2
    committed = store.snapshot()
    assert committed.events[:2] == previous.events and len(committed.events) == 4
    assert synchronize(store, adapters, workspace.environment, SyncRequest(2)).added_count == 0
    assert store.snapshot() == committed and path.read_bytes() == native
