"""Private test-owned Native tmux pane; never operates on agent/host panes."""

import os
import shlex
import signal
import subprocess
import tempfile
import time
from pathlib import Path

import psutil


class NativeTmuxView:
    def __init__(self, argv, environment, cwd):
        from tests.native.claude.channel_controller import View

        self.environment = environment
        self.temporary = tempfile.TemporaryDirectory(prefix="task026-native-", dir="/tmp")
        self.socket = Path(self.temporary.name) / "sock"
        self.client = None
        try:
            self.tmux(
                "-f",
                "/dev/null",
                "new-session",
                "-d",
                "-s",
                "native",
                "-x",
                "120",
                "-y",
                "40",
                "-c",
                str(cwd),
                "exec " + shlex.join(argv),
                create=True,
            )
            self.tmux("set-option", "-t", "native", "status", "off")
            pane, raw_pid = self.tmux(
                "display-message", "-p", "-t", "native", "#{pane_id} #{pane_pid}"
            ).split()
            self.pane, self.pid = pane, int(raw_pid)
            process = psutil.Process(self.pid)
            self.birth = process.create_time()
            until = time.monotonic() + 2
            while process.exe() != str(Path(argv[0]).resolve()):
                if time.monotonic() >= until:
                    raise RuntimeError("private Native pane executable did not appear")
                time.sleep(0.01)
            self.client = View(
                [
                    "/usr/bin/tmux",
                    "-u",
                    "-N",
                    "-S",
                    str(self.socket),
                    "attach-session",
                    "-t",
                    "native",
                ],
                environment,
                cwd,
            )
            self.facts = {
                "socket": str(self.socket),
                "pane_id": self.pane,
                "native_pid": self.pid,
                "native_birth": self.birth,
                "attached_client_pid": self.client.pid,
                "native_executable_verified": True,
                "native_pid_differs_from_client": self.pid != self.client.pid,
                "native_pane_environment": process.environ().get("TMUX_PANE") == self.pane,
                "native_cwd": process.cwd(),
            }
            assert self.facts["native_pid_differs_from_client"]
            assert self.facts["native_pane_environment"]
            assert self.facts["native_cwd"] == str(cwd)
        except BaseException:
            self.close()
            raise

    def tmux(self, *arguments, create=False):
        result = subprocess.run(
            [
                "/usr/bin/tmux",
                "-u",
                *([] if create else ["-N"]),
                "-S",
                str(self.socket),
                *arguments,
            ],
            env=self.environment,
            capture_output=True,
            timeout=2,
        )
        if result.returncode:
            raise RuntimeError("private Native tmux operation failed")
        return result.stdout.decode()

    @property
    def master(self):
        return self.client.master

    @property
    def output(self):
        return self.client.output

    @property
    def renderer(self):
        return self.client.renderer

    @property
    def status(self):
        return self.client.status

    def pump(self):
        return self.client.pump()

    def screen(self):
        return self.client.screen()

    def write(self, raw):
        return self.client.write(raw)

    def close(self):
        forced = False
        if hasattr(self, "pid"):
            try:
                process = psutil.Process(self.pid)
                if process.create_time() == self.birth and process.status() != psutil.STATUS_ZOMBIE:
                    if os.getpgid(self.pid) != self.pid:
                        raise RuntimeError("private Native pane process group changed")
                    forced = True
                    os.killpg(self.pid, signal.SIGKILL)
            except psutil.NoSuchProcess:
                pass
        if self.client:
            self.client.close()
        subprocess.run(
            ["/usr/bin/tmux", "-N", "-S", str(self.socket), "kill-server"],
            env=self.environment,
            capture_output=True,
            timeout=2,
        )
        self.temporary.cleanup()
        return forced
