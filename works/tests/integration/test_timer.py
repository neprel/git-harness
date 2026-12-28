"""Real disposable timer workers over synthetic delivery and private registration."""

import json
import os
import select
import signal
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

import psutil
import pytest

from git_harness.harnesses.base import DiscoverResult
from git_harness.processes import ProcessIdentity, read_workers, stop_workers
from git_harness.session import NativeSession, RuntimeOwner, Target, atomic_json, register
from tests.support.worker_program import native_arguments

pytestmark = pytest.mark.integration
PROGRAM = Path(__file__).resolve().parents[1] / "support/timer_program.py"


@pytest.fixture
def target(workspace, fake_harness):
    owner = psutil.Process()
    target = Target(workspace.work / ".harness/agent.json", workspace.work)
    data = register(
        target,
        NativeSession(
            "fake",
            str(workspace.root),
            workspace.work,
            owner=RuntimeOwner("", ProcessIdentity(owner.pid, owner.create_time())),
        ),
        fake_harness,
        1,
    )
    captured = NativeSession(
        "fake",
        str(workspace.root),
        workspace.work,
        owner=RuntimeOwner(data["agent_id"], ProcessIdentity(owner.pid, owner.create_time())),
    )
    fake_harness.discover = lambda request: DiscoverResult(captured, ("fixture caller Native",))
    atomic_json(workspace.root / "timer-state.json", {"available": True, "activity": "idle"})
    try:
        yield target
    finally:
        if target.path.exists():
            stop_workers(target, 2)


@pytest.fixture
def native(target, fake_harness):
    return fake_harness.discover(None).session


def wait_for(predicate):
    while True:
        value = predicate()
        if value:
            return value
        time.sleep(0.01)
    raise AssertionError("timed out waiting for disposable timer")


def wait_output(process, marker):
    """Wait for the worker outcome before interrupting its next loop iteration."""
    captured = bytearray()
    while marker not in captured:
        assert select.select([process.stdout], [], [])[0]
        part = os.read(process.stdout.fileno(), 65536)
        assert part, "timer exited before reporting admission"
        captured.extend(part)
    return bytes(captured)


def admissions(workspace):
    path = workspace.root / "timer-admissions.jsonl"
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


def spawn(processes, target, native, *options):
    return processes.spawn(
        [
            sys.executable,
            str(PROGRAM),
            *native_arguments(native),
            "timer",
            "--target",
            str(target.path),
            "--check-interval",
            "20ms",
            *options,
        ]
    )


def test_actual_foreground_timer_delivers_utf8_scheduled_instant_and_ctrl_c_cleans(
    native, target, workspace, processes
):
    process = spawn(processes, target, native, "--every", "300ms", "--message", "Проверь работу")
    record = wait_for(lambda: next(iter(read_workers(target, "timers")), None))
    delivered = wait_for(lambda: admissions(workspace))
    payload = delivered[0]["payload"]
    assert payload["event"] == "timer.tick" and payload["message"] == "Проверь работу"
    assert payload["timestamp"].endswith("Z")
    scheduled = datetime.fromisoformat(payload["timestamp"]).timestamp()
    assert scheduled >= record["created_at"] + 0.25
    assert datetime.fromisoformat(delivered[0]["observed_at"]).timestamp() >= scheduled
    completed = wait_output(process, b"Message sent.")
    os.kill(process.pid, signal.SIGINT)
    remaining, stderr = process.communicate()
    stdout = completed + remaining
    assert process.returncode == 0 and not stderr
    assert b"tick: 1 pending" in stdout and b"Message sent." in stdout
    assert read_workers(target, "timers")[0]["status"] == "stale"
    assert stop_workers(target, 1) == [record["id"]]
    assert read_workers(target, "timers") == []
    assert not list(workspace.work.glob("*.log"))


def test_background_ready_actual_pid_original_cwd_duplicate_and_stop(
    native, target, workspace, processes
):
    log = workspace.work / "explicit.log"
    log.write_text("keep existing\n")
    process = spawn(
        processes,
        target,
        native,
        "--every",
        "1h",
        "--background",
        "--name",
        "clock",
        "--log-file",
        "explicit.log",
    )
    stdout, stderr = process.communicate()
    assert process.returncode == 0 and not stderr
    record = read_workers(target, "timers")[0]
    assert record["status"] == "running" and record["pid"] != process.pid
    assert b"Timer initialized: clock" in stdout and record["id"].encode() in stdout
    assert record["cwd"] == str(workspace.work)
    assert record["created_at"] == psutil.Process(record["pid"]).create_time()
    assert record["command"][0] == psutil.Process(record["pid"]).cmdline()[0]
    assert "--worker-bootstrap" not in record["command"]
    assert record["command"][1] == str(PROGRAM)
    duplicate = spawn(processes, target, native, "--every", "60m", "--name", "other", "--quiet")
    out, err = duplicate.communicate()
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
    native, target, workspace, processes, state, code
):
    atomic_json(workspace.root / "timer-state.json", state)
    process = spawn(processes, target, native, "--every", "50ms", "--unavailable-timeout", "0")
    out, err = process.communicate()
    assert process.returncode == code
    if records := read_workers(target, "timers"):
        assert all(record["status"] == "stale" for record in records)
        assert stop_workers(target, 1) == [record["id"] for record in records]
    assert read_workers(target, "timers") == []
    assert len(admissions(workspace)) == (1 if code == 5 else 0)
    assert b"Message status unknown" in err if code == 5 else b"unavailable" in err


def test_busy_unknown_and_offline_recover_same_owner_without_native_queue_flood(
    native, target, workspace, processes
):
    atomic_json(workspace.root / "timer-state.json", {"available": None})
    process = spawn(processes, target, native, "--every", "100ms", "--unavailable-timeout", "200ms")
    wait_for(lambda: read_workers(target, "timers"))
    time.sleep(0.25)  # Unknown must not exhaust the confirmed-offline budget.
    assert process.poll() is None and admissions(workspace) == []
    atomic_json(workspace.root / "timer-state.json", {"available": True, "activity": "waiting"})
    time.sleep(0.2)
    assert admissions(workspace) == []
    atomic_json(workspace.root / "timer-state.json", {"available": False})
    time.sleep(0.04)
    atomic_json(workspace.root / "timer-state.json", {"available": True, "activity": "idle"})
    snapshot = wait_for(lambda: admissions(workspace))
    assert all(set(entry["payload"]) == {"event", "timestamp"} for entry in snapshot)
    assert all(entry["payload"]["event"] == "timer.tick" for entry in snapshot)
    instants = [datetime.fromisoformat(entry["payload"]["timestamp"]) for entry in snapshot]
    assert all(instant.utcoffset() == timedelta(0) for instant in instants)
    assert instants == sorted(set(instants))
    assert all(
        (instant - instants[0]) % timedelta(milliseconds=100) == timedelta(0)
        for instant in instants
    )
    stop_workers(target, 2)
    process.wait()
    assert process.returncode == 0


def test_owner_removal_exits_and_releases_resources(
    native, target, workspace, processes, monkeypatch
):
    process = spawn(processes, target, native, "--every", "1h")
    wait_for(lambda: read_workers(target, "timers"))
    target.path.unlink()
    out, err = process.communicate()
    assert process.returncode == 6 and b"agent changed" in err
    records = read_workers(target, "timers")
    assert records[0]["status"] == "stale"
    from git_harness import worker_gc

    monkeypatch.setattr(worker_gc.psutil, "process_iter", lambda attrs: iter(()))
    assert worker_gc.collect(1, target).cleaned == [records[0]["id"]]
    assert read_workers(target, "timers") == [] and admissions(workspace) == []


def test_background_initialization_failure_preserves_typed_offline_exit_and_no_record(
    native, target, workspace, processes
):
    atomic_json(workspace.root / "timer-state.json", {"available": False})
    process = spawn(
        processes, target, native, "--every", "1h", "--background", "--unavailable-timeout", "0"
    )
    out, err = process.communicate()
    assert process.returncode == 3 and not out and b"unavailable" in err
    assert read_workers(target, "timers") == [] and admissions(workspace) == []


@pytest.mark.parametrize("command,kind", [("timer", "timers"), ("watcher", "watchers")])
@pytest.mark.parametrize("flag", ["-bv", "-vb"])
def test_background_clusters_preserve_python_option_and_initialize_one_foreground_worker(
    native, target, workspace, processes, command, kind, flag
):
    path = workspace.work / "watched"
    path.mkdir()
    options = ["--every", "1h"] if command == "timer" else ["--path", str(path)]
    parent = processes.spawn(
        [
            sys.executable,
            "-b",
            str(PROGRAM),
            *native_arguments(native),
            command,
            "--target",
            str(target.path),
            *options,
            flag,
            "--message=-b",
            "--name=--background",
        ]
    )
    output, error = parent.communicate()
    assert parent.returncode == 0, (output, error)
    try:
        rows = read_workers(target, kind)
        assert len(rows) == 1 and rows[0]["status"] == "running"
        record = rows[0]
        assert str(record["pid"]).encode() in output and record["id"].encode() in output
        assert record["name"] == "--background"
        child = psutil.Process(record["pid"])
        argv = child.cmdline()
        assert argv[1] == "-b" and "-v" in argv and flag not in argv
        assert "--message=-b" in argv and "--name=--background" in argv
        assert not child.children()
    finally:
        stop_workers(target, 2)
    assert read_workers(target, kind) == []


def test_shared_bootstrap_rejects_recursive_application_background_without_a_second_worker(
    native, target
):
    from git_harness.errors import GitHarnessError
    from git_harness.processes import WorkerSpec, start_background

    owner = native.owner
    spec = WorkerSpec(
        target, "timers", owner, {"every": 60}, ("git-harness", "timer"), native=native
    )
    with pytest.raises(GitHarnessError, match="before initialization") as error:
        start_background(spec, ("-b", str(PROGRAM), "timer", "--every", "1m", "-bv"), 3)
    assert error.value.exit_code == 2
    assert read_workers(target, "timers") == []


def test_delaying_only_parent_observer_exposes_regular_ticks_after_recovery(
    native, target, workspace, processes, monkeypatch
):
    """The live worker keeps its original schedule while its parent observes later."""
    actual = admissions
    snapshots = []
    delayed = False

    def observe(selected):
        nonlocal delayed
        state = json.loads((workspace.root / "timer-state.json").read_text())
        if not delayed and state.get("available") is True and state.get("activity") == "idle":
            delayed = True
            while len(actual(selected)) < 3:
                assert processes.children[-1].poll() is None
                time.sleep(0.01)
            snapshots.append(actual(selected))
        return actual(selected)

    monkeypatch.setattr(sys.modules[__name__], "admissions", observe)
    try:
        test_busy_unknown_and_offline_recover_same_owner_without_native_queue_flood(
            native, target, workspace, processes
        )
        # The old total-at-parent-observation cap would fail on these regular ticks.
        assert len(snapshots) == 1 and len(snapshots[0]) >= 3
        instants = [datetime.fromisoformat(row["payload"]["timestamp"]) for row in snapshots[0]]
        gaps = [
            (right - left).total_seconds() * 1_000_000
            for left, right in zip(instants, instants[1:], strict=False)
        ]
        assert all(gap > 0 and round(gap) % 100_000 == 0 for gap in gaps)
        assert all("message" not in row["payload"] for row in snapshots[0])
    finally:
        stop_workers(target, 2)
        for child in processes.children:
            child.wait(timeout=5)
    assert processes.children[-1].returncode == 0
    print({"sampled_admissions": len(snapshots[0]), "scheduled_gaps_us": gaps})


@pytest.mark.parametrize("change", ["duplicate", "order", "phase", "event", "message"])
def test_recovery_snapshot_rejects_invalid_ticks(
    native, target, workspace, processes, monkeypatch, change
):
    actual = admissions

    def observe(selected):
        rows = actual(selected)
        if not rows:
            return rows
        first = rows[0]
        instant = datetime.fromisoformat(first["payload"]["timestamp"])
        later = {
            **first,
            "payload": {
                **first["payload"],
                "timestamp": (instant + timedelta(milliseconds=100)).isoformat(),
            },
        }
        if change == "duplicate":
            return [first, first]
        if change == "order":
            return [later, first]
        if change == "phase":
            later["payload"]["timestamp"] = (instant + timedelta(microseconds=1)).isoformat()
        elif change == "event":
            later["payload"]["event"] = "other"
        else:
            later["payload"]["message"] = "unexpected"
        return [first, later]

    monkeypatch.setattr(sys.modules[__name__], "admissions", observe)
    try:
        with pytest.raises(AssertionError):
            test_busy_unknown_and_offline_recover_same_owner_without_native_queue_flood(
                native, target, workspace, processes
            )
    finally:
        stop_workers(target, 2)
        for child in processes.children:
            child.wait(timeout=5)
    assert processes.children[-1].returncode == 0
