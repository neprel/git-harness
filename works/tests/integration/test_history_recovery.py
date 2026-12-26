"""Recover existing journals; new saves use atomic replacement and rescanning."""

import json
from dataclasses import asdict

import pytest

from git_harness import history
from git_harness.history import HistoryConflict, HistoryStore
from git_harness.session import Target
from tests.unit.test_history_collection import A, event, old_pending_save

pytestmark = pytest.mark.integration


@pytest.fixture
def store(workspace):
    return HistoryStore(Target(workspace.work / "agent.json", workspace.work))


def existing_journal(store, version):
    stage = old_pending_save(store)
    value = json.loads(store.journal.read_bytes())
    if version == 2:
        old = value["index"]
        entries = old["sessions"]
        shared = {
            **old,
            "version": 2,
            "sessions": {key: history._portable_record(entry) for key, entry in entries.items()},
        }
        raw = history._encode(shared) + b"\n"
        original = (stage / "000000.data").read_bytes()
        value.update(
            version=2,
            index=shared,
            base_local_sha256=None,
            local={
                "version": 1,
                "shared_sha256": history._hash(raw),
                "boundary": asdict(history.ProjectionBoundary(1, 1, event(0, 1).event_id)),
                "canonical_sha256": history._hash(original),
                "sessions": entries,
            },
        )
        store.journal.write_bytes(history._encode(value) + b"\n")
    return stage, value


def files(store):
    return {path: path.read_bytes() for path in store.root.rglob("*") if path.is_file()}


@pytest.mark.parametrize("version", [1, 2])
@pytest.mark.parametrize("phase", ["before-data", "after-data", "after-local", "after-index"])
def test_existing_interrupted_save_recovers_then_converts_once(store, version, phase):
    stage, journal = existing_journal(store, version)
    name = journal["files"][0]["name"]
    if phase != "before-data":
        (store.root / name).write_bytes((stage / "000000.data").read_bytes())
    if version == 2 and phase in {"after-local", "after-index"}:
        store.local_path.write_bytes(history._encode(journal["local"]) + b"\n")
    if phase == "after-index":
        store.index_path.write_bytes(history._encode(journal["index"]) + b"\n")
    before = files(store)
    assert store.status()["status"] == "recovery_required" and files(store) == before
    with pytest.raises(HistoryConflict), store.preview():
        pytest.fail("preview recovered an old transaction")
    assert files(store) == before
    with store.writer(create=True) as writer:
        assert writer.snapshot.events == (event(0, 1),)
        writer.collect(None, ())
    assert not stage.exists() and not store.journal.exists()
    assert store.snapshot().events == (event(0, 1),)
    assert store.snapshot().losses == (history.LossCounter("unsupported.synthetic", 2),)
    store.retire_legacy()
    before = files(store)
    with store.writer() as writer:
        writer.collect(A, (event(0, 1),))
    assert files(store) == before and not store.runtime.exists()


@pytest.mark.parametrize(
    "defect", ["version", "prefix", "boundary", "cursor", "binding", "local-base"]
)
def test_malformed_future_local_pair_preserves_all_recovery_bytes(store, defect):
    _, journal = existing_journal(store, 2)
    if defect == "version":
        journal["local"]["version"] = True
    elif defect == "prefix":
        journal["local"]["canonical_sha256"] = "0" * 64
    elif defect == "boundary":
        journal["local"]["boundary"]["event_count"] = 999
    elif defect == "cursor":
        journal["local"]["sessions"][A.key]["cursor"]["record_count"] = 0
    elif defect == "binding":
        journal["local"]["shared_sha256"] = "0" * 64
    else:
        store.local_path.write_bytes(b"unrelated old local checkpoint")
    store.journal.write_bytes(history._encode(journal) + b"\n")
    before = files(store)
    with pytest.raises(HistoryConflict), store.writer(create=True):
        pytest.fail("invalid future pair became writable")
    assert {path: files(store)[path] for path in before} == before


@pytest.mark.parametrize("defect", ["stage", "index", "tail", "unknown-stage", "journal"])
def test_damaged_old_save_never_overwrites_unknown_bytes(store, defect):
    stage, journal = existing_journal(store, 1)
    if defect == "stage":
        (stage / "000000.data").write_bytes(b"damaged stage")
    elif defect == "index":
        store.index_path.write_bytes(b"unrelated old index")
    elif defect == "tail":
        (store.root / journal["files"][0]["name"]).write_bytes(b"unknown tail")
    elif defect == "unknown-stage":
        (stage / "unprepared.data").write_bytes(b"sole copy")
    else:
        store.journal.write_bytes(b"{malformed")
    before = files(store)
    with pytest.raises(HistoryConflict), store.writer(create=True):
        pytest.fail("ambiguous recovery bytes were discarded")
    assert {path: files(store)[path] for path in before} == before


def test_check_reports_only_metadata_without_recovery_or_transcript_output(store, capsys):
    from git_harness.cli import main
    from git_harness.session import atomic_json

    with store.writer(create=True) as writer:
        writer.collect(A, (event(0, 1),))
    atomic_json(
        store.target.path,
        {
            "agent_id": "test",
            "harness": "codex",
            "codex": {"session_id": "offline"},
        },
    )
    before = files(store)
    assert main(["check", "--target", str(store.target.path), "--json"]) == 5
    output = capsys.readouterr()
    assert json.loads(output.out)["history"] == {
        "status": "enabled",
        "revision": 1,
        "events": 1,
        "segments": 1,
    }
    assert "same literal" not in output.out + output.err and files(store) == before


def test_history_lock_serializes_actual_processes_across_descriptor_names(store, processes):
    import subprocess
    import sys

    from git_harness.errors import GitHarnessError

    store.enable()
    script = """
import sys
from pathlib import Path
from git_harness.history import HistoryStore
from git_harness.session import Target
path=Path(sys.argv[1])
with HistoryStore(Target(path,path.parent)).writer():
    print("locked",flush=True)
    sys.stdin.readline()
"""
    child = processes.spawn(
        [sys.executable, "-c", script, str(store.target.path.with_name("other.json"))],
        stdin=subprocess.PIPE,
    )
    assert child.stdout.readline() == b"locked\n"
    before = files(store)
    with pytest.raises(GitHarnessError) as error, store.writer(timeout=0.02):
        pytest.fail("two processes acquired the same history lock")
    assert error.value.exit_code == 5 and files(store) == before
    child.communicate(b"release\n")
    assert child.returncode == 0
    with store.writer() as writer:
        assert writer.collect(A, (event(0, 1),)).events == (event(0, 1),)


@pytest.mark.parametrize(
    "damage",
    [None, "missing-original", "changed-stage-prefix", "published-prefix", "closed-segment"],
)
def test_real_old_append_recovery_preserves_original_or_refuses_unsafe_basis(store, damage):
    import copy

    stage, journal = existing_journal(store, 1)
    name = journal["files"][0]["name"]
    old_raw = (stage / "000000.data").read_bytes()
    old_index = copy.deepcopy(journal["index"])
    old_index["segments"][0]["closed"] = damage == "closed-segment"
    old_bytes = history._encode(old_index) + b"\n"
    store.index_path.write_bytes(old_bytes)
    new_event = event(1, 2)
    future_raw = old_raw + history.encode_event(new_event)
    if damage in {"changed-stage-prefix", "published-prefix"}:
        future_raw = future_raw.replace(b"same literal", b"changed text", 1)
    future = copy.deepcopy(old_index)
    future.update(revision=2, generation=2, event_count=2)
    entry = future["sessions"][A.key]
    entry.update(
        generation=2, boundary=asdict(history.ProjectionBoundary(2, 2, new_event.event_id))
    )
    entry["cursor"].update(record_count=2)
    future["identities"][new_event.event_id] = history._payload_digest(new_event)
    future["segments"][0].update(
        size=len(future_raw),
        sha256=history._hash(future_raw),
        events=2,
        closed=False,
    )
    journal.update(index=future, base_sha256=history._hash(old_bytes))
    journal["files"][0].update(
        old_size=len(old_raw),
        old_sha256=history._hash(old_raw),
        new_size=len(future_raw),
        new_sha256=history._hash(future_raw),
    )
    (stage / "000000.data").write_bytes(future_raw)
    store.journal.write_bytes(history._encode(journal) + b"\n")
    target = store.root / name
    if damage != "missing-original":
        target.write_bytes(future_raw if damage == "published-prefix" else old_raw)
    before = files(store)
    if damage is None:
        with store.writer(create=True) as writer:
            assert writer.snapshot.events == (event(0, 1), new_event)
            writer.collect(None, ())
        assert not store.journal.exists() and not stage.exists()
        assert store.snapshot().events == (event(0, 1), new_event)
        assert store.snapshot().losses == (history.LossCounter("unsupported.synthetic", 2),)
    else:
        with pytest.raises(HistoryConflict), store.writer(create=True):
            pytest.fail("unsafe old append recovery overwrote a source")
        assert {path: files(store)[path] for path in before} == before
        assert store.journal.exists() and stage.exists()
