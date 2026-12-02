"""File-only Pi projections reuse the accepted codec and existing opaque context."""

import json
from dataclasses import replace

import pytest

from git_harness.errors import GitHarnessError
from git_harness.harnesses.base import ProbeRequest, ReadHistoryRequest, WriteHistoryRequest
from git_harness.harnesses.pi import managed, read_context, storage
from git_harness.history import (
    EventKind,
    HistoryConflict,
    MessageContent,
    PortableEvent,
    ProjectionBoundary,
    Provenance,
    Role,
)

pytestmark = pytest.mark.unit


@pytest.fixture
def incoming(workspace):
    events = tuple(
        PortableEvent(
            f"event-{index}",
            Provenance("alpha", "A", index),
            EventKind.MESSAGE,
            MessageContent(text),
            role,
            "2026-11-29T00:00:00Z",
        )
        for index, (role, text) in enumerate(
            [
                (Role.USER, "repeated 世界"),
                (Role.ASSISTANT, "repeated 世界"),
            ]
        )
    )
    return WriteHistoryRequest(
        workspace.work,
        workspace.environment,
        events,
        ProjectionBoundary(2, 2, events[-1].event_id),
        2,
    )


def test_exclusive_publication_and_readback_keep_projection_in_context(incoming):
    first = storage.materialize(incoming)
    path = first.session.history_path
    original = path.read_bytes()
    origin = read_context.decode(first.session)
    result = storage.read_import(ReadHistoryRequest(first.session, 2))
    assert [event.content.text for event in result.events] == [
        event.content.text for event in incoming.events
    ]
    assert (
        result.projection == incoming.projection
        and result.cursor.branch_head == origin["import"]["leaf_id"]
    )
    assert path.stat().st_mode & 0o777 == 0o600
    assert path.parent.name == "--" + str(incoming.launch_directory)[1:].replace("/", "-") + "--"
    assert not (origin["agent_directory"] / ".git-harness-imports").exists()
    second = storage.materialize(incoming)
    assert second.session.session_id != first.session.session_id and path.read_bytes() == original
    assert first.verified is True
    assert {loss.reason: loss.count for loss in first.losses} == {
        "pi.added_model_usage_metadata": 1,
        "pi.timestamp_format_normalized": 2,
    }
    # No exact Core selector/association: sealed bytes alone are not inactivity.
    assert managed.ManagedAdapter().probe(ProbeRequest(first.session, 2)).available is None


@pytest.mark.parametrize("change", ["dry-run", "count", "last", "revision", "duplicate"])
def test_invalid_projection_is_rejected_before_any_native_file(incoming, change):
    if change == "dry-run":
        request = replace(incoming, dry_run=True)
    elif change == "count":
        request = replace(incoming, projection=replace(incoming.projection, event_count=1))
    elif change == "last":
        request = replace(incoming, projection=replace(incoming.projection, last_event_id="other"))
    elif change == "revision":
        request = replace(
            incoming, projection=replace(incoming.projection, canonical_revision=True)
        )
    else:
        request = replace(
            incoming,
            events=(incoming.events[0], incoming.events[0]),
            projection=replace(incoming.projection, last_event_id=incoming.events[0].event_id),
        )
    with pytest.raises(GitHarnessError):
        storage.materialize(request)
    folder = (
        read_context.agent_directory(incoming.environment, incoming.launch_directory) / "sessions"
    )
    assert not folder.exists()


@pytest.mark.parametrize("change", ["prefix", "leaf", "counter", "projection", "extra"])
def test_import_receipt_never_repairs_a_changed_or_malformed_origin(incoming, change):
    written = storage.materialize(incoming)
    session = written.session
    value = json.loads(session.history_context)
    if change == "prefix":
        session.history_path.write_bytes(
            session.history_path.read_bytes().replace(b"repeated", b"modified", 1)
        )
    elif change == "leaf":
        value["import"]["leaf_id"] = "ffffffff"
    elif change == "counter":
        value["import"]["byte_offset"] = True
    elif change == "projection":
        value["import"]["projection"]["event_count"] = -1
    else:
        value["import"]["extra"] = "no"
    with pytest.raises(GitHarnessError):
        storage.read_import(
            ReadHistoryRequest(replace(session, history_context=json.dumps(value)), 2)
        )


def test_extended_ownerless_file_does_not_guess_a_native_active_leaf(incoming):
    result = storage.materialize(incoming)
    path = result.session.history_path
    path.write_bytes(path.read_bytes() + b"\n")
    with pytest.raises(HistoryConflict, match="verified SDK branch"):
        storage.read_import(ReadHistoryRequest(result.session, 2))
