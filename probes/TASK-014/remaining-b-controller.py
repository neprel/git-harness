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
from dataclasses import asdict
from pathlib import Path

from git_harness.defaults import Environment
from git_harness.harnesses import HARNESSES
from git_harness.harnesses.pi import native, read_context
from git_harness.history import EventKind, HistoryStore, SourceIdentity
from git_harness.session import (
    NativeSession,
    native_session,
    read_registration,
    registered_owner,
    resolve_target,
)

OUT = Path("/evidence")
SEED = "TASK014_INSTALLED_SEED 世界\nsecond line"
FOLLOWUP = "/gh-literal TASK014_INSTALLED_FOLLOWUP"
NEW = "TASK014_RESTORED_NEW_TURN"
env = dict(os.environ)
target = resolve_target(".", Path.cwd(), Environment.from_environ(env), create=True)
store = HistoryStore(target, Environment.from_environ(env))
report = {"actions": [], "views": [], "forced_kill": False}
deadline = time.monotonic() + 125
cleanup_deadline = None


def phase_end():
    return cleanup_deadline if cleanup_deadline is not None else deadline


def budget(maximum):
    remaining = phase_end() - time.monotonic()
    if remaining <= 0:
        raise TimeoutError("finite work/cleanup budget exhausted")
    return min(maximum, remaining)


def verify_history(before, after, sid):
    assert after.events[: len(before.events)] == before.events
    suffix = after.events[len(before.events) :]
    assert len(suffix) == 2
    assert [(str(event.role), event.content.text) for event in suffix] == [
        ("user", NEW),
        ("assistant", "TASK014_INSTALLED_REPLY_3"),
    ]
    assert all(
        event.kind is EventKind.MESSAGE
        and event.provenance.harness == "pi"
        and event.provenance.session_id == sid
        for event in suffix
    )
    assert after.source == SourceIdentity("pi", sid)


def core(*arguments, expected=0):
    result = run_process(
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
        timeout=budget(5),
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


def run_process(argv, **options):
    try:
        return subprocess.run(argv, **options)
    except subprocess.TimeoutExpired as error:

        def partial(value):
            return value.decode(errors="replace") if isinstance(value, bytes) else value or ""

        report["actions"].append(
            {"timed_out": argv, "stdout": partial(error.stdout), "stderr": partial(error.stderr)}
        )
        raise


class View:
    def __init__(self, name, argv):
        budget(1)
        self.name, self.output, self.status = name, bytearray(), None
        self.trust_at, self.trusted = None, False
        self.pid, self.master = pty.fork()
        if self.pid == 0:
            os.execve(argv[0], argv, env)
        fcntl.ioctl(self.master, termios.TIOCSWINSZ, struct.pack("HHHH", 40, 120, 0, 0))
        self.record = {"name": name, "pid": self.pid, "argv": argv, "normal_exit": False}
        report["views"].append(self.record)

    def pump(self):
        budget(1)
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
        until = min(phase_end(), time.monotonic() + seconds)
        while time.monotonic() < until:
            self.pump()
            result = predicate()
            if result:
                return result
            assert self.status is None, "TUI exited before required observation"
        raise AssertionError("bounded TUI observation expired")

    def command(self, text):
        assert self.status is None
        offset = len(self.output)
        os.write(self.master, text.encode())
        try:
            self.wait(
                lambda: (
                    text
                    in re.sub(
                        r"\x1b\[[0-?]*[ -/]*[@-~]",
                        "",
                        self.output[offset:].decode(errors="replace"),
                    )
                ),
                seconds=5,
            )
        except Exception:
            self.record["input_uncertain"] = True
            raise
        os.write(self.master, b"\r")
        report["actions"].append({"native-command": text, "view": self.name})

    def quit(self):
        self.command("/quit")
        until = min(phase_end(), time.monotonic() + 10)
        while self.status is None and time.monotonic() < until:
            self.pump()
        assert self.status is not None and os.waitstatus_to_exitcode(self.status) == 0
        self.record["normal_exit"] = True

    def close(self):
        try:
            if (
                self.status is None
                and not self.record.get("input_uncertain")
                and "idle" in globals()
            ):
                try:
                    observed = idle()
                    if observed and observed[0].owner.process.pid == self.record.get("native_pid"):
                        self.quit()
                except Exception as error:
                    self.record["cleanup_quit_error"] = repr(error)
            if self.status is None:
                report.update(result="failed", forced_kill=True)
                # pty.fork created this unreaped child as its own session/group.
                # Include only that owned group, including the foreground launcher.
                with suppress(ProcessLookupError):
                    os.killpg(self.pid, signal.SIGKILL)
                until = min(phase_end(), time.monotonic() + 2)
                while self.status is None and time.monotonic() < until:
                    waited, status = os.waitpid(self.pid, os.WNOHANG)
                    if waited:
                        self.status = status
                    else:
                        time.sleep(0.01)
                self.record["unreaped"] = self.status is None
            self.record["exit"] = (
                os.waitstatus_to_exitcode(self.status) if self.status is not None else None
            )
        finally:
            try:
                (OUT / (self.name + "-tui.bin")).write_bytes(self.output)
            finally:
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
    result = HARNESSES["pi"].probe(ProbeRequest(session, budget(2), registration_path=target.path))
    return (session, result) if result.available is True else None


def idle():
    result = state()
    return result if result and result[1].status == "idle" else None


views = []
try:
    from git_harness.harnesses.base import ProbeRequest, ReadHistoryRequest

    node, entry = sys.argv[1:]
    before = store.snapshot()
    assert before is not None and len(before.events) == 4
    assert before.source.harness == "pi"
    data = read_registration(target)
    owner, alive = registered_owner(target, data)
    assert alive is False, "Core did not establish the copied actual former owner ended"
    former = native_session(target, data, owner)
    assert former.session_id == before.source.session_id
    assert (
        HARNESSES["pi"]
        .probe(ProbeRequest(former, budget(2), registration_path=target.path))
        .available
        is False
    )
    checkpoint = before.sessions[SourceIdentity("pi", former.session_id).key]
    file_a = read_context.decode(former)["session_file"]
    raw_a = file_a.read_bytes()
    assert len(raw_a) == checkpoint.cursor.byte_offset
    assert hashlib.sha256(raw_a).hexdigest() == checkpoint.cursor.prefix_sha256
    cold = HARNESSES["pi"].read_history(ReadHistoryRequest(former, budget(2), checkpoint.cursor))
    assert cold.cursor == checkpoint.cursor and not cold.events
    report["former"] = asdict(former)
    report["former_native_sha256"] = hashlib.sha256(raw_a).hexdigest()
    (OUT / "canonical-A.json").write_text(json.dumps(asdict(before), default=str, indent=2))
    (OUT / "A-native-preserved.jsonl").write_bytes(raw_a)
    file_a.rename(file_a.with_suffix(".preserved"))
    restored = json.loads(core("sync", "--harness", "pi", "--json"))
    repeated = json.loads(core("sync", "--harness", "pi", "--json"))
    assert restored["target_session_id"] == repeated["target_session_id"] != former.session_id
    sid_b = restored["target_session_id"]
    checkpoint_b = store.snapshot().sessions[SourceIdentity("pi", sid_b).key]
    origin_b = json.loads(checkpoint_b.history_context)
    bare_b = NativeSession(
        "pi",
        sid_b,
        read_context.path(origin_b["launch_directory"]),
        history_context=checkpoint_b.history_context,
    )
    prefix_path = read_context.decode(bare_b)["session_file"]
    prefix = prefix_path.read_bytes()
    (OUT / "B-import-prefix.jsonl").write_bytes(prefix)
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
    assert not (OUT / "provider-count").exists()
    core("message", NEW, expected=5)
    b.wait(
        lambda: (OUT / "provider-count").exists() and (OUT / "provider-count").read_text() == "1"
    )
    b.wait(idle)
    assert prefix_path.read_bytes().startswith(prefix)
    core("sync", "--json")
    settled = store.snapshot()
    core("sync", "--json")
    assert store.snapshot().revision == settled.revision
    verify_history(before, settled, sid_b)
    (OUT / "canonical-B-before-quit.json").write_text(
        json.dumps(asdict(settled), default=str, indent=2)
    )
    b.quit()
    final = store.snapshot()
    assert final.events == settled.events and final.source == SourceIdentity("pi", sid_b)
    assert prefix_path.read_bytes().startswith(prefix)
    assert file_a.with_suffix(".preserved").read_bytes() == raw_a
    assert not Path(receiving.endpoints["socket"]).exists()
    (OUT / "canonical-B-finalized.json").write_text(
        json.dumps(asdict(final), default=str, indent=2)
    )
    (OUT / "B-native.jsonl").write_bytes(prefix_path.read_bytes())
    report.update(
        result="passed",
        sid_a=former.session_id,
        sid_b=sid_b,
        imported_prefix_sha256=hashlib.sha256(prefix).hexdigest(),
        imported_prefix_bytes=len(prefix),
        canonical_before=len(before.events),
        canonical_after=len(final.events),
    )
except Exception as error:
    import traceback

    report.update(result="failed", error=repr(error), traceback=traceback.format_exc())
finally:
    cleanup_deadline = time.monotonic() + 15
    for view in reversed(views):
        try:
            view.close()
        except Exception as error:
            report.update(result="failed")
            view.record["cleanup_error"] = repr(error)
    (OUT / "controller.json").write_text(json.dumps(report, indent=2, default=str) + "\n")
raise SystemExit(0 if report.get("result") == "passed" and not report["forced_kill"] else 1)
