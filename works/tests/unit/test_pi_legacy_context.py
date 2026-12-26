"""Released Pi source data recovers without retaining process/progress authority."""

import json
from dataclasses import asdict, replace
from types import SimpleNamespace

import pytest

from git_harness import history, session
from git_harness.errors import GitHarnessError
from git_harness.harnesses.pi import history as codec
from git_harness.harnesses.pi import managed, read_context, storage
from tests.unit.test_pi_managed import scope as scope_fixture

scope = scope_fixture


@pytest.fixture
def legacy(scope, monkeypatch):
    fresh, value, file, calls = scope
    context = json.loads(fresh.history_context)
    # Obsolete backend contents are not READ admission, including old boot/PID.
    context["backend"] = {"obsolete": "prior process authority"}
    old = replace(fresh, owner=None, endpoints={}, history_context=json.dumps(context))
    target = session.Target(fresh.launch_directory / "legacy.json", fresh.launch_directory)
    session.atomic_json(
        target.path,
        {
            "agent_id": "keep-logical",
            "harness": "pi",
            "pi": {"session_id": old.session_id},
        },
    )
    decoded = codec.decode(
        file.read_bytes(),
        fresh.session_id,
        fresh.launch_directory,
        native_version=None,
        leaf_id=value["leaf_id"],
    )
    source = history.SourceIdentity("pi", old.session_id)
    boundary = history.ProjectionBoundary(1, len(decoded.events), decoded.events[-1].event_id)
    checkpoint = history.SessionCheckpoint(
        source,
        decoded.cursor,
        boundary,
        history_context=old.history_context,
        generation=1,
    )
    store = history.HistoryStore(target)
    store.root.mkdir()
    raw = b"".join(history.encode_event(event) for event in decoded.events)
    name = "2026-08-18.001.jsonl"
    (store.root / name).write_bytes(raw)
    index = history._empty_index()
    index.update(
        revision=1,
        event_count=len(decoded.events),
        source=asdict(source),
        sessions={source.key: history._checkpoint_record(checkpoint)},
        segments=[
            asdict(history.Segment(name, len(raw), history._hash(raw), len(decoded.events), False))
        ],
        identities={event.event_id: history._payload_digest(event) for event in decoded.events},
        last_date="2026-08-18",
    )
    store.index_path.write_bytes(history._encode(index) + b"\n")

    def unavailable(*args, **kwargs):
        raise GitHarnessError("unavailable", "no current SDK association")

    monkeypatch.setattr(session, "current_session", unavailable)
    monkeypatch.setattr(
        session, "process_alive", lambda *args: pytest.fail("old process admission")
    )
    return SimpleNamespace(**locals())


@pytest.mark.parametrize("preview", [False, True])
def test_real_sync_recovers_old_origin_without_process_or_checkpoint_publication(legacy, preview):
    value = legacy
    original = value.file.read_bytes()
    before = {path: path.read_bytes() for path in value.store.root.rglob("*") if path.is_file()}
    descriptor = value.target.path.read_bytes()
    result = history.synchronize(
        value.store,
        {"pi": managed.ManagedAdapter()},
        {},
        history.SyncRequest(2, dry_run=preview),
    )
    assert result.added_count == 0 and result.dry_run is preview
    assert value.file.read_bytes() == original and value.calls == []
    assert value.store.snapshot().events == value.decoded.events
    if preview:
        assert value.target.path.read_bytes() == descriptor
        assert {path: path.read_bytes() for path in before} == before
        return
    assert not value.target.runtime_directory.exists() and not value.store.runtime.exists()
    saved = session.read_registration(value.target)
    origin = json.loads(saved["pi"]["history_context"])
    assert "backend" not in origin and "import" not in origin
    assert "cursor" not in value.store.index_path.read_text()
    after = value.target.path.read_bytes(), value.store.index_path.read_bytes()
    again = history.synchronize(
        value.store, {"pi": managed.ManagedAdapter()}, {}, history.SyncRequest(2)
    )
    assert again.added_count == 0
    assert (value.target.path.read_bytes(), value.store.index_path.read_bytes()) == after


@pytest.mark.parametrize("field", ["session_id", "session_file", "agent_directory"])
def test_invalid_legacy_source_preserves_sole_copy(legacy, field):
    index = json.loads(legacy.store.index_path.read_bytes())
    context = json.loads(legacy.old.history_context)
    context[field] = "foreign-or-relative"
    index["sessions"][legacy.source.key]["history_context"] = json.dumps(context)
    legacy.store.index_path.write_bytes(history._encode(index) + b"\n")
    before = (
        legacy.store.index_path.read_bytes(),
        legacy.target.path.read_bytes(),
        legacy.file.read_bytes(),
    )
    with pytest.raises(history.HistoryConflict):
        history.synchronize(
            legacy.store, {"pi": managed.ManagedAdapter()}, {}, history.SyncRequest(2)
        )
    assert (
        legacy.store.index_path.read_bytes(),
        legacy.target.path.read_bytes(),
        legacy.file.read_bytes(),
    ) == before


def test_publication_exports_only_source_coordinates_without_rewriting_legacy_basis(legacy):
    before = legacy.store.index_path.read_bytes(), legacy.file.read_bytes()
    selected, recheck = read_context.prepare_publication(legacy.old, legacy.target, 1)
    clean = read_context.decode(selected)
    assert "backend" not in clean and "import" not in clean and recheck() is None
    assert clean["session_file"] == legacy.file
    assert (legacy.store.index_path.read_bytes(), legacy.file.read_bytes()) == before
    assert not legacy.target.runtime_directory.exists()


def test_legacy_import_evidence_validates_real_prefix_only_for_conversion(legacy):
    context = json.loads(legacy.fresh.history_context)
    context["import"] = {
        "projection": asdict(legacy.boundary),
        "byte_offset": legacy.decoded.cursor.byte_offset,
        "prefix_sha256": legacy.decoded.cursor.prefix_sha256,
        "leaf_id": legacy.decoded.cursor.branch_head,
    }
    old = replace(legacy.old, history_context=json.dumps(context))
    assert storage.legacy_import_evidence(old, 1) == (legacy.decoded.cursor, legacy.boundary)
    context["import"]["prefix_sha256"] = "0" * 64
    with pytest.raises(history.HistoryConflict, match="prefix"):
        storage.legacy_import_evidence(replace(old, history_context=json.dumps(context)), 1)
