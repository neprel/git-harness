"""Actual Core counterexample for reader-only graph-v2 compatibility; no Native."""

import sys
from dataclasses import replace
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "works"))
from git_harness.harnesses.claude import history as codec
from git_harness.history import HistoryConflict, SyncRequest, synchronize
from tests.conftest import isolated_environment, workspace  # noqa: F401
from tests.unit.test_claude_channel_history import core_source, raw, records


def test_ordinary_v2_reader_upgrade_is_refused_by_core(workspace, monkeypatch):  # noqa: F811
    adapter, store, path, _ = core_source(workspace)
    rows = records(workspace.work)
    rows[0]["isMeta"] = False
    before = raw(rows)
    path.write_bytes(before)
    actual_read = adapter.read_history

    def legacy_read(request):
        result = actual_read(request)
        return replace(result, cursor=replace(result.cursor, format_version=codec._PREVIOUS_FORMAT))

    monkeypatch.setattr(adapter, "read_history", legacy_read)
    assert (
        synchronize(store, {"claude": adapter}, workspace.environment, SyncRequest(2)).added_count
        == 2
    )
    old = store.snapshot()
    monkeypatch.setattr(adapter, "read_history", actual_read)
    with pytest.raises(HistoryConflict, match="changed lineage"):
        synchronize(store, {"claude": adapter}, workspace.environment, SyncRequest(2))
    assert store.snapshot() == old and path.read_bytes() == before
