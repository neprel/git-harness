"""Only Pi cycle probes use the existing callback-once/main-pump helper."""

import threading
import time
from types import SimpleNamespace

import pytest

from git_harness.harnesses.base import Activity, ProbeResult
from tests.native import cycle_controller as module


def fixture_case(tmp_path, release, pump_error=None):
    main = threading.current_thread()
    pumps = []

    def pump():
        assert threading.current_thread() is main
        pumps.append(True)
        release.set()
        if pump_error is not None:
            raise pump_error

    case = module.Cycle.__new__(module.Cycle)
    case.view = SimpleNamespace(master=10, status=None, pump=pump)
    case.target = SimpleNamespace(path=tmp_path / "selected.json")
    case.report = {}
    case.timing = {"default": 15}
    case.deadline = time.monotonic() + 60
    return case, pumps


@pytest.mark.parametrize(
    "available,status,expected",
    [
        (True, Activity.IDLE, True),
        (True, Activity.BUSY, False),
        (None, Activity.UNKNOWN, False),
        (False, Activity.OFFLINE, False),
    ],
)
def test_pi_probe_pumps_main_thread_once_callback_original_request_and_joins(
    monkeypatch, tmp_path, available, status, expected
):
    release = threading.Event()
    case, pumps = fixture_case(tmp_path, release)
    native = SimpleNamespace(harness="pi")
    workers, requests = [], []
    result = ProbeResult(available, status, "controlled")

    def probe(request):
        workers.append(threading.current_thread())
        requests.append(request)
        assert release.wait(2)
        return result

    monkeypatch.setitem(module.HARNESSES, "pi", SimpleNamespace(probe=probe))
    deadline = case.deadline
    assert case.receiving_idle(native) is expected
    assert len(requests) == 1 and requests[0].session is native
    assert requests[0].timeout == 15 and requests[0].registration_path == case.target.path
    assert pumps and workers[0] is not threading.current_thread() and not workers[0].is_alive()
    assert case.deadline == deadline
    assert case.report["last_probe"] == {
        "harness": "pi",
        "available": available,
        "activity": status.value,
    }


@pytest.mark.parametrize("callback_fails,pump_fails", [(True, False), (False, True), (True, True)])
def test_same_callback_error_precedes_pump_error_and_worker_is_joined(
    monkeypatch, tmp_path, callback_fails, pump_fails
):
    callback_error, pump_error = ValueError("callback"), RuntimeError("pump")
    release = threading.Event()
    case, _ = fixture_case(tmp_path, release, pump_error if pump_fails else None)
    workers = []

    def probe(request):
        workers.append(threading.current_thread())
        assert release.wait(2)
        if callback_fails:
            raise callback_error
        return ProbeResult(True, Activity.IDLE, "controlled")

    monkeypatch.setitem(module.HARNESSES, "pi", SimpleNamespace(probe=probe))
    expected = callback_error if callback_fails else pump_error
    with pytest.raises(type(expected)) as error:
        case.receiving_idle(SimpleNamespace(harness="pi"))
    assert error.value is expected
    assert len(workers) == 1 and not workers[0].is_alive()


@pytest.mark.parametrize("harness", ["codex", "opencode", "antigravity"])
def test_other_harness_probe_stays_synchronous(monkeypatch, tmp_path, harness):
    case, pumps = fixture_case(tmp_path, threading.Event())
    workers = []

    def probe(request):
        workers.append(threading.current_thread())
        return ProbeResult(True, Activity.IDLE, "controlled")

    monkeypatch.setitem(module.HARNESSES, harness, SimpleNamespace(probe=probe))
    assert case.receiving_idle(SimpleNamespace(harness=harness))
    assert workers == [threading.current_thread()] and not pumps


def test_probe_keeps_global_remaining_budget_without_reset(monkeypatch, tmp_path):
    release = threading.Event()
    case, _ = fixture_case(tmp_path, release)
    case.deadline = time.monotonic() + 0.5
    deadline, requests = case.deadline, []

    def probe(request):
        requests.append(request)
        assert release.wait(2)
        return ProbeResult(True, Activity.IDLE, "controlled")

    monkeypatch.setitem(module.HARNESSES, "pi", SimpleNamespace(probe=probe))
    assert case.receiving_idle(SimpleNamespace(harness="pi"))
    assert len(requests) == 1 and 0 < requests[0].timeout <= 0.5 and case.deadline == deadline


def test_expired_budget_invokes_no_probe_or_pump(monkeypatch, tmp_path):
    case, pumps = fixture_case(tmp_path, threading.Event())
    case.deadline = time.monotonic() - 1
    monkeypatch.setitem(
        module.HARNESSES, "pi", SimpleNamespace(probe=lambda request: pytest.fail("probe"))
    )
    with pytest.raises(TimeoutError):
        case.receiving_idle(SimpleNamespace(harness="pi"))
    assert not pumps
