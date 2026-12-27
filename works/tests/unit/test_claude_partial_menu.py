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


@pytest.mark.parametrize("footer", controller._MANAGED_MCP_FOOTERS)
@pytest.mark.parametrize("method", ["onboard", "wait_empty"])
@pytest.mark.parametrize("completes", [False, True])
def test_imported_startup_waits_for_complete_decline_frame_without_premature_input(
    monkeypatch, tmp_path, method, completes, footer
):
    monkeypatch.setattr(controller.time, "sleep", lambda amount: None)
    case = import_controller.ImportedScenario.__new__(import_controller.ImportedScenario)
    case.state, case.phase, case.output = {}, "controlled", tmp_path
    actions, frames, accepted = [], [], [False]
    native = SimpleNamespace(
        owner=SimpleNamespace(process=SimpleNamespace(pid=1)),
        session_id="fixture",
        launch_directory=None,
        endpoints={"socket": "/tmp/owned-inbox.sock"},
    )

    def keys(*args):
        assert args == ("decline-optional-managed-mcp-server", "Enter")
        actions.append(args)
        accepted[0] = True

    case.keys = keys
    case.startup_pending = lambda observed=None: False
    case.view = Mock(
        return_value=(native, SimpleNamespace(available=True, status="idle", safe_terminal=False))
    )

    def screen():
        if not completes and len(frames) == 3:
            raise RuntimeError("controlled observation ended")
        text = PARTIAL.replace(FOOTER, footer)
        if completes and len(frames) >= 1:
            text = "? for shortcuts" if accepted[0] else COMPLETE.replace(FOOTER, footer)
        frames.append(text)
        return {"text": text, "fields": ["1", "0", "", "2", "37", "120", "40", "2"]}

    case.screen = screen
    if completes:
        result = case.onboard() if method == "onboard" else case.wait_empty(startup=True)
        assert result is native and case.state["mcp_declined"] is True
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
