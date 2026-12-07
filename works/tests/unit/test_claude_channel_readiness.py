"""Registration is not a continuing probe-readiness grant."""

import json
import subprocess
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from git_harness.harnesses.base import Activity, ProbeRequest
from git_harness.harnesses.claude import channel
from tests.native.claude import channel_controller as module
from tests.native.claude import failure_projection as projection
from tests.unit.test_claude_full_failure_content import both


def fixture(tmp_path, monkeypatch):
    case = module.Scenario(tmp_path, "unused")
    case.view = SimpleNamespace(status=None, pump=Mock())
    native = SimpleNamespace(harness="claude", session_id=module.SID, owner="original")
    descriptor = {"agent_id": "original-agent"}
    monkeypatch.setattr(module, "read_registration", lambda target: descriptor.copy())
    case.selected = Mock(return_value=native)
    case.report["original_descriptor"] = descriptor.copy()

    def result(available=True, status="idle", code=0, **updates):
        data = dict(
            target=str(case.target.path),
            agent_id="original-agent",
            harness="claude",
            session_id=module.SID,
            available=available,
            status=status,
        )
        data.update(updates)
        return subprocess.CompletedProcess([], code, json.dumps(data), "")

    return case, native, result


def test_actual_channel_probe_can_be_initially_unknown_then_idle(monkeypatch):
    native = SimpleNamespace(endpoints={"url": "controlled"})
    monkeypatch.setattr(channel, "verify", lambda *args: (None, None, None))
    exchange = Mock(side_effect=[None, "idle"])
    monkeypatch.setattr(channel, "exchange", exchange)
    request = ProbeRequest(native, 15)
    assert channel.probe(request) is None
    ready = channel.probe(request)
    assert ready.available is True and ready.status is Activity.IDLE
    assert exchange.call_count == 2


def test_old_first_check_oracle_rejects_legitimate_unknown(tmp_path, monkeypatch):
    case, native, result = fixture(tmp_path, monkeypatch)
    values = [result(None, "unknown", 5), result()]

    def run(*args, **kwargs):
        value = values.pop(0)
        module.os.write(kwargs["stdout"].fileno(), value.stdout.encode())
        return value

    from tests.native.claude import controller

    monkeypatch.setattr(controller, "_with_pty_pump", lambda view, invoke: invoke())
    monkeypatch.setattr(module.subprocess, "run", run)
    # The previous core default expected=0 failed before the second read-only
    # observation. This is a controlled case, not the historical hosted cause.
    with pytest.raises(AssertionError, match="actual Core result"):
        case.core("check", "--json")
    case.wait_ready(native)
    assert not values


def test_registered_unknown_then_busy_then_idle(tmp_path, monkeypatch):
    case, native, result = fixture(tmp_path, monkeypatch)
    case.core = Mock(side_effect=[result(None, "unknown", 5), result(True, "busy"), result()])
    case.wait_ready(native)
    assert case.core.call_count == 3
    assert all(
        call.args == ("check", "--json") and call.kwargs == {"expected": None}
        for call in case.core.call_args_list
    )
    assert case.view.pump.call_count == 3


@pytest.mark.parametrize(
    "available,status,code",
    [
        (False, "offline", 0),
        (True, "idle", 5),
        (None, "unknown", 3),
        (True, "unknown", 0),
        (1, "idle", 0),
        (True, "idle", 1),
    ],
)
def test_invalid_check_combinations_fail_immediately(
    tmp_path, monkeypatch, available, status, code
):
    case, native, result = fixture(tmp_path, monkeypatch)
    case.core = Mock(return_value=result(available, status, code))
    with pytest.raises((AssertionError, ValueError)):
        case.wait_ready(native)
    assert case.core.call_count == 1


@pytest.mark.parametrize("field", ["target", "agent_id", "harness", "session_id"])
def test_changed_public_identity_fails(tmp_path, monkeypatch, field):
    case, native, result = fixture(tmp_path, monkeypatch)
    case.core = Mock(return_value=result(**{field: "changed"}))
    with pytest.raises(AssertionError):
        case.wait_ready(native)
    assert case.core.call_count == 1


@pytest.mark.parametrize("output", ["not json", "[]", "null", "{}"])
def test_malformed_check_fails(tmp_path, monkeypatch, output):
    case, native, _ = fixture(tmp_path, monkeypatch)
    case.core = Mock(return_value=subprocess.CompletedProcess([], 5, output, ""))
    with pytest.raises((AssertionError, ValueError, KeyError)):
        case.wait_ready(native)
    assert case.core.call_count == 1


@pytest.mark.parametrize("when", ["before", "during"])
def test_replacement_owner_never_adopted(tmp_path, monkeypatch, when):
    case, native, result = fixture(tmp_path, monkeypatch)
    changed = SimpleNamespace(harness="claude", session_id=module.SID, owner="replacement")
    case.selected.side_effect = [changed] if when == "before" else [native, changed]
    case.core = Mock(return_value=result())
    with pytest.raises(AssertionError):
        case.wait_ready(native)
    assert case.core.call_count == (0 if when == "before" else 1)


def test_native_exit_during_check_cannot_pass_ready(tmp_path, monkeypatch):
    case, native, result = fixture(tmp_path, monkeypatch)

    def check(*args, **kwargs):
        case.view.status = 0
        return result()

    case.core = Mock(side_effect=check)
    with pytest.raises(RuntimeError, match="TUI ended"):
        case.wait_ready(native)


def test_stderr_error_with_idle_json_is_not_retried(tmp_path, monkeypatch):
    case, native, result = fixture(tmp_path, monkeypatch)
    value = result()
    value.stderr = "uncertain_snapshot: controlled error"
    case.core = Mock(return_value=value)
    with pytest.raises(AssertionError):
        case.wait_ready(native)
    assert case.core.call_count == 1


def test_changed_descriptor_is_not_retried(tmp_path, monkeypatch):
    case, native, result = fixture(tmp_path, monkeypatch)
    monkeypatch.setattr(module, "read_registration", lambda target: {"agent_id": "replacement"})
    case.core = Mock(return_value=result())
    with pytest.raises(AssertionError):
        case.wait_ready(native)
    case.core.assert_not_called()


def test_core_last_actual_check_and_error_survive_both_closed_reports(tmp_path, monkeypatch):
    case, _, result = fixture(tmp_path, monkeypatch)
    monkeypatch.setattr(projection.sys, "platform", "darwin")
    calls = [
        result(None, "unknown", 5),
        result(),
        subprocess.CompletedProcess([], 5, "", "uncertain_snapshot: PRIVATE"),
    ]

    def run(*args, **kwargs):
        value = calls.pop(0)
        kwargs["stdout"].write(value.stdout.encode())
        kwargs["stderr"].write(value.stderr.encode())
        kwargs["stdout"].flush()
        kwargs["stderr"].flush()
        return value

    monkeypatch.setattr(module.subprocess, "run", run)
    from tests.native.claude import controller

    monkeypatch.setattr(controller, "_with_pty_pump", lambda view, invoke: invoke())
    for expected_status, expected_available in [("unknown", "unknown"), ("idle", "true")]:
        case.core("check", "--json", expected=None)
        assert len(case.report["cli"]) == 1
        for observed in both(
            monkeypatch, tmp_path, json.loads((tmp_path / "controller.json").read_text())
        ):
            assert observed["cli_actual_exit"] == (5 if expected_status == "unknown" else 0)
            assert observed["cli_check_status"] == expected_status
            assert observed["cli_check_available"] == expected_available
    with pytest.raises(AssertionError):
        case.core("check", "--json")
    for observed in both(monkeypatch, tmp_path, case.report):
        assert observed["cli_actual_exit"] == 5
        assert observed["cli_error_code"] == "uncertain_snapshot"
        assert (
            observed.get("cli_check_status") is None and observed.get("cli_check_available") is None
        )
    assert len(case.report["cli"]) == 1


@pytest.mark.parametrize("available,status", [("PRIVATE", "PRIVATE"), (1, []), ({}, {})])
def test_bad_check_enums_never_project(tmp_path, monkeypatch, available, status):
    monkeypatch.setattr(projection.sys, "platform", "darwin")
    state = {}
    projection.observe_cli(
        state,
        [module.sys.executable, "-I", "-B", "-m", "git_harness", "check"],
        None,
        5,
        target="PRIVATE",
        result=subprocess.CompletedProcess(
            [], 5, json.dumps({"available": available, "status": status}), "PRIVATE"
        ),
    )
    for observed in both(monkeypatch, tmp_path, state):
        assert (
            observed.get("cli_check_status") is None and observed.get("cli_check_available") is None
        )
