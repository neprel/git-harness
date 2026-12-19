"""Incomplete generated menu waits; original complete selection alone permits Enter."""

from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from tests.native.claude import controller, import_controller

HEADER = "New MCP server found in this project: git-harness"
OPTIONS = controller._MANAGED_MCP_OPTIONS
FOOTER = "Enter to confirm · Esc to cancel"
PARTIAL = "\n".join((HEADER, OPTIONS[0], OPTIONS[1], FOOTER))
COMPLETE = "\n".join((HEADER, OPTIONS[0], OPTIONS[1], "❯ " + OPTIONS[2], FOOTER))


@pytest.mark.parametrize("kind", [controller.Scenario, import_controller.ImportedScenario])
@pytest.mark.parametrize("method", ["onboard", "wait_empty"])
@pytest.mark.parametrize("completes", [False, True])
def test_actual_startup_callers_wait_for_complete_fresh_frame_without_premature_input(
    monkeypatch, tmp_path, kind, method, completes
):
    clock = [0]
    monkeypatch.setattr(controller.time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(
        controller.time, "sleep", lambda amount: clock.__setitem__(0, clock[0] + amount)
    )
    case = kind.__new__(kind)
    case.started, case.launch_started, case.deadline = 0, 0, 1
    case.state, case.phase = {}, "controlled"
    case.output = tmp_path
    actions, frames = [], []
    native = SimpleNamespace(
        owner=SimpleNamespace(process=SimpleNamespace(pid=1)),
        session_id="fixture",
        launch_directory=None,
    )
    enabled = kind is controller.Scenario
    selection, accepted = [2], [False]

    def keys(*args):
        actions.append(args)
        if args[-1] == "Up":
            assert enabled and selection[0] > 0
            selection[0] -= 1
        else:
            assert args[-1] == "Enter" and selection[0] == (0 if enabled else 2)
            accepted[0] = True

    case.keys = keys
    case.startup_pending = lambda: False
    case.view = Mock(return_value=(native, SimpleNamespace(available=True, safe_terminal=True)))

    def screen():
        assert case.deadline == 1 and case.launch_started == 0
        if not completes and len(frames) == 3:
            raise RuntimeError("controlled observation ended")
        text = PARTIAL
        if completes and len(frames) >= 1 and not accepted[0]:
            if len(frames) == 1:
                assert not actions
            text = "\n".join(
                (
                    HEADER,
                    *[
                        ("❯ " if i == selection[0] else "") + option
                        for i, option in enumerate(OPTIONS)
                    ],
                    FOOTER,
                )
            )
        elif completes and accepted[0]:
            text = "? for shortcuts"
        frames.append(text)
        return {"text": text, "fields": ["1", "0", "", "2", "37", "120", "40", "2"]}

    case.screen = screen
    if completes:
        result = case.onboard() if method == "onboard" else case.wait_empty(startup=True)
        assert result is native
        if enabled:
            assert case.state["mcp_accepted"] is True and not case.state.get("mcp_declined", False)
            assert actions == [
                ("select-only-owned-inert-mcp", "Up"),
                ("select-only-owned-inert-mcp", "Up"),
                ("accept-only-owned-inert-mcp", "Enter"),
            ]
        else:
            assert case.state["mcp_declined"] is True
            assert actions == [("decline-optional-managed-mcp-server", "Enter")]
        assert len(frames) >= 3
    else:
        with pytest.raises(RuntimeError, match="controlled observation"):
            case.onboard() if method == "onboard" else case.wait_empty(startup=True)
        assert not actions and not case.state.get("mcp_declined", False)
        case.view.assert_not_called()
        assert len(frames) == 3


@pytest.mark.parametrize(
    "frame",
    [
        PARTIAL.replace("git-harness", "foreign"),
        PARTIAL + "\n" + HEADER,
        PARTIAL + "\n" + OPTIONS[0],
        PARTIAL + "\n❯ unexpected option",
        PARTIAL + "\nContinue without this changed server",
        PARTIAL + "\n❯\u00a0" + OPTIONS[2],
        PARTIAL.replace(OPTIONS[0], "❯ " + OPTIONS[0]),
        COMPLETE.replace("❯ ", ""),
        COMPLETE.replace("❯ " + OPTIONS[2], OPTIONS[2]).replace(OPTIONS[0], "❯ " + OPTIONS[0]),
        PARTIAL + "\nPRIVATE config/path",
    ],
)
def test_foreign_duplicate_malformed_or_unverified_selection_still_refuses(frame):
    actions, state = [], {}
    with pytest.raises(RuntimeError):
        controller.decline_managed_mcp(frame, state, lambda *args: actions.append(args))
    assert not actions and not state.get("mcp_declined", False)


def test_source_disclaimer_may_wrap_with_incomplete_rows_without_input():
    text = PARTIAL.replace(
        HEADER,
        HEADER + "\nMCP servers may execute code or access system resources.\n"
        "All tool calls require approval. Learn more in the MCP documentation.",
    )
    actions, state = [], {}
    assert controller.decline_managed_mcp(text, state, lambda *args: actions.append(args)) is False
    assert not actions and not state.get("mcp_declined", False)
    with pytest.raises(RuntimeError, match="unexpected MCP consent options"):
        controller.managed_mcp_selection(text)
