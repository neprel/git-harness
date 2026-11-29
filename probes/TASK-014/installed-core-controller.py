"""Finite installed/Core TUI controller. Run only after reviewed native preflight."""

import errno
import fcntl
import hashlib
import json
import os
import pty
import re
import select
import signal
import struct
import subprocess
import sys
import termios
import time
from contextlib import suppress
from dataclasses import asdict, replace
from pathlib import Path

from git_harness.defaults import Environment
from git_harness.delivery import DeliveryStatus, deliver
from git_harness.harnesses import HARNESSES
from git_harness.harnesses.pi import native, read_context
from git_harness.history import HistoryStore, SourceIdentity
from git_harness.processes import read_workers
from git_harness.session import native_session, read_registration, registered_owner, resolve_target

OUT = Path("/evidence")
SEED = "TASK014_INSTALLED_SEED 世界\nsecond line"
FOLLOWUP = "/gh-literal TASK014_INSTALLED_FOLLOWUP"
NEW = "TASK014_RESTORED_NEW_TURN"
env = dict(os.environ)
target = resolve_target(".", Path.cwd(), Environment.from_environ(env), create=True)
store = HistoryStore(target, Environment.from_environ(env))
report = {"actions": [], "views": [], "forced_kill": False}
deadline = time.monotonic() + 150


def core(*arguments, expected=0):
    result = subprocess.run(
        [
            sys.executable,
            "-I",
            "-m",
            "git_harness",
            *arguments,
            "--target",
            str(target.path),
            "--timeout",
            "5s",
        ],
        input="",
        capture_output=True,
        text=True,
        timeout=7,
    )
    report["actions"].append(
        {
            "core": list(arguments),
            "exit": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
        }
    )
    assert result.returncode == expected, result.stderr
    return result.stdout


class View:
    def __init__(self, name, argv):
        self.name, self.output, self.status = name, bytearray(), None
        self.trust_at, self.trusted = None, False
        self.pid, self.master = pty.fork()
        if self.pid == 0:
            os.execve(argv[0], argv, env)
        fcntl.ioctl(self.master, termios.TIOCSWINSZ, struct.pack("HHHH", 40, 120, 0, 0))
        self.record = {"name": name, "pid": self.pid, "argv": argv, "normal_exit": False}
        report["views"].append(self.record)

    def pump(self):
        assert time.monotonic() < deadline, "total experiment deadline"
        if select.select([self.master], [], [], 0.02)[0]:
            try:
                chunk = os.read(self.master, 65536)
            except OSError as error:
                if error.errno != errno.EIO:
                    raise
                chunk = b""
            self.output.extend(chunk)
            if b"\x1b[6n" in chunk:
                os.write(self.master, b"\x1b[1;1R")
        plain = re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", self.output.decode(errors="replace"))
        if not self.trusted and self.trust_at is None and "Trust project folder?" in plain:
            assert str(Path.cwd()) in plain
            os.write(self.master, b"\x1b[B\x1b[B")
            self.trust_at = time.monotonic()
        if (
            self.trust_at is not None
            and not self.trusted
            and time.monotonic() - self.trust_at > 0.4
        ):
            assert "→ Trust (this session only)" in plain
            os.write(self.master, b"\r")
            self.trusted = True
            report["actions"].append(
                {"trust": self.name, "scope": "generated-project/session-only"}
            )
        if self.status is None:
            waited, status = os.waitpid(self.pid, os.WNOHANG)
            if waited:
                self.status = status

    def wait(self, predicate, seconds=20):
        until = min(deadline, time.monotonic() + seconds)
        while time.monotonic() < until:
            self.pump()
            result = predicate()
            if result:
                return result
            assert self.status is None, "TUI exited before required observation"
        raise AssertionError("bounded TUI observation expired")

    def command(self, text):
        assert self.status is None
        os.write(self.master, text.encode())
        until = time.monotonic() + 0.4
        while time.monotonic() < until:
            self.pump()
        # Native commands are only issued at the confirmed idle TUI prompt.
        plain = re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", self.output.decode(errors="replace"))
        assert text in plain
        os.write(self.master, b"\r")
        report["actions"].append({"native-command": text, "view": self.name})

    def quit(self):
        self.command("/quit")
        until = min(deadline, time.monotonic() + 10)
        while self.status is None and time.monotonic() < until:
            self.pump()
        assert self.status is not None and os.waitstatus_to_exitcode(self.status) == 0
        self.record["normal_exit"] = True

    def close(self):
        if self.status is None and "idle" in globals():
            try:
                observed = idle()
                if observed and observed[0].owner.process.pid == self.record.get("native_pid"):
                    self.quit()
            except Exception as error:
                self.record["cleanup_quit_error"] = repr(error)
        if self.status is None:
            report["forced_kill"] = True
            # pty.fork created this unreaped child as its own session/group.
            # Include only that owned group, including the foreground launcher.
            with suppress(ProcessLookupError):
                os.killpg(self.pid, signal.SIGKILL)
            _, self.status = os.waitpid(self.pid, 0)
        self.record["exit"] = os.waitstatus_to_exitcode(self.status)
        (OUT / (self.name + "-tui.bin")).write_bytes(self.output)
        os.close(self.master)


def state():
    if not target.path.exists():
        return None
    from git_harness.harnesses.base import ProbeRequest

    data = read_registration(target)
    owner, alive = registered_owner(target, data)
    if owner is None or alive is not True:
        return None
    session = native_session(target, data, owner)
    result = HARNESSES["pi"].probe(ProbeRequest(session, 2, registration_path=target.path))
    return (session, result) if result.available is True else None


def idle():
    result = state()
    return result if result and result[1].status == "idle" else None


views = []
try:
    node, entry = sys.argv[1:]
    native.client_files(Path(node), Path(entry))
    a = View("A", [node, entry, "--offline"])
    views.append(a)
    initial, _ = a.wait(idle)
    a.record["native_pid"] = initial.owner.process.pid
    report["initial"] = asdict(initial)
    original_endpoint = Path(initial.endpoints["socket"])
    wrong = replace(initial.owner, agent_id="different-owner")
    assert (
        deliver(target, SEED, HARNESSES, 5, expected_owner=wrong).status
        is DeliveryStatus.UNAVAILABLE
    )
    core("message", SEED, expected=5)
    a.wait(lambda: (OUT / "provider-held").exists())
    busy = state()
    assert busy and busy[1].status == "busy" and busy[1].safe_queue
    # Leading slash is provided on stdin, preserving its literal spelling.
    result = subprocess.run(
        [
            sys.executable,
            "-I",
            "-m",
            "git_harness",
            "message",
            "--target",
            str(target.path),
            "--timeout",
            "5s",
        ],
        input=FOLLOWUP,
        text=True,
        capture_output=True,
        timeout=7,
    )
    report["actions"].append({"busy-send-exit": result.returncode, "stderr": result.stderr})
    assert result.returncode == 5 and "uncertain" in result.stderr
    (OUT / "release-main-1").write_text("release fixed first response")
    a.wait(
        lambda: (
            (OUT / "provider-count").read_text() == "2"
            if (OUT / "provider-count").exists()
            else False
        )
    )
    a.wait(idle)
    core("sync", "--json")
    core("timer", "--every", "3600s", "--background", "--name", "native-reload-preservation")
    workers = read_workers(target, "timers")
    assert len(workers) == 1 and workers[0]["status"] == "running"
    report["timer_before_reload"] = workers
    a.command("/reload")
    reloaded, _ = a.wait(
        lambda: value if (value := idle()) and value[0].endpoints != initial.endpoints else None
    )
    assert reloaded.session_id == initial.session_id and reloaded.owner == initial.owner
    report["reloaded"] = asdict(reloaded)
    assert not original_endpoint.exists()
    assert read_workers(target, "timers") == workers
    a.quit()
    assert not Path(reloaded.endpoints["socket"]).exists()
    assert not any(worker["status"] == "running" for worker in read_workers(target, "timers"))
    snapshot = store.snapshot()
    checkpoint_a = snapshot.sessions[SourceIdentity("pi", initial.session_id).key]
    file_a = read_context.decode(initial)["session_file"]
    raw_a = file_a.read_bytes()
    (OUT / "A-native.jsonl").write_bytes(raw_a)
    file_a.rename(file_a.with_suffix(".preserved"))
    restored = json.loads(core("sync", "--harness", "pi", "--json"))
    repeated = json.loads(core("sync", "--harness", "pi", "--json"))
    assert restored["target_session_id"] == repeated["target_session_id"] != initial.session_id
    sid_b = restored["target_session_id"]
    checkpoint_b = store.snapshot().sessions[SourceIdentity("pi", sid_b).key]
    bare_b = replace(
        initial, session_id=sid_b, owner=None, history_context=checkpoint_b.history_context
    )
    prefix_path = read_context.decode(bare_b)["session_file"]
    prefix = prefix_path.read_bytes()
    native.client_files(Path(node), Path(entry))
    b = View(
        "B",
        [
            sys.executable,
            "-I",
            "-m",
            "git_harness",
            "run",
            "--harness",
            "pi",
            "--target",
            str(target.path),
            "--timeout",
            "5s",
        ],
    )
    views.append(b)
    receiving, _ = b.wait(idle)
    b.record["native_pid"] = receiving.owner.process.pid
    report["receiving"] = asdict(receiving)
    assert receiving.session_id == sid_b
    assert read_context.decode(receiving)["session_file"] == prefix_path
    assert (OUT / "provider-count").read_text() == "2"
    core("message", NEW, expected=5)
    b.wait(lambda: (OUT / "provider-count").read_text() == "3")
    b.wait(idle)
    assert prefix_path.read_bytes().startswith(prefix)
    core("sync", "--json")
    settled = store.snapshot()
    core("sync", "--json")
    assert store.snapshot().revision == settled.revision
    assert len(settled.events) == len(snapshot.events) + 2
    b.quit()
    assert not Path(receiving.endpoints["socket"]).exists()
    (OUT / "B-native.jsonl").write_bytes(prefix_path.read_bytes())
    report.update(
        result="passed",
        sid_a=initial.session_id,
        sid_b=sid_b,
        imported_prefix_sha256=hashlib.sha256(prefix).hexdigest(),
        imported_prefix_bytes=len(prefix),
        canonical_before=len(snapshot.events),
        canonical_after=len(settled.events),
        a_cursor=repr(checkpoint_a.cursor),
    )
except Exception as error:
    import traceback

    report.update(result="failed", error=repr(error), traceback=traceback.format_exc())
finally:
    for view in reversed(views):
        view.close()
    (OUT / "controller.json").write_text(json.dumps(report, indent=2, default=str) + "\n")
raise SystemExit(0 if report.get("result") == "passed" and not report["forced_kill"] else 1)
