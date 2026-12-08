"""Explicit opt-in real tmux renderer checks; no coding client is launched."""

import os
import re
import shutil
import sys
import time
from pathlib import Path

import pytest

from tests.native.claude import channel_controller as controller

pytestmark = pytest.mark.native
TMUX = shutil.which("tmux")


@pytest.fixture(autouse=True)
def renderer_tool_path(isolated_environment, monkeypatch):
    assert TMUX, "explicit renderer checks require existing tmux"
    monkeypatch.setenv("PATH", str(Path(TMUX).parent) + os.pathsep + os.defpath)


def test_output_renderer_query_replies_cannot_echo_into_current_frame(tmp_path):
    tmux = shutil.which("tmux")
    assert tmux
    home = tmp_path / "renderer-home"
    home.mkdir()
    environment = {
        "HOME": str(home),
        "PATH": str(Path(tmux).parent) + os.pathsep + os.defpath,
        "TERM": "xterm-256color",
    }
    renderer = controller.Renderer(environment)
    try:
        renderer.feed(b"\x1b[2J\x1b[HBEFORE QUERY\r\n\x1b[>0q\x1b[c")
        time.sleep(0.1)
        first = renderer.capture()
        assert "BEFORE QUERY" in first
        assert "tmux" not in first and "^[" not in first
        renderer.feed("\x1b[2J\x1b[HDo you want to use this API key?\r\n Yes\r\n❯No\r\n".encode())
        time.sleep(0.1)
        second = renderer.capture()
        assert "DoyouwanttousethisAPIkey?" in "".join(second.split())
        assert "❯No" in second and "BEFORE QUERY" not in second
        split = controller.FIXED[:-1].encode() + b"\r\x1b[26C" + controller.FIXED[-1:].encode()
        assert controller.FIXED not in controller.plain(split)
        renderer.feed(b"\x1b[2J\x1b[H" + split)
        time.sleep(0.1)
        assert controller.FIXED in renderer.capture()
        # LF from Native's PTY retains its column. A second ONLCR stage would
        # reset it and lose the prefix used by later incremental updates.
        renderer.feed(b"\x1b[2J\x1b[HKEEP\nTAIL")
        time.sleep(0.1)
        assert renderer.capture().splitlines()[:2] == ["KEEP", "    TAIL"]
        assert renderer.cursor() == (8, 1)
        renderer.feed(b"\x1b[1A\r\x1b[4C_PREFIX")
        time.sleep(0.1)
        assert renderer.capture().splitlines()[:2] == ["KEEP_PREFIX", "    TAIL"]
        assert renderer.cursor() == (11, 0)
    finally:
        renderer.close()


def test_current_plain_pty_is_separate_from_cat_only_renderer(tmp_path):
    tmux = shutil.which("tmux")
    assert tmux, "existing tmux test renderer required; do not install automatically"
    home = tmp_path / "renderer-home"
    home.mkdir()
    env = {
        "HOME": str(home),
        "PATH": str(Path(tmux).parent) + os.pathsep + os.defpath,
        "TERM": "xterm-256color",
    }
    code = (
        "import os,tty;tty.setraw(0);"
        "os.write(1,b'\\x1b[2J\\x1b[HOLD WARNING\\r\\n');"
        "os.write(1,('TTY='+os.ttyname(0)+'\\r\\n').encode());"
        "assert os.read(0,1)==b'1';"
        "os.write(1,b'\\x1b[2J\\x1b[HNEW FRAME\\r\\n');"
        "assert os.read(0,5)==b'/exit';"
        "os.write(1,b'/exit');assert os.read(0,1)==b'\\r'"
    )
    view = controller.View([sys.executable, "-I", "-B", "-c", code], env, tmp_path)
    try:
        while "OLD WARNING" not in view.screen():
            view.pump()
        frame = view.screen()
        tty = re.search(r"TTY=(\S+)", frame)
        assert tty is not None
        renderer_tty = view.renderer.tmux(
            "display-message", "-p", "-t", "render", "#{pane_tty}"
        ).strip()
        assert tty[1] != renderer_tty
        view.write(b"1")
        frame = ""
        while "NEW FRAME" not in frame:
            frame = view.screen()
        assert "NEW FRAME" in frame and "OLD WARNING" not in frame
        view.write(b"/exit")
        while "/exit" not in view.screen():
            view.pump()
        view.write(b"\r")
        while view.status is None:
            view.pump()
        assert view.status == 0
    finally:
        assert not view.close()
