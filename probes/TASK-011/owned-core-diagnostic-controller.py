"""Finite installed-wheel Core composition. Execute ONLY in reviewed Docker capsule."""

import errno
import fcntl
import json
import os
import pty
import select
import signal
import struct
import subprocess
import sys
import termios
import time
from dataclasses import asdict
from pathlib import Path

# This fixture is never a host-native entry point.
assert sys.platform == "linux" and Path("/opt/native/manifest.json").is_file()
assert Path("/evidence").is_dir()

import psutil

import git_harness
from git_harness.activation import Budget
from git_harness.harnesses import HARNESSES
from git_harness.harnesses.base import (
    Activity,
    ProbeRequest,
    ReadHistoryRequest,
)
from git_harness.harnesses.codex import launch, owned, read_context, runtime
from git_harness.history import EventKind, Role, event_record
from git_harness.processes import ProcessIdentity, read_workers
from git_harness.session import (
    Target,
    native_session,
    process_alive,
    read_registration,
    registered_owner,
)

assert Path(git_harness.__file__).is_relative_to("/tmp/task011-installed")
OUT = Path("/evidence")
WORK = Path.cwd().resolve()
HOME = Path(os.environ["CODEX_HOME"]).resolve()
CLIENT = Path(sys.argv[1]).resolve()
CLI = [sys.executable, "-I", "-m", "git_harness"]
ADAPTER = HARNESSES["codex"]
DEADLINE = time.monotonic() + 45
import runpy

export_roots = runpy.run_path("/tmp/owned-core-export.py")["export_roots"]

report = {
    "views": [],
    "commands": [],
    "forced_cleanup": [],
    "known_native": [],
    "native_turn_limit": 1,
}
active = None


def remaining(cap=5):
    left = DEADLINE - time.monotonic()
    assert left > 0, "45 second controller budget exhausted"
    return min(cap, left)


def identity(pid):
    return ProcessIdentity(pid, psutil.Process(pid).create_time())


def cli(*arguments, environment=None, expected=0):
    result = subprocess.run(
        CLI + list(arguments),
        env=environment or dict(os.environ),
        cwd=WORK,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=remaining(8),
    )
    report["commands"].append(
        {
            "argv": list(arguments),
            "exit": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
        }
    )
    assert result.returncode == expected, report["commands"][-1]
    return result


def request_count():
    path = OUT / "provider-observations.jsonl"
    return len(path.read_text().splitlines()) if path.exists() else 0


class View:
    def __init__(self, target, name, *, expected_sid=None, environment=None):
        global active
        assert active is None
        self.target, self.name = target, name
        self.transcript, self.status, self.proof = bytearray(), None, None
        self.trust_seen = self.trust_selected = None
        self.trust_confirmed = False
        self.state = {"name": name, "target": str(target.path), "expected_sid": expected_sid}
        report["views"].append(self.state)
        before = request_count()
        arguments = CLI + ["run", "--target", str(target.path), "--harness", "codex"]
        self.pid, self.master = pty.fork()
        if self.pid == 0:
            os.execve(sys.executable, arguments, environment or dict(os.environ))
        self.core = identity(self.pid)
        active = self
        fcntl.ioctl(self.master, termios.TIOCSWINSZ, struct.pack("HHHH", 40, 120, 0, 0))
        self.state["core"] = asdict(self.core)
        limit = time.monotonic() + remaining(17)
        while time.monotonic() < limit:
            self.pump()
            intent = target.runtime_directory / "launch.json"
            if intent.exists():
                try:
                    proof = json.loads(intent.read_text())
                    if proof.get("child") is not None:
                        assert proof["parent"] == asdict(self.core)
                        helper = ProcessIdentity(**proof["child"])
                        assert psutil.Process(helper.pid).ppid() == self.pid
                        assert process_alive(helper) is True
                        self.proof = proof
                except (FileNotFoundError, json.JSONDecodeError):
                    pass
            if target.path.exists():
                data = read_registration(target)
                owner, alive = registered_owner(target, data)
                if owner and alive is True:
                    self.data, self.owner = data, owner
                    self.native = native_session(target, data, owner)
                    if expected_sid is None or self.native.session_id == expected_sid:
                        break
            assert self.status is None, "Core run exited before registration"
        else:
            raise AssertionError("ordinary Core run did not register before startup budget")
        assert self.proof is not None, "actual Core child handoff was not captured"
        helper = ProcessIdentity(**self.proof["child"])
        backend = psutil.Process(self.owner.process.pid)
        assert backend.ppid() == helper.pid
        assert Path(backend.exe()) == CLIENT
        assert backend.cmdline() == [
            str(CLIENT),
            "app-server",
            "--listen",
            "unix://" + self.native.endpoints["socket"],
        ]
        children = psutil.Process(helper.pid).children()
        tuis = [p for p in children if p.pid != backend.pid and Path(p.exe()) == CLIENT]
        assert len(tuis) == 1
        self.tui = identity(tuis[0].pid)
        argv = [str(CLIENT), "--remote", "unix://" + self.native.endpoints["socket"]]
        if expected_sid is not None:
            argv += ["resume", expected_sid]
        assert tuis[0].cmdline() == argv
        for process in (self.owner.process, self.tui):
            if asdict(process) not in report["known_native"]:
                report["known_native"].append(asdict(process))
        self.endpoint = owned.endpoint_identity(Path(self.native.endpoints["socket"]))
        assert read_context.home(self.native) == HOME and self.native.launch_directory == WORK
        assert request_count() == before, "initialization unexpectedly made a provider request"
        assert (
            runtime.writer_active(
                self.native, Budget(remaining()), expected_process=self.owner.process
            )
            is True
        )
        with runtime.connection(self.native, Budget(remaining())) as peer:
            root = peer.thread(self.native.session_id, WORK)
            assert peer.loaded() == (self.native.session_id,)
            assert (
                root.loaded and root.direct_input and root.parent_id is None and not root.ephemeral
            )
            assert root.status == "idle"
            self.path = root.path
        assert self.path is not None
        self.state.update(
            descriptor=data,
            original_owner=asdict(self.owner),
            launch_intent=self.proof,
            tui=asdict(self.tui),
            native_argv=backend.cmdline(),
            tui_argv=argv,
            loaded_root_before_inference=True,
            known_native_writer_fd=True,
        )
        self.receipt = launch.Receipt(target, self.native.session_id, self.owner)
        self.timer = None

    def pump(self):
        # Inventory only children of the exact captured Core helper, never all PIDs.
        if self.proof is not None:
            helper = ProcessIdentity(**self.proof["child"])
            if process_alive(helper) is True:
                for child in psutil.Process(helper.pid).children():
                    try:
                        if Path(child.exe()) == CLIENT:
                            row = asdict(identity(child.pid))
                            if row not in report["known_native"]:
                                report["known_native"].append(row)
                    except psutil.NoSuchProcess:
                        pass
        now = time.monotonic()
        if (
            self.trust_seen is not None
            and self.trust_selected is None
            and now - self.trust_seen > 0.2
        ):
            os.write(self.master, b"2")
            self.trust_selected = now
        if (
            self.trust_selected is not None
            and not self.trust_confirmed
            and now - self.trust_selected > 0.2
        ):
            os.write(self.master, b"\r")
            self.trust_confirmed = True
            self.state["normal_native_fixture_trust"] = True
        if select.select([self.master], [], [], 0.02)[0]:
            try:
                chunk = os.read(self.master, 65536)
            except OSError as error:
                if error.errno != errno.EIO:
                    raise
                chunk = b""
            self.transcript.extend(chunk)
            if b"\x1b[6n" in chunk:
                os.write(self.master, b"\x1b[1;1R")
            if b"Trust all and continue" in self.transcript and self.trust_seen is None:
                self.trust_seen = now
        if self.status is None:
            waited, value = os.waitpid(self.pid, os.WNOHANG)
            if waited:
                self.status = value

    def wait(self, predicate, seconds=6):
        limit = time.monotonic() + remaining(seconds)
        while time.monotonic() < limit:
            self.pump()
            if predicate():
                return
            assert self.status is None, "Core run exited while active"
        raise AssertionError("bounded native observation did not become true")

    def probe(self):
        return ADAPTER.probe(ProbeRequest(self.native, remaining(2)))

    def message(self, marker):
        result = cli("message", "--target", str(self.target.path), marker)
        assert "accepted" in result.stdout and "native" in result.stdout

    def timer_start(self):
        cli(
            "timer",
            "--target",
            str(self.target.path),
            "--every",
            "1h",
            "--background",
            "--name",
            self.name,
        )
        rows = [
            r
            for r in read_workers(self.target, "timers")
            if r["agent_id"] == self.owner.agent_id and r["status"] == "running"
        ]
        assert len(rows) == 1
        self.timer = ProcessIdentity(rows[0]["pid"], rows[0]["created_at"])
        self.state["timer"] = rows[0]
        report.setdefault("known_workers", []).append(asdict(self.timer))

    def finish(self, expected=0):
        global active
        os.write(self.master, b"/quit")
        self.pump()
        time.sleep(0.2)
        os.write(self.master, b"\r")
        limit = time.monotonic() + remaining(12)
        while self.status is None and time.monotonic() < limit:
            self.pump()
        self.state["exit"] = (
            os.waitstatus_to_exitcode(self.status) if self.status is not None else None
        )
        assert self.state["exit"] == expected, self.state
        assert process_alive(self.owner.process) is False and process_alive(self.tui) is False
        assert self.timer is None or process_alive(self.timer) is False
        assert not Path(self.native.endpoints["socket"]).is_symlink()
        assert not self.endpoint.physical.exists()
        assert not Path(self.native.endpoints["socket"]).parent.exists()
        self.state["normal_exit_and_original_worker_stopped"] = True
        (OUT / (self.name + "-terminal.bin")).write_bytes(self.transcript)
        os.close(self.master)
        active = None


def completed_main_root(view):
    result = ADAPTER.read_history(ReadHistoryRequest(view.native, remaining(2)))
    events = result.events
    user = [
        event
        for event in events
        if event.kind == EventKind.MESSAGE
        and event.role == Role.USER
        and event.content.text == "TASK011_DIAGNOSTIC_IDLE"
    ]
    reply = [
        event
        for event in events
        if event.kind == EventKind.MESSAGE
        and event.role == Role.ASSISTANT
        and event.content.text == "TASK011_DIAGNOSTIC_REPLY"
    ]
    assert all(event.provenance.session_id == view.native.session_id for event in events)
    probe = view.probe()
    with runtime.connection(view.native, Budget(remaining(2))) as peer:
        root = peer.thread(view.native.session_id, WORK)
        pending = peer._request("thread/queue/list", {"threadId": view.native.session_id})
    sample = {
        "users": len(user),
        "replies": len(reply),
        "probe": asdict(probe),
        "root": asdict(root),
        "queue": pending,
    }
    report.setdefault("completion_samples", []).append(sample)
    if (
        len(user) == len(reply) == 1
        and root.status == "idle"
        and probe.status == Activity.IDLE
        and pending["data"] == []
        and pending["nextCursor"] is None
    ):
        (OUT / "selected-root-events.json").write_text(
            json.dumps([event_record(e) for e in events], indent=2) + "\n"
        )
        report["selected_main_root_completed"] = {
            "sid": view.native.session_id,
            "exact_user_count": 1,
            "completed_reply_count": 1,
            "idle": True,
            "pending_queue": 0,
        }
        return True
    return False


try:
    target = Target(WORK / "core-a.json", WORK)
    a = View(target, "diagnostic-a")
    a.timer_start()
    cli("check", "--target", str(target.path), "--json")
    a.message("TASK011_DIAGNOSTIC_IDLE")
    a.wait(lambda: completed_main_root(a), 8)
    # Observe ordinary background work briefly, without holding any provider response.
    until = time.monotonic() + remaining(1)
    while time.monotonic() < until:
        a.pump()
    a.finish()
    assert 1 <= request_count() <= 3
    assert len(report["views"]) == 1
    report["result"] = "passed"
except Exception as error:
    import traceback

    report.update(result="failed", error=repr(error), traceback=traceback.format_exc())
finally:
    try:
        report["before_cleanup_export"] = export_roots(
            {"core": WORK, "native": HOME}, OUT / "before-cleanup"
        )
        assert report["before_cleanup_export"]["complete_regular_files"]
    except Exception as error:
        report["before_cleanup_export_error"] = repr(error)
    if active is not None:
        (OUT / (active.name + "-terminal.bin")).write_bytes(active.transcript)
    candidates = report["known_native"] + report.get("known_workers", [])
    if active is not None:
        candidates.append(asdict(active.core))
        if active.proof:
            candidates.append(active.proof["child"])
    for row in candidates:
        ident = ProcessIdentity(**row)
        if process_alive(ident) is True:
            descriptor = os.pidfd_open(ident.pid)
            try:
                assert process_alive(ident) is True
                signal.pidfd_send_signal(descriptor, signal.SIGTERM)
                if not select.select([descriptor], [], [], 1)[0]:
                    signal.pidfd_send_signal(descriptor, signal.SIGKILL)
                    assert select.select([descriptor], [], [], 1)[0]
                report["forced_cleanup"].append(row)
            finally:
                os.close(descriptor)
    report["remaining_known_native"] = [
        row for row in report["known_native"] if process_alive(ProcessIdentity(**row)) is True
    ]
    try:
        report["after_cleanup_export"] = export_roots(
            {"core": WORK, "native": HOME}, OUT / "after-cleanup"
        )
        assert report["after_cleanup_export"]["complete_regular_files"]
    except Exception as error:
        report["after_cleanup_export_error"] = repr(error)
    (OUT / "owned-core-diagnostic-controller.json").write_text(
        json.dumps(report, indent=2, default=str) + "\n"
    )
print(json.dumps(report, indent=2, default=str))
raise SystemExit(
    0
    if report["result"] == "passed"
    and not report["forced_cleanup"]
    and "before_cleanup_export_error" not in report
    and "after_cleanup_export_error" not in report
    else 1
)
