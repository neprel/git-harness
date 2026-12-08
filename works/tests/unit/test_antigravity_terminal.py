"""Only the changed Native-pane/readiness boundary; shared transport is unchanged."""

from pathlib import Path

import pytest

from git_harness.harnesses.antigravity import runtime, terminal
from git_harness.harnesses.antigravity.adapter import Adapter
from git_harness.harnesses.base import Activity, ProbeRequest, ProbeResult
from git_harness.history import HistoryConflict
from git_harness.tmux import TmuxTransport
from tests.unit.test_antigravity_integration import source as source

FIXTURES = Path(__file__).parents[1] / "fixtures/antigravity-terminal"
DRAFT = "TASK026_FALLBACK_DRAFT"
GEOMETRY = (120, 40, 2, 13, 1, 0)


def frame(name="idle"):
    return (
        (FIXTURES / (name + ".txt")).read_text(),
        (FIXTURES / (name + "-sgr.txt")).read_text(),
    )


def test_actual_input_and_draft_are_compared_exactly():
    assert terminal.matches(*frame(), GEOMETRY)
    assert not terminal.matches(*frame("draft"), (120, 40, 24, 13, 1, 0))
    assert terminal.matches(*frame("draft"), (120, 40, 24, 13, 1, 0), DRAFT)
    assert not terminal.matches(*frame("draft"), (120, 40, 24, 13, 1, 0), DRAFT + "x")


def test_optional_native_status_metadata_warns_but_cannot_supply_missing_send_model(source, capsys):
    payload = {**source.payload, "futureField": "PRIVATE_NATIVE_VALUE"}
    payload.pop("version", None)
    payload.pop("model", None)
    observed = runtime.observe(payload).session
    assert observed.session_id == source.payload["conversation_id"]
    assert "PRIVATE_NATIVE_VALUE" not in observed.history_context
    with pytest.raises(HistoryConflict, match="selected model"):
        runtime.selected_model(observed, 1)
    captured = capsys.readouterr()
    assert not captured.out and "Antigravity status observation" in captured.err
    assert "futureField" in captured.err and "version" in captured.err and "model" in captured.err
    assert "PRIVATE_NATIVE_VALUE" not in captured.err


@pytest.mark.parametrize(
    "geometry",
    [(120, 40, 3, 13, 1, 0), (120, 40, 2, 13, 0, 0), (120, 40, 2, 13, 1, 1), (80, 24, 2, 13, 1, 0)],
)
def test_unverified_cursor_or_layout_refused(geometry):
    assert not terminal.matches(*frame(), geometry)


def test_known_actual_permission_footer_is_not_a_composer_even_if_native_says_idle():
    plain, styled = frame()
    lines, styles = plain.splitlines(), styled.splitlines()
    # Actual approved modal evidence: Requesting permission for:/NoCancel4,
    # with `esc to cancel` footer. Native backend was observed idle in one case.
    lines[15] = styles[15] = "esc to cancel" + " " * 72 + "accept-edits · Gemini 3.1 Pro · low"
    assert not terminal.matches("\n".join(lines) + "\n", "\n".join(styles) + "\n", GEOMETRY)


def test_corrupt_styles_or_additional_controls_after_composer_refused():
    plain, styled = frame()
    assert not terminal.matches(plain, styled.replace("[94m>", "[31m>"), GEOMETRY)
    rows, styles = plain.splitlines(), styled.splitlines()
    rows[20] = styles[20] = "4. No, cancel"
    assert not terminal.matches("\n".join(rows) + "\n", "\n".join(styles) + "\n", GEOMETRY)


class Pane:
    def __init__(self):
        self.changed = False
        self.reads = 0

    def _pane(self, *args):
        return "%1", "/tmp/test.sock"

    def _run(self, socket, arguments, timeout):
        assert timeout > 0
        if arguments[0] == "display-message":
            return "120 40 2 13 1 0\n"
        assert arguments[0] == "capture-pane"  # No input operations in a probe.
        if "-e" in arguments:
            return frame()[1]
        if self.changed:
            self.reads += 1
        return frame()[0] + ("changed" if self.reads > 1 else "")


def bound(source, monkeypatch):
    original = source.parent.environ()
    monkeypatch.setattr(source.parent, "environ", lambda: {**original, "TMUX_PANE": "%1"})
    monkeypatch.setattr(
        TmuxTransport,
        "discover_current",
        lambda *args: {"tmux_pane_id": "%1", "tmux_socket": "/tmp/test.sock"},
    )
    return runtime.observe(source.payload).session


def test_callback_carries_only_shared_verified_pane_binding(source, monkeypatch):
    native = bound(source, monkeypatch)
    assert native.endpoints == {"tmux_pane_id": "%1", "tmux_socket": "/tmp/test.sock"}
    assert runtime.context(native)["native_id"] == source.payload["conversation_id"]


def test_optional_discovery_absence_preserves_native_registration(source, monkeypatch):
    original = source.parent.environ()
    monkeypatch.setattr(source.parent, "environ", lambda: {**original, "TMUX_PANE": "%1"})
    monkeypatch.setattr(TmuxTransport, "discover_current", lambda *args: {})
    native = runtime.observe(source.payload).session
    assert not native.endpoints and runtime.current(native, 1).available is True


def test_probe_attests_composer_only_with_fresh_native_and_pane(source, monkeypatch):
    native = bound(source, monkeypatch)
    pane = Pane()
    monkeypatch.setattr(terminal, "TmuxTransport", lambda: pane)
    result = Adapter().probe(ProbeRequest(native, 1))
    assert result.available is True and result.safe_terminal
    pane.changed = True
    assert not Adapter().probe(ProbeRequest(native, 1)).safe_terminal


def test_native_activity_change_after_capture_withdraws_input_authority(source, monkeypatch):
    native = bound(source, monkeypatch)
    monkeypatch.setattr(terminal, "TmuxTransport", Pane)
    calls = iter(
        [
            ProbeResult(True, Activity.IDLE, "before", True),
            ProbeResult(True, Activity.BUSY, "after"),
        ]
    )
    monkeypatch.setattr(runtime, "current", lambda *args: next(calls))
    result = Adapter().probe(ProbeRequest(native, 1))
    assert result.status == Activity.BUSY and not result.safe_terminal


def test_native_identity_change_after_capture_remains_unknown(source, monkeypatch):
    native = bound(source, monkeypatch)
    monkeypatch.setattr(terminal, "TmuxTransport", Pane)
    calls = [0]

    def current(*args):
        calls[0] += 1
        if calls[0] == 2:
            raise HistoryConflict("changed")
        return ProbeResult(True, Activity.IDLE, "before", True)

    monkeypatch.setattr(runtime, "current", current)
    result = Adapter().probe(ProbeRequest(native, 1))
    assert result.available is None and not result.safe_terminal
