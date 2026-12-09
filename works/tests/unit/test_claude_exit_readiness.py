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
    case = SimpleNamespace(
        state={},
        phase="import",
        native_command=commands.append,
        screen=lambda: {"fields": next(rows)},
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
    case = SimpleNamespace(
        state={},
        phase="resume",
        native_command=lambda _: None,
        remaining=lambda _: None,
        screen=lambda: seen.append(row) or {"fields": row},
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

    def screen():
        (tmp_path / "unexpected-request").touch()
        return {"fields": fields()}

    case.screen = screen
    monkeypatch.setattr(controller.time, "sleep", lambda _: None)
    with pytest.raises(RuntimeError, match="unknown mock request"):
        controller.Scenario.exit(case)
    assert "normal_core_exit" not in case.state


def test_pending_does_not_swallow_cancellation(monkeypatch):
    def cancelled():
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
def test_failed_pid_conversion_retains_query_without_adopting_identity(
    tmp_path, monkeypatch, pane_pid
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
        controller.Scenario.screen(case)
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
