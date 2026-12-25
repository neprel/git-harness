"""Existing error/CLI/frame facts only; no Native, new input or authority."""

import json
import os
import subprocess
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from tests.native.claude import controller, import_controller
from tests.native.claude import failure_projection as projection
from tests.support.native_isolation import record_failure
from tests.unit.test_claude_channel_native_proof import managed_dialog
from tests.unit.test_claude_failure_stdout import emit, fact


@pytest.mark.parametrize("kind", [controller.Scenario, import_controller.ImportedScenario])
@pytest.mark.parametrize(
    "command,expected,actual,operation",
    [
        ("message", 0, 3, 4),
        ("sync", 0, 5, 5),
        ("check", 3, 0, 3),
        ("message", 0, -15, 4),
    ],
)
def test_actual_completed_cli_mismatch_records_existing_result_without_buffers_or_changed_error(
    monkeypatch, tmp_path, kind, command, expected, actual, operation
):
    monkeypatch.setattr(projection.sys, "platform", "darwin")
    case = kind.__new__(kind)
    case.state, case.started, case.deadline = {"cli": []}, 0, 380
    case.output, case.target = tmp_path, SimpleNamespace(path=tmp_path / "target")
    case.remaining = lambda maximum: maximum

    def run(argv, **kwargs):
        if "stdout" in kwargs:
            os.write(kwargs["stdout"].fileno(), b"PRIVATE_STDOUT")
            os.write(kwargs["stderr"].fileno(), b"PRIVATE_STDERR")
        return subprocess.CompletedProcess(argv, actual, "PRIVATE_STDOUT", "PRIVATE_STDERR")

    monkeypatch.setattr(controller.subprocess, "run", run)
    with pytest.raises(RuntimeError, match="actual common CLI result differs"):
        case.cli(command, "PRIVATE_MESSAGE", expected=expected)
    assert case.state["cli"][0]["exit"] == actual
    assert case.state["failure_observation"] == dict(
        cli_command_kind=2,
        cli_operation=operation,
        cli_expected_exit=expected,
        cli_actual_exit=actual,
    )
    public = record_failure(tmp_path / "case", "claude-ordinary", {"controller": case.state})
    assert "PRIVATE" not in json.dumps(public) and str(tmp_path) not in json.dumps(public)


def test_optional_cli_projection_failure_cannot_replace_existing_result_mismatch(
    monkeypatch, tmp_path
):
    case = SimpleNamespace(
        state={"cli": []},
        target=SimpleNamespace(path=tmp_path / "target"),
        remaining=lambda value: value,
    )
    monkeypatch.setattr(
        controller.subprocess, "run", lambda *a, **k: subprocess.CompletedProcess(a, 5, "", "")
    )
    monkeypatch.setattr(controller, "observe_cli", Mock(side_effect=OSError("PRIVATE")))
    with pytest.raises(RuntimeError, match="actual common CLI result differs"):
        controller.Scenario.cli(case, "check")
    assert case.state["cli"][0]["exit"] == 5


@pytest.mark.parametrize(
    "variant,counts",
    [
        ("missing", (0, 1, 1)),
        ("duplicate", (2, 1, 1)),
        ("prefix", (0, 1, 1)),
        ("unselected", (1, 1, 1)),
        ("foreign", (1, 1, 1)),
        ("wrong_selected", (1, 1, 1)),
    ],
)
def test_actual_consent_failure_records_exact_original_frame_counts_without_input_relaxation(
    monkeypatch, variant, counts
):
    monkeypatch.setattr(projection.sys, "platform", "darwin")
    frame = managed_dialog()
    if variant == "missing":
        frame = frame.replace("Use this MCP server", "PRIVATE_NEW_OPTION")
    if variant == "duplicate":
        frame += "\nUse this MCP server"
    if variant == "prefix":
        frame = frame.replace("Use this MCP server", "1. Use this MCP server")
    if variant == "unselected":
        frame = frame.replace("❯ ", "")
    if variant == "foreign":
        frame = managed_dialog(server="PRIVATE_OTHER")
    if variant == "wrong_selected":
        frame = managed_dialog(0)
    state, actions = {}, []
    with pytest.raises(RuntimeError):
        controller.decline_managed_mcp(frame, state, lambda *args: actions.append(args))
    expected = dict(
        zip(
            ("mcp_option_one_count", "mcp_option_two_count", "mcp_option_three_count"),
            counts,
            strict=True,
        )
    )
    assert (
        actions == [] and {key: state["failure_observation"][key] for key in expected} == expected
    )
    assert "PRIVATE" not in json.dumps(state)


def test_optional_counts_fault_does_not_change_valid_selection_or_existing_refusal(monkeypatch):
    monkeypatch.setattr(controller, "observe", Mock(side_effect=OSError("PRIVATE")))
    state, actions = {}, []
    controller.decline_managed_mcp(managed_dialog(), state, lambda *args: actions.append(args))
    assert actions == [("decline-optional-managed-mcp-server", "Enter")]
    with pytest.raises(RuntimeError, match="unexpected MCP consent options"):
        controller.managed_mcp_selection(
            managed_dialog().replace("Use this MCP server", "PRIVATE"), {}
        )


@pytest.mark.parametrize(
    "key,value",
    [
        ("cli_expected_exit", 0),
        ("cli_actual_exit", -15),
        ("cli_actual_exit", 255),
        ("mcp_option_one_count", 0),
        ("mcp_option_two_count", 40),
        ("channel_failure_code", 4),
        ("channel_failure_file", 12),
        ("channel_failure_line", 1000000),
    ],
)
def test_new_closed_values_transport_zero_negative_and_bounded_counts(monkeypatch, key, value):
    row = fact()
    row["observation"][key] = value
    output = json.loads(emit(monkeypatch, [row]))["native_failure_facts"][0]["observation"]
    assert output[key] == value


@pytest.mark.parametrize(
    "key,value",
    [
        ("cli_expected_exit", -256),
        ("cli_actual_exit", 256),
        ("cli_actual_exit", True),
        ("mcp_option_one_count", -1),
        ("mcp_option_two_count", 41),
        ("channel_failure_code", 5),
        ("channel_failure_file", 13),
        ("channel_failure_line", 0),
    ],
)
def test_invalid_new_fields_cannot_escape_stdout_allowlist(monkeypatch, key, value):
    row = fact()
    row["observation"][key] = value
    output = json.loads(emit(monkeypatch, [row]))["native_failure_facts"][0]["observation"]
    assert key not in output
