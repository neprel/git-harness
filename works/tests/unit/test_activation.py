"""Neutral exact-binding state, CAS, crash, snapshot and callback races."""

import io
import json
import sys
import uuid
from dataclasses import asdict, replace
from pathlib import Path

import psutil
import pytest

from git_harness import activation as service
from git_harness import session
from git_harness.activation import (
    ActivationInvocation,
    ActivationKey,
    ActivationState,
    ResponderIdentity,
)
from git_harness.defaults import DEFAULTS
from git_harness.errors import GitHarnessError
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner, Target
from git_harness.validation import duration
from tests.support.activation_harness import ActivationHarness


@pytest.fixture
def activation(workspace, processes):
    child = processes.spawn(
        [sys.executable, "-c", "import time;import threading;threading.Event().wait()"]
    )
    process = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
    target = Target(workspace.work / "agent.json", workspace.work)
    adapter = ActivationHarness()

    def native(token=None, sid="A", process=process):
        key = ActivationKey(
            str(target.path),
            str(target.launch_directory),
            adapter.name,
            sid,
            session.local_boot(),
            service.namespace(),
            process,
            token or uuid.uuid4().hex,
        )
        responder = ResponderIdentity(
            process, key.boot, key.namespace, "independent-test-responder"
        )
        invocation = ActivationInvocation(key, responder, uuid.uuid4().hex)
        adapter.add(invocation)
        return NativeSession(
            adapter.name,
            sid,
            workspace.work,
            owner=RuntimeOwner("", process, "native-placeholder"),
            invocation=invocation,
        )

    return target, adapter, native


@pytest.fixture
def retained_views(activation):
    target, adapter, native = activation
    previous = None
    enrolled = []
    for sid in ("A", "B", "A", "C"):
        if previous is not None:
            adapter.retire(previous.invocation.key)
        previous = native(sid=sid)
        data = register(target, adapter, previous)
        enrolled.append(service.binding(target, data))
    return target, adapter, data, enrolled


def read_former(store, adapter, data, sid):
    from git_harness.history import SourceIdentity, SyncRequest, _Synchronization

    with store.preview() as writer:
        operation = _Synchronization(
            store,
            writer,
            {adapter.name: adapter},
            {},
            SyncRequest(2, dry_run=True),
            data,
            None,
            False,
            None,
        )
        return operation.read(SourceIdentity(adapter.name, sid))


@pytest.mark.parametrize("wrong_result_context", [False, True])
def test_former_history_read_retains_exact_context_and_validates_result(
    retained_views, monkeypatch, wrong_result_context
):
    from git_harness.history import HistoryConflict, HistoryStore

    target, adapter, data, enrolled = retained_views
    alias = Target(target.path, target.launch_directory.parent)
    seen = []
    read = adapter.read_history

    def captured(request):
        seen.append(request.session)
        result = read(request)
        return (
            replace(
                result, session=replace(result.session, launch_directory=alias.launch_directory)
            )
            if wrong_result_context
            else result
        )

    monkeypatch.setattr(adapter, "read_history", captured)
    before = (target.runtime_directory / "owners.json").read_bytes()
    if wrong_result_context:
        with pytest.raises(HistoryConflict, match="another session or launch target"):
            read_former(HistoryStore(alias), adapter, data, "B")
    else:
        result = read_former(HistoryStore(alias), adapter, data, "B")
        assert result.session.enrollment == enrolled[1]
    assert len(seen) == 1 and seen[0].enrollment == enrolled[1]
    assert seen[0].launch_directory == target.launch_directory and seen[0].owner is None
    assert before == (target.runtime_directory / "owners.json").read_bytes()
    assert session.retained_native_sessions(alias, "another", "B") == ()
    assert not (target.path.parent / "history").exists()


def test_equivalent_reentered_views_have_stable_read_locator(retained_views):
    from git_harness.history import HistoryStore

    target, adapter, data, enrolled = retained_views
    first = read_former(HistoryStore(target), adapter, data, "A")
    assert first.session.enrollment in (enrolled[0], enrolled[2])
    path = target.runtime_directory / "owners.json"
    raw = json.loads(path.read_text())
    raw["enrollments"].reverse()
    session.atomic_json(path, raw)
    second = read_former(HistoryStore(target), adapter, data, "A")
    assert second.session == first.session
    unreferenced = read_former(HistoryStore(target), adapter, data, "unreferenced")
    assert unreferenced.session.enrollment is None
    assert unreferenced.session.launch_directory == target.launch_directory


def test_former_read_does_not_equate_distinct_opaque_responders(retained_views, monkeypatch):
    from git_harness.history import HistoryStore

    target, adapter, data, enrolled = retained_views
    path = target.runtime_directory / "owners.json"
    raw = json.loads(path.read_text())
    reference = next(
        value
        for value in raw["enrollments"]
        if value["transaction_id"] == enrolled[2].transaction_id
    )
    reference["responder"]["identity"] = "different-opaque-native-context"
    session.atomic_json(path, raw)
    seen = []
    monkeypatch.setattr(adapter, "read_history", lambda request: seen.append(request))
    with pytest.raises(GitHarnessError) as error:
        read_former(HistoryStore(target), adapter, data, "A")
    assert error.value.code == "uncertain_native_context" and not seen


def test_former_read_does_not_choose_between_distinct_native_processes(
    activation, processes, monkeypatch
):
    from git_harness.history import HistoryStore

    target, adapter, native = activation
    old = native()
    register(target, adapter, old)
    process = psutil.Process(old.owner.process.pid)
    process.terminate()
    process.wait()
    child = processes.spawn(
        [sys.executable, "-c", "import time;import threading;threading.Event().wait()"]
    )
    identity = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
    successor = native(process=identity)
    register(target, adapter, successor)
    adapter.retire(successor.invocation.key)
    data = register(target, adapter, native(sid="C", process=identity))
    seen = []
    monkeypatch.setattr(adapter, "read_history", lambda request: seen.append(request))
    with pytest.raises(GitHarnessError) as error:
        read_former(HistoryStore(target), adapter, data, "A")
    assert error.value.code == "uncertain_native_context" and not seen


@pytest.mark.parametrize("saved_context", [False, True])
def test_selected_missing_proof_is_not_recovered_from_former_read_references(
    retained_views, monkeypatch, saved_context
):
    from git_harness.history import HistoryStore, NativeCursor, SourceIdentity

    target, adapter, data, _ = retained_views
    if saved_context:
        store = HistoryStore(target)
        store.enable()
        source = SourceIdentity(adapter.name, "C")
        with store.writer() as writer:
            writer.checkpoint(
                source,
                (),
                NativeCursor(adapter.name, "C", "1", 0, "a" * 64),
                history_context="opaque-selected",
            )
    path = target.runtime_directory / "owners.json"
    raw = json.loads(path.read_text())
    raw["entries"].pop(session._digest(data))
    session.atomic_json(path, raw)
    before = path.read_bytes()
    seen = []
    monkeypatch.setattr(adapter, "read_history", lambda request: seen.append(request))
    with pytest.raises(GitHarnessError, match="binding is missing"):
        read_former(HistoryStore(target), adapter, data, "C")
    assert not seen and path.read_bytes() == before


@pytest.mark.parametrize("blocked", [True, None])
def test_launch_probes_distinct_reentered_references_before_accepting(
    retained_views, monkeypatch, blocked
):
    from git_harness import launch
    from git_harness.harnesses.base import Activity, ProbeResult

    target, adapter, data, enrolled = retained_views
    seen = []

    def probe(request):
        seen.append(request.session.enrollment)
        available = blocked if request.session.enrollment == enrolled[2] else False
        status = (
            Activity.UNKNOWN
            if available is None
            else (Activity.BUSY if available else Activity.OFFLINE)
        )
        return ProbeResult(available, status, "modeled logical writer")

    monkeypatch.setattr(adapter, "probe", probe)
    monkeypatch.setattr(launch, "registered_owner", lambda *args: (None, False))
    with pytest.raises(GitHarnessError) as error:
        launch.guard(target, data, {adapter.name: adapter}, 2)
    assert error.value.code == ("live_owner" if blocked else "uncertain_owner")
    assert seen == [enrolled[3], enrolled[0], enrolled[1], enrolled[2]]


@pytest.mark.parametrize("elapsed", [0.2, 0.6])
def test_all_retained_writer_checks_share_one_budget_and_keep_legacy_fallback(
    retained_views, monkeypatch, elapsed
):
    from types import SimpleNamespace

    from git_harness import launch
    from git_harness.harnesses.base import Activity, ProbeResult
    from git_harness.history import SourceIdentity

    target, adapter, data, enrolled = retained_views
    alias = Target(target.path, target.launch_directory.parent)
    clock = [0.0]
    seen = []

    def probe(request):
        seen.append((request.session, request.timeout))
        clock[0] += elapsed
        return ProbeResult(False, Activity.OFFLINE, "modeled logical writer")

    monkeypatch.setattr(adapter, "probe", probe)
    monkeypatch.setattr(launch, "registered_owner", lambda *args: (None, False))
    monkeypatch.setattr(launch, "time", SimpleNamespace(monotonic=lambda: clock[0]))
    sources = (SourceIdentity(adapter.name, "unreferenced"),) * 2
    if elapsed == 0.6:
        with pytest.raises(GitHarnessError, match="exceeded its budget"):
            launch.guard(alias, data, {adapter.name: adapter}, 2, sources=sources)
    else:
        launch.guard(alias, data, {adapter.name: adapter}, 2, sources=sources)
        assert [value.enrollment for value, _ in seen] == [
            enrolled[3],
            enrolled[0],
            enrolled[1],
            enrolled[2],
            None,
        ]
        assert all(value.launch_directory == target.launch_directory for value, _ in seen[:-1])
        assert seen[-1][0].launch_directory == alias.launch_directory
    assert [timeout for _, timeout in seen] == pytest.approx(
        [2 - index * elapsed for index in range(len(seen))]
    )


@pytest.mark.parametrize("active", [False, True, None])
def test_launch_checks_saved_checkpoint_context_beside_known_enrollments(
    retained_views, monkeypatch, active
):
    from git_harness import launch
    from git_harness.harnesses.base import Activity, ProbeResult
    from git_harness.history import HistoryStore, NativeCursor, SourceIdentity

    target, adapter, data, enrolled = retained_views
    store = HistoryStore(target)
    store.enable()
    source = SourceIdentity(adapter.name, "C")
    with store.writer() as writer:
        writer.checkpoint(
            source,
            (),
            NativeCursor(adapter.name, "C", "1", 0, "a" * 64),
            history_context="captured-origin",
        )
    seen = []

    def probe(request):
        seen.append(request.session)
        state = active if request.session.history_context is not None else False
        return ProbeResult(
            state,
            Activity.UNKNOWN if state is None else Activity.BUSY if state else Activity.OFFLINE,
            "modeled saved native origin",
        )

    monkeypatch.setattr(adapter, "probe", probe)
    monkeypatch.setattr(launch, "registered_owner", lambda *args: (None, False))
    if active is False:
        launch.guard(target, data, {adapter.name: adapter}, 2, store=store)
    else:
        with pytest.raises(GitHarnessError) as error:
            launch.guard(target, data, {adapter.name: adapter}, 2, store=store)
        assert error.value.exit_code == (5 if active is None else 6)
    assert [native.enrollment for native in seen] == [enrolled[3], *enrolled[:3], None]
    assert seen[-1].history_context == "captured-origin"


def register(target, adapter, native):
    # Normal real-file setup uses the public operation budget. Tests of short
    # deadlines pass their own explicit budgets to the operation under test.
    return session.register(
        target, native, adapter, duration(DEFAULTS.timeout), adapters={adapter.name: adapter}
    )


@pytest.mark.parametrize("handoff", ["valid", "direct", "stale-child"])
def test_portable_descriptor_enrollment_requires_current_owned_spawn(activation, tmp_path, handoff):
    from git_harness.history import HistoryStore, NativeCursor, SourceIdentity

    target, adapter, native = activation
    incoming = native(sid="receiving")
    previous = {
        "agent_id": "remote-owner",
        "harness": adapter.name,
        adapter.name: {"session_id": "remote-source"},
    }
    session.atomic_json(target.path, previous)
    source = HistoryStore(Target(tmp_path / "source/agent.json", tmp_path / "source"))
    source.enable()
    with source.writer() as writer:
        writer.checkpoint(
            SourceIdentity(adapter.name, "remote-source"),
            (),
            NativeCursor(adapter.name, "remote-source", "synthetic", 0, "a" * 64),
        )
    receiving = HistoryStore(target)
    receiving.root.mkdir()
    receiving.index_path.write_bytes(source.index_path.read_bytes())
    target.runtime_directory.mkdir(mode=0o700)
    service.private_runtime(target)
    if handoff != "direct":
        parent = psutil.Process()
        child = asdict(incoming.owner.process)
        if handoff == "stale-child":
            child["created_at"] += 1
        session.atomic_json(
            target.runtime_directory / "launch.json",
            {
                "version": 1,
                "boot": session.local_boot(),
                "previous": session._digest(previous),
                "harness": adapter.name,
                "session_id": incoming.session_id,
                "child": child,
                "parent": asdict(ProcessIdentity(parent.pid, parent.create_time())),
            },
        )

    def forbidden(request):
        pytest.fail("remote provenance must not trigger an old native probe")

    adapter.probe = forbidden
    if handoff == "valid":
        data = register(target, adapter, incoming)
        assert data[adapter.name]["session_id"] == incoming.session_id
        assert (
            service.verify(adapter, service.binding(target, data), service.Budget(1))
            == ActivationState.CURRENT
        )
    else:
        with pytest.raises(GitHarnessError):
            register(target, adapter, incoming)
        assert session.read_registration(target) == previous


def spawn_intent(target, current):
    target.runtime_directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    parent = psutil.Process()
    value = {
        "version": 1,
        "boot": session.local_boot(),
        "previous": None,
        "harness": current.harness,
        "session_id": None,
        "parent": asdict(ProcessIdentity(parent.pid, parent.create_time())),
        "child": asdict(current.owner.process),
    }
    session.atomic_json(target.runtime_directory / "launch.json", value)
    return value


def test_completed_launch_retires_before_immediate_view_replacement(activation):
    target, adapter, native = activation
    first = native()
    spawn_intent(target, first)
    before = register(target, adapter, first)
    # No parent poll occurs between these two native callbacks.
    adapter.retire(first.invocation.key)
    successor = native(sid="B")
    after = register(target, adapter, successor)
    assert not (target.runtime_directory / "launch.json").exists()
    assert after["agent_id"] != before["agent_id"]
    assert service.binding(target, after).owner.key == successor.invocation.key
    assert session.process_alive(first.owner.process) is True


def test_core_owned_child_can_replace_view_before_parent_poll(activation, monkeypatch, workspace):
    from git_harness.harnesses.base import LaunchPlan
    from git_harness.history import HistoryStore
    from git_harness.launch import interactive

    target, adapter, _ = activation
    program = Path(__file__).parents[1] / "support" / "activation_run_program.py"
    environment = {
        **workspace.environment,
        "PYTHONPATH": str(Path(session.__file__).parents[1]),
    }
    monkeypatch.setattr(
        adapter,
        "launch",
        lambda request: LaunchPlan(
            (sys.executable, str(program), str(target.path)),
            request.launch_directory,
            environment,
        ),
    )
    assert (
        interactive(
            target,
            HistoryStore(target),
            {adapter.name: adapter},
            environment,
            adapter.name,
            2,
            warning=lambda _: None,
        )
        == 17
    )
    data = session.read_registration(target)
    assert data[adapter.name]["session_id"] == "B"
    assert not (target.runtime_directory / "launch.json").exists()


@pytest.mark.parametrize(
    "mode",
    [
        "boot",
        "parent",
        "child",
        "unknown-child",
        "harness",
        "sid",
        "previous",
        "extra",
        "unrelated",
    ],
)
def test_registration_keeps_unverified_spawn_intent(activation, processes, mode):
    target, adapter, native = activation
    current = native()
    intent = spawn_intent(target, current)
    if mode in {"parent", "child"}:
        intent[mode]["created_at"] += 1
    elif mode == "unknown-child":
        intent["child"] = None
    elif mode == "sid":
        intent["session_id"] = "unrelated"
    elif mode == "previous":
        intent["previous"] = "unrelated"
    elif mode == "extra":
        intent["unknown"] = True
    elif mode == "unrelated":
        child = processes.spawn(
            [sys.executable, "-c", "import time;import threading;threading.Event().wait()"]
        )
        intent["child"] = asdict(
            ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
        )
    else:
        intent[mode] = "unrelated"
    path = target.runtime_directory / "launch.json"
    session.atomic_json(path, intent)
    before = path.read_bytes()
    data = register(target, adapter, current)
    assert service.binding(target, data).owner.key == current.invocation.key
    assert path.read_bytes() == before


def test_launch_intent_replaced_during_enrollment_is_not_consumed(activation):
    target, adapter, native = activation
    current = native()
    intent = spawn_intent(target, current)
    path = target.runtime_directory / "launch.json"

    def replace_intent(_):
        session.atomic_json(path, {**intent, "session_id": "foreign"})

    adapter.before_enroll = replace_intent
    register(target, adapter, current)
    assert json.loads(path.read_text()) == {**intent, "session_id": "foreign"}


def test_incomplete_enrollment_keeps_exact_spawn_intent(activation):
    target, adapter, native = activation
    current = native()
    spawn_intent(target, current)
    path = target.runtime_directory / "launch.json"
    before = path.read_bytes()
    adapter.bad_ack = True
    with pytest.raises(GitHarnessError):
        register(target, adapter, current)
    assert not target.path.exists() and path.read_bytes() == before


@pytest.mark.parametrize("folder,filename", [(".harness", "agent.json"), ("state", "session")])
def test_existing_registration_aliases_keep_captured_context_and_worker_proof(
    activation, monkeypatch, folder, filename
):
    from git_harness import processes as workers
    from git_harness import worker_gc
    from git_harness.cli import main
    from git_harness.defaults import Environment
    from git_harness.delivery import DeliveryStatus, deliver, message_payload
    from git_harness.harnesses import HARNESSES

    original, adapter, native = activation
    target = Target(original.path.parent / folder / filename, original.launch_directory)
    current = native()
    invocation = replace(
        current.invocation, key=replace(current.invocation.key, target=str(target.path))
    )
    adapter.add(invocation)
    data = register(target, adapter, replace(current, invocation=invocation))
    enrolled = service.binding(target, data)
    environment = Environment.from_environ(
        {"GIT_HARNESS_DIR": folder, "GIT_HARNESS_FILE": filename}
    )
    alias = target.path.parent.parent / "registration-link"
    alias.symlink_to(target.path)
    references = [target.path.parent.parent, target.path.parent, target.path, alias]
    monkeypatch.setitem(HARNESSES, adapter.name, adapter)
    monkeypatch.setenv("GIT_HARNESS_DIR", folder)
    monkeypatch.setenv("GIT_HARNESS_FILE", filename)
    monkeypatch.setattr(sys, "stdin", io.StringIO(""))
    sender = original.path.parent / "sender" / folder / filename
    sender.parent.mkdir(parents=True)
    session.atomic_json(
        sender, {"agent_id": "offline", "harness": "fake", "fake": {"session_id": "offline"}}
    )
    assert (
        main(["message", "--target", str(target.path), "--from", str(sender.parent), "request"])
        == 0
    )
    envelope = json.loads(adapter.sent[-1])
    assert envelope == {"from": str(sender), "message": "request"}
    assert (
        main(
            [
                "message",
                "--target",
                str(target.path.parent),
                "--from",
                str(original.launch_directory),
                "reply",
            ]
        )
        == 0
    )
    reply = json.loads(adapter.sent[-1])
    assert reply["from"] == str(target.path)
    assert main(["message", "--target", reply["from"], "absolute-file reply"]) == 0
    spec = workers.WorkerSpec(
        target,
        "timers",
        service.runtime_owner(enrolled),
        {"every": 60},
        ("git-harness", "timer"),
        enrollment=enrolled,
    )
    before = target.path.read_bytes(), (target.runtime_directory / "owners.json").read_bytes()
    with workers.worker(spec, lambda: None, adapters={adapter.name: adapter}) as (record, _):
        for reference in references:
            found = session.resolve_target(str(reference), original.launch_directory, environment)
            assert service.binding(found, data) == enrolled
            assert session.native_session(found, data).launch_directory == original.launch_directory
            assert (
                session.check_registration(found, {adapter.name: adapter}, 2)["available"] is True
            )
            assert workers.worker_status(found, record) == "running"
            proof = workers._load(workers._proof_path(found, record.identifier))
            assert worker_gc.orphan(found, record, proof) is False
            assert workers.worker_is_current(replace(spec, target=found))
            assert (
                deliver(found, "reply", {adapter.name: adapter}, 2).status
                == DeliveryStatus.ACCEPTED
            )
            assert json.loads(message_payload("reply", found))["from"] == str(target.path)
        assert before == (
            target.path.read_bytes(),
            (target.runtime_directory / "owners.json").read_bytes(),
        )
    explicit = session.resolve_target(str(target.path), original.launch_directory, environment)
    assert (
        explicit.launch_directory == target.path.parent
    )  # Prospective new launch remains distinct.
    entry = session._proofs(target)[session._digest(data)]
    with pytest.raises(GitHarnessError):
        service.entry_enrollment(explicit, data, entry)  # Strict tuple guard remains unchanged.
    adapter.states[enrolled.owner.key] = ActivationState.UNKNOWN
    for reference in references:
        found = session.resolve_target(str(reference), original.launch_directory, environment)
        assert session.check_registration(found, {adapter.name: adapter}, 2)["available"] is None
        assert deliver(found, "reply", {adapter.name: adapter}, 2).status != DeliveryStatus.ACCEPTED
    # Retained identities cannot reconstruct a missing exact descriptor proof, through any alias.
    proof_path = target.runtime_directory / "owners.json"
    proof = json.loads(proof_path.read_text())
    proof["entries"].pop(session._digest(data))
    session.atomic_json(proof_path, proof)
    for reference in references:
        found = session.resolve_target(str(reference), original.launch_directory, environment)
        assert session.check_registration(found, {adapter.name: adapter}, 2)["available"] is None
        with pytest.raises(GitHarnessError, match="binding is missing"):
            service.binding(found, data)


def test_final_enrollment_and_repeated_init_preserve_committed_tuple(activation):
    target, adapter, native = activation
    current = native()
    data = register(target, adapter, current)
    enrolled = service.binding(target, data)
    assert enrolled.owner.agent_id == data["agent_id"]
    assert enrolled.owner.runtime_id != current.owner.runtime_id
    assert enrolled.owner.key == current.invocation.key
    assert not service.intent_path(target).exists()
    assert register(target, adapter, current) == data
    assert len([r for op, r in adapter.requests if op == "enroll"]) == 1
    assert len({r.challenge for _, r in adapter.requests}) == len(adapter.requests)
    assert service.known_enrollments(target) == (enrolled,)
    assert (target.runtime_directory / "owners.json").stat().st_mode & 0o077 == 0


def test_successor_launch_context_is_distinct_from_captured_predecessor(activation):
    target, adapter, native = activation
    current = native()
    first = register(target, adapter, current)
    old = service.binding(target, first)
    successor_target = Target(target.path, target.launch_directory.parent)
    successor = native(sid="B")
    invocation = replace(
        successor.invocation,
        key=replace(
            successor.invocation.key, launch_directory=str(successor_target.launch_directory)
        ),
    )
    adapter.add(invocation)
    successor = replace(
        successor, launch_directory=successor_target.launch_directory, invocation=invocation
    )
    adapter.retire(old.owner.key)
    second = register(successor_target, adapter, successor)
    assert service.binding(target, first) == old
    assert service.binding(target, second).owner.key.launch_directory == str(
        successor_target.launch_directory
    )
    assert session.native_session(target, first).launch_directory == target.launch_directory
    assert (
        session.native_session(target, second).launch_directory == successor_target.launch_directory
    )
    assert not service.intent_path(target).exists()


@pytest.mark.parametrize("wrong_read_context", [False, True])
def test_history_read_checks_captured_request_context_not_file_alias(
    activation, monkeypatch, wrong_read_context
):
    from git_harness.defaults import Environment
    from git_harness.history import (
        EventKind,
        HistoryConflict,
        HistoryStore,
        MessageContent,
        PortableEvent,
        Provenance,
        Role,
        SyncRequest,
        synchronize,
    )

    original, adapter, native = activation
    adapter.events = (
        PortableEvent(
            "source-record",
            Provenance(adapter.name, "A", 0),
            EventKind.MESSAGE,
            MessageContent("captured context"),
            Role.USER,
        ),
    )
    target = Target(original.path.parent / ".harness/agent.json", original.launch_directory)
    current = native()
    invocation = replace(
        current.invocation, key=replace(current.invocation.key, target=str(target.path))
    )
    adapter.add(invocation)
    register(target, adapter, replace(current, invocation=invocation))
    alias = session.resolve_target(
        str(target.path), original.launch_directory, Environment.from_environ({})
    )
    assert alias.launch_directory != target.launch_directory
    read = adapter.read_history
    seen = []

    def history(request):
        seen.append(request.session.launch_directory)
        result = read(request)
        return (
            replace(
                result, session=replace(result.session, launch_directory=alias.launch_directory)
            )
            if wrong_read_context
            else result
        )

    monkeypatch.setattr(adapter, "read_history", history)
    store = HistoryStore(alias)
    if wrong_read_context:
        with pytest.raises(HistoryConflict, match="another session or launch target"):
            synchronize(store, {adapter.name: adapter}, {}, SyncRequest(2))
    else:
        result = synchronize(store, {adapter.name: adapter}, {}, SyncRequest(2))
        assert result.direction == "checkpoint" and store.index_path.exists()
    assert seen == [target.launch_directory]


@pytest.mark.parametrize("state", [ActivationState.CURRENT, ActivationState.UNKNOWN])
def test_same_process_other_activation_requires_positive_old_revocation(activation, state):
    target, adapter, native = activation
    old = native()
    first = register(target, adapter, old)
    new = native(sid="B")
    adapter.states[old.invocation.key] = state
    with pytest.raises(GitHarnessError):
        register(target, adapter, new)
    assert session.read_registration(target) == first
    assert not service.intent_path(target).exists()


def test_revocation_allows_exact_same_process_fresh_label_and_retains_writers(activation):
    target, adapter, native = activation
    old = native()
    first = register(target, adapter, old)
    adapter.retire(old.invocation.key)
    second = register(target, adapter, native(sid="B"))
    assert second["agent_id"] != first["agent_id"]
    assert {e.owner.key.session_id for e in service.known_enrollments(target)} == {"A", "B"}
    assert service.binding(target, first).owner.agent_id == first["agent_id"]
    with pytest.raises(GitHarnessError):
        register(target, adapter, old)


def test_unproved_and_manual_enrollment_refused_before_intent(activation):
    target, adapter, native = activation
    current = native()
    for value in [
        replace(current, invocation=None),
        replace(current, invocation=replace(current.invocation, invocation_id="forged")),
    ]:
        with pytest.raises(GitHarnessError):
            register(target, adapter, value)
        assert not target.path.exists() and not service.intent_path(target).exists()


def test_ambiguous_ack_retains_one_exact_intent_and_retry_reuses_it(activation):
    target, adapter, native = activation
    current = native()
    adapter.bad_ack = True
    with pytest.raises(GitHarnessError):
        register(target, adapter, current)
    pending = service._read_intent(target)
    assert pending is not None and not target.path.exists()
    enrolled = service.enrollment_from_record(pending["enrollment"])
    adapter.bad_ack = False
    data = register(target, adapter, current)
    assert service.binding(target, data) == enrolled
    assert len({request.enrollment for op, request in adapter.requests if op == "enroll"}) == 1


def test_unknown_intent_cannot_be_reassigned_to_new_native_sid(activation):
    target, adapter, native = activation
    current = native()
    adapter.bad_ack = True
    with pytest.raises(GitHarnessError):
        register(target, adapter, current)
    before = service.intent_path(target).read_bytes()
    adapter.bad_ack = False
    with pytest.raises(GitHarnessError):
        register(target, adapter, native(sid="other"))
    assert service.intent_path(target).read_bytes() == before


@pytest.mark.parametrize("boundary", ["intent", "proofs", "descriptor", "committed", "unlink"])
def test_crash_each_durable_boundary_recovers_one_enrollment(activation, monkeypatch, boundary):
    target, adapter, native = activation
    current = native()
    original_write, original_unlink = service._write, Path.unlink
    crashed = False

    def write(path, value):
        nonlocal crashed
        original_write(path, value)
        reached = (
            "proofs"
            if path.name == "owners.json"
            else "descriptor"
            if path == target.path
            else "committed"
            if value.get("phase") == "committed"
            else "intent"
        )
        if reached == boundary and not crashed:
            crashed = True
            raise OSError("simulated process loss after durable boundary")

    def unlink(path, *args, **kwargs):
        nonlocal crashed
        original_unlink(path, *args, **kwargs)
        if path == service.intent_path(target) and boundary == "unlink" and not crashed:
            crashed = True
            raise OSError("simulated loss after intent unlink")

    with monkeypatch.context() as patch:
        patch.setattr(service, "_write", write)
        patch.setattr(Path, "unlink", unlink)
        with pytest.raises(OSError):
            register(target, adapter, current)
    assert crashed
    pending = service._read_intent(target)
    expected = (
        service.enrollment_from_record(pending["enrollment"])
        if pending
        else service.binding(target, session.read_registration(target))
    )
    result = register(target, adapter, current)
    assert service.binding(target, result) == expected
    assert not service.intent_path(target).exists()
    assert {r.enrollment for op, r in adapter.requests if op == "enroll"} == {expected}


def test_lost_commit_reply_recognized_without_current_native_view(activation, monkeypatch):
    target, adapter, native = activation
    current = native()
    original = service._retire_committed
    with monkeypatch.context() as patch:
        patch.setattr(
            service, "_retire_committed", lambda *a: (_ for _ in ()).throw(OSError("lost reply"))
        )
        with pytest.raises(OSError):
            register(target, adapter, current)
    expected = session.read_registration(target)
    adapter.states[current.invocation.key] = ActivationState.UNKNOWN
    assert service.recover(target, {adapter.name: adapter}, 2) == expected
    assert not service.intent_path(target).exists()
    assert len([r for op, r in adapter.requests if op == "enroll"]) == 1
    with pytest.raises(GitHarnessError):
        register(target, adapter, current)
    assert original is not None


def test_recovery_never_bootstraps_ambiguous_or_absent_enrollment(activation, monkeypatch):
    target, adapter, native = activation
    current = native()
    original = service._write

    def persist_then_crash(path, value):
        original(path, value)
        raise OSError("before native enrollment")

    with monkeypatch.context() as patch:
        patch.setattr(service, "_write", persist_then_crash)
        with pytest.raises(OSError):
            register(target, adapter, current)
    before = service.intent_path(target).read_bytes()
    with pytest.raises(GitHarnessError):
        service.recover(target, {adapter.name: adapter}, 2)
    assert service.intent_path(target).read_bytes() == before
    assert not target.path.exists()
    assert not [r for op, r in adapter.requests if op == "enroll"]
    assert register(target, adapter, current)["agent_id"]


def test_replayed_challenge_cannot_authorize_next_verification(activation):
    target, adapter, native = activation
    current = native()
    register(target, adapter, current)
    adapter.replay = True
    with pytest.raises(GitHarnessError):
        register(target, adapter, current)


@pytest.mark.parametrize("mutation", ["descriptor", "predecessor_proof", "staged_proof"])
def test_intent_cas_rejects_foreign_pair_without_repair(activation, mutation):
    target, adapter, native = activation
    old = native()
    first = register(target, adapter, old)
    adapter.retire(old.invocation.key)
    current = native(sid="B")

    def corrupt(request):
        if mutation == "descriptor":
            session.atomic_json(target.path, {**first, "agent_id": "foreign"})
        else:
            raw = json.loads((target.runtime_directory / "owners.json").read_text())
            digest = session._digest(first)
            if mutation == "predecessor_proof":
                raw["entries"][digest]["owner"]["runtime_id"] = "foreign"
            else:
                pending = service._read_intent(target)
                raw["entries"][pending["descriptor_digest"]] = {"foreign": "proof"}
            session.atomic_json(target.runtime_directory / "owners.json", raw)
        adapter.before_enroll = None

    adapter.before_enroll = corrupt
    with pytest.raises(GitHarnessError):
        register(target, adapter, current)
    assert service.intent_path(target).exists()
    frozen = (
        target.path.read_bytes(),
        (target.runtime_directory / "owners.json").read_bytes(),
        service.intent_path(target).read_bytes(),
    )
    with pytest.raises(GitHarnessError):
        register(target, adapter, current)
    assert frozen == (
        target.path.read_bytes(),
        (target.runtime_directory / "owners.json").read_bytes(),
        service.intent_path(target).read_bytes(),
    )


def test_staging_unrelated_owner_entry_does_not_break_exact_entry_cas(activation):
    target, adapter, native = activation
    old = native()
    register(target, adapter, old)
    adapter.retire(old.invocation.key)

    def add_unrelated(request):
        raw = json.loads((target.runtime_directory / "owners.json").read_text())
        raw["entries"]["a" * 64] = {"unrelated": "staged"}
        session.atomic_json(target.runtime_directory / "owners.json", raw)
        adapter.before_enroll = None

    adapter.before_enroll = add_unrelated
    new = register(target, adapter, native(sid="B"))
    assert service.binding(target, new).owner.key.session_id == "B"
    assert session._proofs(target)["a" * 64] == {"unrelated": "staged"}


def test_transition_after_proof_staging_prevents_descriptor_publication(activation):
    target, adapter, native = activation
    current = native()
    verifications = 0

    def retire_at_final(request):
        nonlocal verifications
        verifications += 1
        if verifications == 2:
            adapter.retire(current.invocation.key)

    adapter.before_verify = retire_at_final
    with pytest.raises(GitHarnessError):
        register(target, adapter, current)
    assert not target.path.exists()
    pending = service._read_intent(target)
    assert pending["descriptor_digest"] in session._proofs(target)
    adapter.before_verify = None
    service.recover(target, {adapter.name: adapter}, 2)
    assert not service.intent_path(target).exists()
    assert pending["descriptor_digest"] not in session._proofs(target)
    assert service.known_enrollments(target)[0].owner.key == current.invocation.key
    with pytest.raises(GitHarnessError):
        register(target, adapter, current)


def test_exact_dead_uncommitted_native_can_abort_without_native_response(activation, processes):
    target, adapter, native = activation
    current = native()
    adapter.bad_ack = True
    with pytest.raises(GitHarnessError):
        register(target, adapter, current)
    process = psutil.Process(current.owner.process.pid)
    process.terminate()
    process.wait()
    assert service.recover(target, {adapter.name: adapter}, 2) is None
    assert not target.path.exists() and not service.intent_path(target).exists()
    assert service.known_enrollments(target)[0].owner.key == current.invocation.key


@pytest.mark.parametrize("status", ["running", "unknown"])
def test_revoked_predecessor_with_live_or_uncertain_triggers_blocks_init(
    activation, monkeypatch, status
):
    from git_harness import processes

    target, adapter, native = activation
    old = native()
    first = register(target, adapter, old)
    adapter.retire(old.invocation.key)
    monkeypatch.setattr(processes, "read_workers", lambda *a: [{"status": status}])
    with pytest.raises(GitHarnessError):
        register(target, adapter, native(sid="B"))
    assert session.read_registration(target) == first and not service.intent_path(target).exists()


def test_distinct_live_process_not_authorized_by_old_revocation(activation, processes):
    target, adapter, native = activation
    old = native()
    first = register(target, adapter, old)
    adapter.retire(old.invocation.key)
    child = processes.spawn(
        [sys.executable, "-c", "import time;import threading;threading.Event().wait()"]
    )
    identity = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
    with pytest.raises(GitHarnessError):
        register(target, adapter, native(sid="B", process=identity))
    assert session.read_registration(target) == first


def test_native_transition_after_observation_is_not_continuing_availability(
    activation, monkeypatch
):
    target, adapter, native = activation
    current = native()
    write = service._write

    def publish_then_retire(path, value):
        if path == target.path:
            adapter.retire(current.invocation.key)
        write(path, value)

    monkeypatch.setattr(service, "_write", publish_then_retire)
    data = register(target, adapter, current)
    assert session.read_registration(target) == data
    report = session.check_registration(target, {adapter.name: adapter}, 1)
    assert report["available"] is False and report["status"] == "offline"


def test_check_is_read_only_and_unknown_does_not_repair_pending_intent(activation):
    target, adapter, native = activation
    old = native()
    first = register(target, adapter, old)
    adapter.retire(old.invocation.key)
    adapter.before_enroll = lambda request: setattr(adapter, "bad_ack", True)
    with pytest.raises(GitHarnessError):
        register(target, adapter, native(sid="B"))
    assert service.intent_path(target).exists()
    before = {p: p.read_bytes() for p in target.path.parent.rglob("*") if p.is_file()}
    report = session.check_registration(target, {adapter.name: adapter}, 1)
    assert report["agent_id"] == first["agent_id"] and report["available"] is None
    after = {p: p.read_bytes() for p in target.path.parent.rglob("*") if p.is_file()}
    assert before == after


def test_check_discards_native_result_when_matching_owner_entry_changes_twice(activation):
    target, adapter, native = activation
    current = native()
    data = register(target, adapter, current)
    calls = 0

    def change_proof(request):
        nonlocal calls
        calls += 1
        raw = json.loads((target.runtime_directory / "owners.json").read_text())
        proof = raw["entries"][session._digest(data)]
        proof["owner"]["runtime_id"] = f"changed-{calls}"
        proof["activation"]["enrollment"]["owner"]["runtime_id"] = f"changed-{calls}"
        session.atomic_json(target.runtime_directory / "owners.json", raw)

    adapter.before_verify = change_proof
    report = session.check_registration(target, {adapter.name: adapter}, 1)
    assert report["agent_id"] == data["agent_id"] and report["available"] is None
    assert report["status"] == "unknown" and calls == 2


def test_no_valid_snapshot_has_distinct_uncertain_error(activation, monkeypatch):
    target, adapter, native = activation
    register(target, adapter, native())
    monkeypatch.setattr(
        session, "read_registration", lambda *a: (_ for _ in ()).throw(FileNotFoundError())
    )
    with pytest.raises(GitHarnessError) as error:
        session.check_registration(target, {adapter.name: adapter}, 1)
    assert error.value.code == "uncertain_snapshot" and error.value.exit_code == 5


def test_stale_callback_cannot_stop_or_borrow_new_same_sid_owner(activation, monkeypatch):
    from git_harness import processes

    target, adapter, native = activation
    old = native()
    first = register(target, adapter, old)
    frozen = service.binding(target, first)
    adapter.retire(old.invocation.key)
    new = register(target, adapter, native())
    latest = service.binding(target, new)
    monkeypatch.setattr(
        processes, "read_workers", lambda *a: pytest.fail("stale callback enumerated workers")
    )
    for owner in [service.runtime_owner(frozen), service.runtime_owner(latest)]:
        with pytest.raises(GitHarnessError):
            processes.stop_workers(
                target,
                1,
                expected_owner=owner,
                expected_enrollment=frozen,
                adapters={adapter.name: adapter},
            )
    # A callback without an immutable binding cannot substitute today's RuntimeOwner either.
    with pytest.raises(GitHarnessError):
        processes.stop_workers(
            target,
            1,
            expected_owner=service.runtime_owner(latest),
            adapters={adapter.name: adapter},
        )
    assert session.read_registration(target) == new


@pytest.mark.parametrize("local_proof", ["valid", "malformed"])
def test_manual_stop_verified_worker_survives_unknown_native_endpoint(
    activation, processes, monkeypatch, local_proof
):
    from dataclasses import asdict

    from git_harness import processes as workers

    target, adapter, native = activation
    current = native()
    data = register(target, adapter, current)
    enrollment = service.binding(target, data)
    child = processes.spawn(
        [
            sys.executable,
            "-c",
            "import time;print('ready',flush=True);import threading;threading.Event().wait()",
        ]
    )
    # Capture the actual worker after any framework launcher exec has finished.
    assert child.stdout.readline().strip() == b"ready"
    live = psutil.Process(child.pid)
    record = workers.WorkerRecord(
        uuid.uuid4().hex,
        "timers",
        child.pid,
        live.create_time(),
        data["agent_id"],
        str(target.launch_directory),
        ("git-harness", "timer"),
    )
    proof = {
        "argv": live.cmdline(),
        "owner": asdict(service.runtime_owner(enrollment)),
        "enrollment": asdict(enrollment),
    }
    removed = []
    monkeypatch.setattr(
        workers,
        "read_workers",
        lambda t, k: (
            [{"id": record.identifier, "status": "running", **record.public()}]
            if k == "timers"
            else []
        ),
    )
    monkeypatch.setattr(workers, "worker_status", lambda *a: "running")
    monkeypatch.setattr(workers, "_load", lambda *a: proof)
    monkeypatch.setattr(workers, "_remove", lambda t, r: removed.append(r.identifier))
    adapter.states[current.invocation.key] = ActivationState.UNKNOWN
    if local_proof == "malformed":
        (target.runtime_directory / "owners.json").write_bytes(b"{")
    with pytest.raises(GitHarnessError):
        workers.stop_workers(
            target, 1, expected_enrollment=enrollment, adapters={adapter.name: adapter}
        )
    assert child.poll() is None and not removed
    native_checks = len(adapter.requests)
    assert workers.stop_workers(
        target, 2, timer=record.identifier, adapters={adapter.name: adapter}
    ) == [record.identifier]
    assert len(adapter.requests) == native_checks and removed == [record.identifier]
    assert session.process_alive(current.owner.process) is True


def test_trigger_initialization_transition_cannot_publish_worker(activation):
    from git_harness.processes import WorkerSpec, worker

    target, adapter, native = activation
    current = native()
    data = register(target, adapter, current)
    spec = WorkerSpec(
        target,
        "timers",
        service.runtime_owner(service.binding(target, data)),
        {"every": 60},
        ("git-harness", "timer", "--every", "1m"),
        enrollment=service.binding(target, data),
    )
    with (
        pytest.raises(GitHarnessError),
        worker(
            spec, lambda: adapter.retire(current.invocation.key), adapters={adapter.name: adapter}
        ),
    ):
        pytest.fail("revoked initialization entered run phase")
    assert not list(target.path.parent.glob("timers/*.pid"))
    assert not list((target.runtime_directory / "workers").glob("*.json"))


def test_native_transition_after_worker_observation_still_blocks_owner_replacement(activation):
    from git_harness.processes import WorkerSpec, read_workers, worker

    target, adapter, native = activation
    old = native()
    first = register(target, adapter, old)
    spec = WorkerSpec(
        target,
        "timers",
        service.runtime_owner(service.binding(target, first)),
        {"every": 60},
        ("git-harness", "timer", "--every", "1m"),
        enrollment=service.binding(target, first),
    )
    with worker(spec, lambda: None, adapters={adapter.name: adapter}) as (record, duplicate):
        assert not duplicate and read_workers(target, "timers")[0]["status"] == "running"
        adapter.retire(old.invocation.key)
        candidate = native(sid="B")
        with pytest.raises(GitHarnessError):
            register(target, adapter, candidate)
        assert session.read_registration(target) == first
    assert register(target, adapter, candidate)["agent_id"] != first["agent_id"]


def test_check_uses_one_total_budget_not_one_per_attempt(activation, fake_clock, monkeypatch):
    target, adapter, native = activation
    data = register(target, adapter, native())
    monkeypatch.setattr(service.time, "monotonic", fake_clock.monotonic)
    adapter.before_verify = lambda request: fake_clock.advance(2)
    before = len(adapter.requests)
    result = session.check_registration(target, {adapter.name: adapter}, 1)
    assert result["agent_id"] == data["agent_id"] and result["available"] is None
    assert len(adapter.requests) == before + 1


def test_check_without_complete_snapshot_writes_only_uncertain_error(
    activation, monkeypatch, capsys
):
    from git_harness.cli import main
    from git_harness.harnesses import HARNESSES

    target, adapter, native = activation
    register(target, adapter, native())
    monkeypatch.setitem(HARNESSES, adapter.name, adapter)
    monkeypatch.setattr(
        session, "read_registration", lambda *a: (_ for _ in ()).throw(FileNotFoundError())
    )
    assert main(["check", "--target", str(target.path), "--json"]) == 5
    captured = capsys.readouterr()
    assert captured.out == "" and captured.err.startswith("uncertain_snapshot:")


@pytest.mark.parametrize("quiet", [False, True])
def test_enrollment_helper_reply_contains_exact_committed_transaction(
    activation, monkeypatch, capsys, quiet
):
    import io

    from git_harness.cli import main
    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.base import DiscoverResult

    target, adapter, native = activation
    current = native()
    monkeypatch.setitem(HARNESSES, adapter.name, adapter)
    monkeypatch.setattr(
        adapter, "discover", lambda request: DiscoverResult(current, ("verified origin",))
    )
    monkeypatch.setattr(sys, "stdin", io.StringIO("{}"))
    assert (
        main(
            [
                "init",
                "--target",
                str(target.path),
                "--harness",
                adapter.name,
                "--hook",
                adapter.name,
                "--no-tmux",
                *(["--quiet"] if quiet else []),
            ]
        )
        == 0
    )
    result = json.loads(capsys.readouterr().out)
    committed = service.binding(target, result["descriptor"])
    assert service.enrollment_from_record(result["enrollment"]) == committed
    assert result["invocation_id"] == current.invocation.invocation_id


@pytest.mark.parametrize("corrupt", [b"{", b'{"version":2}', b'{"version":1,"version":1}', b"[]"])
def test_malformed_intent_is_retained_without_repair(activation, corrupt):
    target, adapter, native = activation
    current = native()
    adapter.bad_ack = True
    with pytest.raises(GitHarnessError):
        register(target, adapter, current)
    service.intent_path(target).write_bytes(corrupt)
    adapter.bad_ack = False
    with pytest.raises(GitHarnessError):
        register(target, adapter, current)
    assert service.intent_path(target).read_bytes() == corrupt and not target.path.exists()


@pytest.mark.parametrize(
    "change",
    [
        "foreign-target",
        "foreign-launch",
        "foreign-boot",
        "foreign-namespace",
        "wrong-process",
        "wrong-responder",
    ],
)
def test_invocation_fields_are_bound_before_authorization_or_enrollment(activation, change):
    target, adapter, native = activation
    current = native()
    invocation = current.invocation
    if change == "wrong-responder":
        responder = replace(invocation.responder, namespace="foreign")
        invocation = replace(invocation, responder=responder)
    else:
        values = {
            "foreign-target": {"target": str(target.path.parent / "other.json")},
            "foreign-launch": {"launch_directory": str(target.launch_directory.parent)},
            "foreign-boot": {"boot": "os-boot-v1:" + "a" * 64},
            "foreign-namespace": {"namespace": "foreign"},
            "wrong-process": {"process": ProcessIdentity(current.owner.process.pid, 0)},
        }
        invocation = replace(invocation, key=replace(invocation.key, **values[change]))
    with pytest.raises(GitHarnessError):
        register(target, adapter, replace(current, invocation=invocation))
    assert not adapter.enrollments and not service.intent_path(target).exists()


def test_native_authorizer_failure_and_foreign_challenge_do_not_create_intent(activation):
    from git_harness.activation import InvocationResult

    target, adapter, native = activation
    current = native()
    adapter.authorize_activation = lambda request: InvocationResult(
        request.invocation, "replayed", True
    )
    with pytest.raises(GitHarnessError):
        register(target, adapter, current)
    assert not service.intent_path(target).exists()
    adapter.authorize_activation = lambda request: (_ for _ in ()).throw(OSError())
    with pytest.raises(GitHarnessError):
        register(target, adapter, current)
    assert not adapter.enrollments


def test_capacity_exhaustion_refuses_before_native_enrollment(activation, monkeypatch):
    target, adapter, native = activation
    old = native()
    first = register(target, adapter, old)
    adapter.retire(old.invocation.key)
    calls = len([r for op, r in adapter.requests if op == "enroll"])
    monkeypatch.setattr(
        service, "MAX_FILE", (target.runtime_directory / "owners.json").stat().st_size + 100
    )
    with pytest.raises(GitHarnessError):
        register(target, adapter, native(sid="B"))
    assert session.read_registration(target) == first
    assert len([r for op, r in adapter.requests if op == "enroll"]) == calls
    assert not service.intent_path(target).exists()


def test_reused_activation_token_cannot_enroll_under_another_sid(activation):
    target, adapter, native = activation
    old = native()
    first = register(target, adapter, old)
    adapter.retire(old.invocation.key)
    with pytest.raises(GitHarnessError):
        register(target, adapter, native(token=old.invocation.key.token, sid="B"))
    assert session.read_registration(target) == first


@pytest.mark.parametrize("mutation", ["malformed", "public", "version", "mismatched-proof"])
def test_uncertain_owner_proof_returns_captured_descriptor_without_native_result(
    activation, mutation
):
    target, adapter, native = activation
    data = register(target, adapter, native())
    path = target.runtime_directory / "owners.json"
    if mutation == "malformed":
        path.write_bytes(b"{")
    elif mutation == "public":
        path.chmod(0o644)
    else:
        raw = json.loads(path.read_text())
        if mutation == "version":
            raw["version"] = 2
        else:
            raw["entries"][session._digest(data)]["activation"]["enrollment"]["owner"][
                "agent_id"
            ] = "foreign"
        session.atomic_json(path, raw)
    before = len(adapter.requests)
    report = session.check_registration(target, {adapter.name: adapter}, 1)
    assert report["agent_id"] == data["agent_id"] and report["available"] is None
    assert report["status"] == "unknown" and len(adapter.requests) == before


def test_stable_malformed_descriptor_keeps_existing_validation_error(activation):
    target, adapter, native = activation
    register(target, adapter, native())
    target.path.write_bytes(b"{")
    with pytest.raises(GitHarnessError) as error:
        session.check_registration(target, {adapter.name: adapter}, 1)
    assert error.value.code == "invalid_registration" and error.value.exit_code == 2


@pytest.mark.parametrize("phase", ["aborted", "proof-removal", "retired-unlink"])
def test_terminal_abort_crash_recovery_preserves_predecessor_and_retired_identity(
    activation, monkeypatch, phase
):
    target, adapter, native = activation
    old = native()
    first = register(target, adapter, old)
    adapter.retire(old.invocation.key)
    new = native(sid="B")
    adapter.before_enroll = lambda request: setattr(adapter, "bad_ack", True)
    with pytest.raises(GitHarnessError):
        register(target, adapter, new)
    pending = service._read_intent(target)
    assert pending is not None
    adapter.before_enroll = None
    adapter.bad_ack = False
    adapter.retire(new.invocation.key)
    write, unlink = service._write, Path.unlink

    def fail_write(path, value):
        write(path, value)
        if (phase == "aborted" and value.get("phase") == "aborted") or (
            phase == "proof-removal" and path.name == "owners.json"
        ):
            raise OSError("interrupted terminal abort")

    def fail_unlink(path, *args, **kwargs):
        unlink(path, *args, **kwargs)
        if phase == "retired-unlink" and path == service.intent_path(target):
            raise OSError("interrupted abort retirement")

    with monkeypatch.context() as patch:
        patch.setattr(service, "_write", fail_write)
        patch.setattr(Path, "unlink", fail_unlink)
        with pytest.raises(OSError):
            service.recover(target, {adapter.name: adapter}, 2)
    assert session.read_registration(target) == first
    service.recover(target, {adapter.name: adapter}, 2)
    assert not service.intent_path(target).exists()
    assert pending["descriptor_digest"] not in session._proofs(target)
    assert any(e.owner.key == new.invocation.key for e in service.known_enrollments(target))
    with pytest.raises(GitHarnessError):
        register(target, adapter, new)


def test_launch_guard_does_not_treat_old_view_revocation_as_writer_inactivity(activation):
    from git_harness.harnesses.base import Activity, ProbeResult
    from git_harness.launch import guard

    target, adapter, native = activation
    old = native()
    register(target, adapter, old)
    adapter.retire(old.invocation.key)
    new = register(target, adapter, native(sid="B"))
    # Retain both native backends even after their frontend OS process becomes unavailable.
    original_owner = session.registered_owner
    seen = []
    from unittest.mock import patch

    def backend_probe(request):
        seen.append(request.session.session_id)
        return ProbeResult(
            request.session.session_id == "A",
            Activity.BUSY if request.session.session_id == "A" else Activity.OFFLINE,
            "logical backend",
        )

    adapter.probe = backend_probe
    with (
        patch("git_harness.launch.registered_owner", lambda *a: (None, False)),
        pytest.raises(GitHarnessError) as error,
    ):
        guard(target, new, {adapter.name: adapter}, 2)
    assert error.value.code == "live_owner" and seen == ["B", "A"]
    assert original_owner(target, new)[1] is True


def test_check_retries_one_changed_pair_and_reports_only_new_binding(activation):
    from git_harness.harnesses.base import Activity, ProbeResult

    target, adapter, native = activation
    old = native()
    first = register(target, adapter, old)
    new = native(sid="B")
    published = []

    def switch(request):
        adapter.before_verify = None
        adapter.retire(old.invocation.key)
        published.append(register(target, adapter, new))

    adapter.before_verify = switch
    seen = []

    def activity(request):
        seen.append(request.session.enrollment)
        return ProbeResult(True, Activity.BUSY, "current exact binding")

    adapter.probe = activity
    report = session.check_registration(target, {adapter.name: adapter}, 2)
    assert published and report["agent_id"] == published[0]["agent_id"] != first["agent_id"]
    assert (
        report["session_id"] == "B" and report["status"] == "busy" and report["available"] is True
    )
    assert seen == [service.binding(target, published[0])]


@pytest.mark.parametrize("state", [ActivationState.CURRENT, ActivationState.REVOKED])
def test_matching_captured_callback_may_stop_only_its_verified_worker(
    activation, processes, monkeypatch, state
):
    from dataclasses import asdict

    from git_harness import processes as workers

    target, adapter, native = activation
    current = native()
    data = register(target, adapter, current)
    enrolled = service.binding(target, data)
    child = processes.spawn(
        [
            sys.executable,
            "-c",
            "import time;print('ready',flush=True);import threading;threading.Event().wait()",
        ]
    )
    # A framework launcher can still exec Python.app after Popen returns.
    assert child.stdout.readline().strip() == b"ready"
    live = psutil.Process(child.pid)
    stable_argv = live.cmdline()
    owned = workers.WorkerRecord(
        uuid.uuid4().hex,
        "timers",
        child.pid,
        live.create_time(),
        data["agent_id"],
        str(target.launch_directory),
        ("git-harness", "timer"),
    )
    foreign = replace(owned, identifier=uuid.uuid4().hex, agent_id="different-owner")
    reports = [{"id": r.identifier, "status": "running", **r.public()} for r in [foreign, owned]]
    removed = []
    monkeypatch.setattr(workers, "read_workers", lambda t, k: reports if k == "timers" else [])
    monkeypatch.setattr(workers, "worker_status", lambda *a: "running")
    monkeypatch.setattr(
        workers,
        "_load",
        lambda path: {
            "argv": stable_argv,
            "owner": asdict(service.runtime_owner(enrolled)),
            "enrollment": asdict(enrolled),
        },
    )
    monkeypatch.setattr(workers, "_remove", lambda t, r: removed.append(r.identifier))
    adapter.states[current.invocation.key] = state
    assert workers.stop_workers(
        target, 2, expected_enrollment=enrolled, adapters={adapter.name: adapter}
    ) == [owned.identifier]
    assert removed == [owned.identifier] and session.process_alive(current.owner.process) is True


def test_user_stop_does_not_retire_unknown_activation_or_release_pending_intent(activation):
    from git_harness.processes import stop_workers

    target, adapter, native = activation
    old = native()
    first = register(target, adapter, old)
    adapter.retire(old.invocation.key)
    candidate = native(sid="B")
    adapter.before_enroll = lambda request: setattr(adapter, "bad_ack", True)
    with pytest.raises(GitHarnessError):
        register(target, adapter, candidate)
    adapter.before_enroll = None
    adapter.bad_ack = False
    adapter.states[candidate.invocation.key] = ActivationState.UNKNOWN
    before = service.intent_path(target).read_bytes()
    assert stop_workers(target, 1, adapters={adapter.name: adapter}) == []
    with pytest.raises(GitHarnessError):
        service.recover(target, {adapter.name: adapter}, 1)
    assert (
        service.intent_path(target).read_bytes() == before
        and session.read_registration(target) == first
    )


def test_enrollment_ack_must_match_complete_owner_responder_transaction(activation):
    target, adapter, native = activation
    current = native()
    original = adapter.enroll_activation

    def forged(request):
        result = original(request)
        wrong = replace(
            request.enrollment, responder=replace(request.enrollment.responder, identity="forged")
        )
        return replace(result, enrollment=wrong)

    adapter.enroll_activation = forged
    with pytest.raises(GitHarnessError):
        register(target, adapter, current)
    assert not target.path.exists() and service.intent_path(target).exists()


def test_symlink_intent_and_nonprivate_file_never_authorize_repair(activation):
    target, adapter, native = activation
    current = native()
    adapter.bad_ack = True
    with pytest.raises(GitHarnessError):
        register(target, adapter, current)
    path = service.intent_path(target)
    raw = path.read_bytes()
    path.chmod(0o644)
    adapter.bad_ack = False
    with pytest.raises(GitHarnessError):
        register(target, adapter, current)
    assert path.read_bytes() == raw
    saved = path.with_name("foreign-intent.json")
    path.rename(saved)
    path.symlink_to(saved)
    with pytest.raises(GitHarnessError):
        register(target, adapter, current)
    assert path.is_symlink() and saved.read_bytes() == raw and not target.path.exists()


def test_pending_endpoint_change_cannot_retarget_existing_transaction(activation):
    target, adapter, native = activation
    current = native()
    adapter.bad_ack = True
    with pytest.raises(GitHarnessError):
        register(target, adapter, current)
    raw = service.intent_path(target).read_bytes()
    adapter.bad_ack = False
    with pytest.raises(GitHarnessError):
        register(target, adapter, replace(current, endpoints={"socket": "/foreign"}))
    assert service.intent_path(target).read_bytes() == raw and not target.path.exists()


def test_optional_capability_does_not_override_legacy_live_owner_guard(activation, fake_harness):
    target, adapter, native = activation
    old = native()
    legacy = replace(old, invocation=None)
    first = session.register(target, legacy, fake_harness, 1)
    with pytest.raises(GitHarnessError):
        register(target, adapter, native(sid="B"))
    assert session.read_registration(target) == first


def test_only_native_opencode_wiring_opts_into_enrollment_on_linux():
    from git_harness.harnesses import HARNESSES

    assert {name for name, adapter in HARNESSES.items() if service.supported(adapter)} == (
        {"opencode"} if sys.platform in {"linux", "darwin"} else set()
    )


def test_positive_retired_abort_needs_no_guess_about_predecessor_current_state(activation):
    target, adapter, native = activation
    old = native()
    first = register(target, adapter, old)
    adapter.retire(old.invocation.key)
    new = native(sid="B")
    adapter.before_enroll = lambda request: setattr(adapter, "bad_ack", True)
    with pytest.raises(GitHarnessError):
        register(target, adapter, new)
    assert service.intent_path(target).exists()
    adapter.before_enroll = None
    adapter.bad_ack = False
    adapter.states[old.invocation.key] = ActivationState.UNKNOWN
    adapter.retire(new.invocation.key)
    service.recover(target, {adapter.name: adapter}, 1)
    assert session.read_registration(target) == first and not service.intent_path(target).exists()


def test_uncommitted_enrollment_blocks_native_launch_even_without_descriptor(activation):
    from git_harness.history import HistoryStore
    from git_harness.launch import prepare

    target, adapter, native = activation
    current = native()
    adapter.bad_ack = True
    with pytest.raises(GitHarnessError):
        register(target, adapter, current)
    assert not target.path.exists() and service.intent_path(target).exists()
    adapter.bad_ack = False
    with pytest.raises(GitHarnessError) as error:
        prepare(
            target,
            HistoryStore(target),
            {adapter.name: adapter},
            {},
            adapter.name,
            1,
            preview=True,
            warning=lambda m: None,
        )
    assert error.value.code == "uncertain_owner"
    assert not target.path.exists() and service.intent_path(target).exists()


def test_hook_history_guard_requires_frozen_binding_and_fresh_native_verification(activation):
    from git_harness.history import (
        HistoryConflict,
        HistoryStore,
        SourceIdentity,
        SyncRequest,
        _sync_guard,
    )

    target, adapter, native = activation
    current = native()
    data = register(target, adapter, current)
    enrolled = service.binding(target, data)
    request = SyncRequest(
        1,
        expected_owner=service.runtime_owner(enrolled),
        expected_source=SourceIdentity("fake", "A"),
        require_owner=True,
    )
    with pytest.raises(HistoryConflict):
        _sync_guard(HistoryStore(target), data, request, {"fake": adapter})
    request = replace(request, expected_enrollment=enrolled)
    _sync_guard(HistoryStore(target), data, request, {"fake": adapter})
    adapter.states[current.invocation.key] = ActivationState.UNKNOWN
    with pytest.raises(HistoryConflict):
        _sync_guard(HistoryStore(target), data, request, {"fake": adapter})


def test_native_callback_cannot_replace_pending_intent_during_enrollment(activation):
    target, adapter, native = activation
    current = native()
    foreign = []

    def swap_intent(request):
        raw = service._read_intent(target)
        raw["invocation"]["invocation_id"] = "foreign-invocation"
        session.atomic_json(service.intent_path(target), raw)
        foreign.append(service.intent_path(target).read_bytes())

    adapter.before_enroll = swap_intent
    with pytest.raises(GitHarnessError):
        register(target, adapter, current)
    assert not target.path.exists()
    assert service.intent_path(target).read_bytes() == foreign[0]
    assert not (target.runtime_directory / "owners.json").exists()


@pytest.mark.parametrize("kind", ["public-directory", "symlink-directory"])
def test_unsafe_existing_runtime_is_refused_without_chmod_or_write(activation, kind):
    target, adapter, native = activation
    current = native()
    path = target.runtime_directory
    if kind == "public-directory":
        path.mkdir(mode=0o755)
        with pytest.raises(GitHarnessError):
            register(target, adapter, current)
        assert path.stat().st_mode & 0o777 == 0o755
        assert not list(path.iterdir())
    else:
        actual = path.with_name("foreign-runtime")
        actual.mkdir(mode=0o700)
        path.symlink_to(actual)
        with pytest.raises(GitHarnessError):
            register(target, adapter, current)
        assert path.is_symlink() and not list(actual.iterdir())
    assert not target.path.exists() and not adapter.enrollments


def test_overdeep_private_intent_is_unknown_and_retained(activation):
    target, adapter, native = activation
    current = native()
    adapter.bad_ack = True
    with pytest.raises(GitHarnessError):
        register(target, adapter, current)
    raw = b'{"deep":' + b"[" * 2000 + b"0" + b"]" * 2000 + b"}"
    service.intent_path(target).write_bytes(raw)
    adapter.bad_ack = False
    with pytest.raises(GitHarnessError):
        register(target, adapter, current)
    assert service.intent_path(target).read_bytes() == raw and not target.path.exists()


def test_trigger_and_delivery_retain_full_enrollment_not_only_os_owner(activation):
    from dataclasses import asdict

    from git_harness.delivery import DeliveryStatus, deliver
    from git_harness.processes import WorkerSession, WorkerSpec, worker_is_current

    target, adapter, native = activation
    data = register(target, adapter, native())
    enrolled = service.binding(target, data)
    spec = WorkerSpec(
        target,
        "timers",
        service.runtime_owner(enrolled),
        {"every": 60},
        ("git-harness", "timer"),
        enrollment=enrolled,
    )
    assert worker_is_current(spec)
    assert (
        deliver(target, "hello", {"fake": adapter}, 1, expected_owner=spec.owner).status
        == DeliveryStatus.UNCERTAIN
    )
    assert not adapter.sent
    raw = json.loads((target.runtime_directory / "owners.json").read_text())
    altered = replace(enrolled, responder=replace(enrolled.responder, identity="foreign"))
    raw["entries"][session._digest(data)]["activation"]["enrollment"] = asdict(altered)
    session.atomic_json(target.runtime_directory / "owners.json", raw)
    assert not worker_is_current(spec)
    with pytest.raises(GitHarnessError):
        WorkerSession(spec, {"fake": adapter}, 1, 600).send("unchanged")
    assert (
        deliver(
            target,
            "unchanged",
            {"fake": adapter},
            1,
            expected_owner=spec.owner,
            expected_enrollment=enrolled,
        ).status
        == DeliveryStatus.UNCERTAIN
    )
    assert not adapter.sent


def test_new_responder_identity_cannot_bypass_same_process_reload_exclusion(activation):
    target, adapter, native = activation
    old = native()
    first = register(target, adapter, old)
    adapter.retire(old.invocation.key)
    new = native(sid="B")
    changed = replace(
        new.invocation, responder=replace(new.invocation.responder, identity="new-responder-state")
    )
    adapter.invocations.add(changed)
    with pytest.raises(GitHarnessError):
        register(target, adapter, replace(new, invocation=changed))
    assert session.read_registration(target) == first and not service.intent_path(target).exists()


def test_helper_reply_does_not_reread_a_later_owner_entry(activation, monkeypatch, capsys):
    import io
    from dataclasses import asdict

    from git_harness.cli import main
    from git_harness.commands import init
    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.base import DiscoverResult

    target, adapter, native = activation
    current = native()
    frozen = []
    original = init.register

    def late_change(*args, **kwargs):
        receipt = original(*args, **kwargs)
        frozen.append(receipt.enrollment)
        raw = json.loads((target.runtime_directory / "owners.json").read_text())
        entry = raw["entries"][session._digest(receipt.descriptor)]
        changed = replace(
            receipt.enrollment, responder=replace(receipt.enrollment.responder, identity="later")
        )
        entry["activation"]["enrollment"] = asdict(changed)
        session.atomic_json(target.runtime_directory / "owners.json", raw)
        return receipt

    monkeypatch.setattr(init, "register", late_change)
    monkeypatch.setitem(HARNESSES, adapter.name, adapter)
    monkeypatch.setattr(
        adapter, "discover", lambda request: DiscoverResult(current, ("verified origin",))
    )
    monkeypatch.setattr(sys, "stdin", io.StringIO("{}"))
    assert main(["init", "--target", str(target.path), "--hook", adapter.name, "--no-tmux"]) == 0
    result = json.loads(capsys.readouterr().out)
    assert service.enrollment_from_record(result["enrollment"]) == frozen[0]
    assert service.binding(target, result["descriptor"]) != frozen[0]


def test_legacy_successor_cannot_overflow_retained_activation_proofs(
    activation, processes, fake_harness, monkeypatch
):
    target, adapter, native = activation
    old = native()
    first = register(target, adapter, old)
    path = target.runtime_directory / "owners.json"
    before = path.read_bytes()
    dead = psutil.Process(old.owner.process.pid)
    dead.terminate()
    dead.wait()
    child = processes.spawn(
        [sys.executable, "-c", "import time;import threading;threading.Event().wait()"]
    )
    process = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
    legacy = NativeSession(
        "fake", "B", target.launch_directory, owner=RuntimeOwner("", process, "legacy-runtime")
    )
    monkeypatch.setattr(service, "MAX_FILE", len(before) + 10)
    with pytest.raises(GitHarnessError):
        session.register(target, legacy, fake_harness, 1)
    assert session.read_registration(target) == first and path.read_bytes() == before


@pytest.mark.parametrize("after_wait", ["stale", "unknown"])
def test_callback_rechecks_worker_after_native_verification_wait(
    activation, processes, monkeypatch, after_wait
):
    from dataclasses import asdict

    from git_harness import processes as workers

    target, adapter, native = activation
    current = native()
    data = register(target, adapter, current)
    enrolled = service.binding(target, data)
    child = processes.spawn(
        [
            sys.executable,
            "-c",
            "import time;print('ready',flush=True);import threading;threading.Event().wait()",
        ]
    )
    assert child.stdout.readline().strip() == b"ready"
    live = psutil.Process(child.pid)
    record = workers.WorkerRecord(
        uuid.uuid4().hex,
        "timers",
        child.pid,
        live.create_time(),
        data["agent_id"],
        str(target.launch_directory),
        ("git-harness", "timer"),
    )
    proof = {
        "argv": live.cmdline(),
        "owner": asdict(service.runtime_owner(enrolled)),
        "enrollment": asdict(enrolled),
    }
    stage = {"status": "running", "verifications": 0}
    removed = []

    def transition(request):
        stage["verifications"] += 1
        if stage["verifications"] == 2:
            stage["status"] = after_wait

    adapter.before_verify = transition
    monkeypatch.setattr(
        workers,
        "read_workers",
        lambda t, k: (
            [{"id": record.identifier, "status": "running", **record.public()}]
            if k == "timers"
            else []
        ),
    )
    monkeypatch.setattr(workers, "worker_status", lambda *a: stage["status"])
    monkeypatch.setattr(workers, "_load", lambda path: proof)
    monkeypatch.setattr(workers, "_remove", lambda t, r: removed.append(r.identifier))
    if after_wait == "stale":
        assert workers.stop_workers(
            target, 2, expected_enrollment=enrolled, adapters={"fake": adapter}
        ) == [record.identifier]
        assert removed == [record.identifier]
    else:
        with pytest.raises(GitHarnessError):
            workers.stop_workers(
                target, 2, expected_enrollment=enrolled, adapters={"fake": adapter}
            )
        assert not removed
    assert child.poll() is None and stage["verifications"] == 2


@pytest.mark.parametrize("old_state", [ActivationState.CURRENT, ActivationState.UNKNOWN])
@pytest.mark.parametrize(
    "loss", ["entry", "owner-file", "empty-map", "activation-field", "legacy-shape"]
)
def test_activation_state_loss_cannot_fall_back_to_logical_offline(
    activation, monkeypatch, old_state, loss
):
    from git_harness.harnesses.base import Activity, ProbeResult

    target, adapter, native = activation
    old = native()
    first = register(target, adapter, old)
    adapter.states[old.invocation.key] = old_state
    calls = []
    adapter.probe = lambda request: (
        calls.append(request) or ProbeResult(False, Activity.OFFLINE, "logical offline only")
    )
    candidate = native(sid="B")
    with pytest.raises(GitHarnessError):
        register(target, adapter, candidate)
    path = target.runtime_directory / "owners.json"
    raw = json.loads(path.read_text())
    if loss == "entry":
        raw["entries"].pop(session._digest(first))
        session.atomic_json(path, raw)
    elif loss == "owner-file":
        path.unlink()
    elif loss == "empty-map":
        session.atomic_json(path, {})
    elif loss == "activation-field":
        raw["entries"][session._digest(first)].pop("activation")
        session.atomic_json(path, raw)
    else:
        session.atomic_json(
            path,
            {
                session._digest(first): {
                    key: value
                    for key, value in raw["entries"][session._digest(first)].items()
                    if key != "activation"
                }
            },
        )
    before = {p: p.read_bytes() for p in target.runtime_directory.iterdir() if p.is_file()}
    descriptor = target.path.read_bytes()
    enrolls = [r for op, r in adapter.requests if op == "enroll"]
    monkeypatch.setattr(
        session, "_new_id", lambda previous: pytest.fail("lost proof minted a new label")
    )
    with pytest.raises(GitHarnessError):
        register(target, adapter, candidate)
    assert target.path.read_bytes() == descriptor
    assert before == {p: p.read_bytes() for p in target.runtime_directory.iterdir() if p.is_file()}
    assert [r for op, r in adapter.requests if op == "enroll"] == enrolls
    assert not service.intent_path(target).exists() and not calls
    assert session.process_alive(old.owner.process) is True


def test_recorded_activation_loss_blocks_legacy_adapter_downgrade(activation, fake_harness):
    from git_harness.harnesses.base import Activity, ProbeResult

    target, adapter, native = activation
    old = native()
    first = register(target, adapter, old)
    adapter.states[old.invocation.key] = ActivationState.UNKNOWN
    path = target.runtime_directory / "owners.json"
    raw = json.loads(path.read_text())
    raw["entries"].pop(session._digest(first))
    session.atomic_json(path, raw)
    fake_harness.probe = lambda request: ProbeResult(
        False, Activity.OFFLINE, "not activation revocation"
    )
    before = path.read_bytes()
    new = replace(native(sid="B"), invocation=None)
    with pytest.raises(GitHarnessError):
        session.register(target, new, fake_harness, 1)
    assert session.read_registration(target) == first and path.read_bytes() == before
    assert not service.intent_path(target).exists()


def test_valid_dead_legacy_predecessor_can_adopt_optional_enrollment(
    activation, processes, fake_harness
):
    target, adapter, native = activation
    old = native()
    legacy = replace(old, invocation=None)
    first = session.register(target, legacy, fake_harness, 1)
    process = psutil.Process(old.owner.process.pid)
    process.terminate()
    process.wait()
    child = processes.spawn(
        [sys.executable, "-c", "import time;import threading;threading.Event().wait()"]
    )
    candidate = native(
        sid="B", process=ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
    )
    result = register(target, adapter, candidate)
    assert result["agent_id"] != first["agent_id"] and result["fake"]["session_id"] == "B"
    assert service.binding(target, result).owner.key == candidate.invocation.key


def test_unproved_legacy_predecessor_blocks_opt_in_even_when_logically_offline(
    activation, processes, fake_harness, monkeypatch
):
    from git_harness.harnesses.base import Activity, ProbeResult

    target, adapter, native = activation
    old = native()
    first = session.register(target, replace(old, invocation=None), fake_harness, 1)
    child = processes.spawn(
        [sys.executable, "-c", "import time;import threading;threading.Event().wait()"]
    )
    candidate = native(
        sid="B", process=ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
    )
    actual_alive = session.process_alive
    monkeypatch.setattr(
        session,
        "process_alive",
        lambda identity: None if identity == old.owner.process else actual_alive(identity),
    )
    adapter.probe = lambda request: ProbeResult(False, Activity.OFFLINE, "logical offline")
    before = (target.runtime_directory / "owners.json").read_bytes()
    with pytest.raises(GitHarnessError):
        register(target, adapter, candidate)
    assert session.read_registration(target) == first
    assert (target.runtime_directory / "owners.json").read_bytes() == before
    assert not service.intent_path(target).exists()


def test_legacy_adapter_without_activation_history_retains_offline_restore(
    activation, fake_harness
):
    from git_harness.harnesses.base import Activity, ProbeResult

    target, adapter, native = activation
    old = replace(native(), invocation=None)
    first = session.register(target, old, fake_harness, 1)
    (target.runtime_directory / "owners.json").unlink()
    fake_harness.probe = lambda request: ProbeResult(
        False, Activity.OFFLINE, "verified legacy offline"
    )
    result = session.register(target, replace(old, session_id="B"), fake_harness, 1)
    assert result["agent_id"] != first["agent_id"] and result["fake"]["session_id"] == "B"
    assert service.binding(target, result) is None


@pytest.mark.parametrize("loss", ["entry", "owner-file"])
def test_pending_intent_cannot_repair_missing_current_owner_entry(activation, loss):
    target, adapter, native = activation
    old = native()
    first = register(target, adapter, old)
    adapter.retire(old.invocation.key)
    candidate = native(sid="B")
    adapter.before_enroll = lambda request: setattr(adapter, "bad_ack", True)
    with pytest.raises(GitHarnessError):
        register(target, adapter, candidate)
    adapter.before_enroll = None
    adapter.bad_ack = False
    frozen = service.intent_path(target).read_bytes()
    adapter.states[old.invocation.key] = ActivationState.UNKNOWN
    path = target.runtime_directory / "owners.json"
    if loss == "entry":
        raw = json.loads(path.read_text())
        raw["entries"].pop(session._digest(first))
        session.atomic_json(path, raw)
    else:
        path.unlink()
    before = path.read_bytes() if path.exists() else None
    for action in [
        lambda: register(target, adapter, candidate),
        lambda: service.recover(target, {"fake": adapter}, 1),
    ]:
        with pytest.raises(GitHarnessError):
            action()
        assert service.intent_path(target).read_bytes() == frozen
        assert (path.read_bytes() if path.exists() else None) == before
        assert session.read_registration(target) == first


def test_durable_uncommitted_intent_can_restage_only_its_exact_successor_proof(
    activation, monkeypatch
):
    target, adapter, native = activation
    old = native()
    first = register(target, adapter, old)
    adapter.retire(old.invocation.key)
    candidate = native(sid="B")
    write = service._write

    def before_descriptor(path, value):
        if path == target.path:
            raise OSError("interrupted before publication")
        write(path, value)

    with monkeypatch.context() as patch:
        patch.setattr(service, "_write", before_descriptor)
        with pytest.raises(OSError):
            register(target, adapter, candidate)
    pending = service._read_intent(target)
    path = target.runtime_directory / "owners.json"
    raw = json.loads(path.read_text())
    raw["entries"].pop(pending["descriptor_digest"])
    session.atomic_json(path, raw)
    assert session.read_registration(target) == first
    # The authoritative predecessor entry remains, and exact successor content
    # comes from the durable intent, never from interpreting the identity ledger.
    result = service.recover(target, {"fake": adapter}, 2)
    assert result == pending["descriptor"]
    assert service.binding(target, result) == service.enrollment_from_record(pending["enrollment"])
    assert not service.intent_path(target).exists()


def test_new_labels_do_not_alias_retained_activation_labels_across_legacy_handoff(
    activation, processes, fake_harness, monkeypatch
):
    target, adapter, native = activation
    old = native()
    first = register(target, adapter, old)
    adapter.retire(old.invocation.key)
    second = register(target, adapter, native(sid="B"))
    process = psutil.Process(old.owner.process.pid)
    process.terminate()
    process.wait()
    legacy_child = processes.spawn(
        [sys.executable, "-c", "import time;import threading;threading.Event().wait()"]
    )
    legacy_process = ProcessIdentity(
        legacy_child.pid, psutil.Process(legacy_child.pid).create_time()
    )
    legacy = NativeSession(
        "fake",
        "C",
        target.launch_directory,
        owner=RuntimeOwner("", legacy_process, "legacy-runtime"),
    )
    labels = iter([first["agent_id"], second["agent_id"], "clear-otter-c333"])
    monkeypatch.setattr(session.namer, "generate", lambda **kwargs: next(labels))
    third = session.register(target, legacy, fake_harness, 1)
    assert third["agent_id"] == "clear-otter-c333" and service.binding(target, third) is None
    assert session.register(target, legacy, fake_harness, 1) == third
    process = psutil.Process(legacy_child.pid)
    process.terminate()
    process.wait()
    next_child = processes.spawn(
        [sys.executable, "-c", "import time;import threading;threading.Event().wait()"]
    )
    candidate = native(
        sid="D",
        process=ProcessIdentity(next_child.pid, psutil.Process(next_child.pid).create_time()),
    )
    labels = iter([first["agent_id"], third["agent_id"], "fresh-otter-d444"])
    fourth = register(target, adapter, candidate)
    assert fourth["agent_id"] == "fresh-otter-d444"
    assert service.binding(target, fourth).owner.key == candidate.invocation.key


@pytest.mark.parametrize("loss", ["entry", "owner-file", "empty-map"])
def test_launch_does_not_substitute_logical_offline_for_lost_activation_binding(activation, loss):
    from git_harness.harnesses.base import Activity, ProbeResult
    from git_harness.history import HistoryStore
    from git_harness.launch import prepare

    target, adapter, native = activation
    old = native()
    first = register(target, adapter, old)
    adapter.states[old.invocation.key] = ActivationState.UNKNOWN
    path = target.runtime_directory / "owners.json"
    if loss == "entry":
        raw = json.loads(path.read_text())
        raw["entries"].pop(session._digest(first))
        session.atomic_json(path, raw)
    elif loss == "owner-file":
        path.unlink()
    else:
        session.atomic_json(path, {})
    probes = []
    adapter.probe = lambda request: (
        probes.append(request) or ProbeResult(False, Activity.OFFLINE, "logical offline")
    )
    adapter.launch = lambda request: pytest.fail("unverified activation planned a native launch")
    before = {p: p.read_bytes() for p in target.runtime_directory.iterdir() if p.is_file()}
    with pytest.raises(GitHarnessError):
        prepare(
            target,
            HistoryStore(target),
            {"fake": adapter},
            {},
            "fake",
            1,
            preview=True,
            warning=lambda m: None,
        )
    assert not probes and session.read_registration(target) == first
    assert before == {p: p.read_bytes() for p in target.runtime_directory.iterdir() if p.is_file()}


def test_declared_optional_predecessor_cannot_downgrade_after_complete_metadata_loss(
    activation, fake_harness
):
    from git_harness.harnesses.base import Activity, ProbeResult

    target, adapter, native = activation
    old = native()
    first = register(target, adapter, old)
    (target.runtime_directory / "owners.json").unlink()
    fake_harness.probe = lambda request: ProbeResult(False, Activity.OFFLINE, "logical offline")
    candidate = replace(native(sid="B"), invocation=None)
    with pytest.raises(GitHarnessError):
        session.register(target, candidate, fake_harness, 1, adapters={"fake": adapter})
    assert session.read_registration(target) == first
    assert (
        not (target.runtime_directory / "owners.json").exists()
        and not service.intent_path(target).exists()
    )


@pytest.mark.parametrize("loss", ["legacy-shape", "owner-file", "empty-map"])
def test_missing_required_binding_blocks_workers_and_delivery(activation, loss):
    from git_harness.delivery import DeliveryStatus, deliver
    from git_harness.processes import WorkerSpec, read_workers, worker

    target, adapter, native = activation
    current = native()
    data = register(target, adapter, current)
    adapter.states[current.invocation.key] = ActivationState.UNKNOWN
    path = target.runtime_directory / "owners.json"
    raw = json.loads(path.read_text())
    owner, alive = session.registered_owner(target, data)
    assert alive is True
    if loss == "legacy-shape":
        entry = raw["entries"][session._digest(data)]
        session.atomic_json(
            path, {session._digest(data): {k: v for k, v in entry.items() if k != "activation"}}
        )
    elif loss == "owner-file":
        path.unlink()
    else:
        session.atomic_json(path, {})
    before = target.path.read_bytes(), path.read_bytes() if path.exists() else None
    assert session.check_registration(target, {"fake": adapter}, 1)["available"] is None
    requests = len(adapter.requests)
    spec = WorkerSpec(
        target,
        "timers",
        owner,
        {"every": 60},
        ("git-harness", "timer", "--every", "1m"),
    )
    initialized = []
    with (
        pytest.raises(GitHarnessError),
        worker(spec, lambda: initialized.append(True), adapters={"fake": adapter}),
    ):
        pytest.fail("missing activation binding published a worker")
    assert not initialized and not read_workers(target, "timers")
    assert (
        deliver(target, "state-loss-test", {"fake": adapter}, 1).status == DeliveryStatus.UNCERTAIN
    )
    assert not adapter.sent and len(adapter.requests) == requests
    assert before == (target.path.read_bytes(), path.read_bytes() if path.exists() else None)
