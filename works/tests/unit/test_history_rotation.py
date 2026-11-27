"""Byte-exact size/date rotation, oversized records and rollback safety."""

import hashlib
from dataclasses import replace

import pytest

from git_harness.defaults import Environment
from git_harness.errors import GitHarnessError
from git_harness.history import (
    EventKind,
    HistoryConflict,
    HistoryStore,
    MessageContent,
    NativeCursor,
    PortableEvent,
    Provenance,
    Role,
    SourceIdentity,
    canonical_event_id,
    encode_event,
)
from git_harness.session import Target

pytestmark = pytest.mark.unit
SOURCE = SourceIdentity("fake", "rotation-source")


def event(position, text):
    return PortableEvent(
        "input",
        Provenance(SOURCE.harness, SOURCE.session_id, position),
        EventKind.MESSAGE,
        MessageContent(text),
        Role.USER,
    )


def cursor(count):
    return NativeCursor(
        SOURCE.harness,
        SOURCE.session_id,
        "v1",
        count,
        hashlib.sha256(str(count).encode()).hexdigest(),
    )


def store_at(workspace, fake_clock, limit=None):
    target = Target(workspace.work / "agent.json", workspace.work)
    environment = Environment.from_environ(
        {} if limit is None else {"GIT_HARNESS_HISTORY_MAX_SIZE": str(limit)}
    )
    store = HistoryStore(target, environment, clock=fake_clock.now)
    store.enable()
    return store


def test_default_256k_exact_boundary_and_next_record_rotates(workspace, fake_clock):
    store = store_at(workspace, fake_clock)
    assert store.environment.history_max_size == 262144
    template = event(0, "")
    canonical = replace(template, event_id=canonical_event_id(template.provenance))
    overhead = len(encode_event(canonical))
    exact = event(0, "x" * (262144 - overhead))
    with store.writer() as writer:
        first = writer.checkpoint(SOURCE, (exact,), cursor(1))
        assert first.segments[0].size == 262144
        original = (store.root / first.segments[0].name).read_bytes()
        second = writer.checkpoint(SOURCE, (event(1, "next"),), cursor(2), validated_from=cursor(1))
    assert len(second.segments) == 2
    assert (store.root / first.segments[0].name).read_bytes() == original
    assert first.segments[0].name == "2026-01-01.001.jsonl"
    assert second.segments[1].name == "2026-01-01.002.jsonl"


def test_override_oversized_record_is_never_split_or_truncated(workspace, fake_clock):
    store = store_at(workspace, fake_clock, "1K")
    events = (event(0, "small"), event(1, "世界" * 1000), event(2, "small"))
    with store.writer() as writer:
        result = writer.checkpoint(SOURCE, events, cursor(3))
    assert [segment.events for segment in result.segments] == [1, 1, 1]
    assert result.segments[1].size > 1024
    assert store.snapshot().events[1].content.text == "世界" * 1000
    assert len(list(store.root.glob("*.jsonl"))) == 3
    assert not list(store.root.glob("*.gz"))


def test_utc_publication_date_ignores_event_timestamp_and_handles_rollback(workspace, fake_clock):
    store = store_at(workspace, fake_clock)
    future_event = replace(event(0, "first"), timestamp="2099-12-31T23:59:59Z")
    with store.writer() as writer:
        first = writer.checkpoint(SOURCE, (future_event,), cursor(1))
    assert first.segments[0].name.startswith("2026-01-01.")
    fake_clock.advance(86400)
    with store.writer() as writer:
        second = writer.checkpoint(
            SOURCE, (event(1, "tomorrow"),), cursor(2), validated_from=cursor(1)
        )
    assert second.segments[-1].name == "2026-01-02.001.jsonl"
    before = store.index_path.read_bytes()
    fake_clock.jump_wall(-86400)
    with store.writer() as writer, pytest.raises(HistoryConflict):
        writer.checkpoint(
            SOURCE, (event(2, "unsafe earlier date"),), cursor(3), validated_from=cursor(2)
        )
    assert store.index_path.read_bytes() == before and len(store.snapshot().events) == 2


def test_numeric_sequence_after_999_preserves_canonical_order(workspace, fake_clock, monkeypatch):
    from git_harness import history

    # This case isolates sequence ordering; durability faults are tested separately.
    monkeypatch.setattr(history, "_fsync_directory", lambda path: None)
    monkeypatch.setattr(history.os, "fsync", lambda fd: None)
    store = store_at(workspace, fake_clock, "1")
    events = tuple(event(index, str(index)) for index in range(1001))
    with store.writer() as writer:
        snapshot = writer.checkpoint(SOURCE, events, cursor(1001))
    assert snapshot.segments[998].name.endswith(".999.jsonl")
    assert snapshot.segments[999].name.endswith(".1000.jsonl")
    assert [item.content.text for item in store.snapshot().events] == [str(i) for i in range(1001)]


@pytest.mark.parametrize("value", ["", "0", "-1", "1G", "bad"])
def test_invalid_history_size_environment_rejects_before_creation(workspace, value):
    with pytest.raises(GitHarnessError):
        HistoryStore(
            Target(workspace.work / "agent.json", workspace.work),
            Environment.from_environ({"GIT_HARNESS_HISTORY_MAX_SIZE": value}),
        )
    assert not (workspace.work / "history").exists()


def test_size_environment_is_frozen_for_later_checkpoints(workspace, fake_clock, monkeypatch):
    monkeypatch.setenv("GIT_HARNESS_HISTORY_MAX_SIZE", "1K")
    store = HistoryStore(
        Target(workspace.work / "agent.json", workspace.work), clock=fake_clock.now
    )
    monkeypatch.setenv("GIT_HARNESS_HISTORY_MAX_SIZE", "")
    assert store.environment.history_max_size == 1024
