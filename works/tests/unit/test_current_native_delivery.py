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
        session.atomic_json(state.target.path, {
            **state.data, "fixture": {"session_id": "new-selection"},
        })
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
