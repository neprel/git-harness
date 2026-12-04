"""Same phase deadline, original fully verified BUSY and unchanged one-send boundary."""

from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from git_harness.harnesses.base import Activity, ProbeRequest, ProbeResult
from git_harness.harnesses.claude import channel, managed, metadata
from tests.native.claude import controller as module


def fixture(tmp_path, monkeypatch, until=20, controller_end=100):
    clock = [0.0]
    monkeypatch.setattr(
        module,
        "time",
        SimpleNamespace(
            monotonic=lambda: clock[0],
            sleep=lambda seconds: clock.__setitem__(0, clock[0] + seconds),
        ),
    )
    case = module.Scenario.__new__(module.Scenario)
    case.output = tmp_path
    case.deadline = controller_end
    native = SimpleNamespace(session_id="controlled", owner=SimpleNamespace(runtime_id="owned"))
    return case, native, clock, until


def test_actual_probe_unknown_then_fully_verified_busy_with_same_original_phase_end(
    tmp_path, monkeypatch
):
    case, native, clock, until = fixture(tmp_path, monkeypatch)
    monkeypatch.setattr(managed.supervisor, "supported_platform", lambda: True)
    monkeypatch.setattr(channel, "probe", lambda request: None)
    monkeypatch.setattr(
        managed,
        "scope",
        lambda value: {"child": SimpleNamespace(pid=123), "boot": "fixture", "home": tmp_path},
    )
    monkeypatch.setattr(managed, "local_boot", lambda: "fixture")
    monkeypatch.setattr(managed, "process_alive", lambda value: True)
    monkeypatch.setattr(managed, "_owned", lambda *args: None)
    monkeypatch.setattr(
        metadata,
        "observe",
        Mock(
            side_effect=[
                metadata.MetadataUnknown("controlled transition, not hosted cause"),
                SimpleNamespace(status="busy"),
            ]
        ),
    )
    native.launch_directory = tmp_path
    requests, results = [], []

    def view(*, timeout):
        request = ProbeRequest(native, timeout)
        requests.append(request)
        result = managed.probe(request)
        results.append(result)
        clock[0] += 1
        return native, result

    case.view = view
    assert case.wait_busy(until, native) == (native, results[-1])
    assert results[0].available is None and results[0].status is Activity.UNKNOWN
    assert results[1].available is True and results[1].status is Activity.BUSY
    assert all(request.session is native and request.timeout == 15 for request in requests)
    assert len(requests) == 2 and clock[0] == 2.05 and case.deadline == 100 and until == 20
    assert module.TIMING["provider_hold"] == 63  # Includes existing20s phase, not another20.


@pytest.mark.parametrize(
    "available,status,safe",
    [
        (None, Activity.UNKNOWN, False),
        (False, Activity.OFFLINE, False),
        (True, Activity.IDLE, True),
        (True, Activity.BUSY, True),
        (None, Activity.BUSY, False),
    ],
)
def test_nonverified_busy_never_passes_and_no_probe_after_same_deadline(
    tmp_path, monkeypatch, available, status, safe
):
    case, native, clock, until = fixture(tmp_path, monkeypatch, until=2)
    calls = []

    def view(*, timeout):
        calls.append(timeout)
        assert timeout <= until - clock[0]
        clock[0] += 0.5
        return native, ProbeResult(available, status, "controlled", safe_terminal=safe)

    case.view = view
    with pytest.raises(TimeoutError):
        case.wait_busy(until, native)
    assert clock[0] <= until + 0.5 and len(calls) == 4 and case.deadline == 100


@pytest.mark.parametrize("late,controller_end", [(True, 100), (False, 0)])
def test_late_busy_or_expired_controller_never_passes(tmp_path, monkeypatch, late, controller_end):
    case, native, clock, until = fixture(tmp_path, monkeypatch, controller_end=controller_end)
    calls = []

    def view(*, timeout):
        calls.append(timeout)
        clock[0] = until + 1
        return native, ProbeResult(True, Activity.BUSY, "late")

    case.view = view
    with pytest.raises(TimeoutError):
        case.wait_busy(until, native)
    assert len(calls) == (1 if late else 0)


@pytest.mark.parametrize("field", ["owner", "session_id"])
def test_busy_wait_cannot_adopt_a_different_session_or_owner(tmp_path, monkeypatch, field):
    case, native, clock, until = fixture(tmp_path, monkeypatch)
    other = SimpleNamespace(**vars(native))
    setattr(other, field, "different")
    case.view = Mock(return_value=(other, ProbeResult(True, Activity.BUSY, "other")))
    with pytest.raises(AssertionError):
        case.wait_busy(until, native)
    case.view.assert_called_once()


def test_original_view_error_is_not_swallowed_or_retried(tmp_path, monkeypatch):
    case, native, clock, until = fixture(tmp_path, monkeypatch)
    error = RuntimeError("original observation error")
    case.view = Mock(side_effect=error)
    with pytest.raises(RuntimeError) as caught:
        case.wait_busy(until, native)
    assert caught.value is error
    case.view.assert_called_once()


@pytest.mark.parametrize(
    "negative,timeout,expected",
    [
        (False, None, 15),
        (True, None, 5),
        (False, 0.25, 0.25),
        (True, 10, 5),
        (False, 100, 15),
    ],
)
def test_actual_view_retains_default_negative_budgets_and_clamps_only_supplied_bound(
    tmp_path, monkeypatch, negative, timeout, expected
):
    import json

    from git_harness.processes import ProcessIdentity
    from git_harness.session import RuntimeOwner, Target

    target = Target(tmp_path / "agent.json", tmp_path)
    target.path.write_text("{}")
    target.runtime_directory.mkdir(exist_ok=True)
    (target.runtime_directory / "owners.json").write_text("{}")
    owner = RuntimeOwner(
        "controlled",
        ProcessIdentity(11, 101.0),
        "claude-owned-v1:" + json.dumps({"helper": {"pid": 12, "created_at": 102.0}}),
    )
    native = SimpleNamespace(
        owner=owner,
        session_id="controlled",
        endpoints={"tmux_socket": "controlled", "tmux_pane_id": "%0"},
    )
    case = module.Scenario.__new__(module.Scenario)
    case.target, case.socket, case.pane = target, "controlled", 10
    case.known = {10: 100.0, 12: 102.0}
    case.output, case.phase, case.state = tmp_path, "controlled", {"views": []}
    case.started = module.time.monotonic()
    case.track = Mock()
    requests = []

    def probe(request):
        requests.append(request)
        return ProbeResult(True, Activity.IDLE, "controlled", safe_terminal=True)

    case.adapter = SimpleNamespace(probe=probe)
    monkeypatch.setattr(module, "read_registration", lambda value: {})
    monkeypatch.setattr(module, "registered_owner", lambda *args: (owner, True))
    monkeypatch.setattr(module, "native_session", lambda *args: native)
    monkeypatch.setattr(module, "process_descends", lambda *args: True)
    assert case.view(negative=negative, timeout=timeout)[0] is native
    assert len(requests) == 1 and requests[0].session is native and requests[0].timeout == expected


def test_busy_proof_clamps_to_shorter_controller_without_reset(tmp_path, monkeypatch):
    case, native, clock, until = fixture(tmp_path, monkeypatch, controller_end=0.6)
    calls = []

    def view(*, timeout):
        calls.append(timeout)
        clock[0] += 0.1
        return native, ProbeResult(
            True if len(calls) == 2 else None,
            Activity.BUSY if len(calls) == 2 else Activity.UNKNOWN,
            "controlled",
        )

    case.view = view
    assert case.wait_busy(until, native)[0] is native
    assert calls == pytest.approx([0.6, 0.45]) and clock[0] == pytest.approx(0.25)
    assert case.deadline == 0.6 and until == 20


def test_expired_phase_does_not_query_or_accept_even_ready_busy(tmp_path, monkeypatch):
    case, native, clock, until = fixture(tmp_path, monkeypatch, until=0)
    case.view = Mock(return_value=(native, ProbeResult(True, Activity.BUSY, "ready")))
    with pytest.raises(TimeoutError):
        case.wait_busy(until, native)
    case.view.assert_not_called()
