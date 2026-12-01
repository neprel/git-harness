"""A real child is reaped during either terminal observation; no post-exit action."""

import subprocess
import sys
import threading
import time
from pathlib import Path
from types import SimpleNamespace

import psutil
import pytest

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).resolve().parents[2] / "works")]
from tools_probe import pump  # noqa: E402


@pytest.mark.parametrize("reaped_by", ["pump", "screen"])
def test_normal_reaped_child_does_not_trigger_post_exit_owner_check(reaped_by):
    class RealChildView:
        def __init__(self):
            self.child = subprocess.Popen([sys.executable, "-c", "pass"])
            self.pid = self.child.pid
            self.birth = psutil.Process(self.pid).create_time()
            self.status, self.output = None, b""

        def pump(self):
            if reaped_by == "pump":
                self.status = self.child.wait(timeout=3)

        def screen(self):
            assert reaped_by == "screen"
            self.status = self.child.wait(timeout=3)
            return "TASK026_OWNED_LAST_FRAME"

        def close(self):
            assert self.child.poll() == 0
            return False

    phase = {}
    view = RealChildView()
    callback = []
    pump(
        view,
        phase,
        time.monotonic() + 4,
        SimpleNamespace(refused=threading.Event()),
        lambda frame: callback.append(frame),
    )
    assert not callback
    assert phase["exit_before_cleanup"] == 0 and phase["forced"] is False
