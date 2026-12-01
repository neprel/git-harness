"""Twenty real Core/codec routes; modeled offline processes/API, never Native proof."""

import json
import os
import sys
from dataclasses import replace
from types import SimpleNamespace

import psutil
import pytest

from git_harness.harnesses import HARNESSES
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
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner, Target, register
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
            adapter, "capabilities", replace(adapter.capabilities, activation_ownership=False)
        )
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
    child = processes.spawn([sys.executable, "-c", "import time; time.sleep(60)"])
    owner = RuntimeOwner(
        "", ProcessIdentity(child.pid, psutil.Process(child.pid).create_time()), "seed"
    )
    register(
        target, NativeSession("fixture", "original", request.launch_directory, owner=owner), seed, 5
    )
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
    child.terminate()
    child.wait(timeout=5)
    register(target, replace(native, history_context=None), adapters[source], 5, adapters=adapters)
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
