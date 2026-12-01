"""Real byte writes and inherited View restriction; never executes Native."""

import os
import sys
from pathlib import Path
from types import SimpleNamespace

import psutil
import pytest

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).resolve().parents[2] / "works")]
from identity_oracle import command_step  # noqa: E402

FRAME = "Gemini API key\n> \nGemini 3.1 Pro · low"


@pytest.fixture
def endpoint():
    reader, writer = os.pipe()
    os.set_blocking(reader, False)
    v = SimpleNamespace(
        pid=os.getpid(), birth=psutil.Process().create_time(), output=b"\x1b[?2004h", master=writer
    )
    try:
        yield v, reader
    finally:
        os.close(writer)
        os.close(reader)


def no_bytes(reader):
    with pytest.raises(BlockingIOError):
        os.read(reader, 1024)


def test_real_command_bytes_then_exact_readback_separate_enter_once(endpoint):
    v, reader = endpoint
    state = {}
    command_step(v, FRAME, (2, 1), "/fork", state)
    assert os.read(reader, 1024) == b"\x1b[200~/fork\x1b[201~"
    command_step(v, FRAME, (2, 1), "/fork", state)
    no_bytes(reader)
    shown = FRAME.replace("> ", "> /fork")
    command_step(v, shown, (0, 1), "/fork", state)
    assert os.read(reader, 1024) == b"\r"
    command_step(v, shown, (0, 1), "/fork", state)
    no_bytes(reader)


@pytest.mark.parametrize(
    "frame,cursor",
    [(FRAME + "\napprove", (2, 1)), (FRAME.replace("3.1", "unknown"), (2, 1)), (FRAME, (0, 1))],
)
def test_no_input_for_modal_unknown_layout_or_nonempty_cursor(endpoint, frame, cursor):
    v, reader = endpoint
    command_step(v, frame, cursor, "/clear", {})
    no_bytes(reader)


def test_original_birth_change_refuses_input(endpoint):
    v, reader = endpoint
    v.birth -= 1
    with pytest.raises(AssertionError):
        command_step(v, FRAME, (2, 1), "/clear", {})
    no_bytes(reader)


def test_actual_base_view_refuses_command_before_any_write(endpoint):
    from tests.native.claude.channel_controller import View

    v, reader = endpoint
    with pytest.raises(ValueError, match="unexpected fixture terminal input"):
        View.write(v, b"\x1b[200~/fork\x1b[201~")
    no_bytes(reader)


def test_partial_command_write_fails_without_retry(endpoint, monkeypatch):
    v, _ = endpoint
    attempted = []

    def partial(fd, raw):
        attempted.append(raw)
        return len(raw) - 1

    monkeypatch.setattr(os, "write", partial)
    state = {}
    with pytest.raises(OSError, match="partial command paste; no retry"):
        command_step(v, FRAME, (2, 1), "/clear", state)
    assert attempted == [b"\x1b[200~/clear\x1b[201~"] and not state.get("pasted")


def test_exact_completion_tab_once_then_ordinary_readback_enter(endpoint):
    v, reader = endpoint
    state = {}
    command_step(v, FRAME, (2, 1), "/fork", state)
    os.read(reader, 1024)
    menu = (
        "Gemini API key\n> /fork\n↑/↓ Navigate · enter Select · tab Complete\n"
        "esc to cancel     Gemini 3.1 Pro · low"
    )
    command_step(v, menu, (7, 1), "/fork", state)
    assert os.read(reader, 1024) == b"\t"
    assert state["completion_requested"] and not state.get("submitted")
    command_step(v, menu, (7, 1), "/fork", state)
    no_bytes(reader)
    ordinary = FRAME.replace("> ", "> /fork ")
    command_step(v, ordinary, (8, 1), "/fork", state)
    assert os.read(reader, 1024) == b"\r" and state["submitted"]


@pytest.mark.parametrize(
    "changed", ["approve", "permission request", "esc to interrupt", "onboarding"]
)
def test_completion_hint_never_authorizes_another_modal(endpoint, changed):
    v, reader = endpoint
    state = {"pasted": True}
    menu = (
        "Gemini API key\n> /fork\n↑/↓ Navigate · enter Select · tab Complete\n"
        "esc to cancel     Gemini 3.1 Pro · low\n" + changed
    )
    command_step(v, menu, (7, 1), "/fork", state)
    no_bytes(reader)
    assert not state.get("completion_requested") and not state.get("submitted")


def test_identity_outcome_compares_immediate_prior_without_assuming_empty_clear():
    from identity_oracle import changed_identity

    prior = {
        "process": {"pid": 10, "created_at": 1},
        "cwd": "/work",
        "home": "/home",
        "target": "/work/session.json",
        "generation": "one",
        "native_id": "old",
    }
    for new_id in ["", "another"]:
        assert changed_identity(prior, {**prior, "generation": "two", "native_id": new_id})
    assert not changed_identity(prior, prior)
    assert not changed_identity(prior, {**prior, "native_id": "another"})
    assert not changed_identity(
        prior,
        {
            **prior,
            "generation": "two",
            "native_id": "another",
            "process": {"pid": 99, "created_at": 1},
        },
    )
