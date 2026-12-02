"""Trigger availability budgets and common admission policy with a fake adapter."""

import psutil
import pytest

from git_harness.delivery import DeliveryResult, DeliveryStatus
from git_harness.errors import GitHarnessError
from git_harness.harnesses.base import Activity, Capability, ProbeResult, Unsupported
from git_harness.processes import ProcessIdentity, WorkerSession, WorkerSpec
from git_harness.session import (
    NativeSession,
    RuntimeOwner,
    Target,
    atomic_json,
    read_registration,
    register,
    registered_owner,
)

pytestmark = pytest.mark.unit


@pytest.fixture
def monitor(workspace, fake_harness, fake_clock):
    process = psutil.Process()
    owner = RuntimeOwner("", ProcessIdentity(process.pid, process.create_time()), "native-runtime")
    target = Target(workspace.work / ".harness/agent.json", workspace.work)
    register(
        target, NativeSession("fake", "native-A", workspace.work, owner=owner), fake_harness, 1
    )
    owner = registered_owner(target, read_registration(target))[0]
    spec = WorkerSpec(target, "timers", owner, {}, ("git-harness", "timer", "--every", "1m"))
    return WorkerSession(spec, {"fake": fake_harness}, 1, 600, clock=fake_clock.monotonic)


def state(available, status=Activity.IDLE, safe_queue=False):
    return ProbeResult(available, status, "synthetic state", safe_queue=safe_queue)


def test_default_offline_budget_uses_continuous_monotonic_time(monitor, fake_harness, fake_clock):
    fake_harness.probe = lambda _: state(False, Activity.OFFLINE)
    monitor.check()
    fake_clock.advance(599)
    fake_clock.jump_wall(-86400)
    monitor.check()
    fake_clock.advance(1)
    with pytest.raises(GitHarnessError) as error:
        monitor.check()
    assert error.value.exit_code == 3


@pytest.mark.parametrize("available", [True, None])
def test_reachable_or_unknown_breaks_confirmed_offline_budget(
    monitor, fake_harness, fake_clock, available
):
    fake_harness.probe = lambda _: state(False, Activity.OFFLINE)
    monitor.check()
    fake_clock.advance(599)
    fake_harness.probe = lambda _: state(available)
    monitor.check()
    assert monitor.offline_since is None
    fake_clock.advance(1000)
    fake_harness.probe = lambda _: state(False, Activity.OFFLINE)
    monitor.check()
    assert monitor.offline_since == fake_clock.monotonic()


def test_zero_and_never_offline_timeout(monitor, fake_harness, fake_clock):
    fake_harness.probe = lambda _: state(False, Activity.OFFLINE)
    monitor.unavailable_timeout = 0
    with pytest.raises(GitHarnessError) as error:
        monitor.check()
    assert error.value.exit_code == 3
    monitor.unavailable_timeout = None
    fake_clock.advance(100000)
    monitor.check()


@pytest.mark.parametrize("status", [Activity.BUSY, Activity.WAITING])
def test_busy_or_waiting_defers_until_queue_safety_is_verified(monitor, fake_harness, status):
    fake_harness.probe = lambda _: state(True, status)
    assert monitor.send("pending").status == DeliveryStatus.DEFERRED
    assert fake_harness.sent == []
    fake_harness.probe = lambda _: state(True, status, safe_queue=True)
    assert monitor.send("pending").status == DeliveryStatus.ACCEPTED
    assert fake_harness.sent == ["pending"]


def test_failed_or_unknown_probe_defers_without_counting_offline(monitor, fake_harness):
    def broken(_):
        raise OSError("synthetic endpoint failure")

    fake_harness.probe = broken
    assert monitor.check().available is None
    assert monitor.send("pending").status == DeliveryStatus.DEFERRED
    assert monitor.offline_since is None and fake_harness.sent == []


@pytest.mark.parametrize(
    "status,code", [(DeliveryStatus.UNCERTAIN, 5), (DeliveryStatus.UNSUPPORTED, 4)]
)
def test_uncertain_and_unsupported_delivery_exit_without_automatic_retry(
    monitor, fake_harness, status, code
):
    calls = []

    def send(request):
        calls.append(request.message)
        return DeliveryResult(status, "synthetic admission")

    fake_harness.send = send
    with pytest.raises(GitHarnessError) as error:
        monitor.send("one payload")
    assert error.value.exit_code == code and calls == ["one payload"]


def test_race_to_offline_before_transport_does_not_send(monitor, fake_harness):
    responses = iter([state(True), state(False, Activity.OFFLINE)])
    fake_harness.probe = lambda _: next(responses)
    monitor.unavailable_timeout = 0
    with pytest.raises(GitHarnessError) as error:
        monitor.send("pending")
    assert error.value.exit_code == 3 and fake_harness.sent == []


@pytest.mark.parametrize("removed", [True, False])
def test_removed_or_changed_owner_exits_before_admission(monitor, fake_harness, removed):
    target = monitor.spec.target
    if removed:
        target.path.unlink()
    else:
        data = read_registration(target)
        data["agent_id"] = "different-owner"
        atomic_json(target.path, data)
    with pytest.raises(GitHarnessError) as error:
        monitor.send("pending")
    assert error.value.exit_code == 6 and fake_harness.sent == []


def test_owner_change_during_probe_prevents_send(monitor, fake_harness):
    def change(_):
        monitor.spec.target.path.unlink()
        return state(True)

    fake_harness.probe = change
    with pytest.raises(GitHarnessError) as error:
        monitor.send("pending")
    assert error.value.exit_code == 6 and fake_harness.sent == []


def test_missing_or_unsupported_adapter_is_explicit(monitor, fake_harness):
    fake_harness.probe = lambda _: Unsupported(Capability.PROBE, "not implemented")
    with pytest.raises(GitHarnessError) as error:
        monitor.check()
    assert error.value.exit_code == 4
    monitor.adapters = {}
    with pytest.raises(GitHarnessError) as error:
        monitor.check()
    assert error.value.exit_code == 4
