"""Actual native pane support for the focused default-MCP managed switch."""

import os
import shlex
import shutil
import signal
import tempfile
import time
from contextlib import suppress
from dataclasses import replace
from pathlib import Path

import psutil

from git_harness.processes import ProcessIdentity
from git_harness.runtime import Budget
from git_harness.session import action_endpoints, process_alive, process_descends, read_registration
from git_harness.tmux import TmuxTransport
from tests.native.claude.channel_controller import Renderer, View
from tests.native.cycle_protocol import USERS


class Pane(Renderer):
    """Actual foreground program in private tmux, never the cat-only renderer."""

    def __init__(self, environment):
        self.temporary = tempfile.TemporaryDirectory(prefix="gh-switch-pane-", dir="/tmp")
        directory = Path(self.temporary.name).resolve()
        self.socket = directory / "socket"
        self.environment = environment
        self.config = directory / "tmux.conf"
        self.config.write_text("set-option -g status off\nset-window-option -g remain-on-exit on\n")
        self.started = False
        self.client = None
        self.status = None
        self.output = bytearray()
        self.renderer = self

    def start(self, argv, cwd):
        command = "exec " + shlex.join(argv)
        if self.started:
            self.pump()
            assert self.status == 0, "previous foreground did not exit normally"
            self.tmux("respawn-pane", "-t", self.pane, "-c", str(cwd), command)
        else:
            self.tmux(
                "-f",
                str(self.config),
                "new-session",
                "-d",
                "-s",
                "render",
                "-x",
                "120",
                "-y",
                "40",
                "-c",
                str(cwd),
                command,
                create=True,
            )
            self.started = True
            self.pane = self.tmux("display-message", "-p", "-t", "render", "#{pane_id}").strip()
            self.pid = int(self.tmux("display-message", "-p", "-t", self.pane, "#{pane_pid}"))
            self.birth = psutil.Process(self.pid).create_time()
            # A user-like terminal owns the attached client, separate from the
            # actual Native pane. Reuse the qualified owned-PTY lifecycle.
            executable = shutil.which("tmux", path=self.environment["PATH"])
            assert executable
            self.client = View(
                [executable, "-u", "-N", "-S", str(self.socket), "attach-session", "-t", "render"],
                self.environment,
                cwd,
            )
            while True:
                self.client.pump()
                assert self.client.status is None, "owned tmux client exited during attachment"
                clients = self.tmux("list-clients", "-F", "#{client_pid}").splitlines()
                if clients == [str(self.client.pid)]:
                    break
                time.sleep(0.01)
        self.status, self.output = None, bytearray()
        self.pid = int(self.tmux("display-message", "-p", "-t", self.pane, "#{pane_pid}"))
        self.birth = psutil.Process(self.pid).create_time()

    def pump(self):
        if self.client is not None:
            self.client.pump()
            assert self.client.status is None, "owned tmux client exited before pane cleanup"
        dead, code = (
            self.tmux("display-message", "-p", "-t", self.pane, "#{pane_dead}:#{pane_dead_status}")
            .strip()
            .split(":")
        )
        if dead == "1":
            self.status = int(code)
        self.output = bytearray(self.capture().encode())

    def screen(self):
        self.pump()
        first = self.capture()
        time.sleep(0.03)  # Existing screen sampling, not a readiness deadline.
        self.pump()
        second = self.capture()
        return second if first == second else ""

    def write(self, raw):
        allowed = {
            b"\r",
            b"1",
            b"2",
            b"\x1b[A",
            b"\x1b[B",
            b"\x1b[A\x1b[A",
            b"\x1b[B\x1b[B",
            b"/quit",
            b"/exit",
        }
        allowed.update(b"\x1b[200~" + USERS[i].encode() + b"\x1b[201~" for i in (1, 0))
        if raw not in allowed or self.status is not None:
            raise ValueError("unexpected or ended fixture input")
        keys = {
            b"\r": ("Enter",),
            b"\x1b[A": ("Up",),
            b"\x1b[B": ("Down",),
            b"\x1b[A\x1b[A": ("Up", "Up"),
            b"\x1b[B\x1b[B": ("Down", "Down"),
        }
        if raw in keys:
            # tmux encodes logical keys for the Native's actual terminal mode.
            self.tmux("send-keys", "-t", self.pane, *keys[raw])
        else:
            self.tmux("send-keys", "-t", self.pane, "-H", *(f"{byte:02x}" for byte in raw))

    def close(self):
        self.pump()
        return self.status is None

    def dispose(self):
        try:
            if self.started:
                descendants = []
                with suppress(psutil.Error):
                    root = psutil.Process(self.pid)
                    if root.create_time() == self.birth:
                        descendants = [
                            ProcessIdentity(p.pid, p.create_time())
                            for p in root.children(recursive=True)
                        ]
                self.tmux("kill-server")
                for child in reversed(descendants):
                    if process_alive(child) is True:
                        with suppress(ProcessLookupError):
                            os.kill(child.pid, signal.SIGKILL)
        finally:
            try:
                if self.client is not None:
                    try:
                        self.client.pump()
                    finally:
                        self.client.close()
            finally:
                self.temporary.cleanup()


def visible_owner(native, pane, binary, target, observe=None):
    """Verify current ancestry/TTY against the real pane, never backend-as-TUI."""
    budget = Budget(15)
    assert native.owner is not None
    pane_identity = ProcessIdentity(pane.pid, pane.birth)
    expected = {"tmux_pane_id": pane.pane, "tmux_socket": str(pane.socket.resolve())}
    assert process_alive(pane_identity) is True
    visible = native
    if native.harness == "codex":
        matches = []
        remote = ["--remote", "unix://" + native.endpoints["socket"]]
        for child in psutil.Process(pane.pid).children(recursive=True):
            with suppress(psutil.Error):
                argv = child.cmdline()
                if (
                    len(argv) in {3, 5}
                    and Path(argv[0]).resolve() == Path(binary).resolve()
                    and argv[1:] in (remote, [*remote, "resume", native.session_id])
                ):
                    matches.append(ProcessIdentity(child.pid, child.create_time()))
        assert len(matches) == 1, "no unique actual Codex remote TUI"
        assert matches[0] != native.owner.process, "backend is not the visible TUI"
        visible = replace(native, owner=replace(native.owner, process=matches[0]))
    child = visible.owner.process
    selection = None

    def observed_environment():
        nonlocal selection
        assert ProcessIdentity(pane.pid, pane.birth) == pane_identity
        assert pane.pane == expected["tmux_pane_id"]
        assert str(pane.socket.resolve()) == expected["tmux_socket"]
        assert process_alive(pane_identity) is True and process_alive(child) is True
        assert process_alive(native.owner.process) is True
        process = psutil.Process(child.pid)
        assert process.create_time() == child.created_at
        assert Path(process.exe()).resolve(strict=True) == Path(binary).resolve(strict=True)
        assert process.uids().real == os.geteuid()
        assert Path(process.cwd()).resolve(strict=True) == native.launch_directory
        assert native.launch_directory == target.launch_directory
        assert process_descends(child, pane_identity)
        environment = process.environ()
        assert Path(environment["HOME"]).resolve(strict=True) == Path(
            pane.environment["HOME"]
        ).resolve(strict=True)
        if native.harness == "claude":
            from git_harness.harnesses.claude.storage import native_home
        else:
            assert native.harness == "codex"
            from git_harness.harnesses.codex.storage import native_home
        assert native_home(environment) == native_home(pane.environment)
        selected = read_registration(target)
        assert selected["agent_id"] == native.owner.agent_id
        assert selected["harness"] == native.harness
        assert selected[native.harness]["session_id"] == native.session_id
        actions = action_endpoints(selected[native.harness])
        declared_tmux = selected.get("tmux", {})
        expected_actions = {
            **actions,
            **{f"tmux_{key}": value for key, value in declared_tmux.items()},
        }
        if observe is not None:
            with suppress(Exception):
                observe(
                    {
                        "harness_actions": actions,
                        "declared_tmux": declared_tmux,
                        "expected": expected_actions,
                        "actual": dict(native.endpoints),
                    }
                )
        assert set(declared_tmux) <= {"pane_id", "socket"}
        presentation = {"tmux_socket", "tmux_pane_id"}
        current_selection = (
            selected["agent_id"],
            selected["harness"],
            selected[native.harness]["session_id"],
            {key: value for key, value in actions.items() if key not in presentation},
        )
        if selection is None:
            selection = current_selection
        else:
            assert current_selection == selection
        # Optional hints may change shape while every observed value still
        # identifies this same qualified pane. Actual recipient actions stay exact.
        assert {key: value for key, value in actions.items() if key not in presentation} == {
            key: value for key, value in native.endpoints.items() if key not in presentation
        }
        for hints in (actions, expected_actions, native.endpoints):
            for key in presentation & hints.keys():
                value = hints[key]
                assert (str(Path(value).resolve()) if key == "tmux_socket" else value) == expected[
                    key
                ]
        return environment

    environment = observed_environment()
    transport = TmuxTransport()
    observed = transport.discover_current(visible, environment, budget.remaining())
    assert observed == expected
    # Pane fields qualify only this RAM presentation copy, never the Native
    # action recipient, saved descriptor or SDK readiness.
    visible = replace(visible, endpoints={**native.endpoints, **observed})
    assert transport._pane(visible, budget.remaining()) == (
        expected["tmux_pane_id"],
        expected["tmux_socket"],
    )
    after = observed_environment()
    assert all(after.get(key) == environment.get(key) for key in ("TMUX", "TMUX_PANE"))
    budget.remaining()
    return visible
