"""Actual watchdog/worker processes with one isolated recording adapter."""

import json
import signal
import sys
import time
from pathlib import Path

import psutil
import pytest

from git_harness.processes import ProcessIdentity, read_workers, stop_workers
from git_harness.session import (
    NativeSession,
    RuntimeOwner,
    Target,
    atomic_json,
    read_registration,
    register,
)
from tests.support.worker_program import native_arguments

pytestmark = pytest.mark.integration
PROGRAM = Path(__file__).resolve().parents[1] / "support/watcher_program.py"


def until(predicate):
    while True:
        value = predicate()
        if value:
            return value
        time.sleep(0.01)
    raise AssertionError("watcher condition did not complete within budget")


@pytest.fixture
def watcher(workspace, fake_harness, processes):
    process = psutil.Process()
    launch = workspace.work / "agents/manager/1"
    launch.mkdir(parents=True)
    target = Target(launch / ".harness/agent.json", launch)
    owner = RuntimeOwner("", ProcessIdentity(process.pid, process.create_time()))
    data = register(target, NativeSession("fake", "native-A", launch, owner=owner), fake_harness, 1)
    native = NativeSession(
        "fake", "native-A", launch, owner=RuntimeOwner(data["agent_id"], owner.process)
    )
    capture, control = workspace.root / "capture.jsonl", workspace.root / "control.json"
    atomic_json(control, {"available": True})
    tasks = workspace.work / "tasks"
    tasks.mkdir()

    class Watcher:
        def command(self, *arguments):
            return processes.capture(
                [
                    sys.executable,
                    str(PROGRAM),
                    *native_arguments(native),
                    "--capture",
                    str(capture),
                    "--control",
                    str(control),
                    *arguments,
                ],
                timeout=15,
            )

        def start(self, *options):
            return processes.spawn(
                [
                    sys.executable,
                    str(PROGRAM),
                    *native_arguments(native),
                    "--capture",
                    str(capture),
                    "--control",
                    str(control),
                    "watcher",
                    "--target",
                    str(target.path),
                    "--path",
                    "tasks/**/*.md",
                    "--debounce",
                    "50ms",
                    "--max-wait",
                    "200ms",
                    "--check-interval",
                    "50ms",
                    "--unavailable-timeout",
                    "1s",
                    *options,
                ]
            )

        def records(self):
            return read_workers(target, "watchers")

        def captured(self):
            if not capture.exists():
                return []
            return [json.loads(line) for line in capture.read_text().splitlines()]

        def state(self, **values):
            atomic_json(control, values)

        @property
        def target(self):
            return target

        @property
        def tasks(self):
            return tasks

    result = Watcher()
    try:
        yield result
    finally:
        stop_workers(target, 2)


def changes(watcher):
    return [
        change for entry in watcher.captured() for change in entry["message"].get("changes", [])
    ]


def test_foreground_actual_hidden_moves_exclusions_and_ctrl_c(watcher):
    (watcher.tasks / "existing.md").write_text("no initial replay")
    (watcher.tasks / ".hidden").mkdir()
    (watcher.tasks / "private").mkdir()
    process = watcher.start("--ignore", "tasks/private/**", "--message", "Inspect 世界")
    record = until(watcher.records)[0]
    assert record["pid"] == process.pid and record["cwd"] == str(watcher.tasks.parent)
    assert "--worker-bootstrap" not in record["command"]
    time.sleep(0.1)
    assert watcher.captured() == []
    hidden = watcher.tasks / ".hidden/世界.md"
    hidden.write_text("new")
    until(
        lambda: any(
            value.get("path") == "../../../tasks/.hidden/世界.md" for value in changes(watcher)
        )
    )
    (watcher.tasks / "private/ignored.md").write_text("excluded")
    moved = watcher.tasks / "done.md"
    hidden.rename(moved)
    until(
        lambda: any(
            value.get("type") == "moved" and value.get("to") == "../../../tasks/done.md"
            for value in changes(watcher)
        )
    )
    moved.unlink()
    until(
        lambda: any(
            value == {"type": "deleted", "path": "../../../tasks/done.md"}
            for value in changes(watcher)
        )
    )
    process.send_signal(signal.SIGINT)
    stdout, stderr = process.communicate()
    assert process.returncode == 0
    assert watcher.records()[0]["status"] == "stale"
    stop_workers(watcher.target, 2)
    assert watcher.records() == []
    assert "Inspect 世界" not in stdout.decode() + stderr.decode()
    assert all(entry["message"].get("message") == "Inspect 世界" for entry in watcher.captured())
    assert not any(
        "private" in str(value) or value.get("path") == "../../../tasks/existing.md"
        for value in changes(watcher)
    )


def test_background_preserves_original_cwd_and_returns_existing_equivalent_worker(watcher):
    parent = watcher.start("--background", "--name", "first")
    stdout, stderr = parent.communicate()
    assert parent.returncode == 0, stderr.decode()
    record = watcher.records()[0]
    assert record["pid"] != parent.pid and record["cwd"] == str(watcher.tasks.parent)
    assert "Watcher first started" in stdout.decode() and record["id"] in stdout.decode()
    duplicate = watcher.start("-b", "--name", "other")
    duplicate_out, duplicate_err = duplicate.communicate()
    assert duplicate.returncode == 0, duplicate_err.decode()
    assert len(watcher.records()) == 1 and record["id"] in duplicate_out.decode()
    (watcher.tasks / "relative.md").write_text("observed from caller cwd")
    until(
        lambda: any(value.get("path") == "../../../tasks/relative.md" for value in changes(watcher))
    )
    assert stop_workers(watcher.target, 2) == [record["id"]]
    assert watcher.records() == []


def test_busy_defers_one_pending_batch_until_same_owner_reconnects(watcher):
    watcher.state(available=True, status="busy", safe_queue=False)
    process = watcher.start()
    until(watcher.records)
    for index in range(100):
        (watcher.tasks / f"{index}.md").write_text("bounded")
    time.sleep(0.3)
    assert process.poll() is None and watcher.captured() == []
    watcher.state(available=True, status="idle")
    until(watcher.captured)
    assert watcher.captured()[0]["message"] == {
        "event": "fs.changed",
        "rescan": True,
        "paths": ["../../../tasks/**/*.md"],
    }


def test_uncertain_actual_admission_exits_once_without_retry(watcher):
    watcher.state(available=True, delivery="uncertain")
    process = watcher.start()
    until(watcher.records)
    (watcher.tasks / "one.md").write_text("one uncertain payload")
    process.communicate()
    assert process.returncode == 5 and len(watcher.captured()) == 1
    assert watcher.records()[0]["status"] == "stale"
    stop_workers(watcher.target, 2)
    assert watcher.records() == []


@pytest.mark.parametrize("background", [False, True])
@pytest.mark.parametrize("state,code", [({"available": False}, 3), ({"unsupported": True}, 4)])
def test_failed_initialization_has_no_worker(watcher, background, state, code):
    watcher.state(**state)
    options = ["--unavailable-timeout", "0"] + (["--background"] if background else [])
    process = watcher.start(*options)
    process.communicate()
    assert process.returncode == code and watcher.records() == []


def test_unknown_is_not_offline_and_event_survives_reconnection(watcher):
    watcher.state(available=None, status="unknown")
    process = watcher.start("--unavailable-timeout", "0")
    until(watcher.records)
    (watcher.tasks / "pending.md").write_text("pending")
    time.sleep(0.2)
    assert process.poll() is None and watcher.captured() == []
    watcher.state(available=True)
    until(watcher.captured)


def test_owner_change_ends_worker_without_admitting_pending_batch(watcher):
    watcher.state(available=True, status="waiting")
    process = watcher.start()
    until(watcher.records)
    (watcher.tasks / "pending.md").write_text("pending")
    data = read_registration(watcher.target)
    data["agent_id"] = "new-owner"
    atomic_json(watcher.target.path, data)
    process.communicate()
    assert process.returncode == 6 and watcher.captured() == []
    assert watcher.records()[0]["status"] == "stale"
    stop_workers(watcher.target, 2)
    assert watcher.records() == []


def test_root_recreation_recovers_native_watch_and_requests_rescan(watcher):
    process = watcher.start()
    until(watcher.records)
    deletion_boundary = len(watcher.captured())
    watcher.tasks.rmdir()
    until(
        lambda: any(
            entry["message"].get("rescan") for entry in watcher.captured()[deletion_boundary:]
        )
    )
    recreation_boundary = len(watcher.captured())
    watcher.tasks.mkdir()
    (watcher.tasks / "after.md").write_text("recreated")
    until(
        lambda: any(
            entry["message"].get("rescan")
            or any(
                value.get("path") == "../../../tasks/after.md"
                for value in entry["message"].get("changes", [])
            )
            for entry in watcher.captured()[recreation_boundary:]
        )
    )
    assert process.poll() is None


@pytest.mark.parametrize("background", [False, True])
def test_explicit_log_appends_once_and_does_not_record_default_message(
    watcher, workspace, background
):
    log = workspace.root / "watcher.log"
    log.write_text("preserved prefix\n")
    process = watcher.start("--log-file", str(log), *(["--background"] if background else []))
    if background:
        stdout, stderr = process.communicate()
        assert process.returncode == 0, stderr.decode()
        assert "Watcher" in stdout.decode() and "started" in stdout.decode()
    until(watcher.records)
    (watcher.tasks / "logged.md").write_text("filesystem content must not be logged")
    until(watcher.captured)
    stop_workers(watcher.target, 2)
    if not background:
        process.communicate()
        assert process.returncode == 0
    content = log.read_text()
    assert content.startswith("preserved prefix\n")
    assert content.count("watching 1 patterns") == 1 and "Message sent." in content
    assert "filesystem content must not be logged" not in content


def test_foreground_failure_is_logged_once_and_never_retried(watcher, workspace):
    log = workspace.root / "watcher.log"
    watcher.state(available=True, delivery="uncertain")
    process = watcher.start("--log-file", str(log))
    until(watcher.records)
    (watcher.tasks / "one.md").write_text("one attempt")
    _, stderr = process.communicate()
    assert process.returncode == 5 and len(watcher.captured()) == 1
    assert log.read_text().count("delivery_uncertain:") == 1
    assert stderr.decode().count("Delivery not confirmed.") == 1


def test_explicitly_ignored_log_inside_watch_does_not_feed_back(watcher):
    log = watcher.tasks / "own.md"
    process = watcher.start("--log-file", str(log), "--ignore", "tasks/own.md")
    until(watcher.records)
    (watcher.tasks / "source.md").write_text("source")
    until(watcher.captured)
    time.sleep(0.15)
    assert not any(value.get("path") == "../../../tasks/own.md" for value in changes(watcher))
    assert process.poll() is None


@pytest.mark.parametrize("background", [False, True])
def test_only_own_log_is_automatically_excluded_and_reported(watcher, background):
    own_log, other_log = watcher.tasks / "own.log", watcher.tasks / "other.log"
    process = watcher.start(
        "--path",
        "tasks/**/*.log",
        "--log-file",
        str(own_log),
        *(["--background"] if background else []),
    )
    parent_stdout = b""
    if background:
        parent_stdout, stderr = process.communicate()
        assert process.returncode == 0, stderr.decode()
        assert stderr.decode().count("excluding own log:") == 1
    until(watcher.records)
    other_log.write_text("another log follows ordinary patterns")
    until(
        lambda: any(value.get("path") == "../../../tasks/other.log" for value in changes(watcher))
    )
    (watcher.tasks / "source.md").write_text("watched source")
    until(
        lambda: any(value.get("path") == "../../../tasks/source.md" for value in changes(watcher))
    )
    time.sleep(0.3)
    assert not any(value.get("path") == "../../../tasks/own.log" for value in changes(watcher))
    stop_workers(watcher.target, 2)
    if not background:
        _, stderr = process.communicate()
        assert process.returncode == 0
        assert stderr.decode().count("excluding own log:") == 1
    assert own_log.read_text().count("excluding own log:") == 1


def test_own_open_log_remains_excluded_after_move(watcher):
    own_log, moved_log = watcher.tasks / "own.log", watcher.tasks / "moved.log"
    process = watcher.start("--path", "tasks/**/*.log", "--log-file", str(own_log))
    until(watcher.records)
    own_log.rename(moved_log)
    (watcher.tasks / "source.md").write_text("source event writes to the open moved log")
    until(
        lambda: any(value.get("path") == "../../../tasks/source.md" for value in changes(watcher))
    )
    time.sleep(0.3)
    assert not any(
        value.get("path") in {"../../../tasks/own.log", "../../../tasks/moved.log"}
        or value.get("from") in {"../../../tasks/own.log", "../../../tasks/moved.log"}
        or value.get("to") in {"../../../tasks/own.log", "../../../tasks/moved.log"}
        for value in changes(watcher)
    )
    assert process.poll() is None


def test_quiet_still_reports_own_log_exclusion_once(watcher):
    log = watcher.tasks / "own.md"
    process = watcher.start("--quiet", "--log-file", str(log))
    until(watcher.records)
    stop_workers(watcher.target, 2)
    stdout, stderr = process.communicate()
    assert process.returncode == 0 and stdout == b""
    assert stderr.decode().count("excluding own log:") == 1
    assert log.read_text().count("excluding own log:") == 1


def test_actual_inactivity_worker_notifies_once_then_matching_activity_rearms(watcher):
    process = watcher.start(
        "--inactive-for", "200ms", "--events", "modified", "--message", "status?"
    )
    until(watcher.records)
    first = until(watcher.captured)[0]["message"]
    assert first["event"] == "fs.inactive" and first["quiet_for"] == 0.2
    assert first["paths"] == ["../../../tasks/**/*.md"] and first["message"] == "status?"
    (watcher.tasks / "activity.md").write_text("matching physical activity")
    until(lambda: len(watcher.captured()) >= 2)
    second = watcher.captured()[1]["message"]
    assert second["event"] == "fs.inactive" and second["timestamp"] != first["timestamp"]
    assert all(x["message"]["event"] == "fs.inactive" for x in watcher.captured())
    process.send_signal(signal.SIGINT)
    _, stderr = process.communicate()
    assert process.returncode == 0, stderr
    assert watcher.records()[0]["status"] == "stale"
    stop_workers(watcher.target, 2)
    assert watcher.records() == []


def test_saved_background_watch_is_idempotent_stop_retains_and_remove_deletes_only_owned(watcher):
    before = read_registration(watcher.target)
    parent = watcher.start("--save", "--background", "--name", "saved-watch")
    _, stderr = parent.communicate()
    assert parent.returncode == 0, stderr
    first = until(watcher.records)[0]
    saved = read_registration(watcher.target)
    definition = saved["triggers"]["watchers"]["saved-watch"]
    assert definition["path"] == ["../../../tasks/**/*.md"]
    assert not {"pid", "command", "agent_id", "cwd", "boot", "background"} & definition.keys()
    assert saved["agent_id"] == before["agent_id"]
    repeat = watcher.start("--save", "--background", "--name", "saved-watch")
    stdout, stderr = repeat.communicate()
    assert repeat.returncode == 0 and first["id"] in stdout.decode(), stderr
    assert "already running" in stdout.decode()
    assert len(watcher.records()) == 1 and watcher.records()[0]["id"] == first["id"]
    stop_workers(watcher.target, 2)
    assert read_registration(watcher.target)["triggers"]["watchers"]["saved-watch"] == definition
    assert watcher.records() == []
    restarted = watcher.start("--save", "--background", "--name", "saved-watch")
    _, stderr = restarted.communicate()
    assert restarted.returncode == 0, stderr
    assert watcher.records()[0]["id"] != first["id"]
    removed = watcher.command(
        "watcher", "--target", str(watcher.target.path), "--remove", "saved-watch"
    )
    assert removed.returncode == 0, removed.stderr
    assert (
        watcher.records() == [] and read_registration(watcher.target)["triggers"]["watchers"] == {}
    )
    again = watcher.command(
        "watcher", "--target", str(watcher.target.path), "--remove", "saved-watch"
    )
    assert again.returncode == 0, again.stderr


def test_saved_timer_uses_same_verified_worker_lifecycle(watcher):
    command = [
        "timer",
        "--target",
        str(watcher.target.path),
        "--every",
        "1h",
        "--save",
        "--background",
        "--name",
        "saved-timer",
    ]
    result = watcher.command(*command)
    assert result.returncode == 0, result.stderr
    records = read_workers(watcher.target, "timers")
    assert len(records) == 1 and records[0]["status"] == "running"
    assert read_registration(watcher.target)["triggers"]["timers"]["saved-timer"]["every"] == 3600
    result = watcher.command(
        "timer", "--target", str(watcher.target.path), "--remove", "saved-timer"
    )
    assert result.returncode == 0, result.stderr
    assert read_workers(watcher.target, "timers") == []


@pytest.mark.parametrize("saved_first", [False, True])
def test_saved_and_transient_share_execution_outside_recipient_directory(watcher, saved_first):
    first = watcher.start(
        "--background", *(["--save"] if saved_first else []), "--name", "shared-watch"
    )
    _, stderr = first.communicate()
    assert first.returncode == 0, stderr
    original = until(watcher.records)[0]
    second = watcher.start(
        "--background", *([] if saved_first else ["--save"]), "--name", "shared-watch"
    )
    _, stderr = second.communicate()
    assert second.returncode == 0, stderr
    assert [record["id"] for record in watcher.records()] == [original["id"]]
    assert original["cwd"] != str(watcher.target.launch_directory)
    removed = watcher.command(
        "watcher", "--target", str(watcher.target.path), "--remove", "shared-watch"
    )
    assert removed.returncode == 0, removed.stderr
    assert watcher.records() == []
