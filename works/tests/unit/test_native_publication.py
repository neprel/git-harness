"""Native/address publication has no second admission ledger or held API lock."""

import os
from dataclasses import replace
from types import SimpleNamespace

import psutil
import pytest

from git_harness import history_origins, session
from git_harness.errors import GitHarnessError
from git_harness.processes import ProcessIdentity

pytestmark = pytest.mark.unit


@pytest.fixture
def selection(tmp_path, monkeypatch):
    target = session.Target(tmp_path.resolve() / "chosen.json", tmp_path.resolve())
    native = session.NativeSession(
        "fixture",
        "A",
        target.launch_directory,
        {"socket": "/actual/a.sock"},
        owner=session.RuntimeOwner(
            "", ProcessIdentity(os.getpid(), psutil.Process().create_time())
        ),
        history_context='{"read-location":"actual","import-prefix":"preserved"}',
    )
    adapter = SimpleNamespace(
        name="fixture", probe=lambda *a: pytest.fail("publication queried API")
    )
    return target, native, adapter


def test_new_and_repeated_publication_persist_only_addressing_and_data_origins(selection):
    target, native, adapter = selection
    first = session.register(target, native, adapter, 1)
    second = session.register(target, native, adapter, 1)
    assert first == second and first["agent_id"]
    assert first == {
        "agent_id": first["agent_id"],
        "harness": "fixture",
        "fixture": {
            "session_id": "A",
            "socket": "/actual/a.sock",
            "history_cwd": str(native.launch_directory),
            "history_context": native.history_context,
        },
    }
    assert not (target.runtime_directory / "owners.json").exists()
    assert not (target.runtime_directory / "launch.json").exists()
    (saved,) = history_origins.load(target)
    assert saved.owner is None and saved.runtime_context is None and not saved.endpoints
    assert saved.history_context == native.history_context


def test_old_unknown_proofs_do_not_veto_explicit_current_selection_or_change_old_bytes(selection):
    target, native, adapter = selection
    target.runtime_directory.mkdir(mode=0o700)
    old = target.runtime_directory / "owners.json"
    old.write_bytes(b"{corrupt old process/boot/generation state")
    old_launch = target.runtime_directory / "launch.json"
    old_launch.write_bytes(b"{unfinished old launch state")
    before = old.read_bytes(), old_launch.read_bytes()
    data = session.register(target, native, adapter, 1)
    assert data["fixture"]["session_id"] == "A"
    assert (old.read_bytes(), old_launch.read_bytes()) == before


def test_explicit_switch_preserves_logical_id_old_ids_and_user_configuration(selection):
    target, native, adapter = selection
    first = session.register(target, native, adapter, 1)
    session.atomic_json(target.path, {**first, "other": {"session_id": "retained"}})
    second = session.register(
        target,
        replace(
            native,
            session_id="B",
            endpoints={
                "socket": "/actual/b.sock",
            },
        ),
        adapter,
        1,
    )
    assert second["agent_id"] == first["agent_id"]
    assert second["other"] == {"session_id": "retained"}
    assert second["fixture"]["session_id"] == "B"
    assert {item.session_id for item in history_origins.load(target)} == {"A", "B"}


def test_callback_cannot_reselect_older_frontend_after_explicit_switch(selection):
    target, native, adapter = selection
    session.register(target, native, adapter, 1)
    session.register(
        target,
        replace(
            native,
            session_id="B",
            endpoints={
                "socket": "/actual/b.sock",
            },
        ),
        adapter,
        1,
    )
    before = target.path.read_bytes()
    # A NEW callback from still-live old A has no takeover authority.
    with pytest.raises(GitHarnessError, match="another selected frontend"):
        session.register(target, native, adapter, 1, select=False)
    assert target.path.read_bytes() == before


def test_actual_selected_frontend_event_can_change_sid_without_new_epoch(selection):
    target, native, adapter = selection
    first = session.register(target, native, adapter, 1)
    second = session.register(target, replace(native, session_id="B"), adapter, 1, select=False)
    third = session.register(target, native, adapter, 1, select=False)
    assert first["agent_id"] == second["agent_id"] == third["agent_id"]
    assert session.action_endpoints(third["fixture"]) == session.action_endpoints(first["fixture"])
    assert {native.session_id for native in history_origins.load(target)} == {"A", "B"}
    assert not target.runtime_directory.exists()


def test_prepare_context_runs_outside_lock_and_preserves_concurrent_saved_edits(selection):
    target, native, adapter = selection
    session.register(target, native, adapter, 1)

    def prepare(selected):
        with session.mutation_lock(target, 0.1):
            data = session.read_registration(target)
            session.atomic_json(target.path, {**data, "triggers": {"timers": {}}})
        return replace(selected, history_context='{"read-location":"additional"}')

    data = session.register(target, native, adapter, 1, _prepare_session=prepare)
    assert data["triggers"] == {"timers": {}}
    assert session.read_registration(target)["triggers"] == {"timers": {}}


def test_selection_change_during_context_preparation_refuses_without_retry(selection):
    target, native, adapter = selection
    session.register(target, native, adapter, 1)

    def prepare(selected):
        session.register(target, replace(native, session_id="B"), adapter, 1)
        return selected

    with pytest.raises(GitHarnessError, match="changed during publication"):
        session.register(target, native, adapter, 1, _prepare_session=prepare)
    assert session.read_registration(target)["fixture"]["session_id"] == "B"


def test_unverified_new_process_refuses_but_explicit_saved_sid_needs_no_fake_process(selection):
    target, native, adapter = selection
    unknown = replace(native, owner=None, endpoints={})
    with pytest.raises(GitHarnessError, match="cannot be verified"):
        session.register(target, unknown, adapter, 1)
    data = session.register(target, unknown, adapter, 1, descriptor_only=True)
    assert data["fixture"]["session_id"] == "A"
    assert session.action_endpoints(data["fixture"]) == {}
    (saved,) = history_origins.load(target)
    assert saved.owner is None and saved.runtime_context is None
    assert not target.runtime_directory.exists()


def test_selected_history_locator_uses_no_legacy_process_admission(selection):
    target, native, adapter = selection
    data = session.register(target, native, adapter, 1)
    saved = session.native_session(target, data)
    assert saved.owner is None and saved.runtime_context is None
    assert saved.history_context == native.history_context
    assert saved.endpoints == native.endpoints


def test_absent_target_observation_cannot_adopt_later_selection(selection):
    target, native, adapter = selection
    session.register(target, replace(native, session_id="B"), adapter, 1)
    with pytest.raises(GitHarnessError, match="changed before publication"):
        session.register(target, native, adapter, 1, expected_registration=None)
    assert session.read_registration(target)["fixture"]["session_id"] == "B"
