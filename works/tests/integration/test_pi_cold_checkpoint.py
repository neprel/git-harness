"""Real Core checkpoint/resume planning with synthetic SDK and an owned Python PID."""

import json
import sys
from dataclasses import replace

import psutil
import pytest

from git_harness.harnesses.base import LaunchRequest, ReadHistoryRequest
from git_harness.harnesses.pi import launch, managed
from git_harness.history import (
    HistoryConflict,
    HistoryStore,
    SourceIdentity,
    SyncRequest,
    synchronize,
)
from git_harness.processes import ProcessIdentity
from git_harness.session import Target, native_session, register, registered_owner
from tests.unit.test_pi_managed import scope as scope

pytestmark = pytest.mark.integration


@pytest.mark.parametrize("inactive_branch", [False, True])
def test_ended_writer_checkpoint_preserves_known_branch_and_gates_cold_resume(
    scope,
    processes,
    workspace,
    inactive_branch,
):
    session, value, file, calls = scope
    child = processes.spawn([sys.executable, "-c", "import time;time.sleep(30)"])
    process = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
    session = replace(session, owner=replace(session.owner, process=process))
    value["pid"] = child.pid
    if inactive_branch:
        extra = {
            "type": "message",
            "id": "00000006",
            "parentId": None,
            "timestamp": "2026-01-01T00:00:00.000Z",
            "message": {"role": "user", "content": "inactive branch", "timestamp": 1767225600000},
        }
        file.write_bytes(
            file.read_bytes() + json.dumps(extra, separators=(",", ":")).encode() + b"\n"
        )
    adapter = managed.ManagedAdapter()
    target = Target(workspace.work / "selected.json", workspace.work)
    data = register(target, session, adapter, 2)
    owner = registered_owner(target, data)[0]
    session = native_session(target, data, owner)
    store = HistoryStore(target)
    synchronize(store, {"pi": adapter}, workspace.environment, SyncRequest(2, enable=True))
    snapshot = store.snapshot()
    cursor = snapshot.sessions[SourceIdentity("pi", session.session_id).key].cursor
    assert cursor.branch_head == "00000005"
    assert cursor.last_record_id == ("00000006" if inactive_branch else "00000005")
    original = file.read_bytes(), store.index_path.read_bytes()
    child.terminate()
    child.wait(timeout=2)
    observed = len(calls)
    cold = adapter.read_history(ReadHistoryRequest(session, 2, cursor))
    assert cold.cursor == cursor and not cold.events
    request = LaunchRequest(workspace.work, target.path, workspace.environment, session.session_id)
    if inactive_branch:
        with pytest.raises(HistoryConflict, match="captured active branch"):
            launch.route(request)
    else:
        cwd, environment, selected_file = launch.route(request)
        assert cwd == workspace.work and selected_file == file
        assert environment[launch.native.REGISTRATION] == str(target.path)
    assert len(calls) == observed  # No SDK query, client initialization or inference.
    assert (file.read_bytes(), store.index_path.read_bytes()) == original
