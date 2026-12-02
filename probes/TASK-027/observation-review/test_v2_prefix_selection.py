"""Unchanged ordinary v2 branch control using its real prior decoder; no Native."""
import copy
import importlib.util
import subprocess
import shutil
import sys
from dataclasses import replace
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
GIT = shutil.which("git")
sys.path.insert(0, str(ROOT / "works"))
from git_harness.history import SyncRequest, synchronize
from tests.conftest import isolated_environment, workspace  # noqa: F401
from tests.unit.test_claude_channel_history import ASSISTANT, SID, core_source, raw, records


def previous_reader():
    name = "git_harness.harnesses.claude.review_prior_prefix"
    source = subprocess.check_output([GIT, "show", "837f819:works/src/git_harness/harnesses/claude/history.py"], cwd=ROOT)
    spec = importlib.util.spec_from_loader(name, loader=None)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(source, "git:837f819:claude/history.py", "exec"), module.__dict__)
    return module


@pytest.mark.parametrize("corrected_reader", [False, True])
def test_valid_legacy_prefix_with_unselected_channel_can_continue(workspace, monkeypatch, corrected_reader):
    old = previous_reader()
    adapter, store, path, _ = core_source(workspace)
    rows = records(workspace.work)
    rows[0]["isMeta"] = False
    rows[0]["message"]["content"] = "ordinary prior user"
    inactive = copy.deepcopy(records(workspace.work)[0])
    inactive.update(uuid="20000000-0000-4000-8000-000000000001", parentUuid=None)
    prefix = raw([*rows, inactive])
    path.write_bytes(prefix)
    actual_read = adapter.read_history

    def legacy_read(request):
        # Reuse current read-only path/origin validation, but use the actual
        # previous native decoder for both old selection and cursor validation.
        observed = actual_read(replace(request, cursor=None))
        decoded = old.decode(path.read_bytes(), SID, workspace.work, request.cursor)
        return replace(observed, events=decoded.events, cursor=decoded.cursor, losses=decoded.losses)

    monkeypatch.setattr(adapter, "read_history", legacy_read)
    assert synchronize(store, {"claude": adapter}, workspace.environment, SyncRequest(2)).added_count == 2
    before = store.snapshot()
    # Native later explicitly selects the same ordinary assistant. No channel
    # USER enters its active branch and the physical prefix is unchanged.
    after = prefix + raw([{"type": "last-prompt", "leafUuid": ASSISTANT}])
    path.write_bytes(after)
    monkeypatch.setattr(adapter, "read_history", actual_read if corrected_reader else legacy_read)
    result = synchronize(store, {"claude": adapter}, workspace.environment, SyncRequest(2))
    assert result.added_count == 0
    assert store.snapshot().events == before.events
    assert all(c.cursor.format_version == old.FORMAT for c in store.snapshot().sessions.values())
    assert path.read_bytes() == after
