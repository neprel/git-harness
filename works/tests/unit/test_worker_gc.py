"""Manual orphan selection and actual owned worker cleanup; no native clients."""

import json
import shutil
import sys
import time
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import psutil
import pytest

from git_harness import processes as workers
from git_harness import worker_gc as gc
from git_harness.cli import build_parser, main
from git_harness.defaults import Environment
from git_harness.session import (
    NativeSession,
    RuntimeOwner,
    Target,
    atomic_json,
    read_registration,
    register,
)
from tests.support.worker_program import native_arguments

UV_EXECUTABLE = shutil.which("uv")


@pytest.fixture
def live_workers(tmp_path, processes, fake_harness, monkeypatch):
    script = tmp_path / "gc-bin" / "git-harness"
    script.parent.mkdir()
    script.write_text(
        f"#!{sys.executable}\nimport sys;sys.path.insert(0,{str(Path.cwd())!r})\n"
        "import json,time,os\nfrom pathlib import Path\n"
        "from git_harness.processes import ProcessIdentity,WorkerSpec,worker,public_invocation\n"
        "from git_harness.session import Target,NativeSession,RuntimeOwner\n"
        "os.chdir(Path(sys.argv[3]).parent)\ntarget=Target(Path(sys.argv[3]),Path.cwd())\n"
        "capture=json.loads(sys.argv[sys.argv.index('--native-capture')+1])\n"
        "owner=RuntimeOwner(capture['agent_id'],ProcessIdentity(**capture['process']))\n"
        "native=NativeSession(capture['harness'],capture['session_id'],"
        "Path(capture['launch_directory']),capture['endpoints'],owner=owner)\n"
        "spec=WorkerSpec(target,'timers' if sys.argv[1]=='timer' else 'watchers',owner,"
        "{'every':60},public_invocation(tuple(sys.orig_argv)),native=native)\n"
        "with worker(spec,lambda:None) as (record,duplicate):\n"
        " Path('ready.json').write_text(json.dumps({'id':record.identifier,'kind':record.kind}))\n"
        " if '--closed-tail' not in sys.argv:\n"
        "  import threading;threading.Event().wait()\n"
        "Path('closed-tail').write_text('ready')\n"
        "while not Path('release-tail').exists():time.sleep(0.001)\n"
    )
    script.chmod(0o700)
    created = []

    def spawn(name, kind="timer", via_uv=False, closed=False):
        directory = tmp_path / name
        directory.mkdir()
        target = Target(directory / "agent.json", directory)
        native = processes.spawn(
            [sys.executable, "-c", "import time;import threading;threading.Event().wait()"]
        )
        owner = RuntimeOwner(
            "", workers.ProcessIdentity(native.pid, psutil.Process(native.pid).create_time())
        )
        captured = NativeSession("fake", "A", directory, owner=owner)
        data = register(target, captured, fake_harness, 1)
        captured = replace(captured, owner=replace(owner, agent_id=data["agent_id"]))
        command = [
            sys.executable,
            str(script),
            kind,
            "--target",
            str(target.path),
            *native_arguments(captured),
        ]
        if closed:
            command.append("--closed-tail")
        if via_uv:
            assert UV_EXECUTABLE, "locked test execution requires uv"
            processes.workspace.environment.update(
                UV_PYTHON=sys.executable, UV_OFFLINE="1", UV_NO_PROJECT="1"
            )
            command = [UV_EXECUTABLE, "run", *command[1:]]
        child = processes.spawn(command)
        while not (directory / "ready.json").exists() and child.poll() is None:
            time.sleep(0.01)
        assert (directory / "ready.json").exists(), child.communicate()
        if closed:
            while not (directory / "closed-tail").exists() and child.poll() is None:
                time.sleep(0.001)
            assert (directory / "closed-tail").exists()
        ready = json.loads((directory / "ready.json").read_text())
        record = workers._record(workers.read_workers(target, ready["kind"])[0], ready["kind"])
        assert workers.worker_status(target, record) == "running"
        created.append(child)
        return target, native, child, record

    def scan(attrs):
        rows = []
        for child in created:
            if child.poll() is None:
                process = psutil.Process(child.pid)
                for observed in [process, *process.children()]:
                    observed.info = observed.as_dict(attrs=attrs)
                    rows.append(observed)
        return iter(rows)

    monkeypatch.setattr(gc.psutil, "process_iter", scan)
    return spawn


def changed(target):
    data = read_registration(target)
    data["agent_id"] = "new-owner-a111"
    atomic_json(target.path, data)


def test_global_two_targets_preserves_current_and_cleans_old_owner(live_workers):
    target, native, old, record = live_workers("old")
    current, current_native, active, active_record = live_workers("current", "watcher")
    changed(target)
    result = gc.collect(2)
    assert result.cleaned == [record.identifier] and not result.failed
    assert result.skipped == [(active_record.identifier, "current worker")]
    assert old.poll() is not None and active.poll() is None
    assert native.poll() is None and current_native.poll() is None
    assert not workers.read_workers(target, "timers")
    assert workers.worker_status(current, active_record) == "running"


def test_removed_registration_actual_cli_smoke(live_workers, processes):
    target, native, child, record = live_workers("removed")
    target.path.unlink()
    command = processes.spawn(
        [sys.executable, "-m", "git_harness", "stop", "--gc", "--target", str(target.path)]
    )
    output, error = command.communicate()
    assert command.returncode == 0, (output, error)
    assert record.identifier.encode() in output and b"cleaned 1" in output
    child.wait()
    assert native.poll() is None and not target.path.exists()
    assert not workers.read_workers(target, "timers")


def test_ended_owner_and_restarted_pid_birth_are_orphans(live_workers):
    first, native, child, record = live_workers("ended")
    native.terminate()
    native.wait()
    assert gc.collect(2, first).cleaned == [record.identifier]
    second, native2, child2, record2 = live_workers("restarted")
    record_path = workers._record_path(second, record2)
    value = json.loads(record_path.read_text())
    value["runtime"]["owner"]["process"]["created_at"] -= 10
    atomic_json(record_path, value)
    assert gc.collect(2, second).cleaned == [record2.identifier]
    assert native2.poll() is None


def test_reused_worker_pid_is_stale_metadata_not_signal(live_workers, processes):
    target, native, child, record = live_workers("reused")
    unrelated = processes.spawn(
        [sys.executable, "-c", "import time;import threading;threading.Event().wait()"]
    )
    bad = replace(
        record, pid=unrelated.pid, created_at=psutil.Process(unrelated.pid).create_time() - 10
    )
    original = json.loads(workers._record_path(target, record).read_text())
    atomic_json(workers._record_path(target, bad), {**bad.public(), "runtime": original["runtime"]})
    result = gc.collect(1, target)
    assert result.cleaned == [record.identifier] and not result.failed
    assert unrelated.poll() is None and child.poll() is None and native.poll() is None


def test_uncertain_and_missing_worker_proof_skipped(live_workers, monkeypatch):
    target, native, child, record = live_workers("uncertain")
    monkeypatch.setattr(gc, "process_alive", lambda *args: None)
    result = gc.collect(1, target)
    assert result.skipped == [(record.identifier, "owner is unknown")] and child.poll() is None
    path = workers._record_path(target, record)
    value = json.loads(path.read_text())
    del value["runtime"]
    atomic_json(path, value)
    result = gc.collect(1, target)
    assert result.skipped == [(record.identifier, "worker proof is unknown")]
    assert workers._record_path(target, record).exists() and child.poll() is None


def test_partial_stop_failure_preserves_record_and_continues(live_workers, monkeypatch):
    a, na, ca, ra = live_workers("a")
    b, nb, cb, rb = live_workers("b")
    changed(a)
    changed(b)
    terminate = psutil.Process.terminate

    def refuse(process):
        if process.pid == ca.pid:
            raise psutil.AccessDenied(process.pid)
        return terminate(process)

    monkeypatch.setattr(psutil.Process, "terminate", refuse)
    result = gc.collect(2)
    assert result.cleaned == [rb.identifier] and result.failed[0][0] == ra.identifier
    assert ca.poll() is None and workers._record_path(a, ra).exists()
    assert cb.poll() is not None and na.poll() is None and nb.poll() is None


def test_dead_record_cleaned_at_explicit_target(live_workers):
    target, native, child, record = live_workers("stale")
    # Simulate abrupt worker loss retaining its known record/proof.
    child.kill()
    child.wait()
    assert gc.collect(1, target).cleaned == [record.identifier]
    assert native.poll() is None


@pytest.mark.parametrize(
    "argv",
    [
        ["/python", "-m", "git_harness", "timer"],
        ["/python", "-I", "-B", "-m", "git_harness", "timer"],
        ["/python", "-u", "/bin/git-harness", "watcher"],
        ["/bin/git-harness", "watcher"],
        ["/python", "/bin/git-harness", "timer"],
    ],
)
def test_worker_command_recognition(argv):
    assert gc.worker_arguments(argv)[0] in {"watcher", "timer"}
    assert gc.worker_arguments(["/python", "-c", "print('timer')"]) is None
    assert gc.worker_arguments(["/bin/git-harness", "check"]) is None


def test_target_recovery_custom_layout_and_explicit_default(tmp_path):
    env = Environment.from_environ(
        {"GIT_HARNESS_DIR": ".custom", "GIT_HARNESS_FILE": "session.json"}
    )
    runtime = tmp_path / ".custom/.session.json.runtime"
    runtime.mkdir(parents=True)
    target = gc.target_without_registration(".", tmp_path, env)
    assert target.path == tmp_path / ".custom/session.json" and target.launch_directory == tmp_path
    parser = build_parser()
    assert not parser.parse_args(["stop", "--gc"]).target_explicit
    assert parser.parse_args(["stop", "--gc", "--target", "."]).target_explicit
    assert parser.parse_args(["stop", "--gc", "--target=."]).target_explicit


def test_removed_custom_nonjson_registration_and_directory_alias_recovery(tmp_path):
    env = Environment.from_environ({"GIT_HARNESS_DIR": "state", "GIT_HARNESS_FILE": "record"})
    runtime = tmp_path / "state/.record.runtime"
    runtime.mkdir(parents=True)
    expected = tmp_path / "state/record"
    for value in (".", "state", "state/record"):
        assert gc.target_without_registration(value, tmp_path, env).path == expected
    # Preserve the prior bounded recovery of a removed direct registration.
    runtime.rmdir()
    (tmp_path / ".record.runtime").mkdir()
    assert gc.target_without_registration(".", tmp_path, env).path == tmp_path / "record"


@pytest.mark.parametrize("option", ["--hook", "--agent-id", "--session", "--watcher", "--timer"])
def test_gc_rejects_selectors(option, capsys):
    value = "opencode" if option == "--hook" else "selected"
    assert main(["stop", "--gc", option, value]) == 2
    assert "cannot be combined" in capsys.readouterr().err


def test_missing_whole_record_reported_and_worker_kept(live_workers):
    target, native, child, record = live_workers("no-record")
    workers._record_path(target, record).unlink()
    result = gc.collect(1)
    assert result.skipped == [(f"pid:{child.pid}", "worker record is missing or unreadable")]
    assert not result.cleaned and child.poll() is None and native.poll() is None


def test_explicit_target_restricts_scan_without_omitting_stale_records(live_workers):
    a, na, ca, ra = live_workers("scoped")
    b, nb, cb, rb = live_workers("other")
    changed(a)
    changed(b)
    result = gc.collect(2, a)
    assert result.cleaned == [ra.identifier] and not result.skipped and not result.failed
    assert cb.poll() is None and workers.worker_status(b, rb) == "running"


def test_worker_changes_before_signal_and_budget_failure(live_workers, monkeypatch):
    target, native, child, record = live_workers("changed-before-signal")
    changed(target)
    original = gc.orphan
    calls = []

    def changing(*args):
        calls.append(True)
        return original(*args) if len(calls) == 1 else False

    monkeypatch.setattr(gc, "orphan", changing)
    result = gc.collect(1, target)
    assert result.skipped == [(record.identifier, "worker changed during cleanup")]
    assert child.poll() is None
    monkeypatch.setattr(gc, "orphan", original)
    monkeypatch.setattr(psutil.Process, "terminate", lambda process: None)
    result = gc.collect(0.1, target)
    assert result.failed and not result.cleaned
    assert workers._record_path(target, record).exists() and child.poll() is None


def test_discovery_unknown_inspection_and_finite_budget(monkeypatch):
    result = gc.Collection()
    row = SimpleNamespace(pid=123, info={"cmdline": ["git-harness", "timer"], "uids": None})
    monkeypatch.setattr(psutil, "process_iter", lambda attrs: iter([row]))
    assert gc.discover_targets(time.monotonic() + 1, result) == []
    assert result.skipped == [("pid:123", "process ownership or cwd is unknown")]
    result = gc.Collection()
    assert gc.discover_targets(time.monotonic() - 1, result) == []
    assert result.failed == [("discovery", "cleanup budget expired")]


def test_installed_invocation_discovery_and_other_user(monkeypatch):
    from git_harness.invocation import installed_invocation

    argv = [*installed_invocation(), "timer", "--every", "1m"]
    assert gc.worker_arguments(argv) == ["timer", "--every", "1m"]
    row = SimpleNamespace(
        pid=123, info={"cmdline": argv, "uids": SimpleNamespace(real=gc.os.getuid() + 1)}
    )
    monkeypatch.setattr(psutil, "process_iter", lambda attrs: iter([row]))
    result = gc.Collection()
    assert not gc.discover_targets(time.monotonic() + 1, result)
    assert not result.skipped and not result.failed


def test_gc_cli_counts_quiet_unknown_and_scope(monkeypatch, capsys, tmp_path):
    calls = []

    def collect(timeout, target=None):
        calls.append(target)
        return gc.Collection(cleaned=["worker-id"], skipped=[("current-id", "current worker")])

    monkeypatch.setattr(gc, "collect", collect)
    assert main(["stop", "--gc"]) == 0
    assert calls == [None] and "cleaned 1, skipped 1, failed 0" in capsys.readouterr().out
    assert main(["stop", "--gc", "-q"]) == 0 and not capsys.readouterr().out
    target = Target(tmp_path / "lost.json", tmp_path)
    monkeypatch.setattr(gc, "target_without_registration", lambda *args: target)
    assert main(["stop", "--gc", "--target", ".", "--verbose"]) == 0
    assert calls[-1] == target and "current-id: current worker" in capsys.readouterr().out
    monkeypatch.setattr(
        gc, "collect", lambda *args: gc.Collection(skipped=[("id", "owner is unknown")])
    )
    assert main(["stop", "--gc"]) == 5
    assert "Some workers could not be stopped" in capsys.readouterr().err
    assert main(["stop", "--gc", "--verbose"]) == 5
    assert "worker_gc_incomplete" in capsys.readouterr().err


@pytest.mark.parametrize(
    "argv",
    [
        ["/bin/uv", "run", "/bin/git-harness", "timer"],
        ["/bin/uvx", "git-harness", "watcher"],
        ["/bin/python", "-m", "uv", "run", "git-harness", "timer"],
    ],
)
def test_launchers_are_not_worker_programs(argv):
    assert gc.worker_arguments(argv) is None


def test_actual_uv_launcher_and_child_cleanup_has_no_bogus_unknown(live_workers, processes):
    target, native, launcher, record = live_workers("uv-launch", via_uv=True)
    assert launcher.pid != record.pid
    target.path.unlink()
    command = processes.spawn(
        [sys.executable, "-m", "git_harness", "stop", "--gc", "--target", str(target.path)]
    )
    output, error = command.communicate()
    assert command.returncode == 0, (output, error)
    assert b"cleaned 1, skipped 0, failed 0" in output
    assert record.identifier.encode() in output
    assert not workers.read_workers(target, "timers")
    launcher.communicate()
    assert native.poll() is None


@pytest.mark.parametrize("operand", ["module", "script", "unrelated_module", "unmarked_code"])
def test_framework_python_argv_is_a_candidate_only_for_our_worker_entrypoint(operand):
    # Observed macOS framework argv[0], not a claim of ownership by basename.
    python = (
        "/Library/Frameworks/Python.framework/Versions/3.12/"
        "Resources/Python.app/Contents/MacOS/Python"
    )
    args = {
        "module": [
            python,
            "-I",
            "-B",
            "-m",
            "git_harness",
            "timer",
            "--target",
            "/fixture/agent.json",
        ],
        "script": [python, "/fixture/bin/git-harness", "watcher", "--path", "*.py"],
        "unrelated_module": [python, "-m", "unrelated", "timer"],
        "unmarked_code": [python, "-c", "print('timer')"],
    }[operand]
    expected = (
        ["timer", "--target", "/fixture/agent.json"]
        if operand == "module"
        else ["watcher", "--path", "*.py"]
        if operand == "script"
        else None
    )
    assert gc.worker_arguments(args) == expected


@pytest.mark.parametrize("change", [None, "generation", "public", "definition"])
def test_gc_waits_for_closed_orphan_without_signalling_or_removing_live_tail(
    live_workers, monkeypatch, change
):
    target, native, child, record = live_workers("closed", closed=True)
    changed(target)
    if change == "definition":
        from tests.unit.test_trigger_definitions import timer

        data = read_registration(target)
        atomic_json(target.path, {**data, "triggers": {"timers": {"closing": timer()}}})
        data = workers._load(workers._record_path(target, record))
        data["runtime"]["definition"] = {"name": "closing", "configuration": timer()}
        atomic_json(workers._record_path(target, record), data)
    original_wait = psutil.Process.wait
    waited = []

    def wait(process, timeout=None):
        if process.pid == child.pid and not waited:
            assert workers._record_path(target, record).exists() and child.poll() is None
            waited.append(timeout)
            (target.launch_directory / "release-tail").write_text("release")
        result = original_wait(process, timeout=timeout)
        if process.pid == child.pid and change:
            from git_harness.session import mutation_lock

            with mutation_lock(target, 0):
                if change == "definition":
                    data = read_registration(target)
                    data["triggers"]["timers"]["closing"] = timer(every=61)
                    atomic_json(target.path, data)
                else:
                    path = workers._record_path(target, record)
                    data = workers._load(path)
                    if change == "generation":
                        data["runtime"]["owner"]["generation"] = "f" * 32
                    else:
                        data["pid"] += 1
                    atomic_json(path, data)
        return result

    with monkeypatch.context() as patch:
        patch.setattr(psutil.Process, "wait", wait)
        patch.setattr(psutil.Process, "terminate", lambda *a: pytest.fail("closed orphan signal"))
        result = gc.collect(2, target)
    if change:
        assert not result.cleaned and not result.skipped
        assert [identifier for identifier, _ in result.failed] == [record.identifier]
    else:
        assert result.cleaned == [record.identifier] and not result.skipped and not result.failed
    assert waited and child.wait(timeout=2) == 0
    assert workers._record_path(target, record).exists() is (change is not None)
    assert native.poll() is None
