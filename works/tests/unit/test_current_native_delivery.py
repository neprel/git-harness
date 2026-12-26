"""One Native boundary attempt, with fresh association and no lock across calls."""

from dataclasses import replace
from types import SimpleNamespace

import pytest

from git_harness import runtime, session
from git_harness.delivery import DeliveryResult, DeliveryStatus, deliver
from git_harness.harnesses.base import Activity, Capabilities, Capability, ProbeResult
from tests.support.clock import FakeClock
from tests.unit.test_current_native_session import current as current_fixture

current = current_fixture


@pytest.fixture
def sending(current):
    probes, sends = [], []
    current.adapter.capabilities = Capabilities(frozenset({Capability.SEND}))

    def probe(request):
        with session.mutation_lock(current.target, 0.05):
            probes.append(request)
        return ProbeResult(True, Activity.IDLE, "current Native idle")

    def send(request):
        with session.mutation_lock(current.target, 0.05):
            sends.append(request)
        return DeliveryResult(DeliveryStatus.ACCEPTED, "completed Native submission", "native")

    current.adapter.probe, current.adapter.send = probe, send
    return SimpleNamespace(current=current, probes=probes, sends=sends)


def test_delivery_refreshes_native_and_never_holds_target_lock_across_api(sending):
    state = sending.current
    result = deliver(state.target, "literal\ncontent", {"fixture": state.adapter}, 1)
    assert result.status is DeliveryStatus.ACCEPTED
    assert len(state.calls) == len(sending.probes) == len(sending.sends) == 1
    request = sending.sends[0]
    assert request.message == "literal\ncontent"
    assert request.expected_owner.process == state.identity
    assert request.registration_path == state.target.path


def test_changed_selection_during_probe_never_sends_or_adopts_successor(sending):
    state = sending.current
    original = state.adapter.probe

    def probe(request):
        result = original(request)
        session.atomic_json(
            state.target.path,
            {
                **state.data,
                "fixture": {"session_id": "new-selection"},
            },
        )
        return result

    state.adapter.probe = probe
    assert deliver(state.target, "literal", {"fixture": state.adapter}, 1).status is (
        DeliveryStatus.UNAVAILABLE
    )
    assert not sending.sends


def test_native_attempt_failure_never_retries_or_falls_back(sending):
    state = sending.current
    attempts = []

    def send(request):
        attempts.append(request)
        raise OSError("controlled lost response")

    state.adapter.send = send
    fallback = SimpleNamespace(send=lambda *a: pytest.fail("Native failure used terminal fallback"))
    result = deliver(state.target, "literal", {"fixture": state.adapter}, 1, fallback=fallback)
    assert result.status is DeliveryStatus.UNCERTAIN and len(attempts) == 1


def test_preflight_and_submission_share_original_deadline(sending, monkeypatch):
    state = sending.current
    clock = FakeClock()
    monkeypatch.setattr(runtime, "time", SimpleNamespace(monotonic=clock.monotonic))

    def probe(request):
        clock.advance(1)
        return ProbeResult(True, Activity.IDLE, "current Native idle")

    state.adapter.probe = probe
    assert deliver(state.target, "literal", {"fixture": state.adapter}, 1).status is (
        DeliveryStatus.UNCERTAIN
    )
    assert not sending.sends


def test_captured_resource_cannot_send_through_another_native_process(sending):
    state = sending.current
    captured = session.RuntimeOwner("logical", replace(state.identity, pid=state.identity.pid + 1))
    result = deliver(
        state.target, "literal", {"fixture": state.adapter}, 1, expected_owner=captured
    )
    assert result.status is DeliveryStatus.UNAVAILABLE
    assert not sending.probes and not sending.sends


def test_check_uses_fresh_native_and_reports_last_reason_without_old_owner(sending):
    state = sending.current
    report = session.check_registration(state.target, {"fixture": state.adapter}, 1)
    assert report["session_id"] == "source-A" and report["available"] is True
    assert report["status"] == "idle" and report["reason"] == "current Native idle"
    assert len(state.calls) == len(sending.probes) == 1 and not sending.sends


def test_check_with_changed_observation_never_carries_stale_busy_reason(sending):
    state = sending.current

    def probe(request):
        session.atomic_json(
            state.target.path,
            {
                **state.data,
                "fixture": {"session_id": "another-conversation"},
            },
        )
        return ProbeResult(True, Activity.BUSY, "old busy reason")

    state.adapter.probe = probe
    report = session.check_registration(state.target, {"fixture": state.adapter}, 1)
    assert report["session_id"] == "another-conversation"
    assert report["available"] is None and report["status"] == "unknown"
    assert report["reason"] is None


@pytest.mark.parametrize("change", ["sid", "endpoint"])
def test_worker_check_then_same_process_switch_never_writes_to_successor(sending, change):
    from git_harness.errors import GitHarnessError
    from git_harness.processes import WorkerSession, WorkerSpec

    state = sending.current
    captured = session.current_session(state.target, {"fixture": state.adapter}, 1)
    spec = WorkerSpec(
        state.target, "timers", captured.owner, {}, ("fixture-worker",), native=captured
    )
    monitor = WorkerSession(spec, {"fixture": state.adapter}, 1, 600)
    real_check = monitor.check

    def check_then_switch():
        observed = real_check()
        record = {
            **state.data["fixture"],
            **({"session_id": "successor"} if change == "sid" else {"socket": "/new/native.sock"}),
        }
        session.atomic_json(state.target.path, {**state.data, "fixture": record})
        # The legal successor has the SAME Native PID/birth and logical agent ID.
        successor = replace(
            captured, session_id=record["session_id"], endpoints={"socket": record["socket"]}
        )
        from git_harness.harnesses.base import DiscoverResult

        state.adapter.discover = lambda request: DiscoverResult(successor, ("current successor",))
        return observed

    monitor.check = check_then_switch
    with pytest.raises(GitHarnessError, match="registration was removed or its owner changed"):
        monitor.send("must stay with captured A")
    assert not sending.sends
