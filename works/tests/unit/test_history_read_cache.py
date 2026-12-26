"""Parent RAM data reuse follows actual file/WAL and owning branch observations."""

from dataclasses import replace
from pathlib import Path

import pytest

from git_harness.harnesses.base import (
    MissingHistory,
    ReadHistoryRequest,
    ReadHistoryResult,
    cached_history,
)
from git_harness.history import HistoryConflict, NativeCursor
from git_harness.session import NativeSession


def test_stat_wal_and_branch_change_invalidate_one_source_cache(tmp_path):
    path = tmp_path / "native.db"
    path.write_bytes(b"initial database")
    native = NativeSession("fixture", "A", tmp_path, history_path=path)
    cache, calls = {}, []
    request = ReadHistoryRequest(native, 1, poll=True, cache=cache)

    def load():
        calls.append(path.read_bytes())
        return ReadHistoryResult(native, (), NativeCursor("fixture", "A", "1", 0, "a" * 64))

    first = cached_history(request, path, load, branch="leaf-A")
    assert cached_history(request, path, load, branch="leaf-A") is first and len(calls) == 1
    Path(str(path) + "-wal").write_bytes(b"committed Native write")
    second = cached_history(request, path, load, branch="leaf-A")
    assert second is not first and len(calls) == 2
    assert cached_history(request, path, load, branch="leaf-B") is not second
    assert len(calls) == 3
    old = path.with_suffix(".old")
    path.rename(old)
    path.write_bytes(old.read_bytes())
    cached_history(request, path, load, branch="leaf-B")
    assert len(calls) == 4 and len(cache) == 1
    assert not list(tmp_path.glob("*.runtime"))


@pytest.mark.parametrize("outcome", ["error", "missing"])
def test_failed_or_missing_source_never_supplies_unchanged_cache(tmp_path, outcome):
    path = tmp_path / "native.jsonl"
    path.write_bytes(b"complete line\n")
    native = NativeSession("fixture", "A", tmp_path)
    request = ReadHistoryRequest(native, 1, poll=True, cache={})
    calls = []

    def load():
        calls.append(None)
        if outcome == "error":
            raise HistoryConflict("invalid actual source")
        return MissingHistory(native)

    for _ in range(2):
        if outcome == "error":
            with pytest.raises(HistoryConflict):
                cached_history(request, path, load)
        else:
            assert isinstance(cached_history(request, path, load), MissingHistory)
    assert len(calls) == 2 and request.cache == {}


@pytest.mark.parametrize("mode", ["explicit", "preview", "cursor"])
def test_nonpoll_preview_and_legacy_suffix_reads_do_not_reuse_cache(tmp_path, mode):
    path = tmp_path / "native.jsonl"
    path.write_bytes(b"line\n")
    native = NativeSession("fixture", "A", tmp_path)
    cursor = NativeCursor("fixture", "A", "1", 0, "a" * 64)
    request = ReadHistoryRequest(native, 1, poll=True, cache={})
    request = replace(
        request,
        poll=mode != "explicit",
        dry_run=mode == "preview",
        cursor=cursor if mode == "cursor" else None,
    )
    calls = []

    def load():
        calls.append(None)
        return ReadHistoryResult(native, (), cursor)

    cached_history(request, path, load)
    cached_history(request, path, load)
    assert len(calls) == 2 and request.cache == {}


def test_uncertain_current_branch_evicts_cached_data_without_retry(tmp_path):
    path = tmp_path / "native.jsonl"
    path.write_bytes(b"line\n")
    native = NativeSession("fixture", "A", tmp_path)
    request = ReadHistoryRequest(native, 1, poll=True, cache={})
    calls = []

    def load():
        calls.append(None)
        return ReadHistoryResult(native, (), NativeCursor("fixture", "A", "1", 0, "a" * 64))

    cached_history(request, path, load)

    def verify():
        raise HistoryConflict("actual SDK association changed")

    with pytest.raises(HistoryConflict):
        cached_history(request, path, load, verify=verify)
    assert len(calls) == 1 and request.cache == {}
