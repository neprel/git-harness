"""Individual button focus, two distinct observed navigation states; no Native."""

import importlib
import json
import subprocess
from pathlib import Path

import pytest


@pytest.fixture
def probe(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).parent))
    monkeypatch.setattr(subprocess, "Popen", lambda *a, **kw: pytest.fail("no process"))
    module = importlib.import_module("focus_probe")
    monkeypatch.setattr(module.case, "terms_controls", module.case.terms_controls)
    monkeypatch.setattr(module.case, "consent", module.case.consent)
    module.install()
    return module


def screen(probe, row, *, data_focus=False, checked=True, hint="enter Confirm"):
    return "\n".join(
        [
            probe.case.TERMS_HEADER,
            ("> " if data_focus else "  ")
            + ("[x] " if checked else "[ ] ")
            + probe.case.DATA_LABEL,
            row,
            "↑/↓ Navigate · " + hint,
        ]
    )


def test_two_distinct_focus_moves_not_retry_and_no_enter_on_previous(probe):
    initial = screen(probe, "     Previous       [Done]", data_focus=True, hint="enter Toggle")
    previous = screen(probe, "  >  Previous       [Done]")
    assert probe.case.consent(initial, ["theme"]) == "terms_focus"
    assert probe.case.consent(previous, ["theme", "terms_focus"]) == "terms_focus"
    assert probe.case.consent(previous, ["theme", "terms_focus", "terms_focus"]) is None
    assert probe.case.consent(initial, ["terms_focus", "terms_focus"]) is None
    focused = next(c for c in probe.controls(previous)["controls"] if c.get("focused"))
    assert focused["marker_before"] == focused["label"] == "Previous"
    assert focused["other_label"] == "Done" and focused["marker_column"] == 2


@pytest.mark.parametrize("row", ["[Previous] > Done", "Previous > [Done]", "Previous   > Done"])
def test_new_individual_marker_before_done_after_second_move(probe, row):
    current = screen(probe, row)
    assert probe.case.consent(current, ["terms_focus", "terms_focus"]) == "terms"
    assert probe.case.consent(current, ["terms_focus"]) is None
    assert probe.case.consent(current, ["terms_focus", "terms_focus", "terms"]) is None
    assert (
        probe.case.consent(screen(probe, row, checked=False), ["terms_focus", "terms_focus"])
        is None
    )
    assert (
        probe.case.consent(screen(probe, row, hint="enter Toggle"), ["terms_focus", "terms_focus"])
        is None
    )
    focused = next(c for c in probe.controls(current)["controls"] if c.get("focused"))
    assert focused["marker_before"] == focused["label"] == "Done"
    assert focused["marker_column"] == row.index(">") and focused["column"] == row.index("Done")


@pytest.mark.parametrize(
    "row",
    [
        "> [Previous] Done",
        "> Previous [Done]",
        "Previous [Done]",
        "Previous > Done [Delete]",
        "> Previous > Done",
        "> Something else",
    ],
)
def test_brackets_row_marker_extra_and_unknown_do_not_confirm(probe, row):
    assert probe.case.consent(screen(probe, row), ["terms_focus", "terms_focus"]) is None


def test_all_public_footer_text_retained_auth_and_legal_body_not_exported(probe):
    current = screen(probe, "> Previous [Done]", hint="tab Switch · enter Confirm")
    current += (
        "\nUnrelated legal body\n  ←/→ Native public hint\n  enter CSRF token: private-native"
    )
    value = probe.controls(current)
    exported = json.dumps(value)
    assert "tab Switch" in exported and "Native public hint" in exported
    assert "Unrelated legal body" not in exported and "private-native" not in exported
    assert "[sensitive line omitted]" in exported
    assert probe.case.consent(current + "\nSign in with Google", ["terms_focus"]) is None


@pytest.mark.parametrize("new_done_focus", [True, False])
def test_real_controller_second_down_and_only_new_individual_done_confirm(
    probe, monkeypatch, tmp_path, new_done_focus
):
    import sys
    from types import SimpleNamespace

    root, output = tmp_path / "private", tmp_path / "evidence"
    output.mkdir()
    monkeypatch.setattr(probe.case, "ROOT", root)
    monkeypatch.setattr(probe.case, "OUTPUT", output)
    monkeypatch.setattr(probe.case, "guard", lambda: None)
    monkeypatch.setattr(probe.case.resource, "setrlimit", lambda *a: None)
    monkeypatch.setattr(
        probe.case.psutil, "Process", lambda pid: SimpleNamespace(create_time=lambda: 5)
    )
    writes, current = [], []

    class FakeView:
        pid, birth, master = 123, 5, 99
        status, output = None, b""

        def __init__(self, *args):
            self.phase, self.renderer = 0, self
            current.append(self)

        def pump(self):
            if self.phase >= (4 if new_done_focus else 3):
                self.status = 0

        def screen(self):
            if self.phase == 0:
                return "Choose your color scheme"
            if self.phase == 1:
                return screen(probe, "Previous [Done]", data_focus=True, hint="enter Toggle")
            if self.phase == 2 or not new_done_focus:
                return screen(probe, "> Previous [Done]")
            if self.phase == 3:
                return screen(probe, "[Previous] > Done")
            return "Loading..."

        def write(self, raw):
            assert raw == b"\r" and self.phase in (0, 3)
            assert self.phase == 0 or new_done_focus
            writes.append(raw)
            self.phase += 1

        def close(self):
            return False

        def tmux(self, *args):
            pytest.fail("no composer cursor during setup")

    def write(fd, raw):
        assert fd == 99 and raw == b"\x1b[B" and current[0].phase in (1, 2)
        writes.append(raw)
        current[0].phase += 1
        return 3

    monkeypatch.setattr(probe.case.os, "write", write)
    monkeypatch.setitem(
        sys.modules, "tests.native.claude.channel_controller", SimpleNamespace(View=FakeView)
    )
    assert probe.case.controller() == 1  # no model turn in fake setup-only execution
    report = json.loads((output / "terms.json").read_text())
    assert writes == [b"\r", b"\x1b[B", b"\x1b[B"] + ([b"\r"] if new_done_focus else [])
    assert report["actions"] == ["theme", "terms_focus", "terms_focus"] + (
        ["terms"] if new_done_focus else []
    )
    assert not report["submission"] and report["provider"]["main"] == 0
    assert "error_type" not in report
    assert report["consent_observations"][2]["terms"]["controls"][1]["marker_before"] == "Previous"
    if new_done_focus:
        assert report["consent_observations"][3]["terms"]["controls"][1]["marker_before"] == "Done"
