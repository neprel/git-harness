"""Own fresh first-use readback qualification; no Native or renderer process."""

import importlib
import subprocess
import threading
from pathlib import Path
from types import SimpleNamespace

import pytest


@pytest.fixture
def probe(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).parents[2] / "works"))
    monkeypatch.syspath_prepend(str(Path(__file__).parent))
    monkeypatch.setattr(subprocess, "Popen", lambda *a, **kw: pytest.fail("no process"))
    module = importlib.import_module("readback_probe")
    monkeypatch.setattr(module.prior, "submit_step", module.prior.submit_step)
    monkeypatch.setattr(module.prior.case, "composer", module.prior.case.composer)
    module.install()
    monkeypatch.setattr(
        module.prior.case.psutil, "Process", lambda pid: SimpleNamespace(create_time=lambda: 5)
    )
    return module


def frame(text="", row=2):
    return (
        "Gemini API key\nGemini 3.8 Flash (Low)\n"
        + "\n" * (row - 2)
        + "> "
        + text
        + "\nGemini 3.8 Flash · low\n"
    )


def state_for(probe):
    view = SimpleNamespace(pid=123, birth=5, status=None, master=99, output=b"\x1b[?2004h")
    provider = SimpleNamespace(main_ready=threading.Event())
    writes, state = [], {}

    def write(fd, raw):
        writes.append(raw)
        return len(raw)

    assert probe.prior.submit_step(view, frame(), (2, 2), provider, state, write) == "paste"
    assert len(writes) == 1 and not provider.main_ready.is_set()
    return view, provider, state, writes, write


@pytest.mark.parametrize("physical_x", [0, 29])
def test_own_paste_exact_readback_same_row_one_separate_enter(probe, physical_x):
    from ready_fixture import SEED

    view, provider, state, writes, write = state_for(probe)
    assert (
        probe.prior.submit_step(view, frame(SEED), (physical_x, 2), provider, state, write)
        == "submit"
    )
    assert writes == [b"\x1b[200~" + SEED.encode() + b"\x1b[201~", b"\r"]
    assert provider.main_ready.is_set()
    assert state["strict_readback_oracle"] is (physical_x == 29)
    assert state["submission_scope"] == "controlled_first_use_experiment"
    assert state["observations"][1]["cursor"] == [physical_x, 2]
    assert state["observations"][1]["readback"] is True
    assert (
        probe.prior.submit_step(view, frame(SEED), (physical_x, 2), provider, state, write) is None
    )
    assert len(writes) == 2


@pytest.mark.parametrize(
    "bad",
    [
        "partial",
        "row",
        "mode",
        "approval",
        "busy",
        "duplicate",
        "origin",
        "failed",
        "wrong_model",
        "column",
    ],
)
def test_no_submit_for_unqualified_current_readback(probe, bad):
    from ready_fixture import SEED

    view, provider, state, writes, write = state_for(probe)
    current, cursor = frame(SEED), (0, 2)
    if bad == "column":
        cursor = (1, 2)
    elif bad == "partial":
        current = frame(SEED[:-1])
    elif bad == "row":
        current, cursor = frame(SEED, 3), (0, 3)
    elif bad == "mode":
        view.output += b"\x1b[?2004l"
    elif bad == "approval":
        current += "Approve command?"
    elif bad == "busy":
        current += "esc to interrupt"
    elif bad == "duplicate":
        current += "> " + SEED
    elif bad == "origin":
        state.pop("observations")
    elif bad == "failed":
        state["input_failed"] = True
    elif bad == "wrong_model":
        current = current.replace("Gemini 3.8 Flash · low", "another model")
    assert probe.prior.submit_step(view, current, cursor, provider, state, write) is None
    assert len(writes) == 1 and not provider.main_ready.is_set()


def test_changed_native_owner_refuses_enter(probe):
    from ready_fixture import SEED

    view, provider, state, writes, write = state_for(probe)
    view.birth = 6
    with pytest.raises(ValueError, match="parent changed"):
        probe.prior.submit_step(view, frame(SEED), (0, 2), provider, state, write)
    assert len(writes) == 1 and not provider.main_ready.is_set()


def test_empty_composer_still_requires_actual_initial_cursor(probe):
    for x in (0, 1, 3):
        assert not probe.composer(frame(), (x, 2), b"\x1b[?2004h")
    assert probe.composer(frame(), (2, 2), b"\x1b[?2004h")
