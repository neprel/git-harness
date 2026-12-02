"""Real Claude codec/Core shutdown append; native process identity is synthetic."""

import os
from dataclasses import replace
from types import SimpleNamespace

import psutil
import pytest

from git_harness.defaults import Environment
from git_harness.errors import GitHarnessError
from git_harness.harnesses.base import LaunchRequest
from git_harness.harnesses.claude import history, launch, read_context, storage, supervisor
from git_harness.harnesses.claude.adapter import Adapter
from git_harness.history import (
    EventKind,
    HistoryStore,
    MessageContent,
    PortableEvent,
    Provenance,
    Role,
    SourceIdentity,
    SyncRequest,
    synchronize,
)
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner, Target, register, registered_owner

pytestmark = pytest.mark.integration
SID = "10000000-0000-4000-8000-000000000000"


@pytest.fixture
def captured(workspace):
    environment = {**workspace.environment, "GIT_HARNESS_HISTORY_MAX_SIZE": "1"}
    target = Target(workspace.work / "exact.json", workspace.work)
    adapter = Adapter()
    process = ProcessIdentity(os.getpid(), psutil.Process().create_time())
    native = NativeSession(
        "claude", SID, workspace.work, owner=RuntimeOwner("", process, "synthetic-native-identity")
    )
    home = storage.native_home(environment)
    native = replace(native, history_context=read_context.encode(native, home))
    committed = register(target, native, adapter, 2, return_receipt=True)
    owner = registered_owner(target, committed.descriptor)[0]
    receipt = supervisor.Receipt(target, SID, owner)
    events = tuple(
        PortableEvent(
            f"source-{index}",
            Provenance("claude", SID, index),
            EventKind.MESSAGE,
            MessageContent(text),
            role,
            "2026-11-29T00:00:00Z",
        )
        for index, (role, text) in enumerate(
            [
                (Role.USER, "checkpointed prefix"),
                (Role.ASSISTANT, "unsynced suffix 世界"),
            ]
        )
    )
    extended, more_losses = history.serialize(
        events, SID, workspace.work, timestamp="2026-11-29T00:00:00Z"
    )
    initial = extended.splitlines(keepends=True)[0]
    assert not more_losses and len(extended.splitlines()) == 2
    file = home / storage._relative(environment, workspace.work, SID)
    file.parent.mkdir(parents=True)
    file.write_bytes(initial)
    return SimpleNamespace(
        environment=environment,
        target=target,
        receipt=receipt,
        adapters={"claude": adapter},
        file=file,
        extended=extended,
    )


def enable(value):
    store = HistoryStore(value.target, Environment.from_environ(value.environment))
    synchronize(store, value.adapters, value.environment, SyncRequest(2, enable=True))
    assert len(store.snapshot().events) == 1
    return store


def test_actual_finalizer_appends_suffix_and_uses_captured_segment_limit(captured, monkeypatch):
    store = enable(captured)
    before = store.snapshot()
    original_files = {file.name: file.read_bytes() for file in store.root.glob("*.jsonl")}
    assert len(original_files) == 1
    captured.file.write_bytes(captured.extended)
    # Ambient settings differ. Finalization must use the captured mapping for
    # rotation, not current process defaults or a newly chosen native profile.
    monkeypatch.setenv("GIT_HARNESS_HISTORY_MAX_SIZE", "256K")
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", "/unrelated/current-profile")
    assert supervisor.finalize(captured.receipt, captured.adapters, captured.environment) is True
    after = store.snapshot()
    assert after.events[:1] == before.events
    assert [event.content.text for event in after.events] == [
        "checkpointed prefix",
        "unsynced suffix 世界",
    ]
    assert after.source == SourceIdentity("claude", SID)
    assert len(list(store.root.glob("*.jsonl"))) == 2
    assert all((store.root / name).read_bytes() == raw for name, raw in original_files.items())
    assert captured.file.read_bytes() == captured.extended
    assert supervisor.finalize(captured.receipt, captured.adapters, captured.environment) is True
    assert store.snapshot().events == after.events


def test_disabled_finalization_does_not_enable_or_read_native_history(captured):
    captured.file.write_bytes(b"invalid native input must remain unread")
    assert supervisor.finalize(captured.receipt, captured.adapters, captured.environment) is True
    assert not (captured.target.path.parent / "history").exists()


def test_real_sync_failure_still_attempts_original_owner_stop(captured, monkeypatch):
    store = enable(captured)
    before = store.snapshot()
    captured.file.write_bytes(b"malformed native JSONL")
    stopped = []
    actual_stop = supervisor.stop_workers

    def trace_stop(target, timeout, **options):
        stopped.append(options)
        return actual_stop(target, timeout, **options)

    monkeypatch.setattr(supervisor, "stop_workers", trace_stop)
    assert supervisor.finalize(captured.receipt, captured.adapters, captured.environment) is False
    assert len(stopped) == 1 and stopped[0]["expected_owner"] == captured.receipt.owner
    assert store.snapshot().events == before.events


def test_stale_original_label_cannot_append_or_stop_current_owner(captured):
    store = enable(captured)
    before = store.snapshot()
    captured.file.write_bytes(captured.extended)
    stale = replace(captured.receipt, owner=replace(captured.receipt.owner, agent_id="old-label"))
    assert supervisor.finalize(stale, captured.adapters, captured.environment) is False
    assert store.snapshot().events == before.events


def test_saved_route_reads_actual_snapshot_and_validates_captured_environment(captured):
    enable(captured)
    request = LaunchRequest(
        captured.target.launch_directory, captured.target.path, captured.environment, SID
    )
    cwd, environment = launch.route(request)
    assert cwd == captured.target.launch_directory
    assert environment["CLAUDE_CONFIG_DIR"] == captured.environment["CLAUDE_CONFIG_DIR"]
    assert environment[launch.REGISTRATION] == str(captured.target.path)
    bad = replace(
        request, environment={**captured.environment, "GIT_HARNESS_HISTORY_MAX_SIZE": "invalid"}
    )
    with pytest.raises(GitHarnessError) as error:
        launch.route(bad)
    assert error.value.code == "invalid_environment"
