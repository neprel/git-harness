"""Actual ordinary/imported fixture readiness; no client, clock bound or tmux."""

import json
from types import SimpleNamespace

import pytest

from tests.native.claude import controller, import_controller

pytestmark = pytest.mark.unit


def fields(dead="1", status="", signal=""):
    return ["123", dead, status, "0", "0", "120", "40", "456", signal]


@pytest.mark.parametrize("module", [controller, import_controller.base])
@pytest.mark.parametrize(
    "row,ready",
    [(fields(dead="0"), False), (fields(), False), (fields(status="0"), True)],
)
def test_only_explicit_normal_zero_is_ready(module, row, ready):
    assert module.normal_exit_ready(row) is ready


@pytest.mark.parametrize("module", [controller, import_controller.base])
@pytest.mark.parametrize(
    "row,reason",
    [
        (fields(status="1"), "did not exit cleanly"),
        (fields(status="255"), "did not exit cleanly"),
        (fields(signal="TERM"), "signal TERM"),
        (fields(status="0", signal="SIGPIPE"), "signal SIGPIPE"),
        (fields(signal="invalid signal"), "malformed pane signal"),
        (fields(status="unknown"), "malformed pane status"),
        (fields(status="256"), "malformed final pane status"),
        (fields(status="0", dead="0"), "malformed final pane status"),
        (fields(dead="unknown"), "malformed pane dead flag"),
        (fields()[:-1], "missing pane exit fields"),
        (None, "missing pane exit fields"),
        ([*fields()[:-1], None], "malformed pane exit fields"),
    ],
)
def test_nonzero_signal_or_missing_result_never_pass(module, row, reason):
    with pytest.raises(AssertionError, match=reason):
        module.normal_exit_ready(row)


@pytest.mark.parametrize("module", [controller, import_controller.base])
def test_actual_exit_waits_through_early_closure_then_requires_zero(monkeypatch, module):
    rows = iter([fields(dead="0"), fields(), fields(status="0")])
    guards, sleeps, commands, closed = [], [], [], []

    def screen(*, after_exit):
        assert after_exit is True
        return {"fields": next(rows)}

    case = SimpleNamespace(
        state={},
        phase="import",
        native_command=commands.append,
        screen=screen,
        remaining=guards.append,
        close_attached_client=lambda: closed.append(True),
    )
    monkeypatch.setattr(module.time, "sleep", sleeps.append)
    module.Scenario.exit(case)
    assert commands == ["/exit"] and guards == [1, 1, 1] and sleeps == [0.15] * 3
    assert case.state["normal_core_exit"] == {"import": 0} and closed == [True]
    assert not hasattr(case, "deadline")


@pytest.mark.parametrize("row", [fields(status="3"), fields(signal="TERM"), fields()[:-1]])
def test_failure_is_immediate_without_polling_for_later_zero(monkeypatch, row):
    seen = []

    def screen(*, after_exit):
        assert after_exit is True
        seen.append(row)
        return {"fields": row}

    case = SimpleNamespace(
        state={},
        phase="resume",
        native_command=lambda _: None,
        remaining=lambda _: None,
        screen=screen,
        close_attached_client=lambda: pytest.fail("failed exit closed as success"),
    )
    monkeypatch.setattr(controller.time, "sleep", lambda _: None)
    with pytest.raises(AssertionError):
        controller.Scenario.exit(case)
    assert len(seen) == 1 and "normal_core_exit" not in case.state


def test_pending_preserves_actual_unexpected_request_guard(tmp_path, monkeypatch):
    case = SimpleNamespace(
        state={},
        phase="fresh",
        output=tmp_path,
        native_command=lambda _: None,
        close_attached_client=lambda: pytest.fail("pending was accepted"),
    )
    case.remaining = lambda maximum: controller.Scenario.remaining(case, maximum)

    def screen(*, after_exit):
        assert after_exit is True
        (tmp_path / "unexpected-request").touch()
        return {"fields": fields()}

    case.screen = screen
    monkeypatch.setattr(controller.time, "sleep", lambda _: None)
    with pytest.raises(RuntimeError, match="unknown mock request"):
        controller.Scenario.exit(case)
    assert "normal_core_exit" not in case.state


def test_pending_does_not_swallow_cancellation(monkeypatch):
    def cancelled(*, after_exit):
        assert after_exit is True
        raise KeyboardInterrupt

    case = SimpleNamespace(
        state={},
        phase="fresh",
        native_command=lambda _: None,
        remaining=lambda _: None,
        screen=cancelled,
        close_attached_client=lambda: pytest.fail("cancelled was accepted"),
    )
    monkeypatch.setattr(controller.time, "sleep", lambda _: None)
    with pytest.raises(KeyboardInterrupt):
        controller.Scenario.exit(case)
    assert "normal_core_exit" not in case.state


def test_actual_query_keeps_trailing_blank_status_signal_and_raw_stdout(tmp_path, monkeypatch):
    raw = "\t".join(fields()) + "\n"

    def tmux(*args):
        if args[0] == "display-message":
            assert args[-1].endswith("#{pane_dead_signal}")
            return raw
        assert args[0] == "capture-pane"
        return ""

    case = SimpleNamespace(
        client=None,
        phase="resume",
        started=0,
        tmux=tmux,
        output=tmp_path,
        track=lambda _: None,
        capture_metadata=lambda _: None,
    )
    monkeypatch.setattr(
        controller.psutil, "Process", lambda _: SimpleNamespace(children=lambda **_: [])
    )
    row = controller.Scenario.screen(case)
    assert row["fields"] == fields() and row["query_stdout"] == raw
    assert not controller.normal_exit_ready(row["fields"])
    saved = json.loads((tmp_path / "owned-screens.jsonl").read_text())
    assert saved["query_stdout"] == raw and saved["fields"][-1] == ""


@pytest.mark.parametrize("pane_pid", ["", "not-a-pid"])
@pytest.mark.parametrize("after_exit", [False, True])
def test_failed_pid_conversion_retains_query_without_adopting_identity(
    tmp_path, monkeypatch, pane_pid, after_exit
):
    values = fields(dead="0")
    values[0] = pane_pid
    raw = "\t".join(values) + "\n"
    tracked = []
    case = SimpleNamespace(
        client=None,
        phase="fresh",
        started=0,
        state={},
        output=tmp_path,
        pane=999,
        tmux=lambda *args: raw if args[0] == "display-message" else "",
        track=tracked.append,
        capture_metadata=lambda _: pytest.fail("invalid context reached metadata capture"),
    )
    monkeypatch.setattr(controller.sys, "platform", "darwin")
    with pytest.raises(ValueError):
        controller.Scenario.screen(case, after_exit=after_exit)
    saved = json.loads((tmp_path / "owned-screens.jsonl").read_text())
    assert saved["fields"] == values and saved["query_stdout"] == raw
    assert case.pane == 999 and tracked == []
    observation = case.state["failure_observation"]["pane_query"]
    assert observation["fields"] == values and observation["query_stdout"] == raw
    assert observation["caller_line"] > 0


def test_process_tracking_failure_keeps_the_original_query(tmp_path):
    raw = "\t".join(fields(dead="0")) + "\n"

    def track(_):
        raise RuntimeError("controlled process identity failure")

    case = SimpleNamespace(
        client=None,
        phase="resume",
        started=0,
        state={},
        output=tmp_path,
        tmux=lambda *args: raw if args[0] == "display-message" else "",
        track=track,
    )
    with pytest.raises(RuntimeError, match="controlled process identity failure"):
        controller.Scenario.screen(case)
    assert json.loads((tmp_path / "owned-screens.jsonl").read_text())["query_stdout"] == raw


@pytest.fixture
def post_exit_case(tmp_path, monkeypatch):
    seen = SimpleNamespace(
        rows=[], queries=[], tracked=[], metadata=[], commands=[], sleeps=[], guards=[], closed=[]
    )
    known = {999: 1.25, 456: 2.5}

    def tmux(*args):
        if args[0] == "display-message":
            values = seen.rows.pop(0)
            seen.queries.append(values)
            return "\t".join(values) + "\n"
        assert args[0] == "capture-pane"
        return ""

    case = SimpleNamespace(
        client=None,
        phase="fresh",
        started=0,
        state={},
        output=tmp_path,
        pane=999,
        known=known.copy(),
        tmux=tmux,
        track=seen.tracked.append,
        capture_metadata=seen.metadata.append,
        native_command=seen.commands.append,
        remaining=seen.guards.append,
        close_attached_client=lambda: seen.closed.append(True),
    )
    case.screen = lambda *, after_exit=False: controller.Scenario.screen(
        case, after_exit=after_exit
    )
    monkeypatch.setattr(controller.time, "sleep", seen.sleeps.append)
    monkeypatch.setattr(
        controller.psutil, "Process", lambda _: pytest.fail("dead pane must not enumerate old PID")
    )
    return case, seen, known


@pytest.mark.parametrize("phase,server", [("import", "35939"), ("fresh", "27546")])
def test_both_actual_dead_zero_rows_reach_original_exit_gate(post_exit_case, phase, server):
    case, seen, known = post_exit_case
    case.phase = phase
    known[int(server)] = case.known[int(server)] = 2.5
    actual = ["", "1", "0", "0", "39", "120", "40", server, ""]
    seen.rows.append(actual)
    controller.Scenario.exit(case)
    assert case.state["normal_core_exit"] == {phase: 0}
    assert case.pane == 999 and case.known == known
    assert seen.tracked == [int(server)] and len(seen.metadata) == 1
    assert seen.commands == ["/exit"] and seen.guards == [1] and seen.sleeps == [0.15]
    assert seen.closed == [True] and len(seen.queries) == 1
    saved = json.loads((case.output / "owned-screens.jsonl").read_text())
    assert saved["fields"] == actual and saved["query_stdout"] == "\t".join(actual) + "\n"


def test_explicit_dead_missing_status_stays_pending_until_zero(post_exit_case):
    case, seen, known = post_exit_case
    pending = fields()
    pending[0] = ""
    zero = pending.copy()
    zero[2] = "0"
    seen.rows.extend([pending, zero])
    controller.Scenario.exit(case)
    assert seen.queries == [pending, zero] and seen.tracked == [456, 456]
    assert case.pane == 999 and case.known == known and seen.closed == [True]
    assert seen.sleeps == [0.15, 0.15] and seen.guards == [1, 1]
    assert case.state["normal_core_exit"] == {"fresh": 0}


@pytest.mark.parametrize(
    "status,signal", [("3", ""), ("", "TERM"), ("0", "SIGPIPE"), ("unknown", ""), ("256", "")]
)
def test_dead_missing_pid_does_not_poll_past_nonzero_signal_or_malformed_status(
    post_exit_case, status, signal
):
    case, seen, known = post_exit_case
    failed = fields(status=status, signal=signal)
    failed[0] = ""
    seen.rows.extend([failed, ["", "1", "0", "0", "39", "120", "40", "456", ""]])
    with pytest.raises(AssertionError):
        controller.Scenario.exit(case)
    assert seen.queries == [failed] and seen.closed == []
    assert "normal_core_exit" not in case.state and case.pane == 999 and case.known == known


@pytest.mark.parametrize(
    "pid,dead,after_exit", [("", "1", False), ("bad", "1", True), ("", "unknown", True)]
)
def test_empty_or_malformed_pid_requires_exact_postexit_dead_case(
    post_exit_case, pid, dead, after_exit
):
    case, seen, known = post_exit_case
    values = fields(dead=dead, status="0")
    values[0] = pid
    seen.rows.append(values)
    with pytest.raises(ValueError):
        case.screen(after_exit=after_exit)
    assert case.pane == 999 and case.known == known and seen.tracked == seen.metadata == []


def test_postexit_missing_pid_does_not_hide_invalid_server_identity(post_exit_case):
    case, seen, known = post_exit_case
    values = fields(status="0")
    values[0], values[7] = "", "not-a-server-pid"
    seen.rows.append(values)
    with pytest.raises(ValueError):
        case.screen(after_exit=True)
    assert case.pane == 999 and case.known == known and seen.tracked == seen.metadata == []


def test_postexit_server_tracking_failure_remains_failure(post_exit_case):
    case, seen, known = post_exit_case
    values = fields(status="0")
    values[0] = ""
    seen.rows.append(values)

    def changed(_):
        raise RuntimeError("known server birth changed")

    case.track = changed
    with pytest.raises(RuntimeError, match="server birth changed"):
        case.screen(after_exit=True)
    assert case.pane == 999 and case.known == known and seen.metadata == []


def test_postexit_missing_pid_cannot_adopt_a_new_server(post_exit_case):
    case, seen, known = post_exit_case
    values = fields(status="0")
    values[0], values[7] = "", "98765"
    seen.rows.append(values)
    with pytest.raises(AssertionError, match="server is unverified"):
        case.screen(after_exit=True)
    assert case.pane == 999 and case.known == known and seen.tracked == seen.metadata == []
