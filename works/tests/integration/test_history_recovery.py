"""Fault injection in real canonical files, never native transcript formats."""

import hashlib
import json

import pytest

from git_harness.history import (
    EventKind,
    HistoryConflict,
    HistoryStore,
    MessageContent,
    NativeCursor,
    PortableEvent,
    Provenance,
    Role,
    SourceIdentity,
)
from git_harness.session import Target

pytestmark = pytest.mark.integration
SOURCE = SourceIdentity("fake", "recovery-source")


def event(index):
    return PortableEvent(
        "incoming",
        Provenance(SOURCE.harness, SOURCE.session_id, index),
        EventKind.MESSAGE,
        MessageContent(f"record {index}"),
        Role.USER,
    )


def cursor(count):
    return NativeCursor(
        SOURCE.harness,
        SOURCE.session_id,
        "v1",
        count,
        hashlib.sha256(str(count).encode()).hexdigest(),
    )


@pytest.fixture
def store(workspace, fake_clock):
    result = HistoryStore(
        Target(workspace.work / "agent.json", workspace.work), clock=fake_clock.now
    )
    result.enable()
    with result.writer() as writer:
        writer.checkpoint(SOURCE, (event(0),), cursor(1))
    return result


@pytest.mark.parametrize(
    "phase", ["after_journal", "before_data", "after_data", "after_local", "after_index"]
)
def test_interrupted_publication_recovers_exactly_once(store, monkeypatch, phase):
    from git_harness import history

    original = store._publish
    original_write = history._private_write
    crashed = False

    def publish(directory, item):
        nonlocal crashed
        if not crashed and phase == "before_data":
            crashed = True
            raise OSError("synthetic crash before data")
        original(directory, item)
        if not crashed and phase == "after_data":
            crashed = True
            raise OSError("synthetic crash after data")

    def write(path, raw, **kwargs):
        nonlocal crashed
        original_write(path, raw, **kwargs)
        if not crashed and (
            (phase == "after_index" and path == store.index_path)
            or (phase == "after_local" and path == store.local_path)
            or (phase == "after_journal" and path == store.journal)
        ):
            crashed = True
            raise OSError("synthetic crash after index")

    monkeypatch.setattr(store, "_publish", publish)
    monkeypatch.setattr(history, "_private_write", write)
    with store.writer() as writer:
        with pytest.raises(OSError):
            writer.checkpoint(SOURCE, (event(1),), cursor(2), validated_from=cursor(1))
        with pytest.raises(HistoryConflict):
            _ = writer.snapshot
    assert store.journal.exists()
    assert store.status()["status"] == "recovery_required"
    monkeypatch.setattr(store, "_publish", original)
    monkeypatch.setattr(history, "_private_write", original_write)
    with store.writer() as writer:
        assert len(writer.snapshot.events) == 2
        before = store.index_path.read_bytes()
        writer.checkpoint(SOURCE, (), cursor(2), validated_from=cursor(2))
        assert store.index_path.read_bytes() == before
    assert not store.journal.exists()
    assert [value.content.text for value in store.snapshot().events] == ["record 0", "record 1"]


@pytest.mark.parametrize("defect", ["version", "prefix", "boundary", "cursor"])
def test_malformed_future_local_pair_never_publishes_canonical_data(store, monkeypatch, defect):
    from git_harness import history

    original = history._private_write

    def crash(path, raw, **options):
        original(path, raw, **options)
        if path == store.journal:
            raise OSError("synthetic crash after durable journal")

    monkeypatch.setattr(history, "_private_write", crash)
    with pytest.raises(OSError), store.writer() as writer:
        writer.checkpoint(SOURCE, (event(1),), cursor(2), validated_from=cursor(1))
    monkeypatch.setattr(history, "_private_write", original)
    journal = json.loads(store.journal.read_bytes())
    if defect == "version":
        journal["local"]["version"] = True
    elif defect == "prefix":
        journal["local"]["canonical_sha256"] = "0" * 64
    elif defect == "boundary":
        journal["local"]["boundary"]["event_count"] = 999
    else:
        journal["local"]["sessions"][SOURCE.key]["cursor"]["record_count"] = 0
    store.journal.write_text(json.dumps(journal))
    before = {path: path.read_bytes() for path in store.root.rglob("*") if path.is_file()}
    with pytest.raises(HistoryConflict), store.writer():
        pytest.fail("malformed future local state became writable")
    assert before == {path: path.read_bytes() for path in store.root.rglob("*") if path.is_file()}


def test_legacy_journal_recovers_before_normal_metadata_conversion(store, monkeypatch):
    from git_harness import history

    legacy = json.loads(store.index_path.read_bytes())
    legacy["version"] = 1
    legacy["sessions"] = json.loads(store.local_path.read_bytes())["sessions"]
    store.index_path.write_text(json.dumps(legacy))
    store.local_path.unlink()
    original = history._private_write

    def crash(path, raw, **options):
        original(path, raw, **options)
        if path == store.journal:
            raise OSError("synthetic crash after journal")

    monkeypatch.setattr(history, "_private_write", crash)
    with pytest.raises(OSError), store.writer() as writer:
        writer.checkpoint(SOURCE, (event(1),), cursor(2), validated_from=cursor(1))
    monkeypatch.setattr(history, "_private_write", original)
    journal = json.loads(store.journal.read_bytes())
    journal["version"] = journal["index"]["version"] = 1
    journal["index"]["sessions"] = journal.pop("local")["sessions"]
    journal.pop("base_local_sha256")
    store.journal.write_text(json.dumps(journal))
    with store.writer() as writer:
        assert writer.snapshot.version == 1
        assert [item.content.text for item in writer.snapshot.events] == ["record 0", "record 1"]
        assert writer.snapshot.sessions[SOURCE.key].cursor == cursor(2)
    assert store.snapshot().version == 2 and not store.journal.exists()
    assert store.snapshot().sessions[SOURCE.key].cursor == cursor(2)


def test_unknown_uncommitted_tail_is_preserved_as_conflict(store):
    segment = store.root / store.snapshot().segments[-1].name
    old = segment.read_bytes()
    with segment.open("ab") as stream:
        stream.write(b'{"incomplete":')
    before = segment.read_bytes()
    assert before.startswith(old)
    assert store.status()["status"] == "conflict"
    with pytest.raises(HistoryConflict), store.writer():
        pytest.fail("corrupt tail became writable")
    assert segment.read_bytes() == before


def test_staged_data_corruption_does_not_overwrite_original_prefix(store, monkeypatch):
    original = store._publish
    before = (store.root / store.snapshot().segments[-1].name).read_bytes()

    def crash(*args):
        raise OSError("synthetic interruption")

    monkeypatch.setattr(store, "_publish", crash)
    with store.writer() as writer, pytest.raises(OSError):
        writer.checkpoint(SOURCE, (event(1),), cursor(2), validated_from=cursor(1))
    journal = json.loads(store.journal.read_text())
    staged = store.runtime / f"stage-{journal['id']}" / journal["files"][0]["stage"]
    staged.write_bytes(b"not the expected staged data")
    monkeypatch.setattr(store, "_publish", original)
    with pytest.raises(HistoryConflict), store.writer():
        pytest.fail("corrupt staging was committed")
    assert (store.root / journal["files"][0]["name"]).read_bytes() == before
    assert store.journal.exists() and staged.exists()


def test_missing_journal_never_invents_unindexed_data(store):
    extra = store.root / "2026-01-01.999.jsonl"
    extra.write_bytes(b"unknown data\n")
    assert store.status()["status"] == "conflict"
    with pytest.raises(HistoryConflict), store.writer():
        pytest.fail("unindexed data was adopted")
    assert extra.read_bytes() == b"unknown data\n"


def test_index_changed_after_journal_is_conflict_not_clobber(store, monkeypatch):
    original = store._publish

    def crash(*args):
        raise OSError("interrupted")

    monkeypatch.setattr(store, "_publish", crash)
    with store.writer() as writer, pytest.raises(OSError):
        writer.checkpoint(SOURCE, (event(1),), cursor(2), validated_from=cursor(1))
    store.index_path.write_bytes(b"unrelated external index\n")
    monkeypatch.setattr(store, "_publish", original)
    with pytest.raises(HistoryConflict), store.writer():
        pytest.fail("unknown index overwritten")
    assert store.index_path.read_bytes() == b"unrelated external index\n"


def test_verified_import_mapping_recovers_after_index_before_intent_cleanup(store, monkeypatch):
    from git_harness import history
    from git_harness.history import SourceIdentity

    target = SourceIdentity("destination", "imported-session")
    imported = NativeCursor(
        target.harness, target.session_id, "v1", 0, hashlib.sha256(b"").hexdigest()
    )
    original = history._private_write
    with store.writer() as writer:
        boundary = writer.snapshot.boundary
        intent = writer.begin_import(target.harness)

        def crash(path, raw, **kwargs):
            original(path, raw, **kwargs)
            if path == store.index_path:
                raise OSError("after verified mapping index")

        monkeypatch.setattr(history, "_private_write", crash)
        with pytest.raises(OSError):
            writer.complete_import(intent["id"], target, imported, boundary, verified=True)
    assert store.journal.exists() and store.import_path.exists()
    monkeypatch.setattr(history, "_private_write", original)
    with store.writer() as writer:
        assert not writer.snapshot.pending_import
        assert writer.snapshot.sessions[target.key].imported_cursor == imported
        previous = store.index_path.read_bytes()
        writer.complete_import(intent["id"], target, imported, boundary, verified=True)
        assert store.index_path.read_bytes() == previous
    assert not store.import_path.exists()


def test_unprepared_staging_is_preserved_as_conflict(store):
    private = store.runtime / ("stage-" + "a" * 32)
    private.mkdir()
    source = private / "000000.data"
    source.write_bytes(b"unresolved private staged content")
    with pytest.raises(HistoryConflict), store.writer():
        pytest.fail("unknown staging was deleted or guessed")
    assert source.read_bytes() == b"unresolved private staged content"


def test_corrupt_journal_is_content_free_conflict(store):
    store.journal.write_bytes(b'{"version":1,"raw":"sensitive-untrusted-content"}\n')
    with pytest.raises(HistoryConflict) as error, store.writer():
        pytest.fail("malformed journal was used")
    assert "sensitive-untrusted-content" not in str(error.value)
    assert store.journal.exists()


@pytest.mark.parametrize("field,value", [("index", []), ("index", {"version": 1}), ("files", {})])
def test_corrupt_journal_types_report_conflict_without_overwrite(store, monkeypatch, field, value):
    from git_harness import history

    original = store._publish

    def crash(*args):
        raise OSError("interrupted publication")

    monkeypatch.setattr(store, "_publish", crash)
    before = store.index_path.read_bytes()
    with store.writer() as writer, pytest.raises(OSError):
        writer.checkpoint(SOURCE, (event(1),), cursor(2), validated_from=cursor(1))
    journal = json.loads(store.journal.read_bytes())
    journal[field] = value
    store.journal.write_bytes(history._encode(journal) + b"\n")
    monkeypatch.setattr(store, "_publish", original)
    with pytest.raises(HistoryConflict), store.writer():
        pytest.fail("corrupt journal was accepted")
    assert store.index_path.read_bytes() == before


def test_check_reports_history_metadata_without_content_or_writes(store, capsys):
    from git_harness.cli import main

    store.target.path.write_text(
        '{"agent_id":"test","harness":"codex","codex":{"session_id":"offline"}}'
    )
    before = {
        path: (path.read_bytes(), path.stat().st_mtime_ns)
        for path in store.root.rglob("*")
        if path.is_file()
    }
    assert main(["check", "--target", str(store.target.path), "--json"]) == 5
    output = capsys.readouterr()
    report = json.loads(output.out)
    assert report["history"] == {"status": "enabled", "revision": 1, "events": 1, "segments": 1}
    assert "record 0" not in output.out + output.err
    assert before == {
        path: (path.read_bytes(), path.stat().st_mtime_ns)
        for path in store.root.rglob("*")
        if path.is_file()
    }


def test_history_lock_serializes_processes_across_descriptor_names(store, workspace, processes):
    import subprocess
    import sys
    from concurrent.futures import ThreadPoolExecutor

    from git_harness.errors import GitHarnessError

    # Both registration names resolve to the same logical history directory.
    other = store.target.path.parent / "other-agent.json"
    script = """
import sys
from pathlib import Path
from git_harness.history import HistoryStore
from git_harness.session import Target
path = Path(sys.argv[1])
store = HistoryStore(Target(path, path.parent))
with store.writer():
    print("locked", flush=True)
    sys.stdin.readline()
"""
    child = processes.spawn([sys.executable, "-c", script, str(other)], stdin=subprocess.PIPE)
    with ThreadPoolExecutor(max_workers=1) as executor:
        assert executor.submit(child.stdout.readline).result() == b"locked\n"
    before = store.index_path.read_bytes()
    with pytest.raises(GitHarnessError) as error, store.writer(timeout=0.02):
        pytest.fail("two processes acquired the same history lease")
    assert error.value.exit_code == 5
    assert store.index_path.read_bytes() == before
    child.communicate(b"release\n")
    assert child.returncode == 0
    with store.writer() as writer:
        updated = writer.checkpoint(SOURCE, (event(1),), cursor(2), validated_from=cursor(1))
    assert len(updated.events) == 2


@pytest.mark.parametrize("phase", ["after_journal", "after_local", "after_index"])
def test_loss_only_publication_recovers_exact_delta_once(store, monkeypatch, phase):
    from git_harness import history
    from git_harness.history import LossCounter

    with store.writer() as writer:
        first = writer.checkpoint(
            SOURCE,
            (),
            cursor(1),
            validated_from=cursor(1),
            losses=(LossCounter("aux", 4),),
            losses_cumulative=True,
        )
    segments = {part.name: (store.root / part.name).read_bytes() for part in first.segments}
    original = history._private_write
    crashed = False

    def write(path, raw, **kwargs):
        nonlocal crashed
        original(path, raw, **kwargs)
        selected = {
            "after_journal": store.journal,
            "after_local": store.local_path,
            "after_index": store.index_path,
        }[phase]
        if path == selected and not crashed:
            crashed = True
            raise OSError("controlled loss-only publication interruption")

    monkeypatch.setattr(history, "_private_write", write)
    with store.writer() as writer, pytest.raises(OSError):
        writer.checkpoint(
            SOURCE,
            (),
            cursor(1),
            validated_from=cursor(1),
            losses=(LossCounter("aux", 8),),
            losses_cumulative=True,
        )
    assert store.journal.exists()
    before = {p: p.read_bytes() for p in store.root.rglob("*") if p.is_file()}
    with pytest.raises(HistoryConflict), store.preview():
        pytest.fail("preview recovered transaction")
    assert {p: p.read_bytes() for p in store.root.rglob("*") if p.is_file()} == before
    monkeypatch.setattr(history, "_private_write", original)
    with store.writer() as writer:
        recovered = writer.snapshot
        assert recovered.events == first.events and recovered.revision == first.revision
        assert recovered.losses == (LossCounter("aux", 8),)
        assert recovered.sessions[SOURCE.key].source_losses == (LossCounter("aux", 8),)
        committed = store.index_path.read_bytes(), store.local_path.read_bytes()
        assert (
            writer.checkpoint(
                SOURCE,
                (),
                cursor(1),
                validated_from=cursor(1),
                losses=(LossCounter("aux", 8),),
                losses_cumulative=True,
            )
            == recovered
        )
        assert (store.index_path.read_bytes(), store.local_path.read_bytes()) == committed
    assert not store.journal.exists()
    assert {
        part.name: (store.root / part.name).read_bytes() for part in recovered.segments
    } == segments
