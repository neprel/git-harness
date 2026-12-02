"""Finite installed-wheel Core composition. Execute ONLY in reviewed Docker capsule."""

import errno
import fcntl
import json
import os
import pty
import select
import signal
import socket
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
from git_harness.delivery import DeliveryStatus
from git_harness.harnesses import HARNESSES
from git_harness.harnesses.base import (
    Activity,
    ProbeRequest,
    ReadHistoryRequest,
    SendRequest,
    WriteHistoryRequest,
)
from git_harness.harnesses.codex import api, launch, owned, read_context, runtime
from git_harness.history import HistoryStore, SourceIdentity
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
DEADLINE = time.monotonic() + 95
report = {
    "views": [],
    "commands": [],
    "forced_cleanup": [],
    "known_native": [],
    "native_turn_limit": 6,
}
active = None


def remaining(cap=5):
    left = DEADLINE - time.monotonic()
    assert left > 0, "95 second controller budget exhausted"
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


def read_with_caller(native, environment):
    previous = dict(os.environ)
    try:
        os.environ.clear()
        os.environ.update(environment)
        return ADAPTER.read_history(ReadHistoryRequest(native, remaining()))
    finally:
        os.environ.clear()
        os.environ.update(previous)


def uncertain_once(view):
    """Drop only actual queue response; separate real peer proves pending item once."""
    original = api.Client
    attempts = []

    class LostResponse(original):
        def _send(self, value, opcode=1):
            super()._send(value, opcode)
            if value.get("method") != "thread/queue/add":
                return
            attempts.append(value)
            self.socket.shutdown(socket.SHUT_RD)
            limit = time.monotonic() + remaining(2)
            while time.monotonic() < limit:
                with original(
                    Path(view.native.endpoints["socket"]), view.owner.process, HOME, remaining(1)
                ) as observer:
                    rows = observer._request(
                        "thread/queue/list", {"threadId": view.native.session_id}
                    )
                matches = [
                    row
                    for row in rows["data"]
                    if row.get("clientUserMessageId") == value["params"]["clientUserMessageId"]
                ]
                if matches:
                    assert len(matches) == 1 and matches[0]["input"] == value["params"]["input"]
                    report["lost_response_native_pending"] = matches[0]
                    return
                view.pump()
            raise AssertionError("native queue admission not independently observed")

    api.Client = LostResponse
    try:
        result = ADAPTER.send(
            SendRequest(view.native, "TASK011_CORE_UNCERTAIN", remaining(4), view.owner)
        )
    finally:
        api.Client = original
    assert (
        len(attempts) == 1
        and result.status == DeliveryStatus.UNCERTAIN
        and result.transport == "native"
    )
    assert "lost_response_native_pending" in report
    report["uncertainty"] = {
        "queue_attempts": 1,
        "status": str(result.status),
        "transport": result.transport,
        "fault": "fixture read-half shutdown after actual queue frame, separate real peer pending receipt",
    }


try:
    target_a = Target(WORK / "core-a.json", WORK)
    target_b = Target(WORK / "core-b.json", WORK)
    target_c = Target(WORK / "core-c.json", WORK)
    assert not any(t.path.exists() for t in (target_a, target_b, target_c))
    a = View(target_a, "new-a")
    a.timer_start()
    cli("check", "--target", str(target_a.path), "--json")
    a.message("TASK011_CORE_IDLE")
    a.wait(lambda: request_count() == 1 and a.probe().status == Activity.IDLE)
    a.message("TASK011_CORE_BUSY")
    a.wait(lambda: (OUT / "busy-provider-entered").exists() and a.probe().status == Activity.BUSY)
    a.message("TASK011_CORE_QUEUED")
    uncertain_once(a)
    assert request_count() == 2
    (OUT / "release-busy-provider").touch()
    a.wait(lambda: request_count() == 4 and a.probe().status == Activity.IDLE, 10)
    cli("sync", "--target", str(target_a.path), "--json")
    a.finish()
    prefix_a = a.path.read_bytes()
    before_a = read_registration(target_a)
    cold_a = native_session(target_a, before_a)
    assert ADAPTER.probe(ProbeRequest(cold_a, remaining())).available is False
    wrong = dict(os.environ)
    for key in ("HOME", "CODEX_HOME"):
        path = WORK / ("unrelated-" + key.lower())
        path.mkdir(mode=0o700)
        wrong[key] = str(path)
    cold_read = read_with_caller(cold_a, wrong)
    assert cold_read.events and read_context.home(cold_read.session) == HOME
    report["cold_context_ignores_caller_home"] = True

    b = View(target_b, "new-b-failed-sync")
    assert b.native.session_id != a.native.session_id
    b.timer_start()
    store_b = HistoryStore(target_b)
    with store_b.writer(create=True):
        pass
    store_b.index_path.write_text("{fixture final-sync failure")
    b.finish(expected=5)
    assert read_registration(target_a) == before_a
    report["same_cwd_explicit_targets_independent"] = True
    cold_b = native_session(target_b, read_registration(target_b))
    assert read_context.home(cold_b) == HOME and cold_b.launch_directory == WORK
    assert read_with_caller(cold_b, wrong).session.history_context == b.native.history_context

    resumed = View(target_a, "resume-a", expected_sid=a.native.session_id, environment=wrong)
    assert resumed.owner.agent_id != a.owner.agent_id and resumed.owner.process != a.owner.process
    resumed.timer_start()
    assert launch.finalize(a.receipt, HARNESSES, dict(os.environ)) is False
    assert process_alive(resumed.timer) is True and read_registration(target_a) == resumed.data
    report["late_original_receipt_refused_without_stopping_successor"] = True
    resumed.message("TASK011_CORE_RESUME")
    resumed.wait(lambda: request_count() == 5 and resumed.probe().status == Activity.IDLE)
    resumed.finish()
    assert a.path.read_bytes().startswith(prefix_a)

    cold_a = native_session(target_a, read_registration(target_a))
    source = read_with_caller(cold_a, wrong)
    store_c = HistoryStore(target_c)
    with store_c.writer(create=True) as writer:
        snapshot = writer.checkpoint(
            SourceIdentity("codex", source.session.session_id),
            source.events,
            source.cursor,
            history_context=source.session.history_context,
        )
        intent = writer.begin_import("codex")
        imported = ADAPTER.write_history(
            WriteHistoryRequest(
                WORK, dict(os.environ), snapshot.events, snapshot.boundary, remaining()
            )
        )
        assert imported.verified and imported.session.session_id != source.session.session_id
        imported_read = read_with_caller(imported.session, wrong)
        destination = SourceIdentity("codex", imported.session.session_id)
        writer.record_import_result(
            intent["id"],
            destination,
            verified=True,
            losses=imported.losses,
            history_context=imported.session.history_context,
        )
        writer.complete_import(
            intent["id"],
            destination,
            imported_read.cursor,
            imported.projection,
            verified=True,
            losses=imported.losses,
            native_losses=imported_read.losses,
            history_context=imported.session.history_context,
        )
    report["import_setup"] = {
        "method": "public adapter write/read plus existing HistoryWriter import APIs; fixture setup",
        "source_sid": source.session.session_id,
        "fresh_sid": imported.session.session_id,
    }
    imported_path = imported_read.session.history_path
    assert imported_path is not None
    imported_prefix = imported_path.read_bytes()
    c = View(target_c, "imported-c", expected_sid=imported.session.session_id)
    c.timer_start()
    c.message("TASK011_CORE_IMPORTED")
    c.wait(lambda: request_count() == 6 and c.probe().status == Activity.IDLE)
    c.finish()
    assert imported_path.read_bytes().startswith(imported_prefix)
    assert len(report["views"]) == 4 and request_count() == 6
    assert all(process_alive(ProcessIdentity(**row)) is False for row in report["known_native"])
    report["result"] = "passed"
except Exception as error:
    import traceback

    report.update(result="failed", error=repr(error), traceback=traceback.format_exc())
finally:
    (OUT / "release-busy-provider").touch()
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
    (OUT / "owned-core-controller.json").write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report, indent=2))
raise SystemExit(0 if report["result"] == "passed" and not report["forced_cleanup"] else 1)
