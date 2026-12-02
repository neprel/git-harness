"""Exact observed checkbox, conditional future focus transition and UI privacy."""

import importlib
import json
import subprocess
from pathlib import Path

import pytest


@pytest.fixture
def probe(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).parent))
    monkeypatch.setattr(subprocess, "Popen", lambda *a, **kw: pytest.fail("no process"))
    return importlib.import_module("terms_probe")


def terms(probe, *, selected="checkbox", checked=True, button=None, confirm=False):
    return "\n".join(
        [
            probe.TERMS_HEADER,
            ("> " if selected == "checkbox" else "  ")
            + ("[x] " if checked else "[ ] ")
            + probe.DATA_LABEL,
            (("> " if selected == "button" else "  ") + button) if button else "",
            "↑/↓ Navigate · enter " + ("Confirm" if confirm else "Toggle"),
        ]
    )


def test_exact_observed_checkbox_one_focus_navigation_no_toggle(probe):
    frame = terms(probe)
    assert probe.consent(frame, ["theme"]) == "terms_focus"
    assert probe.consent(frame, ["theme", "terms_focus"]) is None
    report = probe.diagnostic(frame)
    assert report["controls"][0]["label"] == "data_use_optin"
    assert report["controls"][0]["focused"] and report["controls"][0]["checked"]
    assert probe.DATA_LABEL not in json.dumps(report)


@pytest.mark.parametrize("button", ["Continue", "Accept", "Agree", "Confirm"])
def test_confirmation_requires_observed_focused_known_control_and_hint(probe, button):
    frame = terms(probe, selected="button", button=button, confirm=True)
    assert probe.consent(frame, ["theme", "terms_focus"]) == "terms"
    assert probe.consent(frame, ["theme"]) is None
    assert probe.consent(frame, ["theme", "terms_focus", "terms"]) is None
    assert (
        probe.consent(
            terms(probe, selected="checkbox", button=button, confirm=True), ["theme", "terms_focus"]
        )
        is None
    )
    assert (
        probe.consent(terms(probe, selected="button", button=button), ["theme", "terms_focus"])
        is None
    )


@pytest.mark.parametrize(
    "changed", ["unchecked", "unknown", "nohint", "multiple", "approval", "auth"]
)
def test_unknown_or_changed_consent_state_gets_no_action(probe, changed):
    frame = terms(probe)
    if changed == "unchecked":
        frame = terms(probe, checked=False)
    elif changed == "unknown":
        frame = terms(probe, selected="button", button="Something else", confirm=True)
    elif changed == "nohint":
        frame = frame.replace("↑/↓ Navigate", "")
    elif changed == "multiple":
        frame += "\n> Continue"
    elif changed == "approval":
        frame += "\nApprove command?"
    else:
        frame += "\nSign in with Google"
    assert probe.consent(frame, []) is None


def test_structural_rows_capture_all_controls_without_legal_or_secret_text(probe):
    frame = terms(probe, selected="button", button="Continue", confirm=True)
    frame += "\nPrivate legal body must not be exported\n  [ ] private account abc@example.com"
    frame += "\n> unknown-control-abcdefghijklmnopqrstuvwxyz012345\n  [Cancel]"
    result = probe.diagnostic(frame)
    exported = json.dumps(result)
    assert "Private legal" not in exported and "private account" not in exported
    assert "abc@example.com" not in exported and "abcdefghijklmnopqrstuvwxyz" not in exported
    assert [x["kind"] for x in result["controls"]] == [
        "checkbox",
        "button",
        "checkbox",
        "unknown",
        "button",
    ]
    assert (
        result["controls"][1]["label"] == "Continue" and result["controls"][-1]["label"] == "Cancel"
    )
    assert {h["hint"] for h in result["key_hints"]} == {"↑/↓ Navigate", "enter Confirm"}


def test_unchanged_theme_and_no_implicit_composer_from_terms(probe):
    assert probe.consent("Choose your color scheme", []) == "theme"
    frame = terms(probe) + "\nGemini API key\nGemini 3.8 Flash · low\n❯ "
    assert not probe.composer_candidate(frame)
    assert not probe.composer(frame, (2, 5), b"\x1b[?2004h")


@pytest.mark.parametrize("known_confirm", [True, False])
def test_real_controller_focus_only_then_conditional_confirm(
    probe, monkeypatch, tmp_path, known_confirm
):
    import sys
    from types import SimpleNamespace

    root, output = tmp_path / "private", tmp_path / "evidence"
    output.mkdir()
    monkeypatch.setattr(probe, "ROOT", root)
    monkeypatch.setattr(probe, "OUTPUT", output)
    monkeypatch.setattr(probe, "guard", lambda: None)
    monkeypatch.setattr(probe.resource, "setrlimit", lambda *args: None)
    monkeypatch.setattr(probe.psutil, "Process", lambda pid: SimpleNamespace(create_time=lambda: 5))
    writes = []

    class FakeView:
        pid, birth, master = 123, 5, 99
        status = None
        output = b""

        def __init__(self, argv, environment, cwd):
            self.phase = 0
            self.renderer = self
            current.append(self)

        def pump(self):
            if self.phase >= (3 if known_confirm else 2):
                self.status = 0

        def screen(self):
            if self.phase == 0:
                return "Choose your color scheme"
            if self.phase == 1:
                return terms(probe)
            if self.phase == 2:
                return terms(
                    probe,
                    selected="button",
                    button="Continue" if known_confirm else "Unrecognized",
                    confirm=known_confirm,
                )
            return "Loading..."

        def write(self, raw):
            assert raw == b"\r" and self.phase in (0, 2)
            assert self.phase == 0 or known_confirm
            writes.append(raw)
            self.phase += 1

        def close(self):
            return False

        def tmux(self, *args):
            pytest.fail("no composer cursor during setup")

    current = []

    def write(fd, raw):
        assert fd == 99 and raw == b"\x1b[B" and current[0].phase == 1
        writes.append(raw)
        current[0].phase = 2
        return len(raw)

    monkeypatch.setattr(probe.os, "write", write)
    monkeypatch.setitem(
        sys.modules, "tests.native.claude.channel_controller", SimpleNamespace(View=FakeView)
    )
    assert probe.controller() == 1  # no Main/model turn in a fake setup-only execution
    report = json.loads((output / "terms.json").read_text())
    expected = [b"\r", b"\x1b[B"] + ([b"\r"] if known_confirm else [])
    assert writes == expected
    assert report["actions"] == ["theme", "terms_focus"] + (["terms"] if known_confirm else [])
    assert not report["submission"] and report["provider"]["main"] == 0
    assert "error_type" not in report and "cursor_diagnostic" not in report

    assert [x["action"] for x in report["consent_observations"]] == report["actions"]
    assert report["consent_observations"][1]["terms"]["controls"][0]["focused"]
    if known_confirm:
        assert report["consent_observations"][2]["terms"]["controls"][1]["focused"]
