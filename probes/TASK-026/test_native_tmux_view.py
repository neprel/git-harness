"""Private tmux process binding plumbing; no Native executable or inference."""

import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from native_tmux_view import NativeTmuxView  # noqa: E402


def test_private_native_pane_keeps_actual_process_distinct_from_attached_client(tmp_path):
    environment = {"HOME": str(tmp_path), "PATH": "/usr/bin:/bin", "TERM": "xterm-256color"}
    view = NativeTmuxView(
        [
            str(Path(sys.executable).resolve()),
            "-u",
            "-c",
            "import time;print('TASK026_PRIVATE_PANE_READY',flush=True);time.sleep(30)",
        ],
        environment,
        tmp_path,
    )
    socket = view.socket
    try:
        until = time.monotonic() + 3
        while time.monotonic() < until:
            if "TASK026_PRIVATE_PANE_READY" in view.screen():
                break
        else:
            raise AssertionError("private pane output did not reach attached terminal")
        assert view.facts["native_pid_differs_from_client"]
        assert view.facts["native_pane_environment"]
        assert view.tmux("display-message", "-p", "-t", view.pane, "#{pane_pid}").strip() == str(
            view.pid
        )
        assert os.getpgid(view.pid) == view.pid
    finally:
        assert view.close()
    assert not socket.exists()
