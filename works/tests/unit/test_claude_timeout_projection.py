"""Already-caught process timeout localization; no Native, argv export or new call."""

import copy
import json
import subprocess
import sys
from unittest.mock import Mock

import pytest

from tests.native.claude import controller, import_controller
from tests.native.claude import failure_projection as projection
from tests.support.native_isolation import record_failure
from tests.unit.test_claude_failure_stdout import emit, fact


@pytest.fixture(autouse=True)
def darwin(monkeypatch):
    monkeypatch.setattr(projection.sys, "platform", "darwin")


def raised(command, timeout=20, filename="/PRIVATE_SOURCE/controller.py", line=31):
    error = subprocess.TimeoutExpired(
        command, timeout, output=b"PRIVATE_OUTPUT", stderr=b"PRIVATE_STDERR"
    )
    error.__cause__ = ValueError("PRIVATE_CAUSE")
    try:
        exec(compile("\n" * (line - 1) + "raise original", filename, "exec"), {"original": error})
    except subprocess.TimeoutExpired as caught:
        return caught


def core(command="message"):
    return [
        sys.executable,
        "-I",
        "-B",
        "-m",
        "git_harness",
        command,
        "PRIVATE_USER_CONTEXT",
        "--target",
        "/PRIVATE_TARGET/PID42",
        "--timeout",
        "15s",
    ]


@pytest.mark.parametrize(
    "command,kind,operation",
    [
        (["tmux", "-N", "-S", "/PRIVATE_SOCKET", "capture-pane", "-p"], 1, 2),
        (["tmux", "-u", "-N", "-S", "/PRIVATE_SOCKET", "capture-pane", "-p"], 1, 2),
        (["tmux", "-u", "-N", "-S", "/PRIVATE_SOCKET", "display-message", "-p"], 1, 1),
        (["tmux", "-u", "-N", "-S", "/PRIVATE_SOCKET", "kill-server"], 1, 7),
        (["tmux", "-u", "-S", "/PRIVATE_SOCKET", "-f", "/dev/null", "new-session"], 1, 6),
        (
            [sys.executable, "-I", "-B", "/PRIVATE/channel_controller.py", "PRIVATE", "PRIVATE"],
            3,
            3,
        ),
        (["tmux", "-S", "/PRIVATE_SOCKET", "new-session", "-d", "PRIVATE_ARGV"], 1, 6),
        (core("check"), 2, 3),
        (core("message"), 2, 4),
        (core("sync"), 2, 5),
        (core("PRIVATE_OPERATION"), 2, None),
        (["tmux", "-N", "-S", "/PRIVATE_SOCKET", "PRIVATE_OPERATION"], 1, None),
    ],
)
def test_original_error_fields_are_closed_codes_without_mutation_or_raw_data(
    command, kind, operation
):
    original = raised(command)
    before, trace, cause = copy.deepcopy(original.cmd), original.__traceback__, original.__cause__
    state = {}
    projection.observe_timeout(state, original)
    assert state["failure_observation"] == dict(
        timeout_command_kind=kind,
        timeout_operation=operation,
        timeout_limit_ms=20000,
        timeout_caller_file=1,
        timeout_caller_line=31,
    )
    assert (
        original.cmd == before and original.__traceback__ is trace and original.__cause__ is cause
    )
    assert "PRIVATE" not in json.dumps(state) and "42" not in json.dumps(state)
    repeated = {}
    projection.observe_timeout(repeated, original)
    assert json.dumps(repeated) == json.dumps(state)


@pytest.mark.parametrize(
    "command",
    [
        None,
        "PRIVATE shell command",
        (),
        {},
        [],
        [object()],
        ["tmux", object(), "-S", "PRIVATE", "capture-pane"],
        ["tmux", "-S"],
        ["tmux", "-X", "PRIVATE", "capture-pane"],
        ["/PRIVATE/tmux", "-S", "PRIVATE", "capture-pane"],
        ["PRIVATE"] * 129,
        [sys.executable, "-m", "git_harness", "check"],
        [sys.executable, "-I", "-B", "/PRIVATE/unknown.py", "PRIVATE", "PRIVATE"],
        ["/PRIVATE/python", "-I", "-B", "/PRIVATE/channel_controller.py", "PRIVATE", "PRIVATE"],
    ],
)
def test_unsupported_command_stays_unknown_without_inspecting_or_stringifying(command):
    state = {}
    projection.observe_timeout(state, raised(command))
    facts = state["failure_observation"]
    assert facts["timeout_command_kind"] is None and facts["timeout_operation"] is None
    assert facts["timeout_limit_ms"] == 20000 and "PRIVATE" not in json.dumps(facts)


@pytest.mark.parametrize(
    "value,expected",
    [
        (3, 3000),
        (0.0001, 1),
        (1.0001, 1001),
        (1000, 1000000),
        (0, None),
        (-1, None),
        (True, None),
        ("20", None),
        (float("nan"), None),
        (float("inf"), None),
        (10**1000, None),
        (1000.1, None),
    ],
)
def test_timeout_milliseconds_are_bounded_optional_facts_not_a_changed_budget(value, expected):
    state = {}
    error = raised(core(), value)
    projection.observe_timeout(state, error)
    assert state["failure_observation"]["timeout_limit_ms"] == expected
    assert error.timeout is value


@pytest.mark.parametrize(
    "filename,kind",
    [
        ("controller.py", 1),
        ("import_controller.py", 2),
        ("channel_controller.py", 3),
        ("channel_capsule.py", 4),
        ("PRIVATE_UNKNOWN.py", None),
    ],
)
def test_only_fixed_project_caller_files_and_bounded_line_numbers(filename, kind):
    state = {}
    projection.observe_timeout(state, raised(core(), filename="/PRIVATE/" + filename))
    assert state["failure_observation"]["timeout_caller_file"] == kind
    assert state["failure_observation"]["timeout_caller_line"] == (31 if kind else None)


def test_truncated_stack_does_not_choose_a_non_nearest_caller():
    code = compile(
        "def nest(n):\n    if n: return nest(n-1)\n    raise original\nnest(70)",
        "/PRIVATE/controller.py",
        "exec",
    )
    original = subprocess.TimeoutExpired(core(), 20)
    try:
        exec(code, {"original": original})
    except subprocess.TimeoutExpired as error:
        state = {}
        projection.observe_timeout(state, error)
    assert state["failure_observation"]["timeout_caller_file"] is None
    assert state["failure_observation"]["timeout_caller_line"] is None


@pytest.mark.parametrize(
    "system,error", [("linux", raised(core())), ("darwin", RuntimeError("PRIVATE"))]
)
def test_non_selected_failure_adds_nothing(monkeypatch, system, error):
    monkeypatch.setattr(projection.sys, "platform", system)
    state = {}
    projection.observe_timeout(state, error)
    assert state == {}


def test_projection_makes_no_command_clock_filesystem_or_native_queries(monkeypatch):
    error = raised(core())
    deny = Mock(side_effect=AssertionError("no new query"))
    monkeypatch.setattr(projection.subprocess, "run", deny)
    monkeypatch.setattr(projection.os, "open", deny)
    monkeypatch.setattr(projection.metadata, "observe", deny)
    monkeypatch.setattr(projection.metadata, "_process", deny)
    state = {}
    projection.observe_timeout(state, error)
    assert state["failure_observation"]["timeout_operation"] == 4
    deny.assert_not_called()


@pytest.mark.parametrize("entry", ["ordinary", "imported"])
@pytest.mark.parametrize("observer_fails", [False, True])
def test_actual_both_mains_preserve_error_identity_private_report_cleanup_and_public_facts(
    monkeypatch, tmp_path, capsys, entry, observer_fails
):
    module = controller if entry == "ordinary" else import_controller
    observer_module = module if entry == "ordinary" else module.base
    events = []
    original = raised(
        core(),
        filename="/PRIVATE/import_controller.py"
        if entry == "imported"
        else "/PRIVATE/controller.py",
    )
    cause = original.__cause__
    private = tmp_path / "owned-controller.json"
    actual = projection.observe_timeout

    class Scenario:
        def __init__(self):
            self.state = {}

        def run(self):
            events.append("run")
            raise original

        def project_failed_metadata(self):
            events.append("metadata")
            assert sys.exception() is original and original.__cause__ is cause

        def cleanup(self):
            events.append("cleanup")
            private.write_text(json.dumps(self.state))

    def observer(state, error):
        events.append("timeout")
        assert sys.exception() is original and error is original
        if observer_fails:
            raise OSError("PRIVATE_OPTIONAL_OBSERVER_ERROR")
        actual(state, error)

    monkeypatch.setattr(module, "Scenario" if entry == "ordinary" else "ImportedScenario", Scenario)
    monkeypatch.setattr(observer_module, "observe_timeout", observer)
    assert module.main() == 1
    state = json.loads(capsys.readouterr().out)
    assert events == ["run", "timeout", "metadata", "cleanup"]
    assert json.loads(private.read_text()) == state and state["error"] == repr(original)
    assert state["error_type"] == "TimeoutExpired" and original.__cause__ is cause
    assert "PRIVATE_USER_CONTEXT" in state["error"]  # Existing complete private child report first.
    public = record_failure(tmp_path / "evidence", "claude-" + entry, {"controller": state})
    assert "PRIVATE" not in json.dumps(public)
    if observer_fails:
        assert "failure_observation" not in state
    else:
        facts = public["observation"]
        assert facts["timeout_command_kind"] == 2 and facts["timeout_operation"] == 4
        assert facts["timeout_limit_ms"] == 20000 and facts["timeout_caller_file"] == (
            1 if entry == "ordinary" else 2
        )
        assert facts["timeout_caller_line"] == 31


@pytest.mark.parametrize("entry", ["ordinary", "imported"])
def test_success_never_projects_timeout(monkeypatch, capsys, entry):
    module = controller if entry == "ordinary" else import_controller
    observer_module = module if entry == "ordinary" else module.base

    class Scenario:
        def __init__(self):
            self.state = {}

        def run(self):
            self.state["result"] = "passed"

        def cleanup(self):
            pass

    monkeypatch.setattr(module, "Scenario" if entry == "ordinary" else "ImportedScenario", Scenario)
    monkeypatch.setattr(
        observer_module, "observe_timeout", lambda *a: pytest.fail("successful case")
    )
    assert module.main() == 0
    expected = {"result": "passed"}
    if entry == "imported":
        expected["cleanup_started"] = True
    assert json.loads(capsys.readouterr().out) == expected


def test_existing_stdout_fixed_allowlist_transports_only_new_closed_fields(monkeypatch):
    row = fact()
    state = {}
    projection.observe_timeout(state, raised(core()))
    row["observation"].update(state["failure_observation"])
    row["observation"]["timeout_private_argv"] = "PRIVATE"
    value = json.loads(emit(monkeypatch, [row]))["native_failure_facts"][0]["observation"]
    assert all(value[k] == v for k, v in state["failure_observation"].items())
    assert "PRIVATE" not in json.dumps(value)


@pytest.mark.parametrize(
    "key,value",
    [
        ("timeout_command_kind", 4),
        ("timeout_operation", 12),
        ("timeout_limit_ms", 0),
        ("timeout_limit_ms", 1000001),
        ("timeout_caller_file", 5),
        ("timeout_caller_line", True),
        ("timeout_caller_line", 1000001),
    ],
)
def test_stdout_rejects_out_of_schema_timeout_values(monkeypatch, key, value):
    row = fact()
    row["observation"][key] = value
    output = json.loads(emit(monkeypatch, [row]))["native_failure_facts"][0]["observation"]
    assert key not in output
