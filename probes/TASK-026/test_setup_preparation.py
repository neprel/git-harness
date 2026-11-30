"""Setup-order regression with the real Python controller and synthetic renderer."""

import ast
import importlib
import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest


@pytest.fixture
def probe(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).parent))
    monkeypatch.setattr(subprocess, "Popen", lambda *a, **kw: pytest.fail("no process"))
    return importlib.import_module("setup_probe")


@pytest.mark.parametrize(
    "x,y,valid", [(0, 0, True), (119, 39, True), (120, 0, False), (0, 40, False), (-1, 0, False)]
)
def test_same_real_shared_cursor_guard_and_recorded_coordinates(probe, x, y, valid):
    # Execute the actual preserved method, not a rewritten fake of its guard.
    path = Path(__file__).parents[2] / "works/tests/native/claude/channel_controller.py"
    tree = ast.parse(path.read_text())
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "Renderer")
    method = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "cursor")
    namespace = {}
    exec(compile(ast.Module(body=[method], type_ignores=[]), str(path), "exec"), namespace)
    renderer = SimpleNamespace(tmux=lambda *args: f"{x} {y}\n")
    report = {}
    if valid:
        assert namespace["cursor"](renderer) == probe.read_cursor(renderer, report) == (x, y)
    else:
        with pytest.raises(ValueError):
            namespace["cursor"](renderer)
        with pytest.raises(ValueError):
            probe.read_cursor(renderer, report)
    assert report == {"cursor_diagnostic": {"x": x, "y": y, "within_fixed_geometry": valid}}


@pytest.mark.parametrize("raw", ["private raw cursor text", "1 2 3", "999999 0", "1.5 2"])
def test_numeric_diagnostic_never_retains_unrecognized_text(probe, raw):
    report = {}
    with pytest.raises(ValueError):
        probe.read_cursor(SimpleNamespace(tmux=lambda *args: raw), report)
    assert report == {"cursor_diagnostic": {"status": "invalid numeric format"}}


def test_actual_footer_candidate_without_invented_parentheses(probe):
    frame = "Gemini API key\nGemini 3.8 Flash · low\n❯ \n"
    assert probe.composer(frame, (2, 2), b"\x1b[?2004h")
    assert not probe.composer(frame.replace("· low", "(Low)"), (2, 2), b"\x1b[?2004h")
    assert not probe.composer(frame + "Choose your color scheme", (2, 2), b"\x1b[?2004h")


@pytest.mark.parametrize("candidate", [True, False])
def test_real_controller_consent_precedes_cursor_error_without_prompt(
    probe, monkeypatch, tmp_path, candidate
):
    root, output = tmp_path / "private", tmp_path / "evidence"
    output.mkdir()
    monkeypatch.setattr(probe, "ROOT", root)
    monkeypatch.setattr(probe, "OUTPUT", output)
    monkeypatch.setattr(probe, "guard", lambda: None)
    monkeypatch.setattr(probe.resource, "setrlimit", lambda *args: None)
    monkeypatch.setattr(probe.psutil, "Process", lambda pid: SimpleNamespace(create_time=lambda: 5))
    events = []

    class FakeView:
        pid, birth, master = 123, 5, 99
        status = None
        output = b""

        def __init__(self, argv, environment, cwd):
            assert "--prompt-interactive" not in argv
            self.renderer = self
            self.accepted_theme = False

        def pump(self):
            if self.accepted_theme and not candidate:
                self.status = 0

        def screen(self):
            if not self.accepted_theme:
                return "Choose your color scheme\nGemini 3.8 Flash · low"
            return "Gemini API key\nGemini 3.8 Flash · low\n❯ \n" if candidate else "Loading..."

        def write(self, raw):
            assert raw == b"\r" and not self.accepted_theme
            events.append("normal_theme_consent")
            self.accepted_theme = True

        def tmux(self, *args):
            assert self.accepted_theme, "cursor must not gate normal setup consent"
            events.append("composer_cursor")
            return "120 40\n"

        def close(self):
            forced = self.status is None
            self.status = -9 if forced else self.status
            return forced

    monkeypatch.setitem(
        sys.modules, "tests.native.claude.channel_controller", SimpleNamespace(View=FakeView)
    )
    assert probe.controller() == 1
    report = json.loads((output / "setup.json").read_text())
    if candidate:
        assert events == ["normal_theme_consent", "composer_cursor"]
        assert report["stage"] == "composer_cursor" and report["error_type"] == "ValueError"
        assert report["cursor_diagnostic"] == {"x": 120, "y": 40, "within_fixed_geometry": False}
        assert report["forced"] and report["exit"] == -9
    else:
        assert events == ["normal_theme_consent"]
        assert report["stage"] == "waiting_composer"
        assert "error_type" not in report and "cursor_diagnostic" not in report
    assert report["actions"] == ["theme"] and not report["submission"]
    assert report["provider"] == {
        "discovery": 0,
        "main": 0,
        "requests": [],
        "rejected": [],
        "auxiliary_negative": [],
    }
