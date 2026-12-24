"""CHANGE-008 exact committed proof locators, without native clients or inference."""

import sys
from dataclasses import asdict, replace
from types import SimpleNamespace

import psutil
import pytest

from git_harness import history, launch, local_state, session
from git_harness.errors import GitHarnessError
from git_harness.harnesses.base import Activity, Capabilities, ProbeResult
from git_harness.history import HistoryConflict, SourceIdentity
from git_harness.processes import ProcessIdentity, stop_workers
from git_harness.session import NativeSession, RuntimeOwner, Target

pytestmark = [pytest.mark.unit, pytest.mark.usefixtures("codex_import_provider")]


class Adapter:
    capabilities = Capabilities()

    def __init__(self, name):
        self.name = name

    def probe(self, request):
        return ProbeResult(False, Activity.OFFLINE, "synthetic ended source")


@pytest.fixture
def sources(workspace, processes):
    target = Target(workspace.work / "agent.json", workspace.work)
    adapters = {}
    children = []

    def register(name="alpha", sid="SID-A", context="opaque-origin-A", *, cwd=None):
        child = processes.spawn(
            [sys.executable, "-c", "import time;import threading;threading.Event().wait()"]
        )
        children.append(child)
        identity = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
        adapter = adapters.setdefault(name, Adapter(name))
        native = NativeSession(
            name,
            sid,
            cwd or workspace.work,
            {"socket": str(workspace.work / (name + ".sock"))},
            owner=RuntimeOwner("", identity, "runtime-" + name),
            history_context=context,
        )
        data = session.register(target, native, adapter, 2, adapters=adapters)
        return data, child, native

    def end(child):
        child.terminate()
        child.wait()

    return SimpleNamespace(
        target=target, adapters=adapters, register=register, end=end, children=children
    )


def proof(target, data):
    return session._proofs(target)[session._digest(data)]


def route(target, data, source, *, context=None):
    service = object.__new__(history._Synchronization)
    service.store = SimpleNamespace(target=target)
    entries = {} if context is None else {source.key: SimpleNamespace(history_context=context)}
    service.writer = SimpleNamespace(snapshot=SimpleNamespace(sessions=entries))
    service.data = data
    service.current = SourceIdentity(data["harness"], data[data["harness"]]["session_id"])
    return service.native(source)


def test_actual_cwd_and_origin_survive_alias_without_history_index(sources, workspace):
    actual = workspace.work / "native-cwd"
    actual.mkdir()
    data, child, native = sources.register(cwd=actual)
    hinted = Target(sources.target.path, workspace.root)
    restored = session.native_session(hinted, data)
    assert (
        restored.launch_directory == actual and restored.history_context == native.history_context
    )
    assert restored.owner.process == native.owner.process
    sources.end(child)
    assert session.native_session(hinted, data).history_context == native.history_context
    assert not (sources.target.path.parent / "history/index.json").exists()


def test_three_switches_preserve_former_cwd_origin_and_public_saved_id(sources, workspace):
    actual = workspace.work / "actual-native-cwd"
    actual.mkdir()
    original, child, native = sources.register(cwd=actual)
    sources.end(child)
    for name in ("beta", "gamma", "delta"):
        data, child, _ = sources.register(name, name + "-SID", None)
        sources.end(child)
    assert data["alpha"] == {"session_id": "SID-A"}
    (restored,) = session.retained_native_sessions(sources.target, "alpha", "SID-A")
    assert (
        restored.history_context == native.history_context and restored.launch_directory == actual
    )
    assert (
        restored.endpoints == native.endpoints and restored.owner.agent_id == original["agent_id"]
    )
    assert (
        route(sources.target, data, SourceIdentity("alpha", "SID-A")).history_context
        == native.history_context
    )


def test_checkpoint_cannot_erase_or_contradict_saved_origin(sources):
    data, _, native = sources.register()
    source = SourceIdentity(native.harness, native.session_id)
    assert route(sources.target, data, source).history_context == native.history_context
    with pytest.raises(HistoryConflict, match="contexts disagree"):
        route(sources.target, data, source, context="contradictory-origin")


@pytest.mark.parametrize("candidate_context", ["unpublished-origin", "opaque-origin-A"])
def test_failed_publication_keeps_original_origin_and_does_not_promote_candidate(
    sources, monkeypatch, candidate_context
):
    original, child, native = sources.register()
    sources.end(child)
    atomic = session.atomic_json

    def fail(path, value):
        if path == sources.target.runtime_directory / "owners.json":
            raise OSError("synthetic private generation publication failure")
        atomic(path, value)

    monkeypatch.setattr(session, "atomic_json", fail)
    with pytest.raises(OSError):
        sources.register(context=candidate_context)
    assert session.read_registration(sources.target) == original
    assert (
        session.native_session(sources.target, original).history_context == native.history_context
    )
    retained = session.retained_native_sessions(sources.target, "alpha", "SID-A")
    assert [item.history_context for item in retained] == [native.history_context]
    sources.end(sources.children[-1])
    monkeypatch.setattr(session, "atomic_json", atomic)
    current, _, _ = sources.register("beta", "SID-B", None)
    assert (
        route(sources.target, current, SourceIdentity("alpha", "SID-A")).history_context
        == native.history_context
    )


def test_new_sid_keeps_older_local_source_binding(sources):
    _, child, _ = sources.register()
    sources.end(child)
    data, _, native = sources.register("alpha", "SID-NEW", "origin-new")
    assert data["alpha"]["session_id"] == "SID-NEW"
    assert (
        session.retained_native_sessions(sources.target, "alpha", "SID-A")[0].history_context
        == "opaque-origin-A"
    )
    assert session.native_session(sources.target, data).history_context == native.history_context


def test_unambiguous_legacy_locator_converts_without_enrollment_seals(sources):
    data, _, native = sources.register()
    target = sources.target
    entry = proof(target, data)
    entry.pop("bindings", None)
    entry["native_contexts"] = {
        "alpha": {
            "target": str(target.path),
            "descriptor": data,
            "boot": session.local_boot(),
            "owner": asdict(session.registered_owner(target, data)[0]),
            "launch_directory": str(native.launch_directory),
            "history_context": native.history_context,
        }
    }
    session.atomic_json(target.runtime_directory / "owners.json", {session._digest(data): entry})
    assert session.native_session(target, data).history_context == native.history_context
    current = session.register(target, native, sources.adapters["alpha"], 1)
    assert current["agent_id"] == data["agent_id"]
    assert local_state.load(target)["version"] == 2
    assert "enrollments" not in local_state.load(target)


def test_former_binding_from_other_boot_keeps_history_without_claiming_process(sources):
    _, child, _ = sources.register()
    sources.end(child)
    current, _, _ = sources.register("beta", "B", None)
    state = local_state.load(sources.target)
    state["bindings"][0]["boot"] = "os-boot-v1:" + "0" * 64
    session.atomic_json(sources.target.runtime_directory / "owners.json", state)
    (restored,) = session.retained_native_sessions(sources.target, "alpha", "SID-A")
    assert restored.owner is None and restored.history_context == "opaque-origin-A"
    assert stop_workers(sources.target, 1) == []
    assert session.read_registration(sources.target) == current


def test_distinct_same_sid_origins_are_retained_but_not_guessed(sources):
    _, child, _ = sources.register()
    sources.end(child)
    _, child, _ = sources.register(context="second-profile")
    sources.end(child)
    current, _, _ = sources.register("beta", "B", None)
    assert len(session.retained_native_sessions(sources.target, "alpha", "SID-A")) == 2
    with pytest.raises(GitHarnessError, match="ambiguous"):
        route(sources.target, current, SourceIdentity("alpha", "SID-A"))


@pytest.mark.parametrize("available", [True, None])
def test_launch_checks_actual_former_writer_despite_retired_view(sources, monkeypatch, available):
    _, child, _ = sources.register()
    sources.end(child)
    current, child, _ = sources.register("beta", "B", None)
    sources.end(child)
    monkeypatch.setattr(
        sources.adapters["alpha"],
        "probe",
        lambda request: ProbeResult(
            available, Activity.BUSY if available else Activity.UNKNOWN, "actual writer"
        ),
    )
    with pytest.raises(GitHarnessError) as error:
        launch.guard(sources.target, current, sources.adapters, 1)
    assert error.value.code == ("live_owner" if available else "uncertain_owner")


def test_launch_checks_use_one_budget_for_all_sources(sources, monkeypatch):
    _, child, _ = sources.register()
    sources.end(child)
    current, child, _ = sources.register("beta", "B", None)
    sources.end(child)
    clock, seen = [0.0], []

    def probe(native, adapters, timeout, **kwargs):
        seen.append(timeout)
        clock[0] += 0.6

    monkeypatch.setattr(launch, "time", SimpleNamespace(monotonic=lambda: clock[0]))
    monkeypatch.setattr(launch, "inactive", probe)
    with pytest.raises(GitHarnessError, match="exceeded its budget"):
        launch.guard(sources.target, current, sources.adapters, 1)
    assert seen == pytest.approx([1, 0.4])


def test_owner_without_optional_history_context_remains_normal_process_identity(sources):
    data, _, native = sources.register(context=None)
    restored = session.native_session(sources.target, data)
    assert restored.history_context is None and restored.owner.process == native.owner.process
    assert session.retained_native_sessions(sources.target, "alpha", "SID-A") == ()


def test_foreign_captured_owner_is_never_replaced_with_selected_owner(sources):
    data, _, _ = sources.register()
    owner = session.registered_owner(sources.target, data)[0]
    with pytest.raises(GitHarnessError, match="captured owner"):
        session.native_session(sources.target, data, replace(owner, agent_id="foreign"))


def test_unfinished_legacy_publication_keeps_unknown_active_process_without_repair(sources):
    data, child, native = sources.register()
    target = sources.target
    entry = proof(target, data)
    entry.pop("bindings", None)
    session.atomic_json(target.runtime_directory / "owners.json", {session._digest(data): entry})
    intent = {
        "descriptor": {**data, "agent_id": "uncommitted"},
        "enrollment": {
            "owner": {
                "agent_id": "uncommitted",
                "runtime_id": "old-opaque",
                "key": {
                    "target": str(target.path),
                    "process": asdict(native.owner.process),
                    "boot": session.local_boot(),
                    "harness": "alpha",
                    "session_id": "SID-A",
                    "launch_directory": str(native.launch_directory),
                },
            },
            "responder": {"identity": "old-source-context"},
        },
    }
    path = target.runtime_directory / "activation-intent.json"
    session.atomic_json(path, intent)
    original = path.read_bytes()
    with pytest.raises(GitHarnessError):
        session.register(target, native, sources.adapters["alpha"], 1)
    assert target.path.read_text() and path.read_bytes() == original
    sources.end(child)
    assert (
        local_state.bindings(target, local_state.load(target))[0]["runtime_context"]
        == "old-source-context"
    )
    assert path.read_bytes() == original


def test_legacy_descriptor_match_does_not_hide_mismatched_active_pid_publication(sources):
    data, _, native = sources.register()
    target = sources.target
    entry = proof(target, data)
    entry.pop("bindings", None)
    entry["owner"]["process"]["created_at"] -= 1
    session.atomic_json(target.runtime_directory / "owners.json", {session._digest(data): entry})
    intent = {
        "descriptor": data,
        "enrollment": {
            "owner": {
                "agent_id": data["agent_id"],
                "runtime_id": "old-context",
                "key": {
                    "target": str(target.path),
                    "process": asdict(native.owner.process),
                    "boot": session.local_boot(),
                    "harness": "alpha",
                    "session_id": "SID-A",
                    "launch_directory": str(native.launch_directory),
                },
            },
            "responder": {"identity": "legacy-native-source"},
        },
    }
    path = target.runtime_directory / "activation-intent.json"
    session.atomic_json(path, intent)
    before = {
        file: file.read_bytes()
        for file in (path, target.path, target.runtime_directory / "owners.json")
    }
    with pytest.raises(GitHarnessError):
        session.register(target, native, sources.adapters["alpha"], 1)
    assert all(file.read_bytes() == raw for file, raw in before.items())


@pytest.mark.parametrize("entries", [None, [], 42, {"selected": 42}])
def test_malformed_legacy_inflight_state_has_named_error_and_is_preserved(sources, entries):
    data, _, native = sources.register()
    target = sources.target
    if isinstance(entries, dict):
        entries = {session._digest(data): entries["selected"]}
    owners = target.runtime_directory / "owners.json"
    intent = target.runtime_directory / "activation-intent.json"
    session.atomic_json(owners, {"version": 1, "entries": entries})
    session.atomic_json(
        intent,
        {
            "descriptor": data,
            "enrollment": {
                "owner": {
                    "agent_id": data["agent_id"],
                    "runtime_id": "old",
                    "key": {
                        "target": str(target.path),
                        "boot": session.local_boot(),
                        "process": asdict(native.owner.process),
                        "harness": "alpha",
                        "session_id": "SID-A",
                        "launch_directory": str(native.launch_directory),
                    },
                },
                "responder": {"identity": "old-source"},
            },
        },
    )
    before = owners.read_bytes(), intent.read_bytes(), target.path.read_bytes()
    with pytest.raises(GitHarnessError) as error:
        session.register(target, native, sources.adapters["alpha"], 1)
    assert error.value.code == "uncertain_owner"
    assert before == (owners.read_bytes(), intent.read_bytes(), target.path.read_bytes())


@pytest.mark.parametrize("malformed", ["endpoints", "birth", "legacy-list", "legacy-context"])
def test_malformed_source_locator_is_named_unknown_without_destructive_reset(sources, malformed):
    data, _, _ = sources.register()
    target = sources.target
    state = local_state.load(target)
    if malformed == "endpoints":
        state["bindings"][0]["endpoints"] = []
    elif malformed == "birth":
        state["bindings"][0]["owner"]["process"]["created_at"] = 10**1000
    else:
        entry = proof(target, data)
        entry.pop("bindings", None)
        entry["native_contexts"] = [1] if malformed == "legacy-list" else {"alpha": {}}
        state = {session._digest(data): entry}
    path = target.runtime_directory / "owners.json"
    session.atomic_json(path, state)
    before = path.read_bytes()
    with pytest.raises(GitHarnessError) as error:
        session.retained_native_sessions(target)
    assert error.value.code == "uncertain_owner" and path.read_bytes() == before
    assert session.read_registration(target) == data


def test_unrepresentable_legacy_process_time_reports_unknown_without_repair(sources):
    data, _, _ = sources.register()
    target = sources.target
    entry = proof(target, data)
    entry.pop("bindings", None)
    entry["owner"]["process"]["created_at"] = 10**1000
    path = target.runtime_directory / "owners.json"
    session.atomic_json(path, {session._digest(data): entry})
    before = path.read_bytes()
    report = session.check_registration(target, sources.adapters, 1)
    assert report["available"] is None and report["status"] == "unknown"
    assert path.read_bytes() == before and session.read_registration(target) == data
