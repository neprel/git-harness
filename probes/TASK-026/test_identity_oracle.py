"""Controlled physical input refuses wrong view/modal/cursor; no Native."""

import os
import sys
from pathlib import Path
from types import SimpleNamespace

import psutil
import pytest

sys.path.insert(0, str(Path(__file__).parent))
from identity_oracle import command_step  # noqa: E402

FRAME = "Gemini API key\n> \nGemini 3.1 Pro · low"


def view():
    sent = []
    return SimpleNamespace(
        pid=os.getpid(),
        birth=psutil.Process().create_time(),
        output=b"\x1b[?2004h",
        write=sent.append,
    ), sent


def test_command_paste_then_exact_readback_then_separate_enter_once():
    v, sent = view()
    state = {}
    command_step(v, FRAME, (2, 1), "/fork", state)
    assert sent == [b"\x1b[200~/fork\x1b[201~"]
    command_step(v, FRAME, (2, 1), "/fork", state)
    assert len(sent) == 1
    shown = FRAME.replace("> ", "> /fork")
    command_step(v, shown, (0, 1), "/fork", state)
    assert sent == [b"\x1b[200~/fork\x1b[201~", b"\r"]
    command_step(v, shown, (0, 1), "/fork", state)
    assert len(sent) == 2


@pytest.mark.parametrize(
    "frame,cursor",
    [(FRAME + "\napprove", (2, 1)), (FRAME.replace("3.1", "unknown"), (2, 1)), (FRAME, (0, 1))],
)
def test_no_input_for_modal_unknown_layout_or_nonempty_cursor(frame, cursor):
    v, sent = view()
    command_step(v, frame, cursor, "/clear", {})
    assert sent == []


def test_original_birth_change_refuses_input():
    v, sent = view()
    v.birth -= 1
    with pytest.raises(AssertionError):
        command_step(v, FRAME, (2, 1), "/clear", {})
    assert sent == []
