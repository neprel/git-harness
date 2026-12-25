"""Saved configuration never creates or revokes native runtime authority."""

from dataclasses import replace

import pytest

from git_harness import runtime, session, triggers
from git_harness.delivery import DeliveryStatus, deliver
from git_harness.errors import GitHarnessError
from git_harness.harnesses.base import Activity, DiscoverResult, ProbeResult
from git_harness.processes import WorkerSession, WorkerSpec


def timer(**changes):
    return {
        "cron": None,
        "every": 60,
        "timezone": None,
        "check_interval": 30,
        "unavailable_timeout": 600,
        "timeout": 15,
        "message": None,
        "log_file": None,
        **changes,
    }


@pytest.fixture
def current(workspace, fake_harness, monkeypatch):
    import psutil

    from git_harness.processes import ProcessIdentity

    process = psutil.Process()
    target = session.Target(workspace.work / "agent.json", workspace.work)
    native = session.NativeSession(
        "fake",
        "A",
        workspace.work,
        {"socket": "/private/original"},
        owner=session.RuntimeOwner(
            "", ProcessIdentity(process.pid, process.create_time()), "scope"
        ),
    )
    first = session.register(target, native, fake_harness, 1)
    owner = session.registered_owner(target, first)[0]
    native = replace(native, owner=owner)
    fake_harness.discover = lambda request: DiscoverResult(native, ("observed fake Native",))
    from git_harness.harnesses import HARNESSES

    monkeypatch.setitem(HARNESSES, "fake", fake_harness)
    return target, native, fake_harness, first


def publish(target, original, definitions):
    data = {**original, "triggers": definitions}
    session.atomic_json(target.path, data)
    return session.read_registration(target)


def test_valid_definition_edits_preserve_owner_native_binding_pair_and_worker(current):
    target, native, adapter, first = current
    before = runtime.read_pair(target)
    spec = WorkerSpec(target, "timers", native.owner, {}, ("synthetic",), "saved", native=native)
    worker = WorkerSession(spec, {"fake": adapter}, 1, 600)
    worker.check()
    second = publish(target, first, {"timers": {"hourly": timer()}})
    assert session.registered_owner(target, second) == (native.owner, True)
    assert session.native_session(target, second) == native
    assert runtime._pair_equal(before, runtime.read_pair(target))
    assert session._digest(first) == session._digest(second)
    worker.check_owner()
    assert worker.check().available is True
    assert deliver(target, "message", {"fake": adapter}, 1).status is DeliveryStatus.ACCEPTED
    repeated = session.register(target, native, adapter, 1)
    assert repeated["agent_id"] == first["agent_id"] and repeated["triggers"] == second["triggers"]
    assert "triggers" not in runtime.read_pair(target)[1]  # No mutable identity material.


@pytest.mark.parametrize("field", ["agent_id", "session", "socket", "tmux", "extra"])
def test_only_new_top_level_configuration_is_excluded_from_identity(current, field):
    _, _, _, data = current
    changed = {**data, "triggers": {"timers": {"x": timer()}}}
    if field == "agent_id":
        changed["agent_id"] = "different-agent-ab12"
    elif field == "session":
        changed["fake"] = {**data["fake"], "session_id": "other"}
    elif field == "socket":
        changed["fake"] = {**data["fake"], "socket": "/private/other"}
    elif field == "tmux":
        changed["tmux"] = {"pane_id": "%7", "socket": "/private/tmux"}
    else:
        changed["extra"] = {"session_id": "extra"}
    assert not session.same_registration(data, changed)
    assert session._digest(data) != session._digest(changed)


@pytest.mark.parametrize(
    "definitions",
    [
        None,
        [],
        {"unknown": {}},
        {"timers": []},
        {"timers": {"": timer()}},
        {"timers": {"x": timer(pid=123)}},
        {"timers": {"x": timer(every=False)}},
        {"timers": {"x": timer(log_file="/private/absolute")}},
        {"timers": {"x": timer(cron="* * * * *")}},
    ],
)
def test_malformed_configuration_is_named_error_not_offline_authority(current, definitions):
    target, _, _, data = current
    session.atomic_json(target.path, {**data, "triggers": definitions})
    with pytest.raises(GitHarnessError) as error:
        session.read_registration(target)
    assert error.value.code == "invalid_trigger_config"


def test_save_is_idempotent_conflicting_names_or_execution_do_not_mutate(current):
    target, native, _, _ = current
    assert triggers.save(target, "timers", "hourly", timer(), native.owner, 1) is None
    first = target.path.read_bytes()
    assert triggers.save(target, "timers", "hourly", timer(), native.owner, 1) is None
    assert target.path.read_bytes() == first
    for name, definition in [
        ("hourly", timer(every=120)),
        ("alias", timer(log_file="different.log")),
    ]:
        with pytest.raises(GitHarnessError, match="different configuration|another name"):
            triggers.save(target, "timers", name, definition, native.owner, 1)
        assert target.path.read_bytes() == first


def test_dead_or_changed_save_owner_cannot_publish(current, monkeypatch):
    target, native, _, _ = current
    before = target.path.read_bytes()
    monkeypatch.setattr(session, "process_alive", lambda *a: False)
    with pytest.raises(GitHarnessError):
        triggers.save(target, "timers", "hourly", timer(), native.owner, 1)
    assert target.path.read_bytes() == before


def test_remove_absent_definition_does_not_inspect_or_stop_unrelated_transient(
    current, monkeypatch
):
    from git_harness import processes

    target, _, _, _ = current
    monkeypatch.setattr(
        processes, "read_workers", lambda *a: pytest.fail("absent remove inspected workers")
    )
    assert triggers.remove(target, "timers", "absent", 1) is False


def test_remove_unknown_worker_preserves_definition(current, monkeypatch):
    from git_harness import processes

    target, native, _, _ = current
    triggers.save(target, "timers", "hourly", timer(), native.owner, 1)
    before = target.path.read_bytes()
    monkeypatch.setattr(processes, "read_workers", lambda *a: [{"id": None, "status": "unknown"}])
    with pytest.raises(GitHarnessError):
        triggers.remove(target, "timers", "hourly", 1)
    assert target.path.read_bytes() == before


@pytest.mark.parametrize("mutation", [None, "selected", "unrelated", "owner", "deadline"])
def test_remove_stops_only_exact_associated_uuid_before_config_delete(
    current, monkeypatch, fake_clock, mutation
):
    import os
    from dataclasses import asdict

    import psutil

    from git_harness import processes

    target, native, adapter, _ = current
    triggers.save(target, "timers", "hourly", timer(), native.owner, 1)
    identifier = "a" * 32
    report = {
        "id": identifier,
        "pid": os.getpid(),
        "created_at": psutil.Process().create_time(),
        "agent_id": native.owner.agent_id,
        "cwd": str(target.launch_directory),
        "command": ["synthetic"],
        "name": "hourly",
        "status": "running",
    }
    reports = [report]
    monkeypatch.setattr(processes, "read_workers", lambda *a: list(reports))
    monkeypatch.setattr(
        processes,
        "_worker_state",
        lambda *a: {
            "owner": asdict(native.owner),
            "recipient": {"harness": native.harness, "session_id": native.session_id,
                          "endpoints": dict(native.endpoints)},
            "definition": {"name": "hourly", "configuration": timer()},
        },
    )
    calls = []

    def stop(*args, **kwargs):
        assert session.read_registration(target)["triggers"]["timers"]["hourly"] == timer()
        assert (
            kwargs["timer"] == identifier
            and kwargs["agent_id"] == native.owner.agent_id
            and kwargs["_locked"]
        )
        calls.append(kwargs)

        def complete():
            with session.mutation_lock(target, 0):
                pass  # Completion is outside the definition caller's lock too.
            reports.clear()
            if mutation == "owner":
                latest = session.read_registration(target)
                session.atomic_json(target.path, {**latest, "agent_id": "successor-ab12"})
            elif mutation == "deadline":
                fake_clock.advance(2)
            elif mutation is not None:
                with session.mutation_lock(target, 0):
                    latest = session.read_registration(target)
                    latest["triggers"]["timers"][
                        "hourly" if mutation == "selected" else "other"
                    ] = timer(every=61)
                    session.atomic_json(target.path, latest)
            return [identifier]

        return complete

    monkeypatch.setattr(processes, "_prepare_worker_stop", stop)
    if mutation == "deadline":
        from types import SimpleNamespace

        monkeypatch.setattr(runtime, "time", SimpleNamespace(monotonic=fake_clock.monotonic))
    if mutation in {"selected", "owner", "deadline"}:
        with pytest.raises(GitHarnessError):
            triggers.remove(target, "timers", "hourly", 1)
        expected = timer(every=61) if mutation == "selected" else timer()
        assert session.read_registration(target)["triggers"]["timers"]["hourly"] == expected
    else:
        assert triggers.remove(target, "timers", "hourly", 1)
        expected = {"other": timer(every=61)} if mutation == "unrelated" else {}
        assert session.read_registration(target)["triggers"]["timers"] == expected
    assert len(calls) == 1
    if mutation == "owner":
        assert (
            session.registered_owner(target, session.read_registration(target))[0] != native.owner
        )


def test_stop_failure_keeps_definition_and_primary_error(current, monkeypatch):
    import os
    from dataclasses import asdict

    import psutil

    from git_harness import processes

    target, native, _, _ = current
    triggers.save(target, "timers", "hourly", timer(), native.owner, 1)
    before = target.path.read_bytes()
    report = {
        "id": "a" * 32,
        "pid": os.getpid(),
        "created_at": psutil.Process().create_time(),
        "agent_id": native.owner.agent_id,
        "cwd": str(target.launch_directory),
        "command": ["synthetic"],
        "name": "hourly",
        "status": "running",
    }
    monkeypatch.setattr(processes, "read_workers", lambda *a: [report])
    monkeypatch.setattr(
        processes,
        "_worker_state",
        lambda *a: {
            "owner": asdict(native.owner),
            "recipient": {"harness": native.harness, "session_id": native.session_id,
                          "endpoints": dict(native.endpoints)},
            "definition": {"name": "hourly", "configuration": timer()},
        },
    )
    original = GitHarnessError("stop_failed", "controlled stop failure")

    def stop(*a, **kw):
        raise original

    monkeypatch.setattr(processes, "_prepare_worker_stop", stop)
    with pytest.raises(GitHarnessError) as caught:
        triggers.remove(target, "timers", "hourly", 1)
    assert caught.value is original and target.path.read_bytes() == before


def test_saved_mutation_during_read_only_probe_does_not_revoke_availability(current, monkeypatch):
    target, native, adapter, _ = current

    def probe(request):
        triggers.save(target, "timers", "hourly", timer(), native.owner, 1)
        return ProbeResult(True, Activity.IDLE, "observed native")

    monkeypatch.setattr(adapter, "probe", probe)
    assert session.check_registration(target, {"fake": adapter}, 1)["available"] is True


def test_delayed_starter_cannot_revive_removed_definition(current):
    target, native, _, _ = current
    configuration = timer()
    triggers.save(target, "timers", "hourly", configuration, native.owner, 1)
    assert triggers.remove(target, "timers", "hourly", 1)
    with pytest.raises(GitHarnessError, match="changed before startup"):
        triggers.require_definition(
            target, "timers", {"name": "hourly", "configuration": configuration}
        )


def test_parallel_saves_merge_under_target_lock_without_changing_owner(current):
    import threading
    from concurrent.futures import ThreadPoolExecutor

    target, native, _, _ = current
    ready = threading.Barrier(2)

    def save(name, seconds):
        ready.wait()
        return triggers.save(target, "timers", name, timer(every=seconds), native.owner, 2)

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(save, "one", 60), pool.submit(save, "two", 120)]
        assert [f.result() for f in futures] == [None, None]
    data = session.read_registration(target)
    assert set(data["triggers"]["timers"]) == {"one", "two"}
    assert session.registered_owner(target, data) == (native.owner, True)


def test_reused_saved_worker_pid_preserves_record_and_definition(current, monkeypatch):
    import os
    from dataclasses import asdict

    import psutil

    from git_harness import processes

    target, native, _, _ = current
    triggers.save(target, "timers", "hourly", timer(), native.owner, 1)
    before = target.path.read_bytes()
    report = {
        "id": "a" * 32,
        "pid": os.getpid(),
        "created_at": psutil.Process().create_time() + 1,
        "agent_id": native.owner.agent_id,
        "cwd": str(target.launch_directory),
        "command": ["synthetic"],
        "name": "hourly",
        "status": "stale",
    }
    monkeypatch.setattr(processes, "read_workers", lambda *a: [report])
    monkeypatch.setattr(
        processes,
        "_worker_state",
        lambda *a: {
            "owner": asdict(native.owner),
            "recipient": {"harness": native.harness, "session_id": native.session_id,
                          "endpoints": dict(native.endpoints)},
            "definition": {"name": "hourly", "configuration": timer()},
        },
    )
    monkeypatch.setattr(
        processes, "_prepare_worker_stop", lambda *a, **kw: pytest.fail("reused PID signalled")
    )
    with pytest.raises(GitHarnessError, match="PID was reused"):
        triggers.remove(target, "timers", "hourly", 1)
    assert target.path.read_bytes() == before


def test_definitions_survive_ended_owner_harness_switch(workspace, fake_harness, processes):
    import sys

    import psutil

    from git_harness.processes import ProcessIdentity
    from tests.support.fake_harness import FakeHarness

    child = processes.spawn(
        [sys.executable, "-I", "-c", "import signal;print('ready',flush=True);signal.pause()"]
    )
    assert child.stdout.readline() == b"ready\n"
    target = session.Target(workspace.work / "switch.json", workspace.work)
    old = session.NativeSession(
        "fake",
        "A",
        workspace.work,
        owner=session.RuntimeOwner(
            "", ProcessIdentity(child.pid, psutil.Process(child.pid).create_time()), "scope"
        ),
    )
    data = session.register(target, old, fake_harness, 1)
    owner = session.registered_owner(target, data)[0]
    triggers.save(target, "timers", "hourly", timer(), owner, 1, native=replace(old, owner=owner))
    child.terminate()
    child.wait(timeout=2)
    successor = FakeHarness()
    successor.name = "other"
    actual = psutil.Process()
    new = session.NativeSession(
        "other",
        "B",
        workspace.work,
        owner=session.RuntimeOwner("", ProcessIdentity(actual.pid, actual.create_time()), "next"),
    )
    changed = session.register(
        target, new, successor, 1, adapters={"fake": fake_harness, "other": successor}
    )
    assert changed["triggers"] == {"timers": {"hourly": timer()}}
    assert session.registered_owner(target, changed)[0].generation != owner.generation
    assert changed["agent_id"] == data["agent_id"] and changed["fake"]["session_id"] == "A"


def test_existing_endpoint_change_during_read_only_probe_is_still_unknown(current, monkeypatch):
    target, _, adapter, data = current

    def probe(request):
        session.atomic_json(
            target.path, {**data, "fake": {**data["fake"], "socket": "/private/changed"}}
        )
        return ProbeResult(True, Activity.IDLE, "old runtime observation")

    monkeypatch.setattr(adapter, "probe", probe)
    observed = session.check_registration(target, {"fake": adapter}, 1)
    assert observed["available"] is None and observed["status"] == "unknown"


def test_semantically_equivalent_cron_cannot_create_an_alias(current):
    target, native, _, _ = current
    original = timer(cron="* * * * *", every=None)
    triggers.save(target, "timers", "minute", original, native.owner, 1)
    equivalent = timer(cron="*/1 * * * *", every=None)
    assert triggers.save(target, "timers", "minute", equivalent, native.owner, 1) is None
    with pytest.raises(GitHarnessError, match="another name"):
        triggers.save(target, "timers", "alias", equivalent, native.owner, 1)


def test_check_surfaces_malformed_definition_as_named_config_error(current):
    target, _, adapter, data = current
    session.atomic_json(target.path, {**data, "triggers": {"timers": {"bad": timer(pid=1)}}})
    with pytest.raises(GitHarnessError) as error:
        session.check_registration(target, {"fake": adapter}, 1)
    assert error.value.code == "invalid_trigger_config"


def test_malformed_definition_during_probe_is_not_reported_offline(current, monkeypatch):
    target, _, adapter, data = current

    def probe(request):
        session.atomic_json(target.path, {**data, "triggers": {"timers": {"bad": timer(pid=1)}}})
        return ProbeResult(True, Activity.IDLE, "native still available")

    monkeypatch.setattr(adapter, "probe", probe)
    with pytest.raises(GitHarnessError) as error:
        session.check_registration(target, {"fake": adapter}, 1)
    assert error.value.code == "invalid_trigger_config"


@pytest.mark.parametrize(
    "association", ["matching", "foreign-owner", "changed", "malformed", "other-name"]
)
def test_save_verifies_existing_worker_association_before_reusing_execution(
    current, monkeypatch, association
):
    import os
    from dataclasses import asdict

    import psutil

    from git_harness import processes

    target, native, _, _ = current
    definition = {"name": "hourly", "configuration": timer()}
    state = {"owner": asdict(native.owner),
            "recipient": {"harness": native.harness, "session_id": native.session_id,
                          "endpoints": dict(native.endpoints)}, "definition": definition}
    if association == "foreign-owner":
        state["owner"] = asdict(replace(native.owner, agent_id="foreign-ab12"))
    elif association == "changed":
        state["definition"] = {**definition, "configuration": timer(every=120)}
    elif association == "malformed":
        state["definition"] = {"name": "hourly"}
    elif association == "other-name":
        state["definition"] = {**definition, "name": "other"}
    report = {
        "id": "b" * 32,
        "pid": os.getpid(),
        "created_at": psutil.Process().create_time(),
        "agent_id": native.owner.agent_id,
        "cwd": str(target.launch_directory),
        "command": ["synthetic"],
        "name": "hourly",
        "status": "running",
    }
    monkeypatch.setattr(processes, "read_workers", lambda *a: [report])
    monkeypatch.setattr(processes, "_worker_state", lambda *a: state)
    if association in {"foreign-owner", "changed", "malformed"}:
        with pytest.raises(GitHarnessError, match="definition saved; worker startup not confirmed"):
            triggers.save(target, "timers", "hourly", timer(), native.owner, 1)
    else:
        result = triggers.save(target, "timers", "hourly", timer(), native.owner, 1)
        if association == "matching":
            assert result["id"] == report["id"] and result["duplicate"] is True
        else:
            assert result is None  # An unrelated association cannot establish reuse.
    assert session.read_registration(target)["triggers"]["timers"]["hourly"] == timer()
    assert session.registered_owner(target, session.read_registration(target)) == (
        native.owner,
        True,
    )


def stale_saved_worker(current, reason):
    import os
    import uuid
    from dataclasses import asdict

    import psutil

    from git_harness import processes

    target, native, _, _ = current
    record = processes.WorkerRecord(
        uuid.uuid4().hex,
        "timers",
        os.getpid(),
        psutil.Process().create_time(),
        "prior-owner-ab12",
        str(target.launch_directory),
        ("synthetic",),
        "hourly",
    )
    if reason in {"absent", "closed"}:
        record = replace(record, pid=2147483646)
    elif reason == "closed-reused":
        record = replace(record, created_at=record.created_at - 10)
    state = {
        "boot": "os-boot-v1:" + "0" * 64 if reason == "reboot" else session.local_boot(),
        "state": "closed" if reason.startswith("closed") else "running",
        "owner": asdict(replace(native.owner, agent_id="prior-owner-ab12")),
        "definition": {"name": "hourly", "configuration": timer()},
    }
    path = processes._record_path(target, record)
    path.parent.mkdir(exist_ok=True)
    session.atomic_json(path, {**record.public(), "runtime": state})
    assert processes.read_workers(target, "timers")[0]["status"] == (
        "unknown" if reason == "closed-live" else "stale"
    )
    return path


@pytest.mark.parametrize("reason", ["reboot", "closed", "absent"])
def test_remove_positively_absent_prior_owner_saved_record_without_signalling(
    current, monkeypatch, reason
):
    from git_harness import processes

    target, native, _, _ = current
    triggers.save(target, "timers", "hourly", timer(), native.owner, 1)
    path = stale_saved_worker(current, reason)
    if reason == "reboot":
        monkeypatch.setattr(session, "registered_owner", lambda *a: (None, False))
    monkeypatch.setattr(
        processes, "_prepare_worker_stop", lambda *a, **kw: pytest.fail("absent worker signalled")
    )
    assert triggers.remove(target, "timers", "hourly", 1)
    assert not path.exists() and session.read_registration(target)["triggers"]["timers"] == {}


@pytest.mark.parametrize("reason", ["reboot", "closed", "absent"])
def test_save_ignores_stale_prior_owner_for_active_reuse_checks(current, reason):
    target, native, _, _ = current
    triggers.save(target, "timers", "hourly", timer(), native.owner, 1)
    stale_saved_worker(current, reason)
    assert triggers.save(target, "timers", "hourly", timer(), native.owner, 1) is None
    assert session.registered_owner(target, session.read_registration(target)) == (
        native.owner,
        True,
    )


@pytest.mark.parametrize(
    "configuration",
    [
        timer(every=0.000001),
        timer(cron="0 * * * *", every=None, timezone="UTC"),
        timer(unavailable_timeout=None, message="--save\nUnicode Ω", log_file="../log name.txt"),
    ],
)
def test_restoration_serializes_typed_options_through_installed_parser(current, configuration):
    from git_harness.cli import build_parser
    from git_harness.options import trigger_definition

    target, native, _, _ = current
    spec, arguments, log_file = triggers.definition_start(
        target, native, "timers", "--name Ω", configuration
    )
    parsed = build_parser().parse_args(list(spec.command[5:]))
    parsed.launch_directory = native.launch_directory
    assert parsed.save and parsed.name == "--name Ω" and not parsed.background
    assert trigger_definition(parsed, "timers", native.launch_directory) == configuration
    assert arguments == spec.command[1:] and "--worker-bootstrap" not in arguments
    assert log_file == (
        native.launch_directory / configuration["log_file"] if configuration["log_file"] else None
    )


def test_restore_continues_independent_definitions_after_named_failure(current, monkeypatch):
    from types import SimpleNamespace

    from git_harness import processes

    target, native, _, first = current
    publish(target, first, {"timers": {"bad": timer(), "good": timer(every=120)}})
    starts, warnings = [], []

    def start(spec, *args, **kwargs):
        starts.append(spec)
        if spec.name == "bad":
            raise GitHarnessError("worker_start_failed", "controlled error")

    monkeypatch.setattr(processes, "start_background", start)
    triggers.restore(target, native, SimpleNamespace(poll=lambda: None), warning=warnings.append)
    assert [s.name for s in starts] == ["bad", "good"]
    assert all(s.owner == native.owner and s.definition["name"] == s.name for s in starts)
    assert len(warnings) == 1 and "bad" in warnings[0] and "worker_start_failed" in warnings[0]
    assert set(session.read_registration(target)["triggers"]["timers"]) == {"bad", "good"}


@pytest.mark.parametrize("interrupted", [False, True])
def test_restore_does_not_start_more_after_native_exit_or_interrupt(
    current, monkeypatch, interrupted
):
    from types import SimpleNamespace

    from git_harness import processes

    target, native, _, first = current
    publish(target, first, {"timers": {"one": timer(), "two": timer(every=120)}})
    child = SimpleNamespace(returncode=None)
    child.poll = lambda: child.returncode
    starts = []

    def start(spec, *args, **kwargs):
        starts.append(spec.name)
        child.returncode = 0
        if interrupted:
            raise KeyboardInterrupt

    monkeypatch.setattr(processes, "start_background", start)
    triggers.restore(target, native, child, warning=lambda _: pytest.fail("unexpected failure"))
    assert starts == ["one"]


def test_saved_status_distinguishes_missing_running_unknown_and_skips_running_restore(
    current, monkeypatch
):
    import os
    from dataclasses import asdict
    from types import SimpleNamespace

    import psutil

    from git_harness import processes

    target, native, _, first = current
    data = publish(target, first, {"timers": {"hourly": timer()}})
    assert triggers.summaries(target, data, {"timers": []})["timers"][0]["status"] == "not-running"
    report = {
        "id": "a" * 32,
        "pid": os.getpid(),
        "created_at": psutil.Process().create_time(),
        "agent_id": native.owner.agent_id,
        "cwd": str(native.launch_directory),
        "command": ["synthetic"],
        "name": "hourly",
        "status": "running",
    }
    monkeypatch.setattr(
        processes,
        "_worker_state",
        lambda *a: {
            "owner": asdict(native.owner),
            "recipient": {"harness": native.harness, "session_id": native.session_id,
                          "endpoints": dict(native.endpoints)},
            "definition": {"name": "hourly", "configuration": timer()},
        },
    )
    monkeypatch.setattr(processes, "read_workers", lambda *a: [report])
    monkeypatch.setattr(
        processes, "start_background", lambda *a, **kw: pytest.fail("already running")
    )
    value = triggers.summaries(target, data, {"timers": [report]})["timers"][0]
    assert value == {"name": "hourly", "status": "running", "worker_ids": [report["id"]]}
    triggers.restore(
        target,
        native,
        SimpleNamespace(poll=lambda: None),
        warning=lambda _: pytest.fail("running rejected"),
    )
    warnings = []
    monkeypatch.setattr(processes, "read_workers", lambda *a: [{"id": None, "status": "unknown"}])
    triggers.restore(target, native, SimpleNamespace(poll=lambda: None), warning=warnings.append)
    assert len(warnings) == 1 and "uncertain_worker" in warnings[0]
    assert (
        triggers.summaries(target, data, {"timers": [{"status": "unknown"}]})["timers"][0]["status"]
        == "unknown"
    )


@pytest.mark.parametrize(
    "wrong",
    [None, "parent", "child", "boot", "sid", "same-registration", "process", "pending", "dead"],
)
def test_managed_restore_confirmation_requires_fresh_published_original_receipt(
    current, monkeypatch, wrong
):
    from dataclasses import asdict
    from types import SimpleNamespace

    from git_harness import launch, local_state
    from git_harness.processes import ProcessIdentity

    target, native, _, data = current
    identity = native.owner.process
    intent = {"parent": asdict(identity), "child": asdict(identity), "boot": session.local_boot()}
    receipt = {
        "harness": native.harness,
        "session_id": native.session_id,
        "launch_directory": str(native.launch_directory),
        "owner": asdict(native.owner),
            "recipient": {"harness": native.harness, "session_id": native.session_id,
                          "endpoints": dict(native.endpoints)},
        "endpoints": dict(native.endpoints),
    }
    captured = {**intent, "receipt": receipt}
    before = None
    if wrong in {"parent", "child"}:
        captured[wrong] = {**captured[wrong], "pid": 999999}
    elif wrong == "boot":
        captured["boot"] = "os-boot-v1:" + "0" * 64
    elif wrong == "sid":
        receipt["session_id"] = "foreign"
    elif wrong == "same-registration":
        before = data
    elif wrong == "process":
        identity = ProcessIdentity(identity.pid, identity.created_at + 1)
    elif wrong == "pending":
        monkeypatch.setattr(local_state, "pending_generation", lambda *a: native.owner.generation)
    elif wrong == "dead":
        monkeypatch.setattr(launch, "registered_owner", lambda *a: (native.owner, False))
    monkeypatch.setattr(local_state, "launch_record", lambda *a: captured)
    child = SimpleNamespace(returncode=None)
    child.poll = lambda: child.returncode

    def wait(timeout=None):
        child.returncode = 0
        return 0

    child.wait = wait
    result = launch.wait_registration(
        target,
        before,
        SimpleNamespace(harness=native.harness, session_id=None),
        child,
        identity,
        intent,
    )
    assert result == (native if wrong is None else None)
    assert child.returncode == (None if wrong is None else 0)


def test_restore_rechecks_captured_owner_before_each_start(current, monkeypatch):
    from types import SimpleNamespace

    from git_harness import processes

    target, native, _, first = current
    publish(target, first, {"timers": {"one": timer(), "two": timer(every=120)}})
    observed_owner = [native.owner]
    starts = []

    def start(spec, *args, **kwargs):
        starts.append(spec.name)
        observed_owner[0] = replace(native.owner, agent_id="successor-ab12")
        latest = session.read_registration(target)
        session.atomic_json(target.path, {**latest, "agent_id": observed_owner[0].agent_id})

    monkeypatch.setattr(processes, "start_background", start)
    triggers.restore(
        target,
        native,
        SimpleNamespace(poll=lambda: None),
        warning=lambda _: pytest.fail("unexpected diagnostic"),
    )
    assert starts == ["one"]
    assert observed_owner[0].agent_id == "successor-ab12"
    assert set(session.read_registration(target)["triggers"]["timers"]) == {"one", "two"}


@pytest.mark.parametrize("interrupt", [False, True])
def test_managed_confirmation_waits_for_publication_and_survives_terminal_interrupt(
    current, monkeypatch, interrupt
):
    from dataclasses import asdict
    from types import SimpleNamespace

    from git_harness import launch, local_state

    target, native, _, _ = current
    identity = native.owner.process
    intent = {"parent": asdict(identity), "child": asdict(identity), "boot": session.local_boot()}
    captured = {
        **intent,
        "receipt": {
            "harness": native.harness,
            "session_id": native.session_id,
            "launch_directory": str(native.launch_directory),
            "owner": asdict(native.owner),
            "recipient": {"harness": native.harness, "session_id": native.session_id,
                          "endpoints": dict(native.endpoints)},
            "endpoints": dict(native.endpoints),
        },
    }
    calls = []

    def record(*a):
        calls.append("read")
        if len(calls) == 1:
            if interrupt:
                raise KeyboardInterrupt
            return None
        return captured

    waits = []
    monkeypatch.setattr(local_state, "launch_record", record)
    child = SimpleNamespace(poll=lambda: None, wait=lambda timeout: waits.append(timeout))
    assert (
        launch.wait_registration(
            target,
            None,
            SimpleNamespace(harness=native.harness, session_id=None),
            child,
            identity,
            intent,
        )
        == native
    )
    assert calls == ["read", "read", "read"] and waits == ([] if interrupt else [0.05])


def test_check_exposes_saved_status_separately_without_writing_or_changing_availability(
    current, monkeypatch, capsys
):
    import json

    from git_harness.cli import main
    from git_harness.harnesses import HARNESSES

    target, native, adapter, first = current
    publish(target, first, {"timers": {"hourly": timer()}})
    monkeypatch.setitem(HARNESSES, native.harness, adapter)
    before = {
        p: (p.stat().st_mtime_ns, p.read_bytes())
        for p in target.path.parent.rglob("*")
        if p.is_file()
    }
    assert main(["check", "--target", str(target.path), "--json"]) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["available"] is True and report["status"] == "idle"
    assert report["saved_triggers"]["timers"] == [
        {"name": "hourly", "status": "not-running", "worker_ids": []}
    ]
    assert main(["check", "--target", str(target.path)]) == 0
    assert "saved timers: hourly not-running" in capsys.readouterr().out
    after = {
        p: (p.stat().st_mtime_ns, p.read_bytes())
        for p in target.path.parent.rglob("*")
        if p.is_file()
    }
    assert after == before


@pytest.mark.parametrize("reason", ["closed-live", "closed-reused"])
@pytest.mark.parametrize("operation", ["save", "remove"])
def test_closed_saved_record_does_not_prove_old_process_absent(
    current, monkeypatch, reason, operation
):
    from git_harness import processes

    target, native, _, _ = current
    triggers.save(target, "timers", "hourly", timer(), native.owner, 1)
    path = stale_saved_worker(current, reason)
    monkeypatch.setattr(
        processes, "_prepare_worker_stop", lambda *a, **k: pytest.fail("uncertain signal")
    )
    if operation == "save" and reason == "closed-reused":
        assert triggers.save(target, "timers", "hourly", timer(), native.owner, 1) is None
    else:
        with pytest.raises(GitHarnessError):
            if operation == "save":
                triggers.save(target, "timers", "hourly", timer(), native.owner, 1)
            else:
                triggers.remove(target, "timers", "hourly", 1)
    assert path.exists()
    assert session.read_registration(target)["triggers"]["timers"]["hourly"] == timer()


def test_restore_keeps_exact_created_handles_even_when_later_definition_fails(current, monkeypatch):
    from types import SimpleNamespace

    from git_harness import processes

    target, native, _, first = current
    publish(target, first, {"timers": {"one": timer(), "two": timer(every=120)}})
    created, warnings = [], []
    handle = (object(), {"actual": "resource"})
    def start(spec, *args, **kwargs):
        assert kwargs["created"] is created
        if spec.name == "one":
            kwargs["created"].append(handle)
        else:
            raise GitHarnessError("worker_start_failed", "controlled failure")
    monkeypatch.setattr(processes, "start_background", start)
    triggers.restore(target, native, SimpleNamespace(poll=lambda: None),
                     warning=warnings.append, created=created)
    assert created == [handle] and len(warnings) == 1
