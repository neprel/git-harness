"""Ordinary process/session publication, without enrollment or native clients."""

import json
from dataclasses import replace

import psutil
import pytest

from git_harness import local_state, session
from git_harness.errors import GitHarnessError
from git_harness.harnesses.base import Activity, ProbeResult
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner, Target


@pytest.fixture
def current(workspace, fake_harness):
    process = psutil.Process()
    target = Target(workspace.work / "custom.json", workspace.work)
    native = NativeSession(
        "fake",
        "A",
        workspace.work,
        owner=RuntimeOwner("", ProcessIdentity(process.pid, process.create_time())),
        history_context="original source",
    )
    first = session.register(target, native, fake_harness, 1)
    return target, native, fake_harness, first


def test_same_process_sid_reload_preserves_label_and_refreshes_endpoints(current):
    target, native, adapter, first = current
    updated = session.register(
        target, replace(native, endpoints={"socket": "/private/new.sock"}), adapter, 1
    )
    assert updated["agent_id"] == first["agent_id"]
    assert updated["fake"]["socket"] == "/private/new.sock"
    assert session.registered_owner(target, updated)[1] is True
    raw = json.loads((target.runtime_directory / "owners.json").read_bytes())
    assert raw["version"] == 2 and "enrollments" not in raw
    assert session.native_session(target, updated).history_context == "original source"


def test_manual_descriptor_has_no_runtime_authority(current):
    from git_harness.delivery import DeliveryStatus, deliver

    target, native, adapter, _ = current
    other = Target(target.path.with_name("manual.json"), target.launch_directory)
    manual = replace(native, owner=None, history_context=None)
    with pytest.raises(GitHarnessError):
        session.register(other, manual, adapter, 1)
    data = session.register(other, manual, adapter, 1, descriptor_only=True)
    assert session.registered_owner(other, data) == (None, None)
    assert session.native_session(other, data).owner is None
    assert local_state.bindings(other, local_state.load(other)) == []
    assert local_state.launch_record(other) is None
    assert session.check_registration(other, {"fake": adapter}, 1)["available"] is None
    assert deliver(other, "do not submit", {"fake": adapter}, 1).status is DeliveryStatus.UNCERTAIN
    assert adapter.sent == []


@pytest.mark.parametrize("alive", [True, None])
def test_manual_descriptor_cannot_replace_live_or_uncertain_owner(current, monkeypatch, alive):
    target, native, adapter, first = current
    before = (target.runtime_directory / "owners.json").read_bytes()
    monkeypatch.setattr(session, "process_alive", lambda process: alive)
    monkeypatch.setattr(
        adapter, "probe", lambda request: ProbeResult(None, Activity.UNKNOWN, "unresolved")
    )
    with pytest.raises(GitHarnessError):
        session.register(target, replace(native, owner=None), adapter, 1, descriptor_only=True)
    assert session.read_registration(target) == first
    assert (target.runtime_directory / "owners.json").read_bytes() == before


@pytest.mark.parametrize("interrupt", [False, True])
def test_manual_descriptor_preserves_ended_source_and_interrupted_old_pair(
    current, monkeypatch, interrupt
):
    target, native, adapter, first = current
    saved = session.retained_native_sessions(target)
    monkeypatch.setattr(session, "process_alive", lambda process: False)
    atomic = session.atomic_json

    def publish(path, data):
        if interrupt and path == target.path:
            raise OSError("interrupted manual descriptor publication")
        return atomic(path, data)

    monkeypatch.setattr(session, "atomic_json", publish)
    manual = replace(native, session_id="manual-B", owner=None, history_context=None)
    if interrupt:
        with pytest.raises(OSError):
            session.register(target, manual, adapter, 1, descriptor_only=True)
        assert session.read_registration(target) == first
        assert session.registered_owner(target, first)[0].process == native.owner.process
    else:
        data = session.register(target, manual, adapter, 1, descriptor_only=True)
        assert data["agent_id"] != first["agent_id"]
        assert session.registered_owner(target, data) == (None, None)
        assert session.native_session(target, data).history_context is None
    assert session.retained_native_sessions(target) == saved


def test_manual_descriptor_does_not_complete_managed_launch(current):
    target, native, adapter, _ = current
    other = Target(target.path.with_name("manual-launch.json"), target.launch_directory)
    local_state.begin_helper(other, native.owner.process, "fake", None, 1)
    session.register(other, replace(native, owner=None), adapter, 1, descriptor_only=True)
    assert local_state.helper_receipt(other, native.owner.process) is None
    assert local_state.launch_record(other)["receipt"] is None


def test_observed_same_process_sid_switch_gets_fresh_label_and_keeps_former_locator(current):
    target, native, adapter, first = current
    second = session.register(
        target, replace(native, session_id="B", history_context="second source"), adapter, 1
    )
    third = session.register(target, native, adapter, 1)
    assert len({first["agent_id"], second["agent_id"], third["agent_id"]}) == 3
    assert (
        session.retained_native_sessions(target, "fake", "B")[0].history_context == "second source"
    )


def test_manual_alternate_sid_with_unknown_selection_cannot_replace_current(current, monkeypatch):
    target, native, adapter, first = current
    monkeypatch.setattr(
        adapter, "probe", lambda request: ProbeResult(None, Activity.UNKNOWN, "unresolved")
    )
    with pytest.raises(GitHarnessError) as error:
        session.register(target, replace(native, session_id="B"), adapter, 1)
    assert error.value.code == "live_owner"
    assert session.read_registration(target) == first


def test_failed_descriptor_replace_keeps_old_pair_and_reconciles_same_native_candidate(
    current, monkeypatch
):
    target, native, adapter, first = current
    original = session.atomic_json

    def fail(path, data):
        if path == target.path:
            raise OSError("synthetic descriptor replace failure")
        return original(path, data)

    monkeypatch.setattr(session, "atomic_json", fail)
    candidate = replace(native, session_id="B", history_context="second source")
    with pytest.raises(OSError):
        session.register(target, candidate, adapter, 1)
    assert session.read_registration(target) == first
    assert session.native_session(target, first).session_id == "A"
    staged = local_state.load(target)["current"]["descriptor"]
    monkeypatch.setattr(session, "atomic_json", original)
    result = session.register(target, candidate, adapter, 1)
    assert result["agent_id"] == staged["agent_id"] and result["fake"]["session_id"] == "B"


def test_active_incomplete_publication_is_not_overwritten_by_unrelated_claim(current, monkeypatch):
    target, native, adapter, first = current
    original = session.atomic_json

    def fail(path, data):
        if path == target.path:
            raise OSError("synthetic interrupted publication")
        return original(path, data)

    monkeypatch.setattr(session, "atomic_json", fail)
    with pytest.raises(OSError):
        session.register(target, replace(native, session_id="B"), adapter, 1)
    before = (target.runtime_directory / "owners.json").read_bytes()
    with pytest.raises(GitHarnessError) as error:
        session.register(target, replace(native, session_id="C"), adapter, 1)
    assert error.value.code == "uncertain_owner"
    assert (target.runtime_directory / "owners.json").read_bytes() == before


@pytest.mark.parametrize("change", ["boot", "birth"])
def test_copied_boot_or_reused_pid_cannot_claim_live_local_owner(current, change):
    target, _, _, first = current
    path = target.runtime_directory / "owners.json"
    value = json.loads(path.read_bytes())
    if change == "boot":
        value["current"]["entry"]["boot"] = "os-boot-v1:" + "0" * 64
    else:
        value["current"]["entry"]["owner"]["process"]["created_at"] -= 100
    path.write_text(json.dumps(value))
    assert session.registered_owner(target, first)[1] is False


def test_malformed_potentially_active_record_is_reported_without_reset(current):
    target, native, adapter, _ = current
    path = target.runtime_directory / "owners.json"
    value = json.loads(path.read_bytes())
    value["current"]["entry"]["owner"]["process"]["pid"] = "unknown"
    path.write_text(json.dumps(value))
    before = path.read_bytes()
    with pytest.raises(GitHarnessError) as error:
        session.register(target, native, adapter, 1)
    assert error.value.code == "uncertain_owner" and path.read_bytes() == before


def test_observed_return_to_same_sid_gets_fresh_label_and_rejects_stale_callback(current):
    target, native, adapter, first = current
    old_owner, _ = session.registered_owner(target, first)
    second = session.register(target, native, adapter, 1, retired_owner=old_owner)
    assert second["agent_id"] != first["agent_id"]
    before = (target.runtime_directory / "owners.json").read_bytes()
    with pytest.raises(GitHarnessError, match="older owner label"):
        session.register(target, native, adapter, 1, retired_owner=old_owner)
    assert session.read_registration(target) == second
    assert (target.runtime_directory / "owners.json").read_bytes() == before


def test_same_sid_in_another_origin_preserves_former_source_and_selects_current_label(current):
    target, native, adapter, first = current
    old_owner, _ = session.registered_owner(target, first)
    changed = replace(native, history_context="different native profile")
    second = session.register(target, changed, adapter, 1, retired_owner=old_owner)
    assert session.native_session(target, second).history_context == "different native profile"
    assert {
        item.history_context for item in session.retained_native_sessions(target, "fake", "A")
    } == {"original source", "different native profile"}


def test_interrupted_local_write_preserves_both_original_files(current, monkeypatch):
    target, native, adapter, first = current
    path = target.runtime_directory / "owners.json"
    before = path.read_bytes()
    atomic = session.atomic_json

    def fail(selected, data):
        if selected == path:
            raise OSError("local publication interrupted")
        return atomic(selected, data)

    monkeypatch.setattr(session, "atomic_json", fail)
    with pytest.raises(OSError, match="publication interrupted"):
        session.register(target, replace(native, session_id="B"), adapter, 1)
    assert session.read_registration(target) == first and path.read_bytes() == before


def test_concurrent_same_native_init_serializes_to_one_label(current):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier

    target, native, adapter, first = current
    ready = Barrier(2)

    def initialize(index):
        ready.wait()
        return session.register(
            target, replace(native, endpoints={"socket": f"/fixture/{index}"}), adapter, 2
        )

    with ThreadPoolExecutor(max_workers=2) as workers:
        values = list(workers.map(initialize, range(2)))
    assert {value["agent_id"] for value in values} == {first["agent_id"]}
    assert session.read_registration(target) in values
    assert session.registered_owner(target, session.read_registration(target))[1] is True


def test_original_launch_receipt_survives_later_root_and_only_own_helper_clears(current):
    target, native, adapter, _ = current
    other = Target(target.path.with_name("launched.json"), target.launch_directory)
    helper = native.owner.process
    local_state.begin_helper(other, helper, "fake", None, 1)
    first = session.register(other, native, adapter, 1)
    second = session.register(other, replace(native, session_id="B"), adapter, 1)
    captured = local_state.helper_receipt(other, helper)
    assert captured.session_id == "A" and captured.owner.agent_id == first["agent_id"]
    assert captured.owner.agent_id != second["agent_id"]
    local_state.finish_helper(other, replace(helper, created_at=helper.created_at + 1), 1)
    assert local_state.helper_receipt(other, helper) == captured
    local_state.finish_helper(other, helper, 1)
    assert local_state.launch_record(other) is None
    assert session.read_registration(other) == second


def test_read_only_check_discards_result_if_ordinary_pair_changes_during_probe(
    current, monkeypatch
):
    target, native, adapter, first = current
    changed = []

    def probe(request):
        value = local_state.load(target)
        value["current"]["entry"]["owner"]["process"]["created_at"] += 1
        session.atomic_json(target.runtime_directory / "owners.json", value)
        changed.append((target.runtime_directory / "owners.json").read_bytes())
        return ProbeResult(True, Activity.IDLE, "old observation")

    monkeypatch.setattr(adapter, "probe", probe)
    result = session.check_registration(target, {adapter.name: adapter}, 1)
    assert result["available"] is None and result["status"] == "unknown"
    assert result["agent_id"] == first["agent_id"]
    assert session.read_registration(target) == first
    assert (target.runtime_directory / "owners.json").read_bytes() == changed[0]


def test_failed_descriptor_cannot_publish_first_helper_cleanup_receipt(current, monkeypatch):
    target, native, adapter, _ = current
    other = Target(target.path.with_name("failed-launch.json"), target.launch_directory)
    helper = native.owner.process
    local_state.begin_helper(other, helper, "fake", None, 1)
    atomic = session.atomic_json

    def fail(path, data):
        if path == other.path:
            raise OSError("descriptor interrupted")
        atomic(path, data)

    monkeypatch.setattr(session, "atomic_json", fail)
    with pytest.raises(OSError):
        session.register(other, native, adapter, 1)
    assert local_state.helper_receipt(other, helper) is None
    assert session.retained_native_sessions(other) == ()
    monkeypatch.setattr(session, "atomic_json", atomic)
    actual = session.register(other, native, adapter, 1)
    assert local_state.helper_receipt(other, helper).owner.agent_id == actual["agent_id"]


def test_transition_observations_and_publication_share_one_total_budget(current, monkeypatch):
    from types import SimpleNamespace

    from git_harness import runtime

    target, native, adapter, first = current
    elapsed, seen = [0.0], []
    monkeypatch.setattr(runtime, "time", SimpleNamespace(monotonic=lambda: elapsed[0]))

    def probe(request):
        seen.append(request.timeout)
        elapsed[0] += 0.6
        return ProbeResult(True, Activity.IDLE, "selected root")

    monkeypatch.setattr(adapter, "probe", probe)
    before = (target.runtime_directory / "owners.json").read_bytes()
    with pytest.raises(GitHarnessError, match="time budget"):
        session.register(target, replace(native, session_id="B"), adapter, 1)
    assert seen == pytest.approx([1, 0.4])
    assert session.read_registration(target) == first
    assert (target.runtime_directory / "owners.json").read_bytes() == before


@pytest.mark.parametrize("status", [Activity.BUSY, Activity.UNKNOWN, Activity.WAITING])
def test_deferred_result_reports_observed_state_without_send_or_fallback(
    current, monkeypatch, status
):
    from types import SimpleNamespace

    from git_harness.delivery import DeliveryStatus, deliver

    target, native, adapter, _ = current
    monkeypatch.setattr(
        adapter, "probe", lambda req: ProbeResult(True, status, "verified input limitation")
    )
    result = deliver(
        target,
        "do not type",
        {"fake": adapter},
        1,
        fallback=SimpleNamespace(send=lambda *a: pytest.fail("fallback")),
    )
    assert result.status is DeliveryStatus.DEFERRED
    assert (
        result.reason == f"session cannot safely accept input ({status}): verified input limitation"
    )
    assert not adapter.sent
