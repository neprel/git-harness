"""Native locations survive legacy authority loss without copying its authority."""

import json
from dataclasses import replace

import pytest

from git_harness import history_origins, session
from git_harness.processes import ProcessIdentity

pytestmark = pytest.mark.unit


@pytest.fixture
def origin(tmp_path):
    target = session.Target(tmp_path.resolve() / "selected.json", tmp_path.resolve())
    native = session.NativeSession(
        "fixture", "source-A", target.launch_directory,
        {"socket": "/old/endpoint"}, owner=session.RuntimeOwner(
            "logical", ProcessIdentity(999999, 1), "old-runtime", "a" * 32,
        ),
        history_context='{"native-origin":"selected","projection":{"prefix":"exact"}}',
        runtime_context="old process credentials and endpoint must not be copied",
    )
    return target, native


def test_new_location_file_carries_only_exact_read_data(origin):
    target, native = origin
    with session.mutation_lock(target, 1):
        history_origins.preserve(target, native)
    value = json.loads((target.runtime_directory / "history-origins.json").read_text())
    assert set(value) == {"version", "target", "origins"}
    assert value["origins"] == [{
        "harness": native.harness, "session_id": native.session_id,
        "launch_directory": str(native.launch_directory), "history_context": native.history_context,
    }]
    loaded, = history_origins.load(target)
    assert loaded.owner is None and loaded.runtime_context is None and not loaded.endpoints
    assert loaded.history_context == native.history_context
    with session.mutation_lock(target, 1):
        history_origins.preserve(target, native)
    assert json.loads((target.runtime_directory / "history-origins.json").read_text()) == value


@pytest.mark.parametrize("version", [1, 2])
def test_legacy_conversion_does_not_consult_process_boot_generation_or_activation(
    origin, monkeypatch, version,
):
    target, native = origin
    session._runtime_directory(target)
    binding = {
        "harness": native.harness, "session_id": native.session_id,
        "launch_directory": str(native.launch_directory), "history_context": native.history_context,
        "owner": {"unusable": "old"}, "boot": "previous machine",
        "runtime_context": native.runtime_context,
    }
    if version == 2:
        value = {"version": 2, "target": str(target.path), "bindings": [binding],
                 "current": {"owner": "invalid old authority"}, "launch": {"unfinished": True}}
    else:
        value = {"entries": {"old digest": {"native_contexts": {native.harness: {
            **binding, "descriptor": {native.harness: {"session_id": native.session_id}},
        }}}}}
    path = target.runtime_directory / "owners.json"
    raw = json.dumps(value).encode()
    path.write_bytes(raw)
    (target.runtime_directory / "activation-intent.json").write_text("unread old authority")
    monkeypatch.setattr(session, "process_alive", lambda *a: pytest.fail("old liveness query"))
    with session.mutation_lock(target, 1):
        history_origins.preserve(target, native)
    assert path.read_bytes() == raw
    saved = json.loads((target.runtime_directory / "history-origins.json").read_text())
    assert len(saved["origins"]) == 1
    assert set(saved["origins"][0]) == {
        "harness", "session_id", "launch_directory", "history_context",
    }
    assert history_origins.load(target)[0].history_context == native.history_context


def test_distinct_profiles_and_unselected_source_locations_are_not_pruned(origin):
    target, native = origin
    other = replace(native, history_context='{"native-origin":"another profile"}')
    with session.mutation_lock(target, 1):
        history_origins.preserve(target, native)
        history_origins.preserve(target, other)
    assert {n.history_context for n in history_origins.load(target)} == {
        native.history_context, other.history_context,
    }


def test_read_absence_is_read_only_and_does_not_initialize_local_state(origin):
    target, _ = origin
    assert history_origins.load(target) == ()
    assert not target.runtime_directory.exists()


def test_failed_conversion_keeps_only_recoverable_legacy_bytes(origin, monkeypatch):
    target, native = origin
    session._runtime_directory(target)
    path = target.runtime_directory / "owners.json"
    raw = json.dumps({"version": 2, "target": str(target.path), "bindings": [{
        "harness": native.harness, "session_id": native.session_id,
        "launch_directory": str(native.launch_directory), "history_context": native.history_context,
    }]}).encode()
    path.write_bytes(raw)
    def failed(*args):
        raise OSError("synthetic publication failure")
    monkeypatch.setattr(history_origins, "atomic_json", failed)
    with pytest.raises(OSError), session.mutation_lock(target, 1):
        history_origins.preserve(target, native)
    assert path.read_bytes() == raw
    assert not (target.runtime_directory / "history-origins.json").exists()


def test_copied_foreign_local_map_is_not_adopted(origin):
    target, native = origin
    session._runtime_directory(target)
    (target.runtime_directory / "owners.json").write_text(json.dumps({
        "version": 2, "target": "/other/selected.json", "bindings": [],
    }))
    old = (target.runtime_directory / "owners.json").read_bytes()
    history_origins.preserve(target, native)
    assert (target.runtime_directory / "owners.json").read_bytes() == old
    saved, = history_origins.load(target)
    assert saved.history_context == native.history_context and saved.owner is None


def test_corrupt_legacy_authority_cannot_hide_new_independent_read_location(origin):
    target, native = origin
    session._runtime_directory(target)
    path = target.runtime_directory / "owners.json"
    path.write_bytes(b"{unreadable old authority")
    old = path.read_bytes()
    history_origins.preserve(target, native)
    saved, = history_origins.load(target)
    assert saved.history_context == native.history_context
    assert path.read_bytes() == old
