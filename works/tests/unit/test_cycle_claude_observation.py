"""Optional facts preserve the actual guard and the existing single capture."""

import ast
import hashlib
import json
import re
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from tests.native import cycle_controller as module
from tests.native.cycle_observation import closed_cycle_details, empty_input_facts
from tests.native.test_cross_harness_cycle import record_cycle_failure
from tests.support.native_isolation import FAILURE_REPORT_LIMIT, record_failure


def composer():
    rows = [" " * 120 for _ in range(40)]
    rows[36], rows[37], rows[38] = "─" * 120, "❯\u00a0" + " " * 118, "─" * 120
    return "\n".join(rows)


def case(tmp_path, frame, cursor=(2, 37)):
    result = module.Cycle.__new__(module.Cycle)
    result.report = {}
    result.cwd = tmp_path
    result.env = {"HOME": str(tmp_path / "home"), "TEST_API_KEY": "synthetic-secret"}
    result.responses = set()
    result.view = SimpleNamespace(
        pump=Mock(),
        screen=Mock(return_value=frame),
        output=b"",
        write=Mock(),
        renderer=SimpleNamespace(cursor=Mock(return_value=cursor)),
    )
    return result


@pytest.mark.parametrize(
    "failure",
    [
        None,
        "rows_40",
        "cursor_inside",
        "cursor_x_two",
        "prompt_empty",
        "prompt_prefix",
        "upper_border",
        "lower_border",
    ],
)
def test_original_predicate_and_single_cursor_report_actual_failed_flags(tmp_path, failure):
    rows, cursor = composer().splitlines(), (2, 37)
    if failure == "rows_40":
        rows.append("extra")
    elif failure == "cursor_inside":
        cursor = (2, 0)
    elif failure == "cursor_x_two":
        cursor = (3, 37)
    elif failure == "prompt_empty":
        rows[37] += "pending text"
    elif failure == "prompt_prefix":
        rows[37] = "❯ "
    elif failure == "upper_border":
        rows[36] = "x"
    elif failure == "lower_border":
        rows[38] = "x"
    frame = "\n".join(rows)
    cycle = case(tmp_path, frame, cursor)
    assert cycle.claude_empty_input(frame) is (failure is None)
    cycle.view.renderer.cursor.assert_called_once_with()
    facts = cycle.report["claude_empty_input"]
    assert facts["exact_match"] is (failure is None)
    assert facts["frame_sha256"] == hashlib.sha256(frame.encode()).hexdigest()
    if failure:
        assert facts[failure] is False
    cycle.view.screen.assert_not_called()
    cycle.view.write.assert_not_called()


def test_empty_shortcircuit_has_no_cursor_or_capture_and_diagnostics_optional(
    tmp_path, monkeypatch
):
    cycle = case(tmp_path, "")
    assert cycle.claude_empty_input("") is False
    facts = cycle.report["claude_empty_input"]
    assert facts["cursor_x"] is facts["cursor_y"] is facts["rows_40"] is None
    assert facts["frame_nonempty"] is False
    cycle.view.renderer.cursor.assert_not_called()
    cycle.view.screen.assert_not_called()
    monkeypatch.setattr(module, "empty_input_facts", Mock(side_effect=ValueError("optional")))
    assert cycle.claude_empty_input(composer()) is True
    error = RuntimeError("original cursor")
    cycle.view.renderer.cursor.side_effect = error
    with pytest.raises(RuntimeError) as caught:
        cycle.claude_empty_input(composer())
    assert caught.value is error


@pytest.mark.parametrize("name", ["claude", "antigravity"])
def test_existing_capture_retains_unknown_content_spacing_and_masks_fixture_labels(tmp_path, name):
    raw = "\n".join(
        [
            "unknown modal   unrecognized content",
            "",
            str(tmp_path),
            str(tmp_path / "home"),
            "synthetic-secret 01234567-1234-1234-1234-0123456789ab PID: 12345",
            "end",
            "press ctrl+d again to ex",
        ]
    )
    cycle = case(tmp_path, raw)
    assert cycle.frame(name, [], {}) == raw
    cycle.view.screen.assert_called_once_with()
    cycle.view.pump.assert_called_once_with()
    cycle.view.write.assert_not_called()
    cycle.view.renderer.cursor.assert_not_called()
    rows = cycle.report["last_frame"]["rows"]
    assert rows[:2] == ["unknown modal   unrecognized content", ""]
    assert rows[-1] == "press ctrl+d again to ex"
    # The project path is a prefix of HOME; either fixture placeholder masks it.
    assert rows[2] == "[fixture project]"
    assert "synthetic-secret" not in str(rows) and "01234567" not in str(rows)
    assert "12345" not in str(rows) and str(tmp_path) not in str(rows)
    assert "[fixture credential]" in rows[4] and "[fixture session]" in rows[4]
    assert cycle.report["last_frame"]["sha256"] == hashlib.sha256(raw.encode()).hexdigest()


def state():
    return {
        "last_frame": {
            "harness": "claude",
            "sha256": "a" * 64,
            "rows": composer().splitlines(),
            "consent_actions": [],
            "known_labels": [],
        },
        "claude_empty_input": empty_input_facts(composer(), (2, 37)),
        "last_current_error": "RegistrationError",
        "last_current_code": "unavailable",
        "last_probe": {"harness": "codex", "available": True, "activity": "idle"},
        "private_transcript": "do not export",
        "phases": [{"stage": "registered"}],
        "main": [0],
        "aux": [0],
    }


def test_artifact_pipeline_keeps_same_capture_facts_and_cached_not_atomic_state(tmp_path):
    report = {"result": "failed", "controller_exit": 1}
    private = state()
    record_cycle_failure(tmp_path / "result.json", report, private)
    facts = json.loads((tmp_path / "native-failure.json").read_text())
    assert facts == report["failure_facts"]
    details = facts["cycle_details"]
    assert details["cached_state"] is True
    assert details["last_probe"]["harness"] == "codex"  # Deliberately prior harness.
    assert details["last_current_error"] == "RegistrationError"
    assert details["last_current_code"] == "unavailable"
    assert details["last_frame"]["rows"] == private["last_frame"]["rows"]
    assert details["claude_empty_input"] == private["claude_empty_input"]
    assert closed_cycle_details(details) == details
    assert "do not export" not in json.dumps(report)
    assert len((tmp_path / "native-failure.json").read_bytes()) <= FAILURE_REPORT_LIMIT


@pytest.mark.parametrize("rows", [["x"] * 41, ["x" * 121], ["\ud800"], ["\x00"], "not rows"])
def test_invalid_frame_rows_are_unavailable_without_weakening_other_facts(rows):
    original = state()
    original["last_frame"]["rows"] = rows
    details = closed_cycle_details(original)
    assert details["last_frame"]["rows"] is None
    assert details["last_frame"]["rows_status"] == "invalid"
    assert details["claude_empty_input"]["exact_match"] is True
    assert closed_cycle_details(details) == details


def test_oversize_unicode_rows_explicitly_unavailable_keep_predicates_and_private_state(tmp_path):
    original = state()
    original["last_frame"]["rows"] = ["界" * 120] * 40
    facts = record_failure(tmp_path / "out.json", "shared-cycle", {"controller": original})
    details = facts["cycle_details"]
    assert details["last_frame"]["rows"] is None
    assert details["last_frame"]["rows_status"] == "oversize"
    assert details["claude_empty_input"]["exact_match"] is True
    assert original["last_frame"]["rows"] == ["界" * 120] * 40
    assert closed_cycle_details(details) == details
    assert len((tmp_path / "native-failure.json").read_bytes()) <= FAILURE_REPORT_LIMIT


def test_closed_validator_collectible_without_fixture_or_producer_imports():
    path = Path(module.__file__).with_name("cycle_observation.py")
    tree = ast.parse(path.read_text())
    function = next(
        node
        for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "closed_cycle_details"
    )
    assert not any(isinstance(node, (ast.Import, ast.ImportFrom)) for node in ast.walk(function))
    namespace = {"re": re}
    exec(compile(ast.Module(body=[function], type_ignores=[]), str(path), "exec"), namespace)
    assert namespace["closed_cycle_details"](state()) == closed_cycle_details(state())
    assert closed_cycle_details({}) == {}
    assert closed_cycle_details({"claude_empty_input": {"unexpected": True}}) == {}


@pytest.mark.parametrize(
    "name,code,forced,service",
    [
        ("opencode", 5, False, 0),
        ("opencode", -9, False, 0),
        ("opencode", 0, True, 0),
        ("opencode", 0, False, 1),
        ("opencode", 0, False, 0),
        ("codex", 0, False, 0),
    ],
)
def test_actual_close_records_own_exit_before_assert_and_service_outcome(
    tmp_path, monkeypatch, name, code, forced, service
):
    value = module.Cycle.__new__(module.Cycle)
    close = Mock(return_value=forced)
    view = SimpleNamespace(pid=123, birth=4.0, status=None, close=close)
    view.pump = lambda: setattr(view, "status", code)
    value.view, value.report = view, {}
    value.enter = Mock()
    value.workspace = SimpleNamespace(bin=tmp_path)
    value.cwd, value.env = tmp_path, {}
    stop = Mock(return_value=SimpleNamespace(returncode=service))
    monkeypatch.setattr(module.subprocess, "run", stop)
    if code or forced or name == "opencode" and service:
        with pytest.raises(AssertionError):
            value.close_normally(name, [], {})
    else:
        value.close_normally(name, [], {})
    record = value.report["closing_foreground"]
    assert record["harness"] == name and record["pid"] == 123 and record["created_at"] == 4.0
    assert record["expected_exit"] == 0 and record["exit"] == code
    assert close.call_count == (0 if code else 1)
    assert stop.call_count == (1 if not code and not forced and name == "opencode" else 0)
    if stop.called:
        assert record["service_stop_exit"] == service
    report = {"result": "failed"}
    record_cycle_failure(tmp_path / "case.json", report, value.report)
    assert report["failure_facts"]["cycle_details"]["closing_foreground"] == record
    assert (
        closed_cycle_details(report["failure_facts"]["cycle_details"])["closing_foreground"]
        == record
    )
    value.enter.assert_called_once_with(
        name, [], {}, "/quit" if name == "codex" else "/exit", paste=False
    )


def test_close_wait_failure_keeps_unknown_exit_and_primary_error():
    value = module.Cycle.__new__(module.Cycle)
    error = RuntimeError("original wait failure")

    def pump():
        raise error

    value.view = SimpleNamespace(pid=123, birth=4.0, status=None, pump=pump)
    value.report, value.enter = {}, Mock()
    with pytest.raises(RuntimeError) as raised:
        value.close_normally("opencode", [], {})
    assert raised.value is error
    assert value.report["closing_foreground"]["exit"] is None
    assert closed_cycle_details(value.report)["closing_foreground"]["exit"] is None


@pytest.mark.parametrize(
    "change",
    [
        {"harness": "unknown"},
        {"pid": True},
        {"created_at": float("nan")},
        {"exit": True},
        {"exit": 256},
        {"expected_exit": False},
    ],
)
def test_closed_foreground_refuses_invalid_exit_or_identity(change):
    record = dict(harness="opencode", pid=123, created_at=4.0, expected_exit=0, exit=5)
    record.update(change)
    assert "closing_foreground" not in closed_cycle_details({"closing_foreground": record})


@pytest.mark.parametrize("value", [-15, 0, 1, True, 256, "PRIVATE_EXIT"])
def test_premature_exit_projection_preserves_only_signed_status(value):
    details = closed_cycle_details({"premature_foreground_exit": value})
    if type(value) is int and -255 <= value <= 255:
        assert details["premature_foreground_exit"] == value
    else:
        assert "premature_foreground_exit" not in details


@pytest.mark.parametrize(
    "tool,reply,idle",
    [
        (False, False, False),
        (True, False, False),
        (True, True, False),
        (True, True, None),
        (True, True, True),
        (True, True, "error"),
    ],
)
@pytest.mark.parametrize("observer_error", [False, True])
def test_mcp_completed_same_evaluation_retains_shortcircuit_and_primary(
    tmp_path, tool, reply, idle, observer_error
):
    import contextlib

    from tests.native import mcp_switch

    source = Path(mcp_switch.__file__)
    tree = ast.parse(source.read_text())
    function = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef) and node.name == "completed"
    )
    primary = ValueError("PRIVATE_IDLE_PRIMARY")
    cause = OSError("PRIVATE_CAUSE")
    primary.__cause__ = cause
    called = []

    class Frame:
        def __contains__(self, expected):
            assert tool and expected == "FIXED_REPLY"
            called.append("reply")
            return reply

    class Unavailable(dict):
        def __setitem__(self, key, value):
            if observer_error and key == "completion_observation":
                raise OSError("PRIVATE_OBSERVER")
            super().__setitem__(key, value)

    case = SimpleNamespace(
        report=Unavailable(), server=SimpleNamespace(state=SimpleNamespace(results=[tool]))
    )
    native = object()

    def receiving(value):
        assert value is native and tool and reply
        called.append("idle")
        if idle == "error":
            raise primary
        return idle

    case.receiving_idle = receiving
    scope = dict(
        self=case,
        client="claude",
        native=native,
        phase=0,
        REPLIES=["FIXED_REPLY"],
        INDICES=[0],
        suppress=contextlib.suppress,
    )
    exec(compile(ast.Module(body=[function], type_ignores=[]), str(source), "exec"), scope)
    if idle == "error":
        with pytest.raises(ValueError) as caught:
            scope["completed"](Frame())
        assert caught.value is primary and caught.value.__cause__ is cause
    else:
        result = scope["completed"](Frame())
        assert result is (False if not tool or not reply else idle)
    assert called == (["reply"] if tool and not reply else ["reply", "idle"] if tool else [])
    if observer_error:
        assert "completion_observation" not in case.report
        return
    expected = {
        "tool_result": tool,
        "reply_visible": reply if tool else None,
        "receiving_idle": idle if tool and reply and type(idle) is bool else None,
    }
    assert case.report["completion_observation"] == expected
    case.out = tmp_path
    mcp_switch.Switch.capture_report(case)
    private = tmp_path / "controller.json"
    assert private.stat().st_mode & 0o777 == 0o600
    public = record_failure(
        tmp_path, "native-mcp-tmux", {"controller": json.loads(private.read_bytes())}
    )
    assert public["cycle_details"]["completion_observation"] == expected
    assert "PRIVATE" not in json.dumps(public) and "FIXED_REPLY" not in json.dumps(public)


@pytest.mark.parametrize(
    "record",
    [
        None,
        {},
        {"tool_result": 1, "reply_visible": None, "receiving_idle": None},
        {"tool_result": False, "reply_visible": True, "receiving_idle": None},
        {"tool_result": True, "reply_visible": False, "receiving_idle": True},
        {"tool_result": True, "reply_visible": True, "receiving_idle": "PRIVATE"},
    ],
)
def test_completion_projection_refuses_foreign_or_inconsistent_facts(record):
    assert closed_cycle_details({"completion_observation": record}) == {}
