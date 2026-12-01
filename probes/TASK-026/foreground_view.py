"""Test-owned public run PTY; bind actual Native descendant separately from CLI."""

import time
from pathlib import Path

import psutil


class ForegroundView:
    def __init__(self, argv, environment, cwd, client, *, native_cwd=None):
        from tests.native.claude.channel_controller import View

        self.client = View(argv, environment, cwd)
        try:
            until = time.monotonic() + 3
            while time.monotonic() < until:
                candidates = []
                for child in psutil.Process(self.client.pid).children(recursive=True):
                    try:
                        if Path(child.exe()).resolve() == Path(client).resolve():
                            candidates.append(child)
                    except psutil.NoSuchProcess:
                        continue
                if len(candidates) > 1:
                    raise ValueError("ambiguous Native descendants")
                if candidates:
                    native = candidates[0]
                    self.pid, self.birth = native.pid, native.create_time()
                    assert native.cwd() == str(native_cwd if native_cwd is not None else cwd)
                    assert self.pid != self.client.pid
                    self.facts = {
                        "native_pid": self.pid,
                        "native_birth": self.birth,
                        "public_cli_pid": self.client.pid,
                        "native_descendant_executable_verified": True,
                        "native_cwd": native.cwd(),
                    }
                    break
                self.client.pump()
                if self.client.status is not None:
                    raise RuntimeError("public run ended before Native appeared")
            else:
                raise TimeoutError("actual Native descendant did not appear")
        except BaseException as error:
            # In-memory only; the owning controller redacts/bounds any retained diagnostic.
            error.public_cli_exit = self.client.status
            error.public_cli_output = bytes(self.client.output[-4096:])
            self.client.close()
            raise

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
        return self.client.close()
