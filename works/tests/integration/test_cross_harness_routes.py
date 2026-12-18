"""Twenty real Core/codec routes; modeled offline processes/API, never Native proof."""

import json
import os
import sys
from dataclasses import asdict, replace
from pathlib import Path
from types import SimpleNamespace
from uuid import uuid4

import psutil
import pytest

from git_harness.harnesses import HARNESSES
from git_harness.harnesses.antigravity import read_context as antigravity_context
from git_harness.harnesses.antigravity import runtime as antigravity_runtime
from git_harness.harnesses.base import Activity, ProbeResult, ReadHistoryRequest
from git_harness.harnesses.claude import supervisor
from git_harness.harnesses.codex import adapter as codex_adapter
from git_harness.harnesses.opencode import adapter as opencode_adapter
from git_harness.harnesses.opencode import history as opencode_history
from git_harness.harnesses.opencode import origin
from git_harness.harnesses.pi import native as pi_native
from git_harness.history import (
    CompactionContent,
    EventKind,
    HistoryStore,
    Image,
    MessageContent,
    PortableEvent,
    Provenance,
    Role,
    SourceIdentity,
    SyncRequest,
    ToolCallContent,
    ToolResultContent,
    synchronize,
)
from git_harness.processes import (
    ProcessIdentity,
    read_workers,
    start_background,
    stop_workers,
    worker_is_current,
)
from git_harness.session import (
    NativeSession,
    RuntimeOwner,
    Target,
    atomic_json,
    native_session,
    read_registration,
    register,
)
from tests.integration.test_worker_lifecycle import arguments as worker_arguments
from tests.integration.test_worker_lifecycle import spawn as spawn_worker
from tests.integration.test_worker_lifecycle import spec as worker_spec
from tests.support.history_harness import HistoryHarness
from tests.unit.test_antigravity_write import destination as antigravity_destination  # noqa: F401

pytestmark = [pytest.mark.integration, pytest.mark.usefixtures("codex_import_provider")]
NAMES = ("codex", "claude", "opencode", "pi", "antigravity")
ROUTES = [
    (source, destination) for source in NAMES for destination in NAMES if source != destination
]


@pytest.fixture
def routes(antigravity_destination, monkeypatch):  # noqa: F811
    request, _, _ = antigravity_destination
    client_path = request.launch_directory.parent / "bin/claude"
    client_path.write_text("synthetic client identity; never execute")
    client_path.chmod(0o700)
    monkeypatch.setattr(supervisor, "verify_client", lambda *args: None)
    monkeypatch.setattr(codex_adapter, "supported_platform", lambda: True)
    monkeypatch.setattr(pi_native, "supported_platform", lambda: True)
    monkeypatch.setattr(opencode_adapter, "sys", SimpleNamespace(platform="linux"))

    # Only the process/API boundary is modeled. Both import and subsequent
    # export independently parse the stored native payload with the real codec.
    payloads = {}
    writes = []

    class Client:
        def import_history(self, payload, cwd, timeout):
            sid = json.loads(payload)["info"]["id"]
            assert sid not in payloads and timeout > 0
            payloads[sid] = payload
            writes.append(sid)
            return self.export(sid, cwd, timeout)

        def export(self, sid, cwd, timeout, *, cursor=None, imported_cursor=None):
            assert timeout > 0
            return opencode_history.decode(
                payloads[sid], sid, cwd, native_version=opencode_history.VERSION, cursor=cursor
            )

    backend = ProcessIdentity(os.getpid(), psutil.Process().create_time())
    selected = {
        "version": 1,
        "mode": "managed",
        "service_file": str(request.launch_directory / "service.json"),
        "database": str(request.launch_directory / "opencode.db"),
    }
    client = Client()
    monkeypatch.setattr(origin, "destination", lambda env: (selected, client, backend))
    monkeypatch.setattr(origin, "connect", lambda *a, **k: (client, backend))
    monkeypatch.setattr(origin, "recheck", lambda *a: None)
    adapters = {name: type(HARNESSES[name])() for name in NAMES}
    for adapter in adapters.values():
        # Synthetic inactivity is explicit, not a claim of runtime enrollment.
        # Keep owning adapter read/write methods and all common history checks.
        monkeypatch.setattr(
            adapter, "probe", lambda request: ProbeResult(False, Activity.OFFLINE, "modeled ended")
        )
    return request, adapters, payloads, writes


def meaningful(events, projected_for=None):
    result = []
    for event in events:
        content = event.content
        if projected_for == "claude" and isinstance(content, MessageContent) and content.images:
            if content.text:
                result.append((event.kind, MessageContent(content.text), event.role))
            result.extend(
                (event.kind, MessageContent("", (picture,)), event.role)
                for picture in content.images
            )
            continue
        if isinstance(content, ToolCallContent):
            content = (content.name, content.arguments)
        elif isinstance(content, ToolResultContent):
            content = (
                content.text,
                () if projected_for == "codex" else content.images,
                content.is_error,
            )
        result.append((event.kind, content, event.role))
    calls = [event.content.call_id for event in events if event.kind == EventKind.TOOL_CALL]
    outputs = [event.content.call_id for event in events if event.kind == EventKind.TOOL_RESULT]
    assert len(calls) == len(outputs) == 1 and calls == outputs
    return result


@pytest.mark.parametrize("source,destination", ROUTES, ids=[f"{a}-to-{b}" for a, b in ROUTES])
def test_real_core_source_codec_to_destination_codec(routes, source, destination, processes):
    request, adapters, payloads, writes = routes
    seed = HistoryHarness("fixture", request.launch_directory.parent / "seed")
    picture = Image("image/png", "aW1hZ2UgYnl0ZXM=")
    bodies = [
        (EventKind.MESSAGE, MessageContent("repeated 世界\nλ🙂", (picture,)), Role.USER),
        (EventKind.MESSAGE, MessageContent("repeated 世界\nλ🙂"), Role.ASSISTANT),
        (
            EventKind.TOOL_CALL,
            ToolCallContent("linked-call", "inspect", {"path": "世界"}),
            Role.ASSISTANT,
        ),
        (
            EventKind.TOOL_RESULT,
            ToolResultContent("linked-call", "tool result", (picture,)),
            Role.TOOL,
        ),
        (EventKind.COMPACTION, CompactionContent("compatible summary 世界"), None),
        (EventKind.MESSAGE, MessageContent("repeated 世界\nλ🙂"), Role.USER),
        (EventKind.MESSAGE, MessageContent("repeated 世界\nλ🙂"), Role.ASSISTANT),
    ]
    values = tuple(
        PortableEvent(
            str(index),
            Provenance("fixture", "original", index),
            kind,
            content,
            role,
            "2026-12-01T00:00:00Z",
        )
        for index, (kind, content, role) in enumerate(bodies)
    )
    seed.create("original", values)
    target = Target(request.launch_directory / ".sessions/chosen.json", request.launch_directory)
    child = processes.spawn(
        [sys.executable, "-c", "import time; import threading;threading.Event().wait()"]
    )
    owner = RuntimeOwner(
        "", ProcessIdentity(child.pid, psutil.Process(child.pid).create_time()), "seed"
    )
    register(
        target, NativeSession("fixture", "original", request.launch_directory, owner=owner), seed, 5
    )
    child.terminate()
    child.wait()
    store = HistoryStore(target)
    adapters = {**adapters, "fixture": seed}
    # Seed materialization is setup, not the tested cross-harness route.
    initial = synchronize(store, adapters, request.environment, SyncRequest(5, harness=source))
    with store.writer(timeout=5) as writer:
        initial_session = writer.snapshot.sessions[
            SourceIdentity(source, initial.target_session_id).key
        ]
    native = NativeSession(
        source,
        initial.target_session_id,
        request.launch_directory,
        history_context=initial_session.history_context,
    )
    observed = adapters[source].read_history(ReadHistoryRequest(native, 5))
    assert meaningful(observed.events) == meaningful(values, source)
    native = observed.session
    register_ended_model(target, native, adapters, processes)
    before = store.snapshot()
    source_bytes = native.history_path.read_bytes() if native.history_path else dict(payloads)
    imported = synchronize(
        store, adapters, request.environment, SyncRequest(5, harness=destination)
    )
    after = store.snapshot()
    assert after.events == before.events and len({event.event_id for event in after.events}) == len(
        values
    )
    with store.writer(timeout=5) as writer:
        entry = writer.snapshot.sessions[
            SourceIdentity(destination, imported.target_session_id).key
        ]
    receiving = NativeSession(
        destination,
        imported.target_session_id,
        request.launch_directory,
        history_context=entry.history_context,
    )
    readback = adapters[destination].read_history(ReadHistoryRequest(receiving, 5))
    assert meaningful(readback.events) == meaningful(values, destination)
    assert readback.projection.event_count == len(values)
    for name, result in ((source, initial), (destination, imported)):
        if name == "opencode":
            losses = {loss.reason: loss.count for loss in result.projection_losses}
            assert losses["opencode.timestamp_format_normalized"] == len(values)
            assert losses["opencode.qualified_tool_identity"] == 2
    if source == "claude":
        assert {loss.reason: loss.count for loss in initial.projection_losses}[
            "claude.split_message_blocks"
        ] == 1
    if destination == "claude":
        assert {loss.reason: loss.count for loss in imported.projection_losses}[
            "claude.split_message_blocks"
        ] == 1
    if source == "codex":
        assert {loss.reason: loss.count for loss in initial.projection_losses}[
            "codex.tool_result_image"
        ] == 1
    if destination == "codex":
        assert {loss.reason: loss.count for loss in imported.projection_losses}[
            "codex.tool_result_image"
        ] == 1
    if native.history_path:
        assert native.history_path.read_bytes() == source_bytes
    else:
        assert all(payloads[key] == value for key, value in source_bytes.items())
    count = len(writes)
    repeat = synchronize(store, adapters, request.environment, SyncRequest(5, harness=destination))
    assert repeat.target_session_id == imported.target_session_id and repeat.direction == "reuse"
    assert len(writes) == count and store.snapshot().events == before.events


def mapped_session(store, name, sid):
    entry = store.snapshot().sessions[SourceIdentity(name, sid).key]
    return NativeSession(
        name, sid, store.target.launch_directory, history_context=entry.history_context
    )


def register_ended_model(target, native, adapters, processes):
    """Model a native owner receipt using a real disposable local process.

    This supplies only synthetic callback authority. Native ancestry, executable
    verification and live enrollment remain the separate accepted adapter tests.
    """
    child = processes.spawn(
        [sys.executable, "-c", "import time; import threading;threading.Event().wait()"]
    )
    identity = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
    runtime_id = "synthetic-ended-" + native.harness
    if native.harness == "antigravity":
        executable = Path(psutil.Process(child.pid).exe()).resolve()
        runtime_id = "antigravity-owned-v1:" + json.dumps(
            {
                "version": 1,
                "native_id": native.session_id,
                "home": str(antigravity_context.home(native)),
                "target": str(target.path),
                "view": str(antigravity_runtime._view_path(target, identity)),
                "generation": uuid4().hex,
                "process": asdict(identity),
                "executable": str(executable),
            }
        )
    register(
        target,
        replace(native, owner=RuntimeOwner("", identity, runtime_id)),
        adapters[native.harness],
        5,
        adapters=adapters,
    )
    child.terminate()
    child.wait()


def test_two_complete_core_codec_cycles_reuse_prefix_without_duplicates(routes, processes):
    request, adapters, _, _ = routes
    seed = HistoryHarness("fixture", request.launch_directory.parent / "seed")
    values = tuple(
        PortableEvent(
            str(index),
            Provenance("fixture", "cycle", index),
            EventKind.MESSAGE,
            MessageContent("repeated cycle 世界\nλ🙂"),
            role,
        )
        for index, role in enumerate((Role.USER, Role.ASSISTANT, Role.USER, Role.ASSISTANT))
    )
    seed.create("cycle", values)
    adapters = {**adapters, "fixture": seed}
    target = Target(request.launch_directory / ".sessions/chosen.json", request.launch_directory)
    register_ended_model(
        target, NativeSession("fixture", "cycle", request.launch_directory), adapters, processes
    )
    store = HistoryStore(target)
    first = synchronize(store, adapters, request.environment, SyncRequest(5, harness="opencode"))
    native = mapped_session(store, "opencode", first.target_session_id)
    original = store.snapshot().events
    candidates = {"opencode": native.session_id}
    for name in ("codex", "claude", "pi", "antigravity", "opencode") * 2:
        register_ended_model(target, native, adapters, processes)
        result = synchronize(store, adapters, request.environment, SyncRequest(5, harness=name))
        native = mapped_session(store, name, result.target_session_id)
        assert store.snapshot().events == original
        observed = adapters[name].read_history(ReadHistoryRequest(native, 5))
        assert [event.content for event in observed.events] == [event.content for event in values]
        if name in candidates:
            assert native.session_id == candidates[name] and result.direction == "reuse"
        candidates[name] = native.session_id
    assert len(candidates) == 5 and len(store.snapshot().events) == len(values)


@pytest.mark.parametrize("name", ["claude", "pi"])
def test_ended_import_with_appended_native_turn_checkpoints_once_and_switches(
    routes, processes, name
):
    request, adapters, _, _ = routes
    seed = HistoryHarness("fixture", request.launch_directory.parent / "seed-grown")
    seed.create("source", request.events)
    adapters = {**adapters, "fixture": seed}
    target = Target(request.launch_directory / "grown.json", request.launch_directory)
    register_ended_model(
        target, NativeSession("fixture", "source", request.launch_directory), adapters, processes
    )
    store = HistoryStore(target)
    imported = synchronize(store, adapters, request.environment, SyncRequest(5, harness=name))
    native = mapped_session(store, name, imported.target_session_id)
    register_ended_model(target, native, adapters, processes)
    native = native_session(target, read_registration(target))
    observed = adapters[name].read_history(ReadHistoryRequest(native, 5))
    path = observed.session.history_path
    if path is None:
        from git_harness.harnesses.pi import read_context

        path = read_context.decode(native)["session_file"]
    records = [json.loads(line) for line in path.read_bytes().splitlines()]
    if name == "claude":
        record = dict(records[-1])
        record.update(
            uuid=str(uuid4()),
            parentUuid=records[-1]["uuid"],
            type="user",
            message={"role": "user", "content": "one new native suffix"},
        )
    else:
        record = {
            "type": "message",
            "id": "1234abcd",
            "parentId": records[-1]["id"],
            "timestamp": "2026-12-18T00:00:00Z",
            "message": {
                "role": "user",
                "content": [{"type": "text", "text": "one new native suffix"}],
            },
        }
    before = store.snapshot()
    entry = before.sessions[SourceIdentity(name, native.session_id).key]
    with path.open("ab") as stream:
        stream.write((json.dumps(record) + "\n").encode())
    first = synchronize(store, adapters, request.environment, SyncRequest(5))
    after = store.snapshot()
    assert first.added_count == 1 and after.events[:-1] == before.events
    assert after.events[-1].content.text == "one new native suffix"
    updated = after.sessions[entry.source.key]
    assert updated.projection == entry.projection
    assert updated.imported_cursor == entry.imported_cursor
    assert updated.projection_losses == entry.projection_losses
    assert updated.source_losses == entry.source_losses
    repeated = synchronize(store, adapters, request.environment, SyncRequest(5))
    assert repeated.added_count == 0 and store.snapshot() == after
    switched = synchronize(store, adapters, request.environment, SyncRequest(5, harness="codex"))
    assert switched.added_count == 0 and store.snapshot().events == after.events
    receiving = mapped_session(store, "codex", switched.target_session_id)
    exported = adapters["codex"].read_history(ReadHistoryRequest(receiving, 5))
    assert [event.content for event in exported.events] == [event.content for event in after.events]


def test_nested_histories_and_foreground_background_cleanup_are_independent(routes, processes):
    request, adapters, _, _ = routes
    states = []
    identity = ProcessIdentity(os.getpid(), psutil.Process().create_time())
    for index, name in enumerate(("codex", "antigravity"), 1):
        cwd = request.launch_directory / "agents" / "developer" / str(index)
        cwd.mkdir(parents=True)
        target = Target(cwd / ".sessions" / f"instance-{index}.json", cwd)
        environment = {
            **request.environment,
            "GIT_HARNESS_DIR": ".sessions",
            "GIT_HARNESS_FILE": target.path.name,
        }
        seed = HistoryHarness("fixture", cwd / "seed")
        value = PortableEvent(
            "input",
            Provenance("fixture", str(index), 0),
            EventKind.MESSAGE,
            MessageContent(f"instance {index} 世界"),
            Role.USER,
        )
        seed.create(str(index), (value,))
        owner = RuntimeOwner("", identity, f"nested-instance-{index}")
        # Offline source fixture; worker ownership is registered after materialization.
        target.path.parent.mkdir(parents=True, exist_ok=True)
        atomic_json(
            target.path,
            {
                "agent_id": f"fixture-{index}",
                "harness": "fixture",
                "fixture": {"session_id": str(index)},
            },
        )
        store = HistoryStore(target)
        result = synchronize(
            store, {**adapters, "fixture": seed}, environment, SyncRequest(5, harness=name)
        )
        native = mapped_session(store, name, result.target_session_id)
        readback = adapters[name].read_history(ReadHistoryRequest(native, 5))
        assert native.launch_directory == cwd and [event.content for event in readback.events] == [
            value.content
        ]
        # Worker ownership starts after offline materialization, not during it.
        register(target, NativeSession("fixture", str(index), cwd, owner=owner), seed, 5)
        states.append((target, store, environment, seed, result.target_session_id))
    first, second = states
    foreground, report = spawn_worker(processes, first[0], "--name", "nested-foreground")
    background = start_background(
        worker_spec(second[0], name="nested-background"),
        worker_arguments(second[0], "--name", "nested-background"),
        3,
        log_file=request.launch_directory / "worker.log",
    )
    try:
        assert background["status"] == "ready" and not background["duplicate"]
        assert worker_is_current(worker_spec(second[0], name="nested-background"))
        assert read_workers(second[0], "watchers"), (
            request.launch_directory / "worker.log"
        ).read_text()
        assert read_workers(first[0], "watchers")[0]["id"] == report["id"]
        peer_registration = second[0].path.read_bytes()
        peer_index = second[1].index_path.read_bytes()
        peer_events = second[1].snapshot().events
        assert stop_workers(first[0], 3) == [report["id"]]
        foreground.wait()
        assert read_workers(first[0], "watchers") == []
        assert read_workers(second[0], "watchers"), (
            request.launch_directory / "worker.log"
        ).read_text()
        assert read_workers(second[0], "watchers")[0]["status"] == "running"
        assert second[0].path.read_bytes() == peer_registration
        assert second[1].index_path.read_bytes() == peer_index
        assert second[1].snapshot().events == peer_events
        reused = synchronize(
            second[1],
            {**adapters, "fixture": second[3]},
            second[2],
            SyncRequest(5, harness="antigravity"),
        )
        assert reused.direction == "reuse" and reused.target_session_id == second[4]
        assert stop_workers(second[0], 3) == [background["id"]]
        assert read_workers(second[0], "watchers") == []
        assert [event.content.text for event in first[1].snapshot().events] == ["instance 1 世界"]
        assert [event.content.text for event in second[1].snapshot().events] == ["instance 2 世界"]
        assert psutil.Process(identity.pid).create_time() == identity.created_at
    finally:
        stop_workers(first[0], 3)
        stop_workers(second[0], 3)
