"""One startup only; catch original helper refusal without a secondary observer crash."""

import errno
import fcntl
import json
import os
import pty
import select
import signal
import struct
import sys
import termios
import time
from dataclasses import asdict
from pathlib import Path

assert sys.platform == "linux" and Path("/opt/native/manifest.json").is_file()
assert Path("/evidence").is_dir()
import psutil

import git_harness
from git_harness.processes import ProcessIdentity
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
target = Target(WORK / "capture.json", WORK)
report = {"USER_messages": 0, "known_native": [], "forced_cleanup": [], "notes": []}
transcript = bytearray()
status = None
proof = None
core = None
master = None
DEADLINE = time.monotonic() + 30
trust_seen = trust_selected = None
trust_confirmed = False


def identity(pid):
    return ProcessIdentity(pid, psutil.Process(pid).create_time())


def exceptions():
    path = OUT / "startup-exceptions/exceptions.jsonl"
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


def pump():
    global status, proof, trust_seen, trust_selected, trust_confirmed
    now = time.monotonic()
    if trust_seen is not None and trust_selected is None and now - trust_seen > 0.2:
        os.write(master, b"2")
        trust_selected = now
    if trust_selected is not None and not trust_confirmed and now - trust_selected > 0.2:
        os.write(master, b"\r")
        trust_confirmed = True
        report["normal_native_fixture_trust"] = True
    if select.select([master], [], [], 0.03)[0]:
        try:
            chunk = os.read(master, 65536)
        except OSError as error:
            if error.errno != errno.EIO:
                raise
            chunk = b""
        transcript.extend(chunk)
        if b"Trust all and continue" in transcript and trust_seen is None:
            trust_seen = now
        if b"\x1b[6n" in chunk:
            os.write(master, b"\x1b[1;1R")
    if status is None:
        waited, value = os.waitpid(core.pid, os.WNOHANG)
        if waited:
            status = value
    path = target.runtime_directory / "launch.json"
    try:
        intent = json.loads(path.read_text())
        if intent.get("child") is not None:
            assert intent["parent"] == asdict(core)
            proof = intent
            helper = ProcessIdentity(**intent["child"])
            if process_alive(helper) is True:
                try:
                    process = psutil.Process(helper.pid)
                    assert process.ppid() == core.pid
                    for child in process.children():
                        try:
                            if Path(child.exe()) == CLIENT:
                                row = asdict(identity(child.pid))
                                if row not in report["known_native"]:
                                    report["known_native"].append(row)
                        except psutil.NoSuchProcess:
                            pass
                except psutil.NoSuchProcess:
                    report["notes"].append(
                        "helper disappeared during read-only inventory; startup exit remains primary"
                    )
    except (FileNotFoundError, json.JSONDecodeError):
        pass


try:
    assert not target.path.exists() and exceptions() == []
    pid, master = pty.fork()
    if pid == 0:
        os.execve(
            sys.executable,
            [
                sys.executable,
                "-I",
                "-m",
                "git_harness",
                "run",
                "--target",
                str(target.path),
                "--harness",
                "codex",
            ],
            dict(os.environ),
        )
    core = identity(pid)
    report["core"] = asdict(core)
    fcntl.ioctl(master, termios.TIOCSWINSZ, struct.pack("HHHH", 40, 120, 0, 0))
    initialized = False
    while time.monotonic() < DEADLINE and status is None:
        pump()
        if target.path.exists():
            data = read_registration(target)
            owner, alive = registered_owner(target, data)
            if owner and alive is True:
                native = native_session(target, data, owner)
                assert native.harness == "codex" and native.history_context is not None
                report.update(
                    descriptor=data, owner=asdict(owner), native_cwd=str(native.launch_directory)
                )
                initialized = True
                break
    if initialized:
        os.write(master, b"/quit")
        pump()
        time.sleep(0.2)
        os.write(master, b"\r")
        until = min(DEADLINE, time.monotonic() + 12)
        while status is None and time.monotonic() < until:
            pump()
    report["initialized"] = initialized
    report["Core_exit"] = os.waitstatus_to_exitcode(status) if status is not None else None
    report["launch_intent"] = proof
    records = [record for record in exceptions() if record["ppid"] == core.pid]
    report["caught_private_exceptions"] = records
    if report["Core_exit"] == 0:
        assert initialized and not records
        report["outcome"] = "startup_succeeded_not_reproduced"
    else:
        assert report["Core_exit"] not in (None, 0) and records, (
            "refusal must include original private caught exception"
        )
        report["outcome"] = "startup_refusal_captured"
    report["result"] = "passed_diagnostic_only"
except Exception as error:
    import traceback

    report.update(result="failed", error=repr(error), traceback=traceback.format_exc())
finally:
    import runpy

    exporter = runpy.run_path("/tmp/owned-core-export.py")["export_roots"]
    try:
        report["before_cleanup_export"] = exporter(
            {"core": WORK, "native": HOME}, OUT / "before-cleanup"
        )
        assert report["before_cleanup_export"]["complete_regular_files"]
    except Exception as error:
        report["export_error_before"] = repr(error)
    candidates = list(report["known_native"])
    if proof is not None:
        candidates.append(proof["child"])
    if core is not None:
        candidates.append(asdict(core))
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
        report["after_cleanup_export"] = exporter(
            {"core": WORK, "native": HOME}, OUT / "after-cleanup"
        )
        assert report["after_cleanup_export"]["complete_regular_files"]
    except Exception as error:
        report["export_error_after"] = repr(error)
    report["all_private_exceptions"] = exceptions()
    (OUT / "startup-capture-terminal.bin").write_bytes(transcript)
    if master is not None:
        os.close(master)
    (OUT / "startup-capture-controller.json").write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report, indent=2))
raise SystemExit(
    0
    if report["result"] == "passed_diagnostic_only"
    and not report["forced_cleanup"]
    and "export_error_before" not in report
    and "export_error_after" not in report
    else 1
)
