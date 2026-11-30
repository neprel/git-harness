"""Exact observed Terms-row correction and bounded public-control diagnostics; no Native."""

import importlib
import json
import subprocess
from pathlib import Path

import pytest


@pytest.fixture
def probe(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).parent))
    monkeypatch.setattr(subprocess, "Popen", lambda *a, **kw: pytest.fail("no process"))
    module = importlib.import_module("done_probe")
    # Restore delegate functions after each test; old frozen probes stay unchanged.
    monkeypatch.setattr(module.case, "terms_controls", module.case.terms_controls)
    monkeypatch.setattr(module.case, "consent", module.case.consent)
    module.install()
    return module


def frame(probe, button, *, checked=True, hint="enter Confirm", focused=True):
    return "\n".join(
        [
            probe.case.TERMS_HEADER,
            "  " + ("[x] " if checked else "[ ] ") + probe.case.DATA_LABEL,
            ("> " if focused else "  ") + button,
            "↑/↓ Navigate · " + hint,
        ]
    )


@pytest.mark.parametrize(
    "label",
    ["Previous [Done]", "Previous   [Done]", "Previous [ Done ]", "  Previous   [  Done  ]  "],
)
def test_exact_observed_row_conditional_on_fresh_focus_and_hint(probe, label):
    current = frame(probe, label)
    assert probe.case.consent(current, ["theme", "terms_focus"]) == "terms"
    assert probe.case.consent(current, ["theme"]) is None
    assert probe.case.consent(current, ["theme", "terms_focus", "terms"]) is None
    assert probe.case.consent(frame(probe, label, checked=False), ["terms_focus"]) is None
    assert probe.case.consent(frame(probe, label, focused=False), ["terms_focus"]) is None
    assert probe.case.consent(frame(probe, label, hint="enter Toggle"), ["terms_focus"]) is None
    info = probe.controls(current)
    control = next(c for c in info["controls"] if c.get("focused"))
    assert control["kind"] == "button" and control["label"] == "Done"
    assert control["other_label"] == "Previous" and control["bracketed_label"] == "Done"
    assert control["public_control_text"] == current.splitlines()[2]


@pytest.mark.parametrize(
    "label", ["[Previous] Done", "Previous [Cancel]", "Previous [Done] [Delete]", "Previous Done"]
)
def test_unknown_never_confirms_but_public_focused_label_is_visible(probe, label):
    current = frame(probe, label)
    assert probe.case.consent(current, ["terms_focus"]) is None
    control = next(c for c in probe.controls(current)["controls"] if c.get("focused"))
    assert control["kind"] == "unknown" and control["public_control_text"] == "> " + label


def test_public_control_text_is_bounded_and_auth_masked_not_blanket_legal(probe):
    current = frame(probe, "[API key: private-native]")
    current += "\nUnrelated legal body must not be exported"
    exported = json.dumps(probe.case.diagnostic(current))
    assert "private-native" not in exported and "[sensitive line omitted]" in exported
    assert "Unrelated legal body" not in exported
    long = frame(probe, "X" * 81)
    assert "public_control_text" not in json.dumps(probe.controls(long))
    synthetic = current + "\nTASK026_NATIVE_CONTEXT_SEED"
    assert "public_control_text" not in json.dumps(probe.controls(synthetic))
    assert probe.case.consent(synthetic, ["terms_focus"]) is None


@pytest.mark.parametrize("extra", ["Approve command?", "Sign in with Google", "Permission request"])
def test_unsafe_dialog_never_confirms(probe, extra):
    assert (
        probe.case.consent(frame(probe, "Previous [Done]") + "\n" + extra, ["terms_focus"]) is None
    )


def test_host_capsule_guard(probe, monkeypatch):
    monkeypatch.setattr(probe.sys, "platform", "darwin")
    with pytest.raises(AssertionError):
        probe.capsule()
