"""Real disposable workers, synthetic native owner, isolated home and records."""

import json
import os
import select
import sys
import time
from dataclasses import replace
from pathlib import Path

import psutil
import pytest

from git_harness.cli import main
from git_harness.errors import GitHarnessError
from git_harness.processes import (
    ProcessIdentity,
    WorkerSpec,
    read_workers,
    select_workers,
    start_background,
    stop_workers,
)
from git_harness.session import (
    NativeSession,
    RuntimeOwner,
    Target,
    atomic_json,
    read_registration,
    register,
    registered_owner,
)

pytestmark = pytest.mark.integration
PROGRAM = Path(__file__).resolve().parents[1] / "support/worker_program.py"


@pytest.fixture
def target(workspace, fake_harness):
    process = psutil.Process()
    owner = RuntimeOwner("", ProcessIdentity(process.pid, process.create_time()), "native-runtime")
    target = Target(workspace.work / ".harness/agent.json", workspace.work)
    register(
        target, NativeSession("fake", "native-A", workspace.work, owner=owner), fake_harness, 1
    )
    return target


def arguments(target, *args):
    return (str(PROGRAM), "--target", str(target.path), *args)


def spawn(processes, target, *args):
    process = processes.spawn([sys.executable, *arguments(target, *args)])
    assert select.select([process.stdout], [], [], 5)[0], "worker did not initialize"
    line = process.stdout.readline()
    assert line, process.stderr.read().decode()
    return process, json.loads(line)


def spec(target, kind="watchers", configuration=None, name=None):
    owner = registered_owner(target, read_registration(target))[0]
    return WorkerSpec(
        target,
        kind,
        owner,
        configuration or {"path": ["tasks/**"]},
        ("git-harness", "watcher", "--target", str(target.path)),
        name,
    )


def test_real_records_check_and_stop_preserve_native_and_history(target, processes):
    history = target.path.parent / "history/test.jsonl"
    history.parent.mkdir()
    history.write_text("preserved\n")
    before = target.path.read_bytes()
    process, report = spawn(processes, target, "--name", "task monitor")
    records = read_workers(target, "watchers")
    assert len(records) == 1 and records[0]["status"] == "running"
    assert records[0]["id"] == report["id"] and records[0]["pid"] == process.pid
    assert records[0]["name"] == "task monitor"
    assert records[0]["created_at"] == psutil.Process(process.pid).create_time()
    assert records[0]["cwd"] == psutil.Process(process.pid).cwd()
    assert len(report["id"]) == 32
    assert stop_workers(target, 2) == [report["id"]]
    process.wait(timeout=3)
    assert read_workers(target, "watchers") == []
    assert target.path.read_bytes() == before and history.read_text() == "preserved\n"
    assert psutil.Process(os.getpid()).is_running()  # native owner never signaled
    assert stop_workers(target, 1) == []


def test_equivalent_duplicate_excludes_name_and_multiple_names_allowed(target, processes):
    first, first_report = spawn(processes, target, "--name", "duplicate")
    second, second_report = spawn(processes, target, "--name", "other")
    second.wait(timeout=3)
    assert second_report["duplicate"] and second_report["id"] == first_report["id"]
    third, third_report = spawn(
        processes, target, "--name", "duplicate", "--configuration", '{"path":["different/**"]}'
    )
    assert third_report["id"] != first_report["id"]
    records = read_workers(target, "watchers")
    assert len(select_workers(records, "duplicate")) == 2
    assert set(stop_workers(target, 2, watcher="duplicate")) == {
        first_report["id"],
        third_report["id"],
    }
    first.wait(timeout=3)
    third.wait(timeout=3)


def test_selectors_and_kind_isolation(target, processes):
    watcher, w = spawn(processes, target)
    timer, t = spawn(processes, target, "--kind", "timers")
    assert stop_workers(target, 2, watcher=w["id"][:8]) == [w["id"]]
    watcher.wait(timeout=3)
    assert read_workers(target, "timers")[0]["id"] == t["id"]
    assert stop_workers(target, 2, timer=t["id"]) == [t["id"]]
    timer.wait(timeout=3)


def test_pid_reuse_never_signals_unrelated_process(target, processes):
    process, report = spawn(processes, target)
    path = target.path.parent / "watchers" / f"{report['id']}.pid"
    record = json.loads(path.read_text())
    record["pid"] = os.getpid()
    record["created_at"] = psutil.Process().create_time() - 100
    atomic_json(path, record)
    assert read_workers(target, "watchers")[0]["status"] == "stale"
    assert stop_workers(target, 1) == [report["id"]]
    assert process.poll() is None and psutil.Process().is_running()


def test_stop_timeout_keeps_record(target, processes):
    process, report = spawn(processes, target, "--ignore-term")
    with pytest.raises(GitHarnessError):
        stop_workers(target, 0.05)
    assert (target.path.parent / "watchers" / f"{report['id']}.pid").exists()
    assert process.poll() is None


def test_delayed_expected_owner_refuses_new_runtime(target, processes):
    process, report = spawn(processes, target)
    current = spec(target)
    with pytest.raises(GitHarnessError) as error:
        stop_workers(target, 1, expected_owner=replace(current.owner, runtime_id="old"))
    assert error.value.exit_code == 6 and process.poll() is None
    assert (target.path.parent / "watchers" / f"{report['id']}.pid").exists()


def test_background_ready_survives_parent_removing_consumed_bootstrap(target):
    log = target.path.parent / "background-ready.log"
    report = start_background(
        spec(target), arguments(target, "--wait-bootstrap-removal"), 3, log_file=log
    )
    try:
        deadline = time.monotonic() + 3
        while not log.read_text().strip() and time.monotonic() < deadline:
            time.sleep(0.005)
        # The child prints only AFTER its ready publication has fully returned.
        assert log.read_text().lstrip().startswith("{"), log.read_text()
        observed = json.loads(log.read_text())
        assert observed["id"] == report["id"] and observed["pid"] == report["record"]["pid"]
        assert read_workers(target, "watchers")[0]["status"] == "running"
    finally:
        stop_workers(target, 3)


def test_background_readiness_and_failure_are_bounded(target):
    request = spec(target)
    report = start_background(request, arguments(target), 3)
    try:
        assert report["status"] == "ready" and not report["duplicate"]
        assert report["record"]["pid"] != os.getpid()
        assert read_workers(target, "watchers")[0]["status"] == "running"
    finally:
        stop_workers(target, 2)
    with pytest.raises(GitHarnessError):
        start_background(request, arguments(target, "--fail-init"), 2)
    assert read_workers(target, "watchers") == []
    started = time.monotonic()
    with pytest.raises(GitHarnessError) as error:
        start_background(request, arguments(target, "--delay", "5"), 0.05)
    assert error.value.exit_code == 5 and time.monotonic() - started < 3


def test_record_removed_or_owner_changed_ends_worker(target, processes):
    process, _ = spawn(processes, target)
    target.path.unlink()
    process.wait(timeout=3)
    assert read_workers(target, "watchers") == []


def test_cli_check_reports_worker_and_stop_does_not_need_native_support(target, processes, capsys):
    process, report = spawn(processes, target)
    assert main(["check", "--target", str(target.path), "--json"]) == 5
    data = json.loads(capsys.readouterr().out)
    assert data["watchers"][0]["id"] == report["id"]
    assert data["watchers"][0]["status"] == "running"
    assert main(["stop", "--target", str(target.path), "--watcher", report["id"]]) == 0
    process.wait(timeout=3)


def test_concurrent_initialization_and_stop_cannot_miss_publication(target, processes):
    process = processes.spawn([sys.executable, *arguments(target, "--delay", ".15")])
    deadline = time.monotonic() + 3
    while not list(target.runtime_directory.glob("worker-*.lock")) and time.monotonic() < deadline:
        time.sleep(0.01)
    assert list(target.runtime_directory.glob("worker-*.lock"))
    stopped = stop_workers(target, 2)
    assert len(stopped) == 1
    process.wait(timeout=3)
    assert read_workers(target, "watchers") == []


def test_background_duplicate_returns_original_pid_and_append_log(target, processes, workspace):
    first, report = spawn(processes, target)
    output = workspace.work / "worker.log"
    output.write_text("keep existing\n")
    result = start_background(
        spec(target), arguments(target, "--name", "ignored name"), 2, log_file=output
    )
    assert result["duplicate"] and result["record"]["pid"] == first.pid
    assert result["id"] == report["id"] and output.read_text().startswith("keep existing\n")
    stop_workers(target, 2)
    first.wait(timeout=3)


def test_delayed_hook_cannot_stop_same_native_id_new_runtime(
    workspace, fake_harness, processes, monkeypatch
):
    import io

    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.base import DiscoverResult

    native_one = processes.spawn([sys.executable, "-c", "import time; time.sleep(30)"])
    one = psutil.Process(native_one.pid)
    owner_one = RuntimeOwner("", ProcessIdentity(one.pid, one.create_time()), "runtime-one")
    target = Target(workspace.work / "agent.json", workspace.work)
    register(
        target,
        NativeSession("fake", "same-native", workspace.work, owner=owner_one),
        fake_harness,
        1,
    )
    old = registered_owner(target, read_registration(target))[0]
    native_one.terminate()
    native_one.wait(timeout=3)
    native_two = processes.spawn([sys.executable, "-c", "import time; time.sleep(30)"])
    two = psutil.Process(native_two.pid)
    owner_two = RuntimeOwner("", ProcessIdentity(two.pid, two.create_time()), "runtime-two")
    register(
        target,
        NativeSession("fake", "same-native", workspace.work, owner=owner_two),
        fake_harness,
        1,
    )
    worker, report = spawn(processes, target)
    current = read_registration(target)
    monkeypatch.setitem(HARNESSES, "fake", fake_harness)
    monkeypatch.setattr(
        fake_harness,
        "discover",
        lambda request: DiscoverResult(
            NativeSession("fake", "same-native", workspace.work, owner=old),
            ("synthetic delayed hook",),
        ),
    )
    monkeypatch.setattr(sys, "stdin", io.StringIO("{}"))
    assert (
        main(
            [
                "stop",
                "--target",
                str(target.path),
                "--hook",
                "fake",
                "--agent-id",
                current["agent_id"],
                "--session",
                "same-native",
            ]
        )
        == 6
    )
    assert worker.poll() is None
    assert read_workers(target, "watchers")[0]["id"] == report["id"]
    stop_workers(target, 2)
    worker.wait(timeout=3)


def test_stop_hook_requires_complete_verified_ownership(target, processes, monkeypatch):
    import io

    monkeypatch.setattr(sys, "stdin", io.StringIO("{}"))
    assert main(["stop", "--target", str(target.path), "--hook", "codex"]) == 2
    monkeypatch.setattr(sys, "stdin", io.StringIO("[]"))
    data = read_registration(target)
    assert (
        main(
            [
                "stop",
                "--target",
                str(target.path),
                "--hook",
                "codex",
                "--agent-id",
                data["agent_id"],
                "--session",
                "native-A",
            ]
        )
        == 2
    )
    assert main(["stop", "--target", str(target.path), "--agent-id", "old-agent"]) == 6
    assert main(["stop", "--target", str(target.path), "--session", "old-session"]) == 6


def test_check_lists_worker_metadata_without_mutation(target, processes, capsys):
    child, report = spawn(processes, target, "--name", "metadata")

    def snapshot():
        return {
            str(path): (path.read_bytes(), path.stat().st_mtime_ns)
            for path in target.path.parent.rglob("*")
            if path.is_file()
        }

    before = snapshot()
    assert main(["check", "--target", str(target.path), "--verbose"]) == 5
    output = capsys.readouterr().out
    assert report["id"] in output and "metadata" in output and "running" in output
    assert '"command"' in output and snapshot() == before
    stop_workers(target, 2)
    child.wait(timeout=3)


def test_verified_stop_hook_stops_only_trigger(target, processes, fake_harness, monkeypatch):
    import io

    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.base import DiscoverResult

    worker, report = spawn(processes, target)
    data = read_registration(target)
    owner = registered_owner(target, data)[0]
    original = target.path.read_bytes()
    monkeypatch.setitem(HARNESSES, "fake", fake_harness)
    monkeypatch.setattr(
        fake_harness,
        "discover",
        lambda request: DiscoverResult(
            NativeSession("fake", "native-A", request.launch_directory, owner=owner),
            ("owned hook",),
        ),
    )
    monkeypatch.setattr(sys, "stdin", io.StringIO("{}"))
    assert (
        main(
            [
                "stop",
                "--target",
                str(target.path),
                "--hook",
                "fake",
                "--agent-id",
                data["agent_id"],
                "--session",
                "native-A",
            ]
        )
        == 0
    )
    worker.wait(timeout=3)
    assert target.path.read_bytes() == original and psutil.Process(owner.process.pid).is_running()
    assert read_workers(target, "watchers") == []
