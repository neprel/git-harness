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
)
from tests.support.worker_program import native_arguments

pytestmark = pytest.mark.integration
PROGRAM = Path(__file__).resolve().parents[1] / "support/worker_program.py"


@pytest.fixture
def registered(workspace, fake_harness):
    process = psutil.Process()
    owner = RuntimeOwner("", ProcessIdentity(process.pid, process.create_time()))
    target = Target(workspace.work / ".harness/agent.json", workspace.work)
    native = NativeSession("fake", "native-A", workspace.work, owner=owner)
    data = register(target, native, fake_harness, 1)
    return target, replace(native, owner=replace(owner, agent_id=data["agent_id"]))


@pytest.fixture
def target(registered):
    return registered[0]


@pytest.fixture
def captured_native(registered):
    return registered[1]


def arguments(target, native, *args):
    return (str(PROGRAM), "--target", str(target.path), *native_arguments(native), *args)


def spawn(processes, target, native, *args):
    process = processes.spawn([sys.executable, *arguments(target, native, *args)])
    assert select.select([process.stdout], [], [])[0], "worker did not initialize"
    line = process.stdout.readline()
    assert line, process.stderr.read().decode()
    return process, json.loads(line)


def spec(target, native, kind="watchers", configuration=None, name=None):
    return WorkerSpec(
        target,
        kind,
        native.owner,
        configuration or {"path": ["tasks/**"]},
        ("git-harness", "watcher", "--target", str(target.path)),
        name,
        native=native,
    )


def test_real_records_check_and_stop_preserve_native_and_history(
    target, captured_native, processes
):
    history = target.path.parent / "history/test.jsonl"
    history.parent.mkdir()
    history.write_text("preserved\n")
    before = target.path.read_bytes()
    process, report = spawn(processes, target, captured_native, "--name", "task monitor")
    records = read_workers(target, "watchers")
    assert len(records) == 1 and records[0]["status"] == "running"
    assert records[0]["id"] == report["id"] and records[0]["pid"] == process.pid
    assert records[0]["name"] == "task monitor"
    assert records[0]["created_at"] == psutil.Process(process.pid).create_time()
    assert records[0]["cwd"] == psutil.Process(process.pid).cwd()
    assert len(report["id"]) == 32
    assert stop_workers(target, 2) == [report["id"]]
    process.wait()
    assert read_workers(target, "watchers") == []
    assert target.path.read_bytes() == before and history.read_text() == "preserved\n"
    assert psutil.Process(os.getpid()).is_running()  # native owner never signaled
    assert stop_workers(target, 1) == []


def test_equivalent_duplicate_excludes_name_and_multiple_names_allowed(
    target, captured_native, processes
):
    first, first_report = spawn(processes, target, captured_native, "--name", "duplicate")
    second, second_report = spawn(processes, target, captured_native, "--name", "other")
    second.wait()
    assert second_report["duplicate"] and second_report["id"] == first_report["id"]
    third, third_report = spawn(
        processes,
        target,
        captured_native,
        "--name",
        "duplicate",
        "--configuration",
        '{"path":["different/**"]}',
    )
    assert third_report["id"] != first_report["id"]
    records = read_workers(target, "watchers")
    assert len(select_workers(records, "duplicate")) == 2
    assert set(stop_workers(target, 2, watcher="duplicate")) == {
        first_report["id"],
        third_report["id"],
    }
    first.wait()
    third.wait()


def test_selectors_and_kind_isolation(target, captured_native, processes):
    watcher, w = spawn(processes, target, captured_native)
    timer, t = spawn(processes, target, captured_native, "--kind", "timers")
    assert stop_workers(target, 2, watcher=w["id"][:8]) == [w["id"]]
    watcher.wait()
    assert read_workers(target, "timers")[0]["id"] == t["id"]
    assert stop_workers(target, 2, timer=t["id"]) == [t["id"]]
    timer.wait()


def test_pid_reuse_never_signals_unrelated_process(target, captured_native, processes):
    process, report = spawn(processes, target, captured_native)
    path = target.path.parent / "watchers" / f"{report['id']}.pid"
    record = json.loads(path.read_text())
    record["pid"] = os.getpid()
    record["created_at"] = psutil.Process().create_time() - 100
    atomic_json(path, record)
    assert read_workers(target, "watchers")[0]["status"] == "stale"
    assert stop_workers(target, 1) == [report["id"]]
    assert process.poll() is None and psutil.Process().is_running()


def test_stop_timeout_keeps_record(target, captured_native, processes):
    process, report = spawn(processes, target, captured_native, "--ignore-term")
    with pytest.raises(GitHarnessError):
        stop_workers(target, 0.05)
    assert (target.path.parent / "watchers" / f"{report['id']}.pid").exists()
    assert process.poll() is None


def test_delayed_expected_owner_refuses_new_runtime(target, captured_native, processes):
    process, report = spawn(processes, target, captured_native)
    current = spec(target, captured_native)
    with pytest.raises(GitHarnessError) as error:
        stop_workers(target, 1, expected_owner=replace(current.owner, agent_id="old"))
    assert error.value.exit_code == 6 and process.poll() is None
    assert (target.path.parent / "watchers" / f"{report['id']}.pid").exists()


def test_background_ready_survives_parent_removing_consumed_bootstrap(target, captured_native):
    log = target.path.parent / "background-ready.log"
    report = start_background(
        spec(target, captured_native),
        arguments(target, captured_native, "--wait-bootstrap-removal"),
        3,
        log_file=log,
    )
    try:
        while not log.read_text().strip():
            time.sleep(0.005)
        # The child prints only AFTER its ready publication has fully returned.
        assert log.read_text().lstrip().startswith("{"), log.read_text()
        observed = json.loads(log.read_text())
        assert observed["id"] == report["id"] and observed["pid"] == report["record"]["pid"]
        assert read_workers(target, "watchers")[0]["status"] == "running"
    finally:
        stop_workers(target, 3)


def test_background_readiness_and_failure_are_bounded(target, captured_native):
    request = spec(target, captured_native)
    report = start_background(request, arguments(target, captured_native), 3)
    try:
        assert report["status"] == "ready" and not report["duplicate"]
        assert report["record"]["pid"] != os.getpid()
        assert read_workers(target, "watchers")[0]["status"] == "running"
    finally:
        stop_workers(target, 2)
    with pytest.raises(GitHarnessError):
        start_background(request, arguments(target, captured_native, "--fail-init"), 2)
    assert read_workers(target, "watchers") == []
    with pytest.raises(GitHarnessError) as error:
        start_background(request, arguments(target, captured_native, "--delay", "5"), 0.05)
    assert error.value.exit_code == 5


def test_background_parent_reaps_worker_while_separate_explicit_stop_waits(
    target, captured_native, processes
):
    """A managed parent can wait for the helper that is stopping its worker."""
    report = start_background(
        spec(target, captured_native, kind="timers"),
        arguments(target, captured_native, "--kind", "timers"),
        3,
    )
    identity = ProcessIdentity(report["record"]["pid"], report["record"]["created_at"])
    observer = processes.spawn(
        [
            sys.executable,
            "-c",
            "import json,sys; from pathlib import Path; "
            "from git_harness.processes import stop_workers; "
            "from git_harness.session import Target; "
            "from git_harness.errors import GitHarnessError; "
            "target=Target(Path(sys.argv[1]),Path.cwd()); "
            "\n"
            "try: stopped=stop_workers(target,2,timer=sys.argv[2])\n"
            "except GitHarnessError as error:\n"
            " print(json.dumps({'error':error.code}),flush=True);raise SystemExit(1)\n"
            "print(json.dumps({'stopped':stopped}),flush=True)",
            str(target.path),
            report["id"],
        ]
    )
    try:
        output, _ = observer.communicate(timeout=10)
        try:
            state = psutil.Process(identity.pid).status()
        except psutil.NoSuchProcess:
            state = "gone"
        assert observer.returncode == 0, (json.loads(output), state)
        assert json.loads(output) == {"stopped": [report["id"]]}
        assert read_workers(target, "timers") == []
    finally:
        stop_workers(target, 2)
        try:
            process = psutil.Process(identity.pid)
            assert process.create_time() == identity.created_at
            process.wait(timeout=2)
        except psutil.NoSuchProcess:
            pass


def test_record_removed_or_owner_changed_ends_worker(
    target, captured_native, processes, monkeypatch
):
    process, _ = spawn(processes, target, captured_native)
    target.path.unlink()
    process.wait()
    records = read_workers(target, "watchers")
    assert records[0]["status"] == "stale"
    from git_harness import worker_gc

    monkeypatch.setattr(worker_gc.psutil, "process_iter", lambda attrs: iter(()))
    assert worker_gc.collect(1, target).cleaned == [records[0]["id"]]
    assert read_workers(target, "watchers") == []


def test_cli_check_reports_worker_and_stop_does_not_need_native_support(
    target, captured_native, processes, capsys
):
    process, report = spawn(processes, target, captured_native)
    assert main(["check", "--target", str(target.path), "--json"]) == 5
    data = json.loads(capsys.readouterr().out)
    assert data["watchers"][0]["id"] == report["id"]
    assert data["watchers"][0]["status"] == "running"
    assert main(["stop", "--target", str(target.path), "--watcher", report["id"]]) == 0
    process.wait()


def test_concurrent_initialization_and_stop_cannot_miss_publication(
    target, captured_native, processes
):
    process = processes.spawn(
        [sys.executable, *arguments(target, captured_native, "--delay", ".15")]
    )
    folder = target.path.parent / "watchers"
    while not list(folder.glob(".worker-*.lock")):
        assert process.poll() is None, process.stderr.read().decode()
        time.sleep(0.01)
    assert list(folder.glob(".worker-*.lock"))
    assert not target.runtime_directory.exists()
    stopped = stop_workers(target, 2)
    assert len(stopped) == 1
    process.wait()
    assert read_workers(target, "watchers") == []


def test_background_duplicate_returns_original_pid_and_append_log(
    target, captured_native, processes, workspace
):
    first, report = spawn(processes, target, captured_native)
    output = workspace.work / "worker.log"
    output.write_text("keep existing\n")
    result = start_background(
        spec(target, captured_native),
        arguments(target, captured_native, "--name", "ignored name"),
        2,
        log_file=output,
    )
    assert result["duplicate"] and result["record"]["pid"] == first.pid
    assert result["id"] == report["id"] and output.read_text().startswith("keep existing\n")
    stop_workers(target, 2)
    first.wait()


def test_delayed_hook_cannot_stop_same_native_id_new_runtime(
    workspace, fake_harness, processes, monkeypatch
):
    import io

    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.base import DiscoverResult

    native_one = processes.spawn(
        [sys.executable, "-c", "import time; import threading;threading.Event().wait()"]
    )
    one = psutil.Process(native_one.pid)
    owner_one = RuntimeOwner("", ProcessIdentity(one.pid, one.create_time()))
    target = Target(workspace.work / "agent.json", workspace.work)
    register(
        target,
        NativeSession("fake", "same-native", workspace.work, owner=owner_one),
        fake_harness,
        1,
    )
    old = replace(owner_one, agent_id=read_registration(target)["agent_id"])
    native_one.terminate()
    native_one.wait()
    native_two = processes.spawn(
        [sys.executable, "-c", "import time; import threading;threading.Event().wait()"]
    )
    two = psutil.Process(native_two.pid)
    owner_two = RuntimeOwner("", ProcessIdentity(two.pid, two.create_time()))
    register(
        target,
        NativeSession("fake", "same-native", workspace.work, owner=owner_two),
        fake_harness,
        1,
    )
    current = read_registration(target)
    replacement = NativeSession(
        "fake",
        "same-native",
        workspace.work,
        owner=replace(owner_two, agent_id=current["agent_id"]),
    )
    worker, report = spawn(processes, target, replacement)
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
        == 0
    )
    assert read_registration(target) == current
    assert worker.poll() is None
    assert read_workers(target, "watchers")[0]["id"] == report["id"]
    stop_workers(target, 2)
    worker.wait()


def test_stop_hook_requires_complete_verified_ownership(
    target, captured_native, processes, monkeypatch
):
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


def test_check_lists_worker_metadata_without_mutation(target, captured_native, processes, capsys):
    child, report = spawn(processes, target, captured_native, "--name", "metadata")

    def snapshot():
        return {
            str(path): (path.read_bytes(), path.stat().st_mtime_ns)
            for path in target.path.parent.rglob("*")
            if path.is_file()
        }

    before = snapshot()
    assert main(["check", "--target", str(target.path), "--verbose"]) == 5
    output = capsys.readouterr().err
    assert report["id"] in output and "metadata" in output and "running" in output
    assert f"PID {child.pid}" in output and snapshot() == before
    stop_workers(target, 2)
    child.wait()


def test_verified_stop_hook_stops_only_trigger(
    target, captured_native, processes, fake_harness, monkeypatch
):
    import io

    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.base import DiscoverResult

    worker, report = spawn(processes, target, captured_native)
    data = read_registration(target)
    owner = captured_native.owner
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
    worker.wait()
    assert target.path.read_bytes() == original and psutil.Process(owner.process.pid).is_running()
    assert read_workers(target, "watchers") == []


def test_same_recipient_publication_preserves_worker_and_descriptor(
    target, captured_native, processes, fake_harness
):
    before = target.path.read_bytes()
    child, report = spawn(processes, target, captured_native)
    assert register(target, captured_native, fake_harness, 2) == read_registration(target)
    assert target.path.read_bytes() == before and child.poll() is None
    record = read_workers(target, "watchers")[0]
    assert record["id"] == report["id"] and "generation" not in record
    assert stop_workers(target, 3, expected_owner=captured_native.owner) == [report["id"]]
    child.wait(timeout=3)
    assert psutil.Process(captured_native.owner.process.pid).create_time() == (
        captured_native.owner.process.created_at
    )
