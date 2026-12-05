"""Worker leases, validation, selectors and ownership under private OS roots."""

import sys
import uuid
from dataclasses import replace

import psutil
import pytest

from git_harness import processes as service
from git_harness.errors import GitHarnessError
from git_harness.session import (
    NativeSession,
    RuntimeOwner,
    Target,
    read_registration,
    register,
    registered_owner,
)

pytestmark = pytest.mark.unit


@pytest.fixture
def worker_spec(workspace, processes, fake_harness):
    native = processes.spawn(
        [sys.executable, "-c", "import time; import threading;threading.Event().wait()"]
    )
    process = psutil.Process(native.pid)
    owner = RuntimeOwner(
        "", service.ProcessIdentity(process.pid, process.create_time()), "native-run"
    )
    target = Target(workspace.work / ".harness/agent.json", workspace.work)
    register(target, NativeSession("fake", "A", workspace.work, owner=owner), fake_harness, 1)
    actual = registered_owner(target, read_registration(target))[0]
    return service.WorkerSpec(
        target, "timers", actual, {"every": 60}, ("git-harness", "timer", "--every", "1m")
    )


def test_foreground_lease_private_record_and_ctrl_c_cleanup(worker_spec, tmp_path, capsys):
    log = tmp_path / "worker.log"
    log.write_text("previous\n")
    observed = []

    def run(record):
        assert service.read_workers(worker_spec.target, "timers")[0]["status"] == "running"
        observed.append(record)
        print("event count 1")
        raise KeyboardInterrupt

    service.run_foreground(worker_spec, lambda: None, run, log_file=log)
    assert len(observed) == 1
    assert service.read_workers(worker_spec.target, "timers") == []
    assert log.read_text().startswith("previous\n") and "event count 1" in log.read_text()
    assert "event count 1" in capsys.readouterr().out


def test_failed_initialization_has_no_success_record(worker_spec):
    def initialize():
        raise OSError("synthetic initialization failure")

    with pytest.raises(OSError), service.worker(worker_spec, initialize):
        pytest.fail("failed worker entered run phase")
    assert service.read_workers(worker_spec.target, "timers") == []
    with service.worker(worker_spec, lambda: None) as (record, duplicate):
        assert not duplicate and uuid.UUID(hex=record.identifier).version == 4
        assert service.worker_is_current(worker_spec)
        assert service.worker_status(worker_spec.target, record) == "running"


def test_equivalent_foreground_returns_existing_without_initializing(worker_spec):
    changed = replace(
        worker_spec,
        name="a different name",
        configuration={"every": 60, "name": "ignored", "background": True, "log_file": "ignored"},
    )
    with service.worker(worker_spec, lambda: None) as (first, duplicate):
        assert not duplicate

        def never():
            pytest.fail("duplicate initialized")

        with service.worker(changed, never) as (second, is_duplicate):
            assert is_duplicate and first.identifier == second.identifier
        assert service.worker_status(worker_spec.target, first) == "running"


def test_invalid_worker_owner_and_kind_rejected(worker_spec):
    for changed in (
        replace(worker_spec, kind="other"),
        replace(worker_spec, command=()),
        replace(worker_spec, owner=replace(worker_spec.owner, runtime_id="stale")),
    ):
        with pytest.raises(GitHarnessError), service.worker(changed, lambda: None):
            pytest.fail("invalid worker entered run phase")


@pytest.mark.parametrize(
    "selector,expected",
    [
        (None, ["abc1", "abc2", "def1"]),
        ("dup", ["abc1", "def1"]),
        ("abc1", ["abc1"]),
        ("def", ["def1"]),
        ("missing", []),
    ],
)
def test_selectors_exact_names_and_uuid_prefixes(selector, expected):
    reports = [{"id": "abc1", "name": "dup"}, {"id": "abc2"}, {"id": "def1", "name": "dup"}]
    assert [r["id"] for r in service.select_workers(reports, selector)] == expected


def test_selector_collision_and_ambiguous_prefix_rejected():
    reports = [{"id": "abc1"}, {"id": "abc2", "name": "abc1"}]
    for selector in ("abc", "abc1"):
        with pytest.raises(GitHarnessError) as error:
            service.select_workers(reports, selector)
        assert error.value.exit_code == 6


def test_malformed_and_unknown_metadata_preserved(worker_spec):
    target = worker_spec.target
    folder = target.path.parent / "watchers"
    folder.mkdir()
    path = folder / f"{uuid.uuid4().hex}.pid"
    path.write_text("{")
    assert service.read_workers(target, "watchers")[0]["status"] == "unknown"
    with pytest.raises(GitHarnessError):
        service.stop_workers(target, 1)
    assert path.read_text() == "{"


def test_other_machine_boot_never_counts_as_current_worker(worker_spec, monkeypatch):
    from git_harness import session

    with service.worker(worker_spec, lambda: None) as (record, _):
        monkeypatch.setattr(session, "local_boot", lambda: "different-machine-or-boot")
        assert service.worker_status(worker_spec.target, record) == "stale"
        assert not service.worker_is_current(worker_spec)


def test_reaped_test_group_permission_error_does_not_hide_live_failure(workspace, monkeypatch):
    from tests.support.workspace import Processes

    owned = Processes(workspace)
    process = owned.spawn(
        [sys.executable, "-c", "import time; import threading;threading.Event().wait()"]
    )
    original = __import__("os").killpg

    def denied(*args):
        raise PermissionError("synthetic inaccessible group")

    monkeypatch.setattr("os.killpg", denied)
    with pytest.raises(PermissionError):
        owned.close()
    monkeypatch.setattr("os.killpg", original)
    process.terminate()
    process.wait()
    monkeypatch.setattr("os.killpg", denied)
    owned.close()
    assert process.stdout.closed and process.stderr.closed


def test_closing_worker_leaves_stale_metadata_if_stop_holds_target_lock(worker_spec):
    from git_harness.session import mutation_lock

    context = service.worker(worker_spec, lambda: None)
    record, _ = context.__enter__()
    with mutation_lock(worker_spec.target, 0):
        context.__exit__(None, None, None)
        assert service.worker_status(worker_spec.target, record) == "stale"
        assert service.read_workers(worker_spec.target, "timers")[0]["status"] == "stale"
    assert service.stop_workers(worker_spec.target, 1) == [record.identifier]
    assert psutil.Process().is_running()  # closed worker context's PID is not signaled


def test_owner_death_during_initialization_is_not_published(worker_spec):
    def initialize():
        native = psutil.Process(worker_spec.owner.process.pid)
        native.terminate()
        native.wait()

    with pytest.raises(GitHarnessError), service.worker(worker_spec, initialize):
        pytest.fail("published worker for dead native runtime")
    assert service.read_workers(worker_spec.target, "timers") == []


def test_unreadable_directory_reports_unknown_and_no_signal(worker_spec, monkeypatch):
    from pathlib import Path

    original = Path.iterdir

    def denied(path):
        if path == worker_spec.target.path.parent / "watchers":
            raise PermissionError("synthetic denial")
        return original(path)

    monkeypatch.setattr(Path, "iterdir", denied)
    assert service.read_workers(worker_spec.target, "watchers") == [
        {"id": None, "status": "unknown"}
    ]
    with pytest.raises(GitHarnessError):
        service.stop_workers(worker_spec.target, 1)


def test_exclusive_publication_failure_preserves_existing_record(worker_spec, monkeypatch):
    original = service.os.link
    collided = []

    def collide(source, destination):
        if destination.suffix == ".pid":
            destination.write_text("external existing record")
            collided.append(destination)
            raise FileExistsError("synthetic publication race")
        return original(source, destination)

    monkeypatch.setattr(service.os, "link", collide)
    with pytest.raises(FileExistsError), service.worker(worker_spec, lambda: None):
        pytest.fail("collision entered run phase")
    assert collided[0].read_text() == "external existing record"
    assert not list((worker_spec.target.runtime_directory / "workers").glob("*.json"))


def test_public_command_omits_only_private_bootstrap():
    invocation = (
        "git-harness",
        "timer",
        "--every",
        "1m",
        "--background",
        "--message",
        "世界",
        "--worker-bootstrap",
        "/private/ready.json",
    )
    assert service.public_invocation(invocation) == invocation[:-2]
    assert service.public_invocation(
        ("git-harness", "timer", "--worker-bootstrap=/private/ready")
    ) == ("git-harness", "timer")


def test_unknown_record_cannot_be_silently_skipped_by_name_selector():
    with pytest.raises(GitHarnessError) as error:
        service.select_workers([{"id": None, "status": "unknown"}], "a name")
    assert error.value.exit_code == 5


@pytest.mark.parametrize("typed", [True, False])
def test_explicit_foreground_log_retains_one_error_after_cleanup(
    worker_spec, tmp_path, capsys, typed
):
    log = tmp_path / "error.log"

    def initialize():
        if typed:
            raise GitHarnessError("synthetic_unavailable", "bounded failure")
        raise OSError("not for logging: SYNTHETIC_SECRET")

    with pytest.raises((GitHarnessError, OSError)):
        service.run_foreground(worker_spec, initialize, lambda _: None, log_file=log, quiet=True)
    text = log.read_text()
    assert len(text.splitlines()) == 1 and "SYNTHETIC_SECRET" not in text
    assert text.startswith("synthetic_unavailable:" if typed else "operation_failed:")
    assert service.read_workers(worker_spec.target, "timers") == []
    assert capsys.readouterr().out == ""
