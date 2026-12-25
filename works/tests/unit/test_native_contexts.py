"""Saved read locations retain source data without process admission."""

import sys
from dataclasses import replace
from types import SimpleNamespace

import psutil
import pytest

from git_harness import history, session
from git_harness.errors import GitHarnessError
from git_harness.harnesses.base import Activity, Capabilities, Capability, ProbeResult, Unsupported
from git_harness.history import HistoryConflict, SourceIdentity
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner, Target

pytestmark = [pytest.mark.unit, pytest.mark.usefixtures("codex_import_provider")]


class Adapter:
    capabilities = Capabilities()

    def __init__(self, name):
        self.name = name

    def discover(self, request):
        return Unsupported(Capability.DISCOVER, "synthetic Native is unavailable")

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
            owner=RuntimeOwner("", identity),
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



def route(sources, data, source, *, context=None):
    service = object.__new__(history._Synchronization)
    service.store = SimpleNamespace(target=sources.target)
    entries = {} if context is None else {source.key: SimpleNamespace(history_context=context)}
    service.writer = SimpleNamespace(snapshot=SimpleNamespace(sessions=entries))
    service.data = data
    service.current = SourceIdentity(data["harness"], data[data["harness"]]["session_id"])
    service.request = SimpleNamespace(expected_owner=None, timeout=2)
    service.adapters, service.environment = sources.adapters, {}
    return service.native(source)


def test_actual_cwd_and_read_origin_survive_alias_without_process_admission(sources, workspace):
    actual = workspace.work / "native-cwd"
    actual.mkdir()
    data, child, native = sources.register(cwd=actual)
    hinted = Target(sources.target.path, workspace.root)
    restored = session.native_session(hinted, data)
    assert (restored.launch_directory, restored.history_context) == (actual, native.history_context)
    assert restored.owner is None and restored.runtime_context is None
    assert restored.endpoints == native.endpoints
    sources.end(child)
    assert session.native_session(hinted, data).history_context == native.history_context
    assert not (sources.target.path.parent / "history/index.json").exists()


def test_switches_keep_former_cwd_read_origin_and_public_saved_id(sources, workspace):
    actual = workspace.work / "actual-native-cwd"
    actual.mkdir()
    original, child, native = sources.register(cwd=actual)
    sources.end(child)
    for name in ("beta", "gamma", "delta"):
        data, child, _ = sources.register(name, name + "-SID", None)
        sources.end(child)
    assert data["alpha"]["session_id"] == "SID-A"
    restored, = session.retained_native_sessions(sources.target, "alpha", "SID-A")
    assert (restored.launch_directory, restored.history_context) == (actual, native.history_context)
    assert not restored.endpoints and restored.owner is None
    selected = route(sources, data, SourceIdentity("alpha", "SID-A"))
    assert selected.history_context == native.history_context
    assert data["agent_id"] == original["agent_id"]


def test_checkpoint_cannot_erase_or_contradict_saved_read_origin(sources):
    data, _, native = sources.register()
    source = SourceIdentity(native.harness, native.session_id)
    assert route(sources, data, source).history_context == native.history_context
    with pytest.raises(HistoryConflict, match="contexts disagree"):
        route(sources, data, source, context="contradictory-origin")


def test_new_sid_keeps_older_data_only_source(sources):
    _, child, _ = sources.register()
    sources.end(child)
    data, _, native = sources.register("alpha", "SID-NEW", "origin-new")
    assert data["alpha"]["session_id"] == "SID-NEW"
    prior, = session.retained_native_sessions(sources.target, "alpha", "SID-A")
    assert prior.history_context == "opaque-origin-A" and prior.owner is None
    assert session.native_session(sources.target, data).history_context == native.history_context


def test_distinct_same_sid_origins_are_retained_but_not_guessed(sources):
    _, child, _ = sources.register()
    sources.end(child)
    _, child, _ = sources.register(context="second-profile")
    sources.end(child)
    current, _, _ = sources.register("beta", "B", None)
    assert len(session.retained_native_sessions(sources.target, "alpha", "SID-A")) == 2
    with pytest.raises(GitHarnessError, match="ambiguous"):
        route(sources, current, SourceIdentity("alpha", "SID-A"))


def test_only_caller_memory_can_supply_original_process(sources):
    data, _, native = sources.register(context=None)
    assert session.native_session(sources.target, data).owner is None
    owner = replace(native.owner, agent_id=data["agent_id"])
    assert session.native_session(sources.target, data, owner).owner == owner
    assert session.retained_native_sessions(sources.target, "alpha", "SID-A") == ()
    with pytest.raises(GitHarnessError, match="captured owner"):
        session.native_session(sources.target, data, replace(owner, agent_id="foreign"))
