"""Saved configuration never creates or revokes native runtime authority."""

from dataclasses import replace

import pytest

from git_harness import runtime, session, triggers
from git_harness.delivery import DeliveryStatus, deliver
from git_harness.errors import GitHarnessError
from git_harness.harnesses.base import Activity, ProbeResult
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
def current(workspace, fake_harness):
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
    return target, replace(native, owner=owner), fake_harness, first


def publish(target, original, definitions):
    data = {**original, "triggers": definitions}
    session.atomic_json(target.path, data)
    return session.read_registration(target)


def test_valid_definition_edits_preserve_owner_native_binding_pair_and_worker(current):
    target, native, adapter, first = current
    before = runtime.read_pair(target)
    spec = WorkerSpec(target, "timers", native.owner, {}, ("synthetic",), "saved")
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
    monkeypatch.setattr(session, "registered_owner", lambda *a: (native.owner, False))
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


def test_remove_stops_only_exact_associated_uuid_before_config_delete(current, monkeypatch):
    import os
    from dataclasses import asdict

    import psutil

    from git_harness import processes

    target, native, _, _ = current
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
            "definition": {"name": "hourly", "configuration": timer()},
        },
    )
    calls = []

    def stop(*args, **kwargs):
        assert session.read_registration(target)["triggers"]["timers"]["hourly"] == timer()
        assert (
            kwargs["timer"] == identifier
            and kwargs["expected_owner"] == native.owner
            and kwargs["_locked"]
        )
        calls.append(kwargs)
        reports.clear()

    monkeypatch.setattr(processes, "stop_workers", stop)
    assert triggers.remove(target, "timers", "hourly", 1)
    assert len(calls) == 1 and session.read_registration(target)["triggers"]["timers"] == {}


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
            "definition": {"name": "hourly", "configuration": timer()},
        },
    )
    original = GitHarnessError("stop_failed", "controlled stop failure")

    def stop(*a, **kw):
        raise original

    monkeypatch.setattr(processes, "stop_workers", stop)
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
            "definition": {"name": "hourly", "configuration": timer()},
        },
    )
    monkeypatch.setattr(
        processes, "stop_workers", lambda *a, **kw: pytest.fail("reused PID signalled")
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
    triggers.save(target, "timers", "hourly", timer(), owner, 1)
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
    assert changed["agent_id"] != data["agent_id"] and changed["fake"]["session_id"] == "A"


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
    state = {"owner": asdict(native.owner), "definition": definition}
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
    if reason == "absent":
        record = replace(record, pid=2147483646)
    state = {
        "boot": "os-boot-v1:" + "0" * 64 if reason == "reboot" else session.local_boot(),
        "state": "closed" if reason == "closed" else "running",
        "owner": asdict(replace(native.owner, agent_id="prior-owner-ab12")),
        "definition": {"name": "hourly", "configuration": timer()},
    }
    path = processes._record_path(target, record)
    path.parent.mkdir(exist_ok=True)
    session.atomic_json(path, {**record.public(), "runtime": state})
    assert processes.read_workers(target, "timers")[0]["status"] == "stale"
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
        processes, "stop_workers", lambda *a, **kw: pytest.fail("absent worker signalled")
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
