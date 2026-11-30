"""Focused one-Right/source-correlated selection and actual controller I/O tests."""

import importlib
import json
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest


@pytest.fixture
def probe(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).parent))
    monkeypatch.setattr(subprocess, "Popen", lambda *a, **kw: pytest.fail("no process"))
    module = importlib.import_module("right_probe")
    monkeypatch.setattr(module.case, "terms_controls", module.case.terms_controls)
    monkeypatch.setattr(module.case, "consent", module.case.consent)
    module.install()
    return module


def screen(probe, row, *, data_focus=False, checked=True, hint="enter Confirm"):
    return "\n".join(
        [
            probe.TERMS_HEADER,
            ("> " if data_focus else "  ")
            + ("[x] " if checked else "[ ] ")
            + probe.case.DATA_LABEL,
            row,
            "↑/↓ Navigate · " + hint,
        ]
    )


def test_one_down_then_source_right_not_repeated_down(probe):
    checkbox = screen(probe, "Previous [Done]", data_focus=True, hint="enter Toggle")
    previous = screen(probe, "> Previous [Done]")
    assert probe.consent(checkbox, []) == "terms_focus"
    assert probe.consent(previous, ["theme", "terms_focus"]) == "terms_right"
    assert probe.consent(previous, ["terms_focus", "terms_right"]) is None
    assert probe.consent(previous, ["terms_focus", "terms_focus"]) is None


@pytest.mark.parametrize("row", ["[Previous] > Done", "Previous > [Done]", "> [Previous] Done"])
def test_new_selection_after_right_and_all_prior_gates(probe, row):
    current = screen(probe, row)
    actions = ["terms_focus", "terms_right"]
    assert probe.consent(current, actions) == "terms"
    assert probe.consent(current, ["terms_focus"]) is None
    assert probe.consent(current, ["terms_right"]) is None
    assert probe.consent(current, actions + ["terms"]) is None
    assert probe.consent(screen(probe, row, checked=False), actions) is None
    assert probe.consent(screen(probe, row, hint="enter Toggle"), actions) is None
    assert probe.consent(current + "\nSign in with Google", actions) is None


@pytest.mark.parametrize(
    "row", ["> Previous [Done]", "Previous [Done]", "> [Previous] Done [Extra]", "> Unknown"]
)
def test_unchanged_extra_unknown_never_confirm(probe, row):
    assert probe.consent(screen(probe, row), ["terms_focus", "terms_right"]) is None


def test_sgr_snapshot_is_short_public_row_only_and_does_not_authorize_input(probe):
    frame = screen(probe, "> Previous [Done]")
    renderer = SimpleNamespace(tmux=lambda *args: "\x1b[1m> Previous\x1b[0m [Done]\n")
    value = probe.public_style(renderer, frame)
    assert value["available"] and value["row"] == 2
    assert value["public_text"] == "> Previous [Done]"
    assert value["spans"] == [
        {"start": 0, "end": 10, "sgr": [1]},
        {"start": 10, "end": 17, "sgr": [0]},
    ]
    assert "\x1b" not in json.dumps(value)
    assert probe.consent(frame, ["terms_focus", "terms_right"]) is None
    bad = SimpleNamespace(tmux=lambda *args: "different private data\n")
    assert not probe.public_style(bad, frame)["available"]
    assert not probe.public_style(renderer, frame + "\nTASK026_NATIVE_CONTEXT_SEED")["available"]


@pytest.mark.parametrize("new_selection", [True, False])
def test_actual_controller_one_right_then_conditional_enter_no_model(
    probe, monkeypatch, tmp_path, new_selection
):
    import sys

    root, output = tmp_path / "private", tmp_path / "evidence"
    output.mkdir()
    monkeypatch.setattr(probe, "ROOT", root)
    monkeypatch.setattr(probe, "OUTPUT", output)
    monkeypatch.setattr(probe, "guard", lambda: None)
    monkeypatch.setattr(probe.resource, "setrlimit", lambda *a: None)
    monkeypatch.setattr(probe.psutil, "Process", lambda pid: SimpleNamespace(create_time=lambda: 5))
    writes, current = [], []

    class FakeView:
        pid, birth, master = 123, 5, 99
        status, output = None, b""

        def __init__(self, *args):
            self.phase, self.renderer = 0, self
            current.append(self)

        def pump(self):
            if self.phase >= (4 if new_selection else 3):
                self.status = 0

        def screen(self):
            if self.phase == 0:
                return "Choose your color scheme"
            if self.phase == 1:
                return screen(probe, "Previous [Done]", data_focus=True, hint="enter Toggle")
            if self.phase == 2 or not new_selection:
                return screen(probe, "> Previous [Done]")
            if self.phase == 3:
                return screen(probe, "> [Previous] Done")
            return "Loading..."

        def capture(self):
            return self.screen()

        def tmux(self, *args):
            assert args[:2] == ("capture-pane", "-p")
            return self.screen().splitlines()[int(args[-1])] + "\n"

        def write(self, raw):
            assert raw == b"\r" and self.phase in (0, 3)
            assert self.phase == 0 or new_selection
            writes.append(raw)
            self.phase += 1

        def close(self):
            return False

    def write(fd, raw):
        phase = current[0].phase
        assert fd == 99 and ((phase == 1 and raw == b"\x1b[B") or (phase == 2 and raw == b"\x1b[C"))
        writes.append(raw)
        current[0].phase += 1
        return 3

    monkeypatch.setattr(probe.os, "write", write)
    monkeypatch.setitem(
        sys.modules, "tests.native.claude.channel_controller", SimpleNamespace(View=FakeView)
    )
    assert probe.controller() == 1
    report = json.loads((output / "terms.json").read_text())
    assert writes == [b"\r", b"\x1b[B", b"\x1b[C"] + ([b"\r"] if new_selection else [])
    assert report["actions"] == ["theme", "terms_focus", "terms_right"] + (
        ["terms"] if new_selection else []
    )
    assert not report["submission"] and report["provider"]["main"] == 0
    assert "error_type" not in report and report["public_styles"]
