"""Authoritative portable events/losses, private-source separation and safe saves."""

import json
from dataclasses import asdict, replace

import pytest

from git_harness import history
from git_harness.errors import GitHarnessError
from git_harness.history import (
    CompactionContent,
    EventKind,
    HistoryConflict,
    HistoryStore,
    Image,
    LossCounter,
    MessageContent,
    PortableEvent,
    Provenance,
    Role,
    SourceIdentity,
    ToolCallContent,
    ToolResultContent,
    canonical_event_id,
)
from git_harness.session import Target

pytestmark = pytest.mark.unit
A, B = SourceIdentity("fake", "native-A"), SourceIdentity("other", "native-B")


def event(position=0, text="identical 世界", source=A):
    provenance = Provenance(source.harness, source.session_id, position)
    return PortableEvent(
        canonical_event_id(provenance),
        provenance,
        EventKind.MESSAGE,
        MessageContent(text),
        Role.USER,
    )


@pytest.fixture
def store(workspace, fake_clock):
    return HistoryStore(Target(workspace.work / "agent.json", workspace.work), clock=fake_clock.now)


def collect(store, source, events=(), **options):
    with store.writer(create=True) as writer:
        return writer.collect(source, events, **options)


def files(store):
    return {
        path: (path.read_bytes(), path.stat().st_mtime_ns)
        for path in store.root.rglob("*")
        if path.is_file()
    }


def test_shared_copy_keeps_literal_content_and_provenance_without_native_locations(store, tmp_path):
    native = store.target.path.parent / "native.jsonl"
    native.write_bytes(b"private original Native storage\n")
    original = collect(
        store, A, (event(text="keep /Users/synthetic/project/path in conversation"),)
    )
    receiving = HistoryStore(Target(tmp_path / "other/agent.json", tmp_path / "other"))
    receiving.root.mkdir(parents=True)
    for path in [store.index_path, *(store.root / segment.name for segment in original.segments)]:
        (receiving.root / path.name).write_bytes(path.read_bytes())
    copied = receiving.snapshot()
    assert copied.events == original.events and copied.source == A
    assert copied.events[0].content.text == "keep /Users/synthetic/project/path in conversation"
    shared = json.loads(receiving.index_path.read_bytes())
    assert set(shared) == {"version", "segments", "event_count", "sessions", "losses"}
    assert shared["sessions"] == {} and str(native) not in receiving.index_path.read_text()
    assert not receiving.target.path.exists() and not receiving.runtime.exists()
    assert not receiving.target.runtime_directory.exists()
    assert native.read_bytes() == b"private original Native storage\n"


def test_disabled_reader_never_creates_opt_in_or_auxiliary_files(store):
    before = set(store.target.path.parent.iterdir())
    assert store.snapshot() is None and store.status() == {"status": "disabled"}
    assert set(store.target.path.parent.iterdir()) == before
    with pytest.raises(HistoryConflict), store.writer():
        pytest.fail("disabled store became writable")
    assert not store.root.exists()


def test_repeated_text_has_distinct_ids_and_unchanged_collect_writes_nothing(store):
    assert store.enable().events == ()
    result = collect(store, A, (event(0), event(1)))
    assert len(result.events) == 2 and result.events[0].event_id != result.events[1].event_id
    before = files(store)
    assert collect(store, A, (event(0), event(1))) == result
    assert store.snapshot() == result and files(store) == before
    assert not store.runtime.exists() and not store.target.runtime_directory.exists()


def test_completed_tools_images_and_compaction_keep_exact_originals(store):
    first = replace(event(0), content=MessageContent("with image", (Image("image/png", "eA=="),)))
    call = replace(
        event(1),
        kind=EventKind.TOOL_CALL,
        role=None,
        content=ToolCallContent("call-A", "read", {"path": "literal"}),
    )
    result = replace(
        event(2),
        kind=EventKind.TOOL_RESULT,
        role=Role.TOOL,
        content=ToolResultContent("call-A", "exact result"),
    )
    compacted = replace(
        event(3),
        kind=EventKind.COMPACTION,
        role=Role.ASSISTANT,
        content=CompactionContent("completed context summary"),
    )
    expected = (first, call, result, compacted, event(4))
    assert collect(store, A, expected).events == expected
    assert store.snapshot().events == expected
    before = files(store)
    assert collect(store, A, expected).events == expected and files(store) == before


@pytest.mark.parametrize("layout", ["root", "index_path", "runtime", "import_path"])
def test_history_aliases_fail_without_touching_destination(store, workspace, layout):
    destination = workspace.root / "protected"
    destination.mkdir()
    sentinel = destination / "sentinel"
    sentinel.write_bytes(b"preserve")
    path = getattr(store, layout)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.symlink_to(destination, target_is_directory=True)
    assert store.status()["status"] == "conflict"
    with pytest.raises(HistoryConflict):
        store.enable()
    assert sentinel.read_bytes() == b"preserve" and set(destination.iterdir()) == {sentinel}


@pytest.mark.parametrize("failure_directory", ["parent", "history"])
def test_new_history_directory_durability_failure_does_not_publish_opt_in(
    store,
    monkeypatch,
    failure_directory,
):
    original = history._fsync_directory
    failed = store.root.parent if failure_directory == "parent" else store.root

    def interrupt(path):
        if path == failed:
            raise OSError("directory durability unavailable")
        original(path)

    monkeypatch.setattr(history, "_fsync_directory", interrupt)
    with pytest.raises(OSError):
        store.enable()
    assert not store.index_path.exists() and store.status() == {"status": "disabled"}
    monkeypatch.setattr(history, "_fsync_directory", original)
    assert store.enable().events == ()


@pytest.mark.parametrize("legacy", [False, True])
def test_actual_sqlite_auxiliary_growth_reconciles_losses_without_new_events(store, legacy):
    from git_harness.harnesses.antigravity import history as adapter_history
    from tests.unit.test_antigravity_history import SID, candidate, edited

    raw = candidate()
    initial = adapter_history.decode(raw, SID)
    source = SourceIdentity("antigravity", SID)
    other = collect(store, B, (event(source=B),), losses=(LossCounter("other.omitted", 3),))
    first = collect(store, source, initial.events, losses=initial.losses)
    if legacy:
        old = json.loads(store.index_path.read_bytes())
        previous = old["sessions"][source.key]
        entry = history.SessionCheckpoint(
            source,
            initial.cursor,
            first.boundary,
            source_losses=tuple(LossCounter(**value) for value in previous["source_losses"]),
            generation=1,
        )
        # A valid old v1 ledger is a conversion input, never a new checkpoint.
        index = history._empty_index()
        index.update(
            generation=1,
            revision=first.revision,
            event_count=len(first.events),
            segments=[asdict(segment) for segment in first.segments],
            sessions={
                source.key: history._checkpoint_record(entry),
                B.key: history._checkpoint_record(
                    history.SessionCheckpoint(
                        B,
                        replace(initial.cursor, harness=B.harness, session_id=B.session_id),
                        other.boundary,
                        source_losses=(LossCounter("other.omitted", 3),),
                        generation=1,
                    )
                ),
            },
            losses=old["losses"],
            identities={value.event_id: history._payload_digest(value) for value in first.events},
            last_date="2026-01-01",
        )
        store.index_path.write_bytes(history._encode(index) + b"\n")
    changed = edited(
        raw, "INSERT INTO gen_metadata(idx,data,size) VALUES(?,?,?)", (37, b"synthetic", 9)
    )
    result = adapter_history.decode(changed, SID)
    assert result.events == initial.events
    updated = collect(store, source, result.events, losses=result.losses)
    assert updated.events == first.events
    totals = {value.reason: value.count for value in updated.losses}
    assert totals["antigravity.omitted_auxiliary_records"] == 2 and totals["other.omitted"] == 3
    before = files(store)
    assert collect(store, source, result.events, losses=result.losses) == updated
    assert files(store) == before
    # A shorter later source cannot erase recorded non-derivable losses.
    shortened = adapter_history.decode(edited(changed, "DELETE FROM gen_metadata"), SID)
    assert (
        collect(store, source, shortened.events, losses=shortened.losses).losses == updated.losses
    )
    assert files(store) == before


@pytest.mark.parametrize("bad", ["root", "entry", "source", "loss-type", "duplicate", "private"])
def test_corrupt_authoritative_index_data_preserves_all_bytes(store, bad):
    collect(store, A, (event(),), losses=(LossCounter("native.omitted", 1),))
    index = json.loads(store.index_path.read_bytes())
    if bad == "root":
        index = []
    elif bad == "entry":
        index["sessions"][A.key] = 1
    elif bad == "source":
        index["sessions"][A.key]["source"]["session_id"] = "foreign"
    elif bad == "loss-type":
        index["losses"] = {}
    elif bad == "duplicate":
        index["losses"] *= 2
    else:
        index["losses"] = [{"reason": "private output text", "count": 1}]
    store.index_path.write_bytes(history._encode(index) + b"\n")
    before = files(store)
    assert store.status()["status"] == "conflict"
    with pytest.raises(GitHarnessError), store.writer():
        pytest.fail("corrupt authoritative metadata became writable")
    assert files(store) == before


def test_invalid_portable_identity_refuses_before_any_publication(store):
    collect(store, A, (event(),))
    before = files(store)
    invalid = replace(event(1), event_id="unrelated-id")
    with pytest.raises(HistoryConflict):
        collect(store, A, (invalid,))
    assert files(store) == before and store.snapshot().events == (event(),)


def test_first_enable_retries_nested_directory_durability_after_process_restart(
    workspace,
    monkeypatch,
):
    target = Target(workspace.work / "new/nested/agent.json", workspace.work)
    first = HistoryStore(target)
    calls, failing = [], [True]
    original = history._fsync_directory

    def fsync(path):
        calls.append((path, first.index_path.exists()))
        if path == workspace.work and failing[0]:
            raise OSError("created ancestor entry not durable")
        original(path)

    monkeypatch.setattr(history, "_fsync_directory", fsync)
    with pytest.raises(OSError):
        first.enable()
    assert first.root.is_dir() and not first.index_path.exists()
    failing[0] = False
    calls.clear()
    restarted = HistoryStore(target)
    assert restarted.enable().events == ()
    preflight = [path for path, published in calls if not published]
    assert preflight[: len(restarted.root.parents) + 1] == [
        restarted.root,
        *restarted.root.parents,
    ]
    assert workspace.work in preflight and not restarted.runtime.exists()
