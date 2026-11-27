"""Run from exact reviewed works/ with uv run --locked python PATH."""

import os
from pathlib import Path
from tempfile import TemporaryDirectory

import psutil

from git_harness.delivery import deliver
from git_harness.harnesses.base import Activity, Capability, ProbeResult, Unsupported
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner, Target, register
from git_harness.tmux import TmuxTransport


class Adapter:
    name = "fake"

    def probe(self, request):
        return ProbeResult(True, Activity.IDLE, "safe prompt", safe_terminal=True)

    def send(self, request):
        return Unsupported(Capability.SEND, "definite non-delivery")


with TemporaryDirectory() as temporary:
    directory = Path(temporary).resolve()
    target = Target(directory / "agent.json", directory)
    process = psutil.Process(os.getpid())
    owner = RuntimeOwner("", ProcessIdentity(process.pid, process.create_time()), "runtime-A")
    adapter = Adapter()
    register(
        target,
        NativeSession(
            "fake", "A", directory,
            {"tmux_pane_id": "%7", "tmux_socket": "/mock/socket"},
            owner=owner,
        ),
        adapter,
        1,
    )
    transport = TmuxTransport()
    transport._pane = lambda *args: ("%7", "/mock/socket")
    calls = []

    def run(socket, arguments, timeout, data=None, environment=None):
        calls.append(arguments[0])
        if arguments[0] == "paste-buffer":
            # An external editor need not honor the package mutation lock.
            target.path.write_text("{")
        return ""

    transport._run = run
    try:
        print("result:", deliver(target, "hello", {"fake": adapter}, 1, fallback=transport))
    except Exception as error:
        print("uncaught:", type(error).__name__, "exit:", getattr(error, "exit_code", None))
    print("tmux operations:", calls)
