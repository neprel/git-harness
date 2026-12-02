"""Real disposable timer workers over synthetic delivery and private registration."""

import json
import os
import select
import signal
import sys
import time
from datetime import datetime
from pathlib import Path

import psutil
import pytest

from git_harness.processes import ProcessIdentity, read_workers, stop_workers
from git_harness.session import NativeSession, RuntimeOwner, Target, atomic_json, register

pytestmark = pytest.mark.integration
PROGRAM = Path(__file__).resolve().parents[1] / "support/timer_program.py"


@pytest.fixture
def target(workspace, fake_harness):
    owner = psutil.Process()
    target = Target(workspace.work / ".harness/agent.json", workspace.work)
    register(
        target,
        NativeSession(
            "fake",
            str(workspace.root),
            workspace.work,
            owner=RuntimeOwner("", ProcessIdentity(owner.pid, owner.create_time()), "timer-owner"),
        ),
        fake_harness,
        1,
    )
    atomic_json(workspace.root / "timer-state.json", {"available": True, "activity": "idle"})
    try:
        yield target
    finally:
        if target.path.exists():
            stop_workers(target, 2)


def wait_for(predicate, seconds=5):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        value = predicate()
        if value:
            return value
        time.sleep(0.01)
    raise AssertionError("timed out waiting for disposable timer")


def wait_output(process, marker, seconds=5):
    """Wait for the worker outcome before interrupting its next loop iteration."""
    captured = bytearray()
    deadline = time.monotonic() + seconds
    while marker not in captured:
        remaining = deadline - time.monotonic()
        assert remaining > 0 and select.select([process.stdout], [], [], remaining)[0]
        part = os.read(process.stdout.fileno(), 65536)
        assert part, "timer exited before reporting admission"
        captured.extend(part)
    return bytes(captured)


def admissions(workspace):
    path = workspace.root / "timer-admissions.jsonl"
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


def spawn(processes, target, *options):
    return processes.spawn(
        [
            sys.executable,
            str(PROGRAM),
            "timer",
            "--target",
            str(target.path),
            "--check-interval",
            "20ms",
            *options,
        ]
    )


def test_actual_foreground_timer_delivers_utf8_scheduled_instant_and_ctrl_c_cleans(
    target, workspace, processes
):
    process = spawn(processes, target, "--every", "300ms", "--message", "Проверь работу")
    record = wait_for(lambda: next(iter(read_workers(target, "timers")), None))
    delivered = wait_for(lambda: admissions(workspace))
    payload = delivered[0]["payload"]
    assert payload["event"] == "timer.tick" and payload["message"] == "Проверь работу"
    assert payload["timestamp"].endswith("Z")
    scheduled = datetime.fromisoformat(payload["timestamp"]).timestamp()
    assert scheduled >= record["created_at"] + 0.25
    assert datetime.fromisoformat(delivered[0]["observed_at"]).timestamp() >= scheduled
    completed = wait_output(process, b"send: accepted")
    os.kill(process.pid, signal.SIGINT)
    remaining, stderr = process.communicate(timeout=3)
    stdout = completed + remaining
    assert process.returncode == 0 and not stderr
    assert b"tick: 1 pending" in stdout and b"send: accepted" in stdout
    assert read_workers(target, "timers") == []
    assert not list(workspace.work.glob("*.log"))


def test_background_ready_actual_pid_original_cwd_duplicate_and_stop(target, workspace, processes):
    log = workspace.work / "explicit.log"
    log.write_text("keep existing\n")
    process = spawn(
        processes,
        target,
        "--every",
        "1h",
        "--background",
        "--name",
        "clock",
        "--log-file",
        "explicit.log",
    )
    stdout, stderr = process.communicate(timeout=5)
    assert process.returncode == 0 and not stderr
    record = read_workers(target, "timers")[0]
    assert record["status"] == "running" and record["pid"] != process.pid
    assert str(record["pid"]).encode() in stdout and record["id"].encode() in stdout
    assert record["cwd"] == str(workspace.work)
    assert record["created_at"] == psutil.Process(record["pid"]).create_time()
    assert record["command"][0] == psutil.Process(record["pid"]).cmdline()[0]
    assert "--worker-bootstrap" not in record["command"]
    assert record["command"][1] == str(PROGRAM)
    duplicate = spawn(processes, target, "--every", "60m", "--name", "other", "--quiet")
    out, err = duplicate.communicate(timeout=5)
    assert duplicate.returncode == 0 and out == b"" and err == b""
    assert len(read_workers(target, "timers")) == 1
    before = target.path.read_bytes()
    assert stop_workers(target, 2, timer="clock") == [record["id"]]
    assert read_workers(target, "timers") == [] and target.path.read_bytes() == before
    assert log.read_text().startswith("keep existing\n")
    assert psutil.Process(os.getpid()).is_running()


@pytest.mark.parametrize(
    "state,code", [({"available": False}, 3), ({"available": True, "result": "uncertain"}, 5)]
)
def test_confirmed_offline_or_uncertain_admission_exits_without_retry(
    target, workspace, processes, state, code
):
    atomic_json(workspace.root / "timer-state.json", state)
    process = spawn(processes, target, "--every", "50ms", "--unavailable-timeout", "0")
    out, err = process.communicate(timeout=5)
    assert process.returncode == code
    assert read_workers(target, "timers") == []
    assert len(admissions(workspace)) == (1 if code == 5 else 0)
    assert b"uncertain" in err if code == 5 else b"unavailable" in err


def test_busy_unknown_and_offline_recover_same_owner_without_native_queue_flood(
    target, workspace, processes
):
    atomic_json(workspace.root / "timer-state.json", {"available": None})
    process = spawn(processes, target, "--every", "100ms", "--unavailable-timeout", "200ms")
    wait_for(lambda: read_workers(target, "timers"))
    time.sleep(0.25)  # Unknown must not exhaust the confirmed-offline budget.
    assert process.poll() is None and admissions(workspace) == []
    atomic_json(workspace.root / "timer-state.json", {"available": True, "activity": "waiting"})
    time.sleep(0.2)
    assert admissions(workspace) == []
    atomic_json(workspace.root / "timer-state.json", {"available": False})
    time.sleep(0.04)
    atomic_json(workspace.root / "timer-state.json", {"available": True, "activity": "idle"})
    wait_for(lambda: admissions(workspace))
    assert len(admissions(workspace)) <= 2
    assert all("message" not in entry["payload"] for entry in admissions(workspace))
    stop_workers(target, 2)
    process.wait(timeout=3)
    assert process.returncode == 0


def test_owner_removal_exits_and_releases_resources(target, workspace, processes):
    process = spawn(processes, target, "--every", "1h")
    wait_for(lambda: read_workers(target, "timers"))
    target.path.unlink()
    out, err = process.communicate(timeout=5)
    assert process.returncode == 6 and b"owner_changed" in err
    assert read_workers(target, "timers") == [] and admissions(workspace) == []


def test_background_initialization_failure_preserves_typed_offline_exit_and_no_record(
    target, workspace, processes
):
    atomic_json(workspace.root / "timer-state.json", {"available": False})
    process = spawn(
        processes, target, "--every", "1h", "--background", "--unavailable-timeout", "0"
    )
    out, err = process.communicate(timeout=5)
    assert process.returncode == 3 and not out and b"worker_start_failed" in err
    assert read_workers(target, "timers") == [] and admissions(workspace) == []
