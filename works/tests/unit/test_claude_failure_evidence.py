"""Existing failure data only: no Native child, extra frame read or input."""

import ast
import inspect
import json
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest

from tests.native.claude import channel_controller, import_capsule, import_controller
from tests.support.native_isolation import record_failure

pytestmark = pytest.mark.unit


def child_result_block(output, returncode, report):
    """Execute the actual capsule's read/attach/nonzero assertion without setup or Native."""
    tree = ast.parse(inspect.getsource(import_capsule.exercise))
    candidates = []
    for node in ast.walk(tree):
        body = getattr(node, "body", [])
        if not isinstance(body, list):
            continue
        for index, statement in enumerate(body):
            if (
                isinstance(statement, ast.Assign)
                and isinstance(statement.value, ast.Call)
                and isinstance(statement.value.func, ast.Name)
                and statement.value.func.id == "controller_report"
            ):
                candidates.append(body[index : index + 3])
    assert len(candidates) == 1
    assert isinstance(candidates[0][-1], ast.Assert)
    scope = {
        "output": output,
        "result": subprocess.CompletedProcess(["ordinary"], returncode),
        "report": report,
        "controller_report": import_capsule.controller_report,
    }
    exec(
        compile(ast.Module(body=candidates[0], type_ignores=[]), import_capsule.__file__, "exec"),
        scope,
    )


@pytest.mark.parametrize("body", [None, "{", "[]", "null", "valid", "claims_pass"])
def test_nonzero_child_exit_remains_primary_with_optional_report(tmp_path, body):
    state = {
        "result": "failed",
        "error_type": "RuntimeError",
        "error_file": "controller.py",
        "error_line": 165,
        "private_frame": "PRIVATE_NATIVE_FRAME",
    }
    if body == "claims_pass":
        state["result"] = "passed"
    if body is not None:
        raw = json.dumps(state) if body in {"valid", "claims_pass"} else body
        (tmp_path / "owned-controller.json").write_text(raw)
    report = {"result": "failed", "audited_exit": 1}
    with pytest.raises(AssertionError):
        child_result_block(tmp_path, 1, report)
    assert ("controller" in report) is (body in {"valid", "claims_pass"})
    if body == "valid":
        output = tmp_path / "private"
        output.mkdir()
        facts = record_failure(output, "claude-imported", report)
        assert facts["case"] == "claude-imported" and facts["error_type"] == "RuntimeError"
        assert facts["error_file"] == "controller.py" and facts["error_line"] == 165
        assert "PRIVATE_NATIVE_FRAME" not in json.dumps(facts)


@pytest.mark.parametrize("body", [None, "{", "[]", "null"])
def test_zero_exit_still_requires_valid_controller_evidence(tmp_path, body):
    if body is not None:
        (tmp_path / "owned-controller.json").write_text(body)
    with pytest.raises((OSError, ValueError)):
        child_result_block(tmp_path, 0, {})


@pytest.mark.parametrize("returncode", [0, 1])
def test_report_read_error_cannot_mask_nonzero_exit(returncode):
    failure = OSError("private synthetic file error")

    class Unreadable:
        def read_text(self):
            raise failure

    if returncode:
        assert import_capsule.controller_report(Unreadable(), returncode) is None
    else:
        with pytest.raises(OSError) as caught:
            import_capsule.controller_report(Unreadable(), returncode)
        assert caught.value is failure


def test_import_main_captures_existing_exception_location_only(monkeypatch, capsys):
    instances = []

    class Scenario:
        def __init__(self):
            self.state = {}
            instances.append(self)

        def run(self):
            raise RuntimeError("PRIVATE_NATIVE_DETAIL")

        def cleanup(self):
            self.cleaned = True

    monkeypatch.setattr(import_controller, "ImportedScenario", Scenario)
    assert import_controller.main() == 1
    state = json.loads(capsys.readouterr().out)
    assert state["result"] == "failed" and state["error_type"] == "RuntimeError"
    assert state["error_file"] == Path(__file__).name and state["error_line"] > 0
    assert instances[0].cleaned


def test_onboarding_diagnostics_are_closed_predicates_not_consent_receipts(tmp_path):
    frame = "WARNING: Loading development channels\n? for shortcuts\nPRIVATE_NATIVE_DETAIL"
    facts = channel_controller.onboarding_observation(frame, {"dev", "mcp", "PRIVATE_VALUE"})
    assert facts["onboard_dev_warning_visible"] and facts["onboard_shortcuts_visible"]
    assert facts["controller_dev_step_done"] and facts["controller_mcp_step_done"]
    assert not facts["controller_trust_step_done"]
    assert len(facts) == 13 and all(type(value) is bool for value in facts.values())
    output = tmp_path / "private"
    output.mkdir()
    result = record_failure(
        output,
        "claude-channels",
        {
            "result": "failed",
            "controller": {"error_type": "TimeoutError", "failure_observation": facts},
        },
    )
    assert result["observation"] == facts
    assert "PRIVATE" not in json.dumps(result)
    assert all("receipt" not in key and "consent" not in key for key in facts)


def test_unknown_frame_has_no_inferred_menu_or_completed_controller_step():
    result = channel_controller.onboarding_observation("PRIVATE_UNKNOWN_FRAME", set())
    assert len(result) == 13 and not any(result.values())


@pytest.mark.parametrize("header", ["Trust this folder?", "Accessing workspace:"])
@pytest.mark.parametrize("platform", ["linux", "darwin"])
def test_both_native_trust_headers_are_closed_visibility_without_consent(
    monkeypatch, header, platform
):
    from tests.native.claude import failure_projection

    monkeypatch.setattr(failure_projection, "sys", SimpleNamespace(platform=platform))

    text = header + "\nPRIVATE_WORKSPACE\n❯ No, exit\nYes, I trust this folder"
    channels = channel_controller.onboarding_observation(text, set())
    assert channels["onboard_trust_visible"] and not channels["controller_trust_step_done"]
    projected = failure_projection.frame_facts(text)
    if platform == "darwin":
        assert projected["frame_trust_visible"] is True
    else:
        assert projected == {}
    assert "PRIVATE" not in json.dumps(channels) + json.dumps(projected)
