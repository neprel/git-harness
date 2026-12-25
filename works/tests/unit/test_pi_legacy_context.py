"""Exact legacy read bytes survive without new process-context publication."""

import json
from dataclasses import replace
from types import SimpleNamespace

import pytest

from git_harness import history, history_origins, session
from git_harness.harnesses.pi import history as codec
from git_harness.harnesses.pi import launch, managed, read_context
from git_harness.history import HistoryConflict, HistoryStore, ProjectionBoundary, SourceIdentity
from tests.unit.test_pi_managed import scope as scope_fixture

scope = scope_fixture


@pytest.fixture
def legacy(scope):
    fresh, value, file, calls = scope
    legacy_context = read_context.with_backend(
        fresh, session.ProcessIdentity(900001, 1.0), "os-boot-v1:" + "f" * 64,
    )
    old = replace(fresh, history_context=legacy_context)
    target = session.Target(fresh.launch_directory / "legacy.json", fresh.launch_directory)
    session.atomic_json(target.path, {
        "agent_id": "keep-logical", "harness": "pi",
        "pi": {"session_id": fresh.session_id, "socket": fresh.endpoints["socket"]},
    })
    decoded = codec.decode(file.read_bytes(), fresh.session_id, fresh.launch_directory,
                           native_version=None, leaf_id=value["leaf_id"])
    store = HistoryStore(target)
    with store.writer(create=True) as writer:
        writer.checkpoint(SourceIdentity("pi", fresh.session_id), decoded.events, decoded.cursor,
                          initialize_source=True, history_context=legacy_context)
    return SimpleNamespace(**locals())


def test_same_sdk_locator_retains_exact_canonical_bytes_without_pid_lookup(legacy, monkeypatch):
    monkeypatch.setattr(session, "process_alive", lambda *args: pytest.fail("legacy PID lookup"))
    result = read_context.validate_match(legacy.fresh, legacy.legacy_context, 1)
    assert result.history_context == legacy.legacy_context
    assert replace(result, history_context=legacy.fresh.history_context) == legacy.fresh


@pytest.mark.parametrize("field", [
    "session_id", "launch_directory", "agent_directory", "session_file",
])
def test_different_or_unverifiable_locator_never_borrows_canonical_context(legacy, field):
    value = json.loads(legacy.fresh.history_context)
    value[field] += "-different"
    changed = replace(legacy.fresh, history_context=json.dumps(value))
    with pytest.raises(HistoryConflict):
        read_context.validate_match(changed, legacy.legacy_context, 1)


@pytest.mark.parametrize("with_old_file", [False, True])
def test_legacy_backed_publication_never_copies_context_to_new_map(legacy, with_old_file):
    original = legacy.store.local_path.read_bytes()
    old_file = legacy.target.runtime_directory / "owners.json"
    if with_old_file:
        old_file.parent.mkdir(mode=0o700, exist_ok=True)
        old_file.write_text(json.dumps({
            "version": 2, "target": str(legacy.target.path), "bindings": [{
                "harness": "pi", "session_id": legacy.old.session_id,
                "launch_directory": str(legacy.old.launch_directory),
                "history_context": legacy.legacy_context, "owner": "unusable", "boot": "old",
            }],
        }))
    old_bytes = old_file.read_bytes() if old_file.exists() else None
    data = session.register(legacy.target, legacy.fresh, managed.ManagedAdapter(), 1)
    assert data["agent_id"] == "keep-logical"
    assert not (legacy.target.runtime_directory / "history-origins.json").exists()
    assert legacy.store.local_path.read_bytes() == original
    if with_old_file:
        assert old_file.read_bytes() == old_bytes


def test_existing_fresh_and_legacy_same_origin_use_validated_canonical_basis_in_ram(legacy):
    with session.mutation_lock(legacy.target, 1):
        history_origins.preserve(legacy.target, legacy.fresh)
    old_file = legacy.target.runtime_directory / "owners.json"
    old_file.write_text(json.dumps({
        "version": 2, "target": str(legacy.target.path), "bindings": [{
            "harness": "pi", "session_id": legacy.old.session_id,
            "launch_directory": str(legacy.old.launch_directory),
            "history_context": legacy.legacy_context,
        }],
    }))
    before = old_file.read_bytes(), legacy.store.local_path.read_bytes()
    selected = session.native_session(legacy.target, session.read_registration(legacy.target))
    assert selected.owner is None and selected.history_context == legacy.legacy_context
    assert (old_file.read_bytes(), legacy.store.local_path.read_bytes()) == before


def test_canonical_context_validator_is_exact_by_default_and_cannot_change_actor(legacy):
    with pytest.raises(HistoryConflict, match="contexts disagree"):
        session.validated_read_context(legacy.fresh, legacy.legacy_context, object(), 1)
    foreign = SimpleNamespace(validate_read_context=lambda native, context, timeout: replace(
        native, history_context=context, session_id="another-recipient",
    ))
    with pytest.raises(HistoryConflict, match="source association"):
        session.validated_read_context(legacy.fresh, legacy.legacy_context, foreign, 1)


def test_import_basis_requires_real_prefix_and_matching_projection(legacy):
    decoded = legacy.decoded
    boundary = ProjectionBoundary(1, len(decoded.events), decoded.events[-1].event_id)
    projected = SimpleNamespace(data=legacy.file.read_bytes(), leaf_id=legacy.value["leaf_id"])
    imported = read_context.with_import(legacy.old, projected, boundary)
    assert read_context.validate_match(legacy.fresh, imported, 1).history_context == imported
    malformed = json.loads(imported)
    malformed["import"]["projection"]["event_count"] += 1
    with pytest.raises(HistoryConflict, match="projection"):
        read_context.validate_match(legacy.fresh, json.dumps(malformed), 1)
    malformed = json.loads(imported)
    malformed["import"]["prefix_sha256"] = "0" * 64
    with pytest.raises(HistoryConflict, match="prefix"):
        read_context.validate_match(legacy.fresh, json.dumps(malformed), 1)


@pytest.mark.parametrize("current", [False, True])
def test_core_synchronization_retains_validated_canonical_context(legacy, monkeypatch, current):
    source = SourceIdentity("pi", legacy.fresh.session_id)
    service = object.__new__(history._Synchronization)
    service.store = legacy.store
    service.writer = SimpleNamespace(snapshot=legacy.store.snapshot())
    service.data = session.read_registration(legacy.target)
    service.current = source if current else SourceIdentity("pi", "another-session")
    service.request = SimpleNamespace(expected_owner=None, timeout=1)
    service.adapters, service.environment = {"pi": managed.ManagedAdapter()}, {}
    monkeypatch.setattr(session, "current_session", lambda *args, **kwargs: legacy.fresh)
    monkeypatch.setattr(session, "retained_native_sessions", lambda *args: (
        replace(legacy.fresh, owner=None, endpoints={}),
        replace(legacy.old, owner=None, endpoints={}),
    ))
    actual = service.native(source)
    assert actual.history_context == legacy.legacy_context
    assert actual.owner == (legacy.fresh.owner if current else None)


def test_cold_launch_uses_validated_canonical_basis_without_rewriting_it(legacy, monkeypatch):
    monkeypatch.setattr(launch, "retained_native_sessions", lambda *args: (legacy.fresh,))
    original = legacy.store.local_path.read_bytes()
    cwd, environment, path = launch.route(SimpleNamespace(
        environment={}, registration_path=legacy.target.path,
        launch_directory=legacy.fresh.launch_directory, session_id=legacy.fresh.session_id,
    ))
    assert (cwd, path) == (legacy.fresh.launch_directory, legacy.file)
    assert environment["PI_CODING_AGENT_DIR"] == str(legacy.file.parent.parent.parent)
    assert legacy.store.local_path.read_bytes() == original


@pytest.mark.parametrize("changed", ["pending_import", "origins"])
def test_prepared_publication_rechecks_basis_before_new_map_write(legacy, changed):
    selected, recheck = read_context.prepare_publication(legacy.fresh, legacy.target, 1)
    assert selected is None  # Existing canonical legacy basis is never reexported.
    if changed == "pending_import":
        with legacy.store.writer() as writer:
            writer.begin_import("pi")
    else:
        with session.mutation_lock(legacy.target, 1):
            history_origins.preserve(legacy.target, legacy.fresh)
    with pytest.raises(HistoryConflict):
        recheck()


def test_new_origin_write_does_not_copy_another_legacy_source(legacy):
    old_file = legacy.target.runtime_directory / "owners.json"
    old_file.parent.mkdir(mode=0o700, exist_ok=True)
    old_file.write_text(json.dumps({
        "version": 2, "target": str(legacy.target.path), "bindings": [{
            "harness": "pi", "session_id": legacy.old.session_id,
            "launch_directory": str(legacy.old.launch_directory),
            "history_context": legacy.legacy_context,
        }],
    }))
    original = old_file.read_bytes()
    other = replace(legacy.fresh, session_id="another-source", history_context="another-origin")
    with session.mutation_lock(legacy.target, 1):
        history_origins.preserve(legacy.target, other)
    saved = json.loads((legacy.target.runtime_directory / "history-origins.json").read_bytes())
    assert [item["history_context"] for item in saved["origins"]] == ["another-origin"]
    assert old_file.read_bytes() == original
    assert {item.history_context for item in history_origins.load(legacy.target)} == {
        "another-origin", legacy.legacy_context,
    }


def test_register_keeps_changed_origins_instead_of_overwriting_prepared_basis(legacy):
    target = session.Target(
        legacy.target.path.with_name("fresh.json"), legacy.target.launch_directory,
    )
    other = replace(legacy.fresh, session_id="another-source", history_context="another-origin")

    class Interleaving(managed.ManagedAdapter):
        def prepare_read_origin(self, selected, target, timeout):
            prepared = super().prepare_read_origin(selected, target, timeout)
            with session.mutation_lock(target, timeout):
                history_origins.preserve(target, other)
            return prepared

    data = session.register(target, legacy.fresh, Interleaving(), 1)
    assert data["pi"]["session_id"] == legacy.fresh.session_id
    assert [item.history_context for item in history_origins.load(target)] == ["another-origin"]
