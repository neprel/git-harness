"""Observe actual CLI errors without changing the failed stop or exposing text."""

import json
import subprocess
from unittest.mock import Mock

import pytest

from tests.native.antigravity import controller
from tests.support.native_isolation import record_failure


@pytest.mark.parametrize("code,expected", [("lock_timeout", 1), ("uncertain_worker", 2)])
def test_actual_stop_boundary_distinguishes_equal_exit_five_and_retains_closed_fact(
    tmp_path, monkeypatch, code, expected
):
    result = subprocess.CompletedProcess([], 5, "PRIVATE_STDOUT", code + ": PRIVATE_DETAIL\n")
    run = Mock(return_value=result)
    monkeypatch.setattr(controller.subprocess, "run", run)
    clock = iter([10.0, 10.25])
    monkeypatch.setattr(controller.time, "monotonic", lambda: next(clock))
    arguments = ["stop", "--timer", "PRIVATE_ID", "--timeout", "3s"]
    with pytest.raises(AssertionError, match="public command failed: stop") as caught:
        controller.call(tmp_path, {}, arguments)
    observation = caught.value.observation
    assert observation == {
        "failed_command": "stop",
        "command_returncode": 5,
        "command_elapsed_ms": 250,
        "command_timeout": False,
        "command_status": 0,
        "command_reason": 0,
        "command_error_code": expected,
    }
    run.assert_called_once()
    assert run.call_args.args[0][-len(arguments) :] == arguments
    saved = record_failure(
        tmp_path / "case",
        "antigravity-delivery",
        {"controller": {"error_type": "AssertionError", "failure_observation": observation}},
    )
    assert saved["observation"]["command_error_code"] == expected
    assert json.loads((tmp_path / "native-failure.json").read_text()) == saved
    assert "PRIVATE" not in json.dumps(saved)
    assert result.stdout == "PRIVATE_STDOUT" and result.stderr == code + ": PRIVATE_DETAIL\n"


@pytest.mark.parametrize(
    "stderr",
    [
        "",
        "PRIVATE",
        "PRIVATE_CODE: PRIVATE_DETAIL",
        "lock_timeout:",
        "lock_timeout: ",
        "lock_timeout: \t",
        "lock_timeout PRIVATE_DETAIL",
        "PRIVATE lock_timeout: PRIVATE_DETAIL",
        "lock_timeout: PRIVATE\nuncertain_worker: PRIVATE\n",
        "lock_timeout: PRIVATE\nPRIVATE",
        "lock_timeout: " + "PRIVATE" * 11000,
    ],
)
def test_unknown_or_malformed_errors_remain_unknown_and_private(tmp_path, monkeypatch, stderr):
    result = subprocess.CompletedProcess([], 5, "uncertain_worker: PRIVATE_STDOUT", stderr)
    run = Mock(return_value=result)
    monkeypatch.setattr(controller.subprocess, "run", run)
    with pytest.raises(AssertionError, match="public command failed: stop") as caught:
        controller.call(tmp_path, {}, ["stop", "--timer", "PRIVATE_ID"])
    assert caught.value.observation["command_error_code"] == 0
    assert caught.value.observation["command_returncode"] == 5
    assert "PRIVATE" not in json.dumps(caught.value.observation)
    run.assert_called_once()


def test_known_prefix_with_wrong_exit_is_not_a_verified_category(tmp_path, monkeypatch):
    monkeypatch.setattr(
        controller.subprocess,
        "run",
        Mock(return_value=subprocess.CompletedProcess([], 1, "PRIVATE", "lock_timeout: PRIVATE")),
    )
    with pytest.raises(AssertionError) as caught:
        controller.call(tmp_path, {}, ["stop"])
    assert caught.value.observation["command_returncode"] == 1
    assert caught.value.observation["command_error_code"] == 0


def test_success_result_is_unchanged_without_failure_collection(tmp_path, monkeypatch):
    result = subprocess.CompletedProcess([], 0, "PRIVATE_STDOUT", "lock_timeout: PRIVATE_DETAIL")
    run = Mock(return_value=result)
    monkeypatch.setattr(controller.subprocess, "run", run)
    assert controller.call(tmp_path, {}, ["stop"]) is result
    run.assert_called_once()
