"""Fail-closed launch planning and local spawn-proof recovery."""

import os
import stat
from dataclasses import asdict

import psutil
import pytest

import git_harness.launch as launch
from git_harness.errors import GitHarnessError
from git_harness.harnesses.base import Activity, Capability, LaunchPlan, ProbeResult, Unsupported
from git_harness.history import HistoryStore
from git_harness.processes import ProcessIdentity
from git_harness.session import (
    NativeSession,
    RuntimeOwner,
    Target,
    atomic_json,
    local_boot,
    register,
)
from tests.support.history_harness import HistoryHarness

pytestmark = pytest.mark.unit


def test_new_launch_lease_creates_private_target_runtime_without_chmod(workspace):
    from git_harness.runtime import private_runtime

    target = Target(workspace.work / "fresh.json", workspace.work)
    previous = os.umask(0o022)
    try:
        with launch.launch_lease(target):
            assert stat.S_IMODE(target.runtime_directory.stat().st_mode) == 0o700
            private_runtime(target)
        target.runtime_directory.chmod(0o755)
        with launch.launch_lease(target):
            assert stat.S_IMODE(target.runtime_directory.stat().st_mode) == 0o755
            with pytest.raises(GitHarnessError, match="not private"):
                private_runtime(target)
    finally:
        os.umask(previous)


@pytest.fixture
def context(workspace):
    target = Target(workspace.work / "agent.json", workspace.work)
    adapter = HistoryHarness("alpha", workspace.root / "native")
    adapter.create("A")
    # Restored offline source, not a live native init.
    atomic_json(
        target.path,
        {"agent_id": "fixture-source", "harness": "alpha", "alpha": {"session_id": "A"}},
    )
    target.runtime_directory.mkdir(mode=0o700)
    adapter.launch = lambda req: LaunchPlan(
        ("native", "--resume", req.session_id), req.launch_directory, req.environment
    )
    return target, {adapter.name: adapter}


def prepare(context):
    target, adapters = context
    return launch.prepare(
        target, HistoryStore(target), adapters, {}, None, 1, preview=True, warning=lambda _: None
    )


@pytest.mark.parametrize("mode", ["unbound", "local-binding"])
def test_portable_snapshot_guard_preserves_local_bindings_and_imports(context, tmp_path, mode):
    from git_harness.history import NativeCursor, SourceIdentity
    from git_harness.session import portable_predecessor, read_registration

    source_target, adapters = context
    source = HistoryStore(source_target)
    source.enable()
    identity = SourceIdentity("alpha", "A")
    with source.writer() as writer:
        writer.checkpoint(identity, (), NativeCursor("alpha", "A", "synthetic", 0, "a" * 64))
    receiving = Target(tmp_path / "receiving" / "agent.json", tmp_path / "receiving")
    receiving.path.parent.mkdir()
    receiving.path.write_bytes(source_target.path.read_bytes())
    copied = HistoryStore(receiving)
    copied.root.mkdir()
    copied.index_path.write_bytes(source.index_path.read_bytes())
    data = read_registration(receiving)
    assert portable_predecessor(receiving, data)
    if mode != "unbound":
        copied.runtime.mkdir(mode=0o700)
        copied.local_path.write_bytes(source.local_path.read_bytes())
        assert not portable_predecessor(receiving, data)
        before = {p: p.read_bytes() for p in copied.root.rglob("*") if p.is_file()}
        adapters["alpha"].probe = lambda request: ProbeResult(
            None, Activity.UNKNOWN, "local unknown"
        )
        with pytest.raises(GitHarnessError):
            launch.guard(receiving, data, adapters, 1, ("alpha", "A"), store=copied)
        assert before == {p: p.read_bytes() for p in copied.root.rglob("*") if p.is_file()}
        return

    def forbidden(request):
        pytest.fail("portable provenance must not query a source-machine native endpoint")

    adapters["alpha"].probe = forbidden
    launch.guard(receiving, data, adapters, 1, ("alpha", "A"), store=copied)
    assert not receiving.runtime_directory.exists()
    assert not copied.runtime.exists()


def test_shared_planning_passes_selected_file_separately_from_cwd(workspace):
    adapter = HistoryHarness("alpha", workspace.root / "native")
    requests = []

    def planned(request):
        requests.append(request)
        return LaunchPlan(("native",), request.launch_directory, request.environment)

    adapter.launch = planned
    for name in ("one.json", "two.json"):
        target = Target(workspace.work / name, workspace.work)
        launch.prepare(
            target,
            HistoryStore(target),
            {adapter.name: adapter},
            {},
            adapter.name,
            1,
            preview=True,
            warning=lambda _: None,
        )
    assert [request.registration_path for request in requests] == [
        workspace.work / "one.json",
        workspace.work / "two.json",
    ]
    assert all(request.launch_directory == workspace.work for request in requests)


@pytest.mark.parametrize(
    "state,code",
    [
        (ProbeResult(True, Activity.BUSY, "active"), 6),
        (ProbeResult(None, Activity.UNKNOWN, "unknown"), 5),
        (Unsupported(Capability.PROBE, "no proof"), 5),
        (object(), 5),
        (OSError("secret"), 5),
        (ValueError("secret"), 5),
    ],
)
def test_native_duplicate_and_uncertainty_refuse_plan(context, state, code):
    target, adapters = context

    def probe(_):
        if isinstance(state, Exception):
            raise state
        return state

    adapters["alpha"].probe = probe
    with pytest.raises(GitHarnessError) as error:
        prepare(context)
    assert error.value.exit_code == code
    assert "secret" not in str(error.value)


def test_confirmed_local_owner_blocks_even_when_native_probe_claims_offline(context):
    target, adapters = context
    process = psutil.Process()
    owner = RuntimeOwner("", ProcessIdentity(process.pid, process.create_time()), "owned-test")
    register(
        target,
        NativeSession("alpha", "A", target.launch_directory, owner=owner),
        adapters["alpha"],
        1,
    )
    with pytest.raises(GitHarnessError) as error:
        prepare(context)
    assert error.value.exit_code == 6


@pytest.mark.parametrize(
    "mode",
    [
        "empty",
        "argv-list",
        "nul",
        "cwd",
        "env",
        "other",
        "fresh-field",
        "final-field",
        "exit-field",
        "conflicting-exit",
    ],
)
def test_invalid_native_plan_is_rejected_without_launch(context, mode):
    target, adapters = context
    plans = {
        "empty": LaunchPlan((), target.launch_directory, {}),
        "argv-list": LaunchPlan(["native"], target.launch_directory, {}),
        "nul": LaunchPlan(("native", "x\0"), target.launch_directory, {}),
        "cwd": LaunchPlan(("native",), target.launch_directory.parent, {}),
        "env": LaunchPlan(("native",), target.launch_directory, {"key": "\0"}),
        "other": object(),
        "fresh-field": LaunchPlan(("native",), target.launch_directory, {}, fresh_session=1),
        "final-field": LaunchPlan(("native",), target.launch_directory, {}, finalizes_history=1),
        "exit-field": LaunchPlan(("native",), target.launch_directory, {}, prepare_exit=1),
        "conflicting-exit": LaunchPlan(
            ("native",),
            target.launch_directory,
            {},
            finalizes_history=True,
            prepare_exit=lambda _: None,
        ),
    }
    adapters["alpha"].launch = lambda _: plans[mode]
    with pytest.raises(GitHarnessError) as error:
        prepare(context)
    assert error.value.exit_code == 6


def test_adapter_cannot_replace_enabled_history_with_a_fresh_launch(context):
    target, adapters = context
    from git_harness.history import SyncRequest, synchronize

    synchronize(HistoryStore(target), adapters, {}, SyncRequest(1))
    adapters["alpha"].launch = lambda _: LaunchPlan(
        ("native",), target.launch_directory, {}, fresh_session=True
    )
    with pytest.raises(GitHarnessError, match="fresh launch cannot replace shared history"):
        prepare(context)


@pytest.mark.parametrize(
    "result,code",
    [
        (Unsupported(Capability.LAUNCH, "no launch"), 4),
        (OSError("sensitive"), 5),
        (TypeError("sensitive"), 5),
    ],
)
def test_failed_or_unsupported_native_plan_does_not_expose_details(context, result, code):
    def plan(_):
        if isinstance(result, Exception):
            raise result
        return result

    context[1]["alpha"].launch = plan
    with pytest.raises(GitHarnessError) as error:
        prepare(context)
    assert error.value.exit_code == code and "sensitive" not in str(error.value)


def test_registry_and_registration_changes_are_rejected(context):
    target, adapters = context
    with pytest.raises(GitHarnessError):
        launch.guard(target, {}, adapters, 1)
    with pytest.raises(GitHarnessError) as error:
        launch.inactive(NativeSession("other", "A", target.launch_directory), adapters, 1)
    assert error.value.exit_code == 4
    original = adapters["alpha"].launch

    def plan(req):
        data = launch.registration(target)
        data["agent_id"] = "changed"
        atomic_json(target.path, data)
        return original(req)

    adapters["alpha"].launch = plan
    with pytest.raises(GitHarnessError) as error:
        prepare(context)
    assert error.value.exit_code == 6


@pytest.mark.parametrize(
    "change,code",
    [
        ({"version": 2}, 5),
        ({"boot": "old-unknown-proof"}, 5),
        ({"child": None}, 5),
        ({"child": {"pid": 0, "created_at": 1}}, 5),
        ({"child": {"pid": 1}}, 5),
        ({"child": {"pid": True, "created_at": 1}}, 5),
        ({"child": {"pid": 1, "created_at": -1}}, 5),
        ({"child": "bad"}, 5),
    ],
)
def test_unknown_launch_intent_never_retries_spawn(context, change, code):
    target, _ = context
    value = {"version": 1, "boot": local_boot(), "child": None, **change}
    atomic_json(launch.intent_path(target), value)
    before = launch.intent_path(target).read_bytes()
    with pytest.raises(GitHarnessError) as error:
        launch.inspect_intent(target)
    assert error.value.exit_code == code
    assert launch.intent_path(target).read_bytes() == before


def test_live_unknown_dead_and_other_boot_launch_proofs(context, monkeypatch):
    target, _ = context
    process = psutil.Process()
    identity = ProcessIdentity(process.pid, process.create_time())
    value = {"version": 1, "boot": local_boot(), "child": asdict(identity)}
    atomic_json(launch.intent_path(target), value)
    with pytest.raises(GitHarnessError) as error:
        launch.inspect_intent(target)
    assert error.value.exit_code == 6
    monkeypatch.setattr(launch, "process_alive", lambda _: None)
    with pytest.raises(GitHarnessError) as error:
        launch.inspect_intent(target)
    assert error.value.exit_code == 5
    monkeypatch.setattr(launch, "process_alive", lambda _: False)
    before = launch.intent_path(target).read_bytes()
    launch.inspect_intent(target)
    assert launch.intent_path(target).read_bytes() == before
    value["boot"] = "os-boot-v1:" + "0" * 64
    atomic_json(launch.intent_path(target), value)
    launch.inspect_intent(target)


def test_spawn_failure_is_definite_and_clears_intent(context):
    target, adapters = context
    adapters["alpha"].launch = lambda req: LaunchPlan(
        (str(target.launch_directory / "missing-native"),), req.launch_directory, {}
    )
    with pytest.raises(OSError):
        launch.interactive(
            target, HistoryStore(target), adapters, {}, None, 1, warning=lambda _: None
        )
    assert not launch.intent_path(target).exists()


def test_activity_guard_shares_budget_across_recorded_native_checks(context, monkeypatch):
    target, adapters = context
    a = adapters["alpha"]
    b = HistoryHarness("beta", a.root.parent)
    adapters[b.name] = b
    clock, budgets = [0.0], []
    monkeypatch.setattr(launch.time, "monotonic", lambda: clock[0])

    def probe(request):
        budgets.append(request.timeout)
        clock[0] += 0.6
        return ProbeResult(False, Activity.OFFLINE, "offline")

    a.probe = b.probe = probe
    with pytest.raises(GitHarnessError) as error:
        launch.guard(target, launch.registration(target), adapters, 1, ("beta", "B"))
    assert error.value.exit_code == 5 and budgets == [1.0, 0.4]


def test_late_fresh_plan_cannot_replace_source_established_by_sync(context):
    target, adapters = context
    adapter = adapters["alpha"]
    calls = []

    def changing(request):
        calls.append(request.session_id)
        return LaunchPlan(
            ("native",),
            request.launch_directory,
            request.environment,
            fresh_session=len(calls) > 1,
        )

    adapter.launch = changing
    descriptor = target.path.read_bytes()
    with pytest.raises(
        GitHarnessError, match="fresh launch cannot replace shared history"
    ) as error:
        launch.prepare(
            target,
            HistoryStore(target),
            adapters,
            {},
            None,
            1,
            preview=False,
            warning=lambda _: None,
        )
    assert error.value.exit_code == 5 and calls == ["A", "A"]
    snapshot = HistoryStore(target).snapshot()
    assert snapshot.source is not None and snapshot.sessions
    assert target.path.read_bytes() == descriptor


def test_supported_adapter_preflight_reason_is_preserved_through_core(context):
    reason = "Pi explicit installed extension is missing; run config"
    context[1]["alpha"].launch = lambda _: Unsupported(Capability.LAUNCH, reason)
    with pytest.raises(GitHarnessError, match=reason) as error:
        prepare(context)
    assert error.value.exit_code == 4


@pytest.mark.parametrize("native_code", [0, 7])
@pytest.mark.parametrize("restore_failure", [False, True])
def test_parent_cleans_only_its_created_workers_after_child_exit(
    workspace, monkeypatch, native_code, restore_failure,
):
    from contextlib import nullcontext
    from types import SimpleNamespace

    from git_harness import local_state, processes, triggers

    target = Target(workspace.work / "selected.json", workspace.work)
    identity = ProcessIdentity(os.getpid(), psutil.Process().create_time())
    native = NativeSession("fake", "A", workspace.work,
                           owner=RuntimeOwner("logical", identity))
    plan = LaunchPlan(("synthetic",), workspace.work, {}, finalizes_history=True)
    pin = SimpleNamespace(index_sha256=None)
    prepared = launch.PreparedLaunch("fake", "A", plan, history_pin=pin)
    before = {"agent_id": "logical", "harness": "fake", "fake": {"session_id": "A"},
              "triggers": {"timers": {"named": {}}}}
    child = SimpleNamespace(pid=identity.pid, returncode=None)
    calls, warnings = [], []
    child.poll = lambda: child.returncode
    def wait(timeout=None):
        child.returncode = native_code
        calls.append("child-exited")
        return native_code
    child.wait = wait
    monkeypatch.setattr(launch, "local_boot", lambda: "synthetic-existing-bootstrap")
    monkeypatch.setattr(launch.subprocess, "Popen", lambda *a, **kw: child)
    monkeypatch.setattr(launch, "prepare", lambda *a, **kw: (before, prepared))
    monkeypatch.setattr(launch, "guard", lambda *a, **kw: None)
    monkeypatch.setattr(launch, "launch_lease", lambda *a: nullcontext())
    monkeypatch.setattr(launch, "publish_intent", lambda *a: None)
    monkeypatch.setattr(launch, "_remove_launch_intent", lambda *a: True)
    monkeypatch.setattr(local_state, "launch_record", lambda *a: None)
    monkeypatch.setattr(launch, "wait_registration", lambda *a: native)
    captured = (object(), {"full": "captured resource state"})
    created_list = []
    def restore(*args, created, **kwargs):
        assert child.poll() is None
        created_list.append(created)
        created.append(captured)
        calls.append("created-worker")
        if restore_failure:
            raise GitHarnessError("synthetic", "later restoration failed")
    monkeypatch.setattr(triggers, "restore", restore)
    def stop(selected, created, timeout):
        assert selected == target and timeout == 1
        assert child.poll() == native_code
        assert created is created_list[0] and created == [captured]
        calls.append("closed-exact-workers")
    monkeypatch.setattr(processes, "stop_captured_workers", stop)
    monkeypatch.setattr(processes, "stop_workers", lambda *a, **kw: pytest.fail("borrowed workers"))
    store = SimpleNamespace(unchanged=lambda *a: nullcontext())
    assert launch.interactive(
        target, store, {}, {}, "fake", 1, warning=warnings.append,
    ) == native_code
    assert calls == ["created-worker", "child-exited", "closed-exact-workers"]
    assert bool(warnings) == restore_failure
