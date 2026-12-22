"""Hidden paths, move endpoints and one bounded monotonic batch."""

import pytest

from git_harness.commands.watcher import PendingBatch, WatchPaths

pytestmark = pytest.mark.unit


@pytest.mark.parametrize(
    "path,expected",
    [
        ("tasks/T.md", True),
        ("tasks/.hidden/T.md", True),
        ("tasks/a/b/T.md", True),
        ("tasks/.T.md", True),
        ("tasks/T.txt", False),
        ("tasks/private/T.md", False),
        ("other/T.md", False),
    ],
)
def test_component_globs_include_hidden_and_zero_directory_double_star(workspace, path, expected):
    paths = WatchPaths(workspace.work, ("tasks/**/*.md",), ("tasks/private/**",))
    assert paths.includes(workspace.work / path) is expected


def test_single_star_does_not_cross_directories_and_literal_directory_covers_subtree(workspace):
    single = WatchPaths(workspace.work, ("tasks/*.md",))
    assert not single.includes(workspace.work / "tasks/nested/T.md")
    literal = WatchPaths(workspace.work, ("tasks",))
    assert literal.includes(workspace.work / "tasks/nested/.T.md")
    assert not literal.includes(workspace.work / "tasks-other/T.md")


def test_known_move_matches_either_nonexcluded_endpoint_and_preserves_both(workspace):
    paths = WatchPaths(workspace.work, ("tasks/**/*.md",), ("tasks/private/**",))
    assert paths.change("moved", "tasks/T.md", "archive/T.md") == {
        "type": "moved",
        "from": "tasks/T.md",
        "to": "archive/T.md",
    }
    assert paths.change("moved", "archive/T.md", "tasks/T.md")["to"] == "tasks/T.md"
    assert paths.change("moved", "tasks/private/T.md", "tasks/T.md") is not None
    assert paths.change("moved", "tasks/private/T.md", "other/T.md") is None
    assert paths.change("moved", "other/T.md", "tasks/private/T.md") is None


def test_unknown_move_and_absolute_paths(
    workspace,
):
    paths = WatchPaths(workspace.work, ("tasks/**", str(workspace.root / "outside/**")))
    assert paths.change("moved", "tasks/T.md") == {"type": "deleted", "path": "tasks/T.md"}
    assert paths.change("moved", "", "tasks/T.md") == {"type": "created", "path": "tasks/T.md"}
    outside = workspace.root / "outside/T.md"
    assert paths.change("modified", str(outside))["path"] == "../outside/T.md"
    assert paths.change("opened", "tasks/T.md") is None
    assert paths.change("moved", "", "") is None


def test_roots_follow_static_prefix_and_reconcile_missing_or_recreated_directory(workspace):
    watched = workspace.work / "tasks"
    paths = WatchPaths(workspace.work, ("tasks/**/*.md", "tasks/nested/**"))
    assert paths.roots() == (workspace.work,)
    watched.mkdir()
    assert paths.roots() == (watched,)
    watched.rmdir()
    assert paths.roots() == (workspace.work,)
    watched.mkdir()
    assert paths.roots() == (watched,)
    assert paths.patterns == ("tasks/**/*.md", "tasks/nested/**")


def change(index):
    return {"type": "modified", "path": f"tasks/{index}.md"}


def test_default_debounce_preserves_distinct_order_and_duplicate_activity_extends_delay():
    pending = PendingBatch(10, 60)
    assert pending.deadline is None and pending.take(0) is None
    pending.add(change(1), 0)
    pending.add(change(2), 2)
    pending.add(change(1), 5)
    assert pending.deadline == 15 and pending.take(14.9) is None
    batch = pending.take(15)
    assert batch.changes == (change(1), change(2))
    assert batch.payload(("tasks/**",)) == {
        "event": "fs.changed",
        "changes": [change(1), change(2)],
    }
    assert pending.deadline is None


def test_continuous_changes_cannot_extend_default_max_wait():
    pending = PendingBatch(10, 60)
    for now in range(0, 60, 5):
        pending.add(change(now), now)
    assert pending.deadline == 60 and pending.take(59) is None
    assert len(pending.take(60).changes) == 12


def test_explicit_timings_and_unicode_message():
    pending = PendingBatch(0.25, 0.1)
    pending.add({"type": "created", "path": "tasks/世界.md"}, 7)
    assert pending.take(7.09) is None
    batch = pending.take(7.1)
    assert batch.payload(("tasks/**",), "Inspect 世界")["message"] == "Inspect 世界"


def test_fifty_distinct_changes_fit_but_overflow_is_only_rescan_and_patterns():
    pending = PendingBatch(1, 5)
    for index in range(50):
        pending.add(change(index), 0)
    assert len(pending.take(1).changes) == 50
    for index in range(500):
        pending.add(change(index), 2)
    batch = pending.take(3)
    assert batch.changes == ()
    assert batch.payload(("tasks/**/*.md",)) == {
        "event": "fs.changed",
        "rescan": True,
        "paths": ["tasks/**/*.md"],
    }


def test_native_event_loss_always_requests_rescan_even_without_filtered_changes():
    pending = PendingBatch(1, 5)
    pending.rescan(1)
    pending.add(change(1), 1.5)
    batch = pending.take(2.5)
    assert batch.rescan and batch.changes == ()


def test_deferred_batch_merges_before_new_changes_without_duplicate_or_extra_pending_batch():
    pending = PendingBatch(1, 5)
    pending.add(change(1), 0)
    previous = pending.take(1)
    pending.add(change(2), 2)
    pending.add(change(1), 2)
    pending.restore(previous)
    batch = pending.take(3)
    assert batch.first == 0 and batch.last == 2
    assert batch.changes == (change(1), change(2))
    assert pending.take(10) is None


def test_merge_overflow_and_rescan_remain_bounded():
    pending = PendingBatch(1, 5)
    for index in range(30):
        pending.add(change(index), 0)
    previous = pending.take(1)
    for index in range(30, 60):
        pending.add(change(index), 2)
    pending.restore(previous)
    previous = pending.take(3)
    assert previous.rescan and previous.changes == ()
    pending.restore(previous)
    pending.add(change(99), 4)
    assert pending.take(5).rescan


def test_empty_restore_keeps_original_deadline():
    pending = PendingBatch(1, 5)
    pending.add(change(0), 0)
    batch = pending.take(1)
    pending.restore(batch)
    assert pending.deadline == 1
    assert pending.take(1) == batch


def test_output_base_is_recipient_while_multiple_patterns_resolve_from_command_cwd(
    workspace, monkeypatch
):
    recipient = workspace.work / "agents/assistant/1"
    paths = WatchPaths(
        workspace.work,
        ("tasks/**/*.md", "specs/**"),
        ("tasks/private/**", "specs/private/**"),
        output_directory=recipient,
    )
    assert paths.patterns == ("../../../specs/**", "../../../tasks/**/*.md")
    assert paths.change("moved", "tasks/世界.md", "specs/后.md") == {
        "type": "moved",
        "from": "../../../tasks/世界.md",
        "to": "../../../specs/后.md",
    }
    assert paths.change("modified", "tasks/private/T.md") is None
    import os

    monkeypatch.setattr(
        os.path, "relpath", lambda *a: (_ for _ in ()).throw(ValueError("other volume"))
    )
    assert paths.display(workspace.work / "tasks/T.md") == str(workspace.work / "tasks/T.md")
