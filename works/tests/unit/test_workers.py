"""Worker leases, validation, selectors and ownership under private OS roots."""

import json
import sys
import uuid
from dataclasses import asdict, replace
from types import SimpleNamespace

import psutil
import pytest

from git_harness import processes as service
from git_harness.errors import GitHarnessError
from git_harness.session import (
    NativeSession,
    RuntimeOwner,
    Target,
    atomic_json,
    read_registration,
    register,
)
from tests.support.worker_program import native_arguments

pytestmark = pytest.mark.unit


@pytest.fixture
def worker_spec(workspace, processes, fake_harness):
    native = processes.spawn(
        [sys.executable, "-c", "import time; import threading;threading.Event().wait()"]
    )
    process = psutil.Process(native.pid)
    owner = RuntimeOwner("", service.ProcessIdentity(process.pid, process.create_time()))
    target = Target(workspace.work / ".harness/agent.json", workspace.work)
    register(target, NativeSession("fake", "A", workspace.work, owner=owner), fake_harness, 1)
    actual = replace(owner, agent_id=read_registration(target)["agent_id"])
    return service.WorkerSpec(
        target,
        "timers",
        actual,
        {"every": 60},
        ("git-harness", "timer", "--every", "1m"),
        native=NativeSession("fake", "A", workspace.work, owner=actual),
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
    assert service.read_workers(worker_spec.target, "timers")[0]["status"] == "running"
    assert service._worker_state(worker_spec.target, observed[0])["state"] == "closed"
    assert log.read_text().startswith("previous\n") and "event count 1" in log.read_text()
    assert "event count 1" in capsys.readouterr().out
    assert not worker_spec.target.runtime_directory.exists()
    lease = service._lease_path(
        worker_spec.target, worker_spec.kind, service._fingerprint(worker_spec)
    )
    assert lease.parent == worker_spec.target.path.parent / worker_spec.kind
    assert lease.read_bytes() == b""


def test_failed_initialization_has_no_success_record(worker_spec):
    def initialize():
        raise OSError("synthetic initialization failure")

    with pytest.raises(OSError), service.worker(worker_spec, initialize):
        pytest.fail("failed worker entered run phase")
    assert service.read_workers(worker_spec.target, "timers") == []
    assert not worker_spec.target.runtime_directory.exists()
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
        replace(worker_spec, owner=replace(worker_spec.owner, agent_id="stale")),
        replace(worker_spec, native=replace(worker_spec.native, session_id="other-SID")),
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


def test_worker_prior_boot_is_stale_without_vetoing_actual_native(worker_spec, monkeypatch):
    from git_harness import session

    with service.worker(worker_spec, lambda: None) as (record, _):
        monkeypatch.setattr(session, "local_boot", lambda: "different-machine-or-boot")
        assert service.worker_status(worker_spec.target, record) == "stale"
        assert service.worker_is_current(worker_spec)  # Native process remains positively matched.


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


def test_closing_worker_retains_live_process_proof_if_stop_holds_target_lock(worker_spec):
    from git_harness.session import mutation_lock

    context = service.worker(worker_spec, lambda: None)
    record, _ = context.__enter__()
    with mutation_lock(worker_spec.target, 0):
        context.__exit__(None, None, None)
        assert service.worker_status(worker_spec.target, record) == "running"
        assert service.read_workers(worker_spec.target, "timers")[0]["status"] == "running"
    with pytest.raises(GitHarnessError, match="could not be verified or stopped"):
        service.stop_workers(worker_spec.target, 0.01)
    assert service._record_path(worker_spec.target, record).exists()
    assert psutil.Process().is_running()  # closed publication is not process exit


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


@pytest.fixture
def background_parent(worker_spec, fake_clock, monkeypatch):
    record = service.WorkerRecord(
        uuid.uuid4().hex,
        "timers",
        42,
        1,
        worker_spec.owner.agent_id,
        str(worker_spec.target.launch_directory),
        ("git-harness", "timer"),
    )
    state = dict(
        publication="timely",
        defect=None,
        duplicate=False,
        exit=None,
        terminated=False,
        polls=0,
        sleeps=[],
        waits=[],
        reapers=[],
        reads=[],
        path=None,
    )
    original_load = service._load

    def load(path):
        if path == state["path"]:
            value = original_load(path)
            if not state["reads"]:
                fake_clock.advance(14.99)
            state["reads"].append((fake_clock.monotonic(), value["status"]))
            return value
        return {
            "fingerprint": "f" * 64
            if state["defect"] == "fingerprint"
            else service._fingerprint(worker_spec)
        }

    def rows(*args):
        value = {"id": record.identifier, **record.public(), "status": "running"}
        if state["defect"] == "lease":
            value["status"] = "unknown"
        if state["defect"] == "agent":
            value["agent_id"] = "different-owner"
        if state["defect"] == "pid" or state["duplicate"]:
            value["pid"] = 43
        return [value]

    def sleep(seconds):
        state["sleeps"].append(seconds)
        assert len(state["sleeps"]) == 1, "expired parent must not sleep again"
        if state["publication"] != "missing":
            at = 14.995 if state["publication"] == "timely" else 15.01
            fake_clock.advance(at - fake_clock.monotonic())
            public = service._record(rows()[0], worker_spec.kind).public()
            if state["defect"] == "record":
                public["name"] = "different-record"
            report = dict(
                status="ready", record=public, id=record.identifier, duplicate=state["duplicate"]
            )
            if state["defect"] == "id":
                report["id"] = uuid.uuid4().hex
            atomic_json(state["path"], report)
            state["published_at"] = fake_clock.monotonic()
        fake_clock.advance(max(0, 15.001 - fake_clock.monotonic()))
        state["woke_at"] = fake_clock.monotonic()

    class Child:
        pid = 42

        def poll(self):
            state["polls"] += 1
            return state["exit"]

        def terminate(self):
            state["terminated"] = True
            state["exit"] = -15

        def wait(self, timeout=None):
            state["waits"].append(timeout)
            return state["exit"] or 0

        def kill(self):
            pytest.fail("controlled child should settle after terminate")

    def popen(arguments, **kwargs):
        from pathlib import Path

        state["path"] = Path(arguments[-1])
        return Child()

    class Reaper:
        def __init__(self, *, target, args, daemon):
            assert target is service._reap_background and args[0].pid == 42
            assert args[1] == worker_spec.target and args[2].pid == 42
            self.daemon = daemon

        def start(self):
            state["reapers"].append(self.daemon)

    current = service.worker_is_current
    monkeypatch.setattr(
        service, "time", SimpleNamespace(monotonic=fake_clock.monotonic, sleep=sleep)
    )
    monkeypatch.setattr(service.subprocess, "Popen", popen)
    monkeypatch.setattr(
        service,
        "threading",
        SimpleNamespace(
            Thread=Reaper,
            current_thread=service.threading.current_thread,
            main_thread=service.threading.main_thread,
        ),
    )
    monkeypatch.setattr(service, "_load", load)
    monkeypatch.setattr(service, "read_workers", rows)
    monkeypatch.setattr(
        service, "worker_is_current", lambda spec: state["defect"] != "owner" and current(spec)
    )
    return state


@pytest.mark.parametrize("publication", ["timely", "late"])
def test_final_read_accepts_valid_ready_without_another_wait(
    worker_spec, background_parent, publication
):
    state = background_parent
    state["publication"] = publication
    report = service.start_background(worker_spec, ("-c", "unused"), 15)
    assert report["status"] == "ready" and not state["terminated"]
    assert len(state["reads"]) == 2 and state["reads"][0] == (14.99, "starting")
    assert state["reads"][1][1] == "ready" and state["woke_at"] >= 15
    assert (state["published_at"] < 15) is (publication == "timely")
    assert len(state["sleeps"]) == state["polls"] == 1 and state["waits"] == []
    assert state["reapers"] == [True]  # An owned daemon waits; the parent does not.
    assert not state["path"].parent.exists()


def test_expired_unready_keeps_five_cleanup_without_another_poll_or_wait(
    worker_spec, background_parent
):
    state = background_parent
    state["publication"] = "missing"
    with pytest.raises(GitHarnessError) as error:
        service.start_background(worker_spec, ("-c", "unused"), 15)
    assert error.value.code == "worker_start_timeout" and error.value.exit_code == 5
    assert state["reads"] == [(14.99, "starting"), (15.001, "starting")]
    # One pre-deadline poll; the second belongs only to existing error cleanup.
    assert state["polls"] == 2 and state["terminated"]
    assert len(state["sleeps"]) == 1 and state["waits"] == [1]
    assert not state["path"].parent.exists()


@pytest.mark.parametrize(
    "defect", ["lease", "owner", "agent", "record", "pid", "fingerprint", "id"]
)
def test_final_read_still_rejects_unverified_ready(worker_spec, background_parent, defect):
    state = background_parent
    state["defect"] = defect
    with pytest.raises(GitHarnessError) as error:
        service.start_background(worker_spec, ("-c", "unused"), 15)
    assert error.value.code == "worker_start_failed"
    assert state["terminated"] and len(state["sleeps"]) == 1 and state["waits"] == [1]
    assert not state["path"].parent.exists()


def test_final_read_preserves_verified_duplicate_and_waits_for_child(
    worker_spec, background_parent
):
    state = background_parent
    state["duplicate"] = True
    report = service.start_background(worker_spec, ("-c", "unused"), 15)
    assert report["duplicate"] and report["record"]["pid"] != 42
    assert not state["terminated"] and state["waits"] == [1] and state["polls"] == 1


def test_child_failure_before_expiry_keeps_exit_and_does_not_wait(worker_spec, background_parent):
    state = background_parent
    state["exit"] = 5
    with pytest.raises(GitHarnessError) as error:
        service.start_background(worker_spec, ("-c", "unused"), 15)
    assert error.value.code == "worker_start_failed" and error.value.exit_code == 5
    assert state["sleeps"] == state["waits"] == [] and not state["terminated"]
    assert not state["path"].parent.exists()


@pytest.mark.parametrize(
    "reason",
    [
        "inspection_unknown",
        "status_unknown",
        "owner_pid",
        "create_time_mismatch",
        "process_exception",
    ],
)
@pytest.mark.parametrize("active", [False, True])
def test_stop_refusal_retains_closed_actual_boundary_without_changing_failure(
    worker_spec, monkeypatch, capsys, reason, active
):
    from git_harness.diagnostics import run_with_diagnostics

    owner = worker_spec.owner
    record = service.WorkerRecord(
        uuid.uuid4().hex,
        "timers",
        owner.process.pid if reason == "owner_pid" else owner.process.pid + 100000,
        owner.process.created_at,
        owner.agent_id,
        str(worker_spec.target.launch_directory),
        ("SECRET-private-command",),
        None,
    )
    report = {"id": record.identifier, **record.public(), "status": "running"}
    if reason == "inspection_unknown":
        report = {"id": record.identifier, "status": "unknown"}
    monkeypatch.setattr(
        service, "read_workers", lambda target, kind: [report] if kind == "timers" else []
    )
    monkeypatch.setattr(
        service,
        "worker_status",
        lambda *args: "unknown" if reason == "status_unknown" else "running",
    )

    monkeypatch.setattr(
        service, "_worker_state", lambda *args: {"argv": [], "owner": asdict(owner)}
    )

    class Process:
        def create_time(self):
            if reason == "process_exception":
                raise psutil.AccessDenied(record.pid, msg="SECRET-private-error")
            return record.created_at + 1

    monkeypatch.setattr(
        service, "psutil", SimpleNamespace(**{**vars(psutil), "Process": lambda pid: Process()})
    )

    def operation():
        return service.stop_workers(worker_spec.target, 1, expected_owner=owner)

    with pytest.raises(GitHarnessError) as error:
        if active:
            run_with_diagnostics(worker_spec.target, operation)
        else:
            operation()
    assert error.value.code == "worker_stop_failed"
    assert capsys.readouterr().err == ""
    path = worker_spec.target.path.parent / "diagnostics.log"
    if active:
        text = path.read_text()
        assert "reason=" + reason in text and "kind=timers" in text
        from tests.support.codex_progress import exported_close_details

        facts = exported_close_details(path)
        assert "reason=" + reason in facts["last_retained_worker_stop_refusal"]
        assert "SECRET" not in text and str(worker_spec.target.launch_directory) not in text
        if reason == "inspection_unknown":
            assert "worker_pid=unknown, worker_birth=unknown, state=unknown" in text
        else:
            assert "worker_pid=" + str(record.pid) in text
            assert "worker_birth=" + str(record.created_at) in text
        assert ("exception_class=AccessDenied" in text) == (reason == "process_exception")
    else:
        assert not path.exists()


@pytest.fixture
def empty_command_worker(worker_spec):
    from dataclasses import asdict

    from git_harness.session import local_boot

    target = worker_spec.target
    process = psutil.Process()
    record = service.WorkerRecord(
        uuid.uuid4().hex,
        "timers",
        process.pid,
        process.create_time(),
        worker_spec.owner.agent_id,
        process.cwd(),
        worker_spec.command,
        None,
    )
    proof = {
        "boot": local_boot(),
        "state": "running",
        "argv": process.cmdline(),
        "fingerprint": service._fingerprint(worker_spec),
        "owner": asdict(worker_spec.owner),
    }
    path = service._record_path(target, record)
    path.parent.mkdir(exist_ok=True)
    atomic_json(path, {**record.public(), "runtime": proof})
    lease = service._lease_path(target, record.kind, proof["fingerprint"], create=True)
    lease.touch(mode=0o600)
    return target, record, proof, lease


@pytest.mark.parametrize("held", [False, True])
@pytest.mark.parametrize("liveness", ["live", "gone", "zombie"])
def test_empty_command_requires_positive_process_inactivity_before_stale(
    empty_command_worker, monkeypatch, held, liveness
):
    from contextlib import nullcontext

    target, record, proof, path = empty_command_worker
    queries = []

    class Process:
        def create_time(self):
            return record.created_at

        def status(self):
            queries.append("status")
            return (
                psutil.STATUS_ZOMBIE
                if liveness == "zombie" and len(queries) > 1
                else psutil.STATUS_RUNNING
            )

        def cmdline(self):
            return []

        def is_running(self):
            return liveness != "gone"

    monkeypatch.setattr(
        service, "psutil", SimpleNamespace(**{**vars(psutil), "Process": lambda pid: Process()})
    )
    with service._lease(path) if held else nullcontext():
        assert service.worker_status(target, record) == (
            "unknown" if liveness == "live" else "stale"
        )


@pytest.mark.parametrize("ended", [False, True])
def test_empty_command_during_stop_never_signals_live_unknown_or_refuses_confirmed_exit(
    empty_command_worker, worker_spec, monkeypatch, ended
):
    target, record, proof, path = empty_command_worker
    calls = []
    monkeypatch.setattr(
        service,
        "read_workers",
        lambda target, kind: (
            [{"id": record.identifier, **record.public(), "status": "running"}]
            if kind == "timers" and service._record_path(target, record).exists()
            else []
        ),
    )

    class Process:
        def create_time(self):
            return record.created_at

        def status(self):
            return psutil.STATUS_RUNNING

        def cmdline(self):
            calls.append("cmdline")
            return proof["argv"] if len(calls) == 1 else []

        def is_running(self):
            return not ended

        def terminate(self):
            pytest.fail("empty command is not signal authority")

    monkeypatch.setattr(
        service, "psutil", SimpleNamespace(**{**vars(psutil), "Process": lambda pid: Process()})
    )
    with service._lease(path):
        if ended:
            assert service.stop_workers(target, 1, expected_owner=worker_spec.owner) == [
                record.identifier
            ]
            assert not service._record_path(target, record).exists()
        else:
            with pytest.raises(GitHarnessError, match="could not be verified"):
                service.stop_workers(target, 1, expected_owner=worker_spec.owner)
            assert service._record_path(target, record).exists()


def test_sigterm_during_closed_publication_always_releases_lease_and_handler(
    worker_spec, monkeypatch
):
    import signal

    from git_harness import session

    previous = signal.getsignal(signal.SIGTERM)
    original = session.atomic_json

    def interrupted(path, data):
        if data.get("runtime", {}).get("state") == "closed":
            service._terminate_worker(signal.SIGTERM, None)
        return original(path, data)

    monkeypatch.setattr(session, "atomic_json", interrupted)
    with (
        pytest.raises(SystemExit),
        service.worker(worker_spec, lambda: None) as (record, duplicate),
    ):
        assert not duplicate
        proof = service._worker_state(worker_spec.target, record)
    assert signal.getsignal(signal.SIGTERM) == previous
    path = service._lease_path(worker_spec.target, record.kind, proof["fingerprint"])
    with service._lease(path):
        pass
    assert service.worker_status(worker_spec.target, record) == "unknown"
    with pytest.raises(GitHarnessError, match="could not be verified or stopped"):
        service.stop_workers(worker_spec.target, 0.01)
    assert service._record_path(worker_spec.target, record).exists()
    assert psutil.Process().is_running()


@pytest.fixture
def closed_worker(worker_spec, processes):
    import select
    import subprocess
    from pathlib import Path

    script = """import json,sys
from pathlib import Path
sys.path.insert(0,sys.argv[1])
from git_harness.processes import ProcessIdentity,WorkerSpec,worker
from git_harness.session import Target,NativeSession,RuntimeOwner
target=Target(Path(sys.argv[2]),Path.cwd())
capture=json.loads(sys.argv[3])
owner=RuntimeOwner(capture['agent_id'],ProcessIdentity(**capture['process']))
native=NativeSession(capture['harness'],capture['session_id'],
 Path(capture['launch_directory']),capture['endpoints'],owner=owner)
spec=WorkerSpec(target,'timers',owner,{'every':60},('fixture-worker',),native=native)
with worker(spec,lambda:None) as (record,duplicate):
 print(json.dumps(record.public()),flush=True)
print('closed-context',flush=True)
sys.stdin.buffer.read(1)
"""
    child = processes.spawn(
        [
            sys.executable,
            "-I",
            "-c",
            script,
            str(Path(service.__file__).resolve().parents[1]),
            str(worker_spec.target.path),
            native_arguments(worker_spec.native)[1],
        ],
        stdin=subprocess.PIPE,
    )
    assert select.select([child.stdout], [], [], 3)[0]
    public = json.loads(child.stdout.readline())
    assert select.select([child.stdout], [], [], 3)[0]
    assert child.stdout.readline() == b"closed-context\n" and child.poll() is None
    reports = service.read_workers(worker_spec.target, "timers")
    assert len(reports) == 1 and reports[0]["pid"] == child.pid
    record = service._record(reports[0], "timers")
    assert record.public() == public
    path = service._record_path(worker_spec.target, record)
    assert service._worker_state(worker_spec.target, record)["state"] == "closed"
    return child, psutil.Process(child.pid), record, path


@pytest.mark.parametrize("complete", [False, True])
def test_closed_worker_with_same_live_pid_cannot_be_removed_before_exit(
    worker_spec, closed_worker, monkeypatch, complete
):
    child, process, record, path = closed_worker
    original_wait = psutil.Process.wait
    waited = []

    def wait(selected, timeout=None):
        if selected.pid == child.pid:
            waited.append(timeout)
            if complete:
                child.stdin.write(b"x")
                child.stdin.flush()
        return original_wait(selected, timeout=timeout)

    monkeypatch.setattr(psutil.Process, "wait", wait)
    if not complete:
        from git_harness.diagnostics import run_with_diagnostics
        from tests.support.codex_progress import exported_close_details

        with pytest.raises(GitHarnessError, match="could not be verified or stopped"):
            run_with_diagnostics(
                worker_spec.target,
                lambda: service.stop_workers(
                    worker_spec.target, 0.01, expected_owner=worker_spec.owner
                ),
            )
        facts = exported_close_details(worker_spec.target.path.parent / "diagnostics.log")
        assert "state=running" in facts["last_retained_worker_stop_refusal"]
        assert waited and path.exists() and process.is_running()
        child.terminate()
        child.wait(timeout=2)
    assert service.stop_workers(worker_spec.target, 1, expected_owner=worker_spec.owner) == [
        record.identifier
    ]
    assert waited and not path.exists()
    if complete:
        assert not process.is_running() and child.wait(timeout=2) == 0


@pytest.mark.parametrize("boundary", ["foreign-boot", "reused-pid", "unknown"])
def test_closed_worker_preserves_identity_boundaries(
    worker_spec, closed_worker, monkeypatch, boundary
):
    child, process, record, path = closed_worker
    data = service._load(path)
    if boundary == "foreign-boot":
        data["runtime"]["boot"] = "os-boot-v1:" + "0" * 64
    elif boundary == "reused-pid":
        data["created_at"] -= 10
    atomic_json(path, data)
    original_birth = psutil.Process.create_time

    def birth(selected):
        if boundary == "unknown" and selected.pid == child.pid:
            raise psutil.AccessDenied(child.pid)
        return original_birth(selected)

    with monkeypatch.context() as patch:
        patch.setattr(psutil.Process, "create_time", birth)
        patch.setattr(psutil.Process, "wait", lambda *a, **k: pytest.fail("foreign/unknown wait"))
        patch.setattr(psutil.Process, "terminate", lambda *a: pytest.fail("closed worker signal"))
        if boundary == "unknown":
            with pytest.raises(GitHarnessError, match="could not be verified or stopped"):
                service.stop_workers(worker_spec.target, 0.01, expected_owner=worker_spec.owner)
            assert path.exists()
        else:
            assert service.stop_workers(
                worker_spec.target, 1, expected_owner=worker_spec.owner
            ) == [record.identifier]
            assert not path.exists()
    assert process.is_running()


@pytest.mark.parametrize("replacement", [None, "pid", "created_at", "boot", "owner", "unknown"])
def test_background_reaper_removes_only_exact_record_after_actual_exit(
    worker_spec, closed_worker, monkeypatch, replacement
):
    child, process, record, path = closed_worker
    proof = {**service._worker_state(worker_spec.target, record), "state": "running"}
    original_wait = child.wait

    def wait():
        assert path.exists() and process.is_running()
        child.stdin.write(b"x")
        child.stdin.flush()
        result = original_wait(timeout=2)
        assert result == 0
        if replacement:
            data = service._load(path)
            if replacement in {"pid", "created_at"}:
                data[replacement] += 1
            elif replacement == "boot":
                data["runtime"]["boot"] = "os-boot-v1:" + "0" * 64
            elif replacement == "owner":
                data["runtime"]["owner"]["agent_id"] = "replacement"
            else:
                data["runtime"]["state"] = "unknown"
            atomic_json(path, data)
        return result

    with monkeypatch.context() as patch:
        patch.setattr(child, "wait", wait)
        service._reap_background(child, worker_spec.target, record, proof)
    assert path.exists() is (replacement is not None)


def test_new_worker_startup_preserves_closed_live_predecessor(worker_spec, closed_worker):
    child, process, previous, path = closed_worker
    with service.worker(worker_spec, lambda: None) as (current, duplicate):
        assert not duplicate and current.identifier != previous.identifier
        assert path.exists() and process.is_running()
        assert len(service.read_workers(worker_spec.target, "timers")) == 2
    assert path.exists() and child.poll() is None


@pytest.mark.parametrize("change", ["record", "owner", "definition", "unrelated"])
def test_stop_revalidates_captured_scope_after_unlocked_wait(
    worker_spec, closed_worker, monkeypatch, fake_harness, change
):
    from git_harness.session import mutation_lock
    from tests.unit.test_trigger_definitions import timer

    child, process, record, path = closed_worker
    target = worker_spec.target
    data = read_registration(target)
    atomic_json(target.path, {**data, "triggers": {"timers": {"closing": timer()}}})
    value = service._load(path)
    value["runtime"]["definition"] = {"name": "closing", "configuration": timer()}
    atomic_json(path, value)
    original_wait = psutil.Process.wait
    successors = []

    def wait(selected, timeout=None):
        if selected.pid != child.pid:
            return original_wait(selected, timeout=timeout)
        child.stdin.write(b"x")
        child.stdin.flush()
        result = original_wait(selected, timeout=timeout)
        if change == "owner":
            current = read_registration(target)
            owner = replace(worker_spec.owner, agent_id="replacement")
            atomic_json(target.path, {**current, "agent_id": owner.agent_id})
            replacement = replace(
                worker_spec, owner=owner, native=replace(worker_spec.native, owner=owner)
            )
            with service.worker(replacement, lambda: None) as (new_record, duplicate):
                assert not duplicate
                successors.append((owner, new_record))
        else:
            with mutation_lock(target, 0):
                if change == "record":
                    current = service._load(path)
                    current["runtime"]["owner"]["agent_id"] = "replacement"
                    atomic_json(path, current)
                else:
                    current = read_registration(target)
                    definitions = current["triggers"]["timers"]
                    definitions["closing" if change == "definition" else "unrelated"] = timer(
                        every=61
                    )
                    atomic_json(target.path, current)
        return result

    with monkeypatch.context() as patch:
        patch.setattr(psutil.Process, "wait", wait)
        if change == "unrelated":
            assert service.stop_workers(target, 1, expected_owner=worker_spec.owner) == [
                record.identifier
            ]
        else:
            with pytest.raises(GitHarnessError, match="could not be verified or stopped"):
                service.stop_workers(target, 1, expected_owner=worker_spec.owner)
    assert not process.is_running() and child.wait(timeout=2) == 0
    if successors:
        owner, new_record = successors[0]
        assert read_registration(target)["agent_id"] == owner.agent_id != worker_spec.owner.agent_id
        assert service._record_path(target, new_record).exists()
        assert service._worker_state(target, new_record)["owner"] == {
            "agent_id": owner.agent_id,
            "process": asdict(owner.process),
        }
    elif change == "unrelated":
        assert not path.exists()
        assert read_registration(target)["triggers"]["timers"]["unrelated"] == timer(every=61)
    else:
        assert path.exists()
        if change == "definition":
            assert read_registration(target)["triggers"]["timers"]["closing"] == timer(every=61)


def test_split_stop_keeps_original_deadline_across_capture_and_wait(
    worker_spec, closed_worker, monkeypatch, fake_clock
):
    child, _, record, path = closed_worker
    original_wait = psutil.Process.wait
    monkeypatch.setattr(service, "time", SimpleNamespace(monotonic=fake_clock.monotonic))
    complete = service._prepare_worker_stop(worker_spec.target, 1, expected_owner=worker_spec.owner)
    fake_clock.advance(0.6)

    def wait(selected, timeout=None):
        assert selected.pid == child.pid and timeout == pytest.approx(0.4)
        child.stdin.write(b"x")
        child.stdin.flush()
        result = original_wait(selected, timeout=timeout)
        fake_clock.advance(0.5)
        return result

    with monkeypatch.context() as patch:
        patch.setattr(psutil.Process, "wait", wait)
        with pytest.raises(GitHarnessError, match="could not be verified or stopped"):
            complete()
    assert path.exists() and service._worker_state(worker_spec.target, record)["state"] == "closed"
    assert child.wait(timeout=2) == 0


@pytest.mark.parametrize("operation", ["stop", "remove"])
def test_new_same_owner_worker_cannot_be_adopted_during_unlocked_completion(
    worker_spec, closed_worker, monkeypatch, fake_harness, operation
):
    import os

    from git_harness import triggers
    from tests.unit.test_trigger_definitions import timer

    child, _, previous, path = closed_worker
    target = worker_spec.target
    definition = None
    if operation == "remove":
        triggers.save(
            target, "timers", "closing", timer(), worker_spec.owner, 1, native=worker_spec.native
        )
        definition = {"name": "closing", "configuration": timer()}
        stored = service._load(path)
        stored["runtime"]["definition"] = definition
        atomic_json(path, stored)
    created = []

    def start_new():
        spec = replace(
            worker_spec,
            configuration=timer() if definition else worker_spec.configuration,
            definition=definition,
        )
        context = service.worker(spec, lambda: None)
        record, duplicate = context.__enter__()
        assert not duplicate and record.identifier != previous.identifier
        created.append((context, record))

    original_wait = psutil.Process.wait
    original_prepare = service._prepare_worker_stop

    def wait(selected, timeout=None):
        child.stdin.write(b"x")
        child.stdin.flush()
        result = original_wait(selected, timeout=timeout)
        if operation == "stop":
            start_new()
        return result

    def prepare(*args, **kwargs):
        complete = original_prepare(*args, **kwargs)

        def finish():
            result = complete()
            start_new()  # Publication between inner completion and outer reacquisition.
            return result

        return finish

    def signal(selected):
        assert selected.pid != os.getpid(), "new worker must not be adopted or signalled"
        pytest.fail("the original closed worker needs no extra signal")

    try:
        with monkeypatch.context() as patch:
            patch.setattr(psutil.Process, "wait", wait)
            patch.setattr(psutil.Process, "terminate", signal)
            if operation != "stop":
                patch.setattr(service, "_prepare_worker_stop", prepare)
            with pytest.raises(GitHarnessError):
                if operation == "stop":
                    service.stop_workers(target, 1, expected_owner=worker_spec.owner)
                else:
                    triggers.remove(target, "timers", "closing", 1)
        assert len(created) == 1
        record = created[0][1]
        assert service.worker_status(target, record) == "running"
        assert service._worker_state(target, record)["owner"] == {
            "agent_id": worker_spec.owner.agent_id,
            "process": asdict(worker_spec.owner.process),
        }
        data = read_registration(target)
        assert data["fake"]["session_id"] == "A"
        if operation == "remove":
            assert data["triggers"]["timers"]["closing"] == timer()
        assert data["agent_id"] == worker_spec.owner.agent_id
    finally:
        for context, _ in created:
            context.__exit__(None, None, None)
    assert child.wait(timeout=2) == 0


def test_new_worker_record_keeps_only_native_resource_association(worker_spec):
    with service.worker(worker_spec, lambda: None) as (record, duplicate):
        assert not duplicate
        state = service._worker_state(worker_spec.target, record)
        assert state["owner"] == {
            "agent_id": worker_spec.owner.agent_id,
            "process": asdict(worker_spec.owner.process),
        }
        assert state["recipient"] == {
            "harness": "fake",
            "session_id": "A",
            "endpoints": {},
        }
        assert not {"generation", "runtime_id", "receipt", "activation"} & state.keys()


def test_unknown_native_process_cannot_initialize_a_new_worker(worker_spec, monkeypatch):
    from git_harness import session

    monkeypatch.setattr(session, "process_alive", lambda *a: None)
    # An existing worker can wait on unknown activity; new initialization cannot.
    assert service.worker_is_current(worker_spec)
    with (
        pytest.raises(GitHarnessError),
        service.worker(
            worker_spec, lambda: pytest.fail("unverified Native process initialized worker")
        ),
    ):
        pytest.fail("unverified Native process published worker")
    assert service.read_workers(worker_spec.target, "timers") == []


def test_created_handles_include_only_new_verified_background_workers(
    worker_spec,
    background_parent,
):
    created = []
    report = service.start_background(worker_spec, ("-c", "unused"), 15, created=created)
    assert len(created) == 1
    record, proof = created[0]
    assert record.identifier == report["id"] and record.public() == report["record"]
    assert proof["fingerprint"] == service._fingerprint(worker_spec)


def test_duplicate_background_worker_is_not_a_created_resource(worker_spec, background_parent):
    background_parent["duplicate"] = True
    created = []
    report = service.start_background(worker_spec, ("-c", "unused"), 15, created=created)
    assert report["duplicate"] is True and created == []


def test_captured_worker_cleanup_survives_new_selection_without_adopting_workers(
    worker_spec,
    closed_worker,
    monkeypatch,
):
    child, _, record, path = closed_worker
    proof = service._worker_state(worker_spec.target, record)
    # Parent has the exact handle; today's target/worker list is not its authority.
    worker_spec.target.path.unlink()
    monkeypatch.setattr(service, "read_workers", lambda *a: pytest.fail("successor scan"))
    original_wait = psutil.Process.wait

    def wait(process, timeout=None):
        if process.pid == child.pid:
            child.stdin.write(b"x")
            child.stdin.flush()
        return original_wait(process, timeout=timeout)

    monkeypatch.setattr(psutil.Process, "wait", wait)
    monkeypatch.setattr(psutil.Process, "terminate", lambda *a: pytest.fail("closed worker signal"))
    assert service.stop_captured_workers(worker_spec.target, [(record, proof)], 2) == [
        record.identifier,
    ]
    assert not path.exists() and child.wait(timeout=2) == 0


@pytest.mark.parametrize("change", ["record", "proof", "missing", "alias"])
def test_captured_cleanup_refuses_replacement_or_missing_live_record(
    worker_spec,
    closed_worker,
    monkeypatch,
    change,
):
    child, _, record, path = closed_worker
    proof = service._worker_state(worker_spec.target, record)
    if change == "missing":
        path.unlink()
    elif change == "alias":
        moved = path.with_suffix(".other")
        path.rename(moved)
        path.symlink_to(moved)
    else:
        data = json.loads(path.read_text())
        if change == "record":
            data["name"] = "replacement"
        else:
            data["runtime"]["recipient"]["session_id"] = "successor"
        atomic_json(path, data)
    monkeypatch.setattr(psutil.Process, "terminate", lambda *a: pytest.fail("replacement signal"))
    with pytest.raises(GitHarnessError, match="captured worker record"):
        service.stop_captured_workers(worker_spec.target, [(record, proof)], 1)
    assert child.poll() is None


def test_missing_captured_record_is_complete_only_after_positive_process_exit(
    worker_spec,
    closed_worker,
):
    child, _, record, path = closed_worker
    proof = service._worker_state(worker_spec.target, record)
    child.stdin.write(b"x")
    child.stdin.flush()
    assert child.wait(timeout=2) == 0
    path.unlink()
    assert service.stop_captured_workers(worker_spec.target, [(record, proof)], 1) == [
        record.identifier,
    ]


def test_captured_closed_live_worker_timeout_preserves_record(worker_spec, closed_worker):
    child, _, record, path = closed_worker
    proof = service._worker_state(worker_spec.target, record)
    with pytest.raises(GitHarnessError, match="could not be verified or stopped"):
        service.stop_captured_workers(worker_spec.target, [(record, proof)], 0.01)
    assert path.exists() and child.poll() is None


def test_captured_cleanup_preserves_record_replaced_during_unlocked_wait(
    worker_spec,
    closed_worker,
    monkeypatch,
):
    child, _, record, path = closed_worker
    proof = service._worker_state(worker_spec.target, record)
    original_wait = psutil.Process.wait

    def wait(process, timeout=None):
        if process.pid == child.pid:
            child.stdin.write(b"x")
            child.stdin.flush()
        result = original_wait(process, timeout=timeout)
        data = json.loads(path.read_text())
        data["runtime"]["recipient"]["session_id"] = "replacement"
        atomic_json(path, data)
        return result

    monkeypatch.setattr(psutil.Process, "wait", wait)
    with pytest.raises(GitHarnessError, match="could not be verified or stopped"):
        service.stop_captured_workers(worker_spec.target, [(record, proof)], 2)
    assert child.wait(timeout=2) == 0 and path.exists()
    assert service._worker_state(worker_spec.target, record)["recipient"]["session_id"] == (
        "replacement"
    )


def test_new_uuid_is_never_adopted_by_captured_cleanup(worker_spec, closed_worker, monkeypatch):
    child, _, record, path = closed_worker
    proof = service._worker_state(worker_spec.target, record)
    with service.worker(replace(worker_spec, configuration={"every": 120}), lambda: None) as (
        successor,
        duplicate,
    ):
        assert not duplicate and successor.identifier != record.identifier
        data = read_registration(worker_spec.target)
        atomic_json(worker_spec.target.path, {**data, "fake": {"session_id": "B"}})
        original_wait = psutil.Process.wait

        def wait(process, timeout=None):
            assert process.pid == child.pid
            child.stdin.write(b"x")
            child.stdin.flush()
            return original_wait(process, timeout=timeout)

        monkeypatch.setattr(psutil.Process, "wait", wait)
        monkeypatch.setattr(psutil.Process, "terminate", lambda *a: pytest.fail("closed signal"))
        assert service.stop_captured_workers(worker_spec.target, [(record, proof)], 2) == [
            record.identifier,
        ]
        assert not path.exists() and service._record_path(worker_spec.target, successor).exists()


@pytest.mark.parametrize("saved_kind", [None, "timers", "watchers"])
def test_legacy_resource_proof_consolidates_in_exact_pid_record_without_stopping_worker(
    worker_spec,
    saved_kind,
):
    import os

    from git_harness import history_origins, session

    target = worker_spec.target
    if saved_kind is not None:
        from tests.unit.test_trigger_definitions import timer

        configuration = timer()
        if saved_kind == "watchers":
            for field in ("cron", "every", "timezone"):
                configuration.pop(field)
            configuration.update(
                path=["."],
                ignore=[],
                events=["modified"],
                debounce=1,
                max_wait=5,
                inactive_for=None,
            )
        definition = {"name": "saved", "configuration": configuration}
        data = read_registration(target)
        atomic_json(target.path, {**data, "triggers": {saved_kind: {"saved": configuration}}})
        worker_spec = replace(
            worker_spec,
            kind=saved_kind,
            configuration=configuration,
            definition=definition,
        )
    with service.worker(worker_spec, lambda: None) as (record, duplicate):
        assert not duplicate
        path = service._record_path(target, record)
        public = service._load(path)
        proof = public.pop("runtime")
        proof["owner"].update(generation="obsolete-not-an-admission-key", runtime_id="old")
        folder = target.runtime_directory / "workers"
        folder.mkdir(parents=True, mode=0o700)
        session.atomic_json(folder / (record.identifier + ".json"), proof)
        session.atomic_json(path, public)
        lease = service._lease_path(target, record.kind, proof["fingerprint"])
        # The currently held new lease and the old name refer to the same actual
        # kernel resource, as for a process surviving a metadata conversion.
        os.link(lease, target.runtime_directory / ("worker-" + proof["fingerprint"] + ".lock"))
        inode = lease.stat().st_ino
        with session.mutation_lock(target, 1):
            history_origins.retire_legacy(target)
        assert not target.runtime_directory.exists()
        assert service.worker_status(target, record) == "running"
        assert service.worker_is_current(worker_spec)
        assert lease.stat().st_ino == inode
        clean = service._worker_state(target, record)
        assert set(clean["owner"]) == {"agent_id", "process"}
        assert clean["owner"]["process"] == proof["owner"]["process"]
        if saved_kind is not None:
            assert clean["definition"] == definition


def test_orphan_legacy_resource_proof_is_preserved_without_pid_adoption(worker_spec):
    from git_harness import history_origins, session
    from git_harness.history import HistoryConflict

    target = worker_spec.target
    folder = target.runtime_directory / "workers"
    folder.mkdir(parents=True, mode=0o700)
    unknown = folder / (uuid.uuid4().hex + ".json")
    unknown.write_bytes(b'{"unresolved":"unknown actual resource"}')
    before = unknown.read_bytes()
    with pytest.raises(HistoryConflict, match="worker resources"), session.mutation_lock(target, 1):
        history_origins.retire_legacy(target)
    assert unknown.read_bytes() == before and target.runtime_directory.is_dir()
    assert service.read_workers(target, "timers") == []


@pytest.mark.parametrize("change", ["malformed", "foreign"])
def test_legacy_worker_definition_error_preserves_exact_evidence(worker_spec, change):
    from git_harness import history_origins, session
    from git_harness.history import HistoryConflict
    from tests.unit.test_trigger_definitions import timer

    target = worker_spec.target
    with service.worker(worker_spec, lambda: None) as (record, _):
        path = service._record_path(target, record)
        public = service._load(path)
        proof = public["runtime"]
        definition = {"name": "saved", "configuration": timer()}
        proof["definition"] = definition if change == "foreign" else {"name": "broken"}
        atomic_json(path, public)
        folder = target.runtime_directory / "workers"
        folder.mkdir(parents=True, mode=0o700)
        legacy = folder / (record.identifier + ".json")
        old = (
            {**proof, "definition": {**definition, "name": "other"}}
            if change == "foreign"
            else proof
        )
        atomic_json(legacy, old)
        before = path.read_bytes(), legacy.read_bytes()
        with pytest.raises(HistoryConflict), session.mutation_lock(target, 1):
            history_origins.retire_legacy(target)
        assert (path.read_bytes(), legacy.read_bytes()) == before
        assert service.worker_status(target, record) == "running"
