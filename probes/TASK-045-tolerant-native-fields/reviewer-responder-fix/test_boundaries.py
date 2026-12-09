import os
import socket
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).parents[3] / "works"))
from tests.native.claude.channel_controller import Renderer, View


@pytest.mark.parametrize("split", range(1, len(b"\x1b[40;120R")))
def test_every_cursor_report_split_with_unrelated_modes_and_real_nonblocking_fd(split):
    reader, writer = socket.socketpair()
    reader.setblocking(False)
    renderer = Renderer.__new__(Renderer)
    renderer.reader, renderer.report_pending = reader.fileno(), b""
    reply = b"\x1b[40;120R"
    try:
        writer.sendall(b"\x1b[?2026;1$y" + reply[:split])
        assert renderer.cursor_reports() == ()
        pending = renderer.report_pending
        assert renderer.cursor_reports() == ()
        assert renderer.report_pending == pending
        writer.sendall(reply[split:] + b"\x1b[?1;2c\x1b[1;3R")
        assert renderer.cursor_reports() == (reply, b"\x1b[1;3R")
        assert renderer.report_pending == b""
        assert renderer.cursor_reports() == ()
    finally:
        reader.close()
        writer.close()


def test_short_reply_write_fails_without_recording_full_answer(monkeypatch):
    view = View.__new__(View)
    view.master, view.output, view.answered_dsr, view.status = 99, bytearray(b"\x1b[6n"), 0, 0
    view.renderer = SimpleNamespace(cursor_reports=lambda: (b"\x1b[1;3R",))
    monkeypatch.setattr("tests.native.claude.channel_controller.select.select", lambda *a: ([], [], []))
    monkeypatch.setattr(os, "write", lambda fd, value: len(value) - 1)
    with pytest.raises(ValueError, match="write is incomplete"):
        view.pump()
    assert view.answered_dsr == 0
