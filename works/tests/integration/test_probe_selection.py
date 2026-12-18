"""Approved CHANGE-009 selection forwarding through real generic Core paths."""

import os
import sys
from dataclasses import asdict, fields

import psutil
import pytest

from git_harness.defaults import Environment
from git_harness.delivery import DeliveryStatus, deliver
from git_harness.harnesses.base import ProbeRequest, WriteHistoryRequest
from git_harness.history import (
    EventKind,
    HistoryStore,
    MessageContent,
    PortableEvent,
    Provenance,
    Role,
    SyncRequest,
    synchronize,
)
from git_harness.launch import guard
from git_harness.processes import ProcessIdentity, WorkerSession, WorkerSpec
from git_harness.session import (
    NativeSession,
    RuntimeOwner,
    Target,
    atomic_json,
    check_registration,
    read_registration,
    register,
    registered_owner,
    resolve_target,
)
from tests.support.history_harness import HistoryHarness

pytestmark = pytest.mark.integration


class SelectedHarness(HistoryHarness):
    def __init__(self, name, root, expected):
        super().__init__(name, root)
        self.expected = expected
        self.probes = []

    def probe(self, request):
        assert request.registration_path == self.expected
        self.probes.append(request)
        return super().probe(request)


def test_default_and_third_positional_input_remain_compatible(workspace):
    native = NativeSession("fake", "A", workspace.work)
    old = ProbeRequest(native, 2, "literal input")
    assert old == ProbeRequest(native, 2, expected_input="literal input", registration_path=None)
    assert asdict(old)["expected_input"] == "literal input"
    assert asdict(old)["registration_path"] is None
    selected = ProbeRequest(native, 2, "literal input", workspace.work / "custom.json")
    assert (
        selected != old and asdict(selected)["registration_path"] == workspace.work / "custom.json"
    )
    assert [field.name for field in fields(WriteHistoryRequest)] == [
        "launch_directory",
        "environment",
        "events",
        "projection",
        "timeout",
        "dry_run",
    ]


def test_session_replacement_check_launch_and_import_receive_exact_custom_file(
    workspace, processes
):
    target = Target(workspace.work / "custom.json", workspace.work)
    alpha = SelectedHarness("alpha", workspace.root / "native", target.path)
    beta = SelectedHarness("beta", workspace.root / "native", target.path)
    alpha.create(
        "A",
        (
            PortableEvent(
                "event",
                Provenance("alpha", "A", 0),
                EventKind.MESSAGE,
                MessageContent("ordered prefix"),
                Role.USER,
            ),
        ),
    )
    adapters = {"alpha": alpha, "beta": beta}
    # A saved offline source has no live owner; adoption must probe it.
    atomic_json(
        target.path,
        {"agent_id": "saved-source", "harness": "alpha", "alpha": {"session_id": "A"}},
    )
    child = processes.spawn([sys.executable, "-c", "import time; time.sleep(60)"])
    owner = RuntimeOwner("", ProcessIdentity(child.pid, psutil.Process(child.pid).create_time()))
    native = NativeSession("alpha", "A", workspace.work, owner=owner)
    register(target, native, alpha, 2)
    assert len(alpha.probes) == 1
    check_registration(target, adapters, 2)
    assert len(alpha.probes) == 2
    child.terminate()
    child.wait(timeout=2)
    guard(target, read_registration(target), adapters, 2)
    assert len(alpha.probes) == 3
    result = synchronize(
        HistoryStore(target),
        adapters,
        workspace.environment,
        SyncRequest(2, harness="beta", enable=True),
    )
    assert result.target_session_id is not None and len(beta.probes) == 1
    assert beta.probes[0].session.owner is None
    assert not (workspace.work / ".harness/agent.json").exists()


def test_delivery_and_worker_forward_one_configured_target_per_folder(workspace):
    adapter = SelectedHarness("alpha", workspace.root / "native", None)
    process = ProcessIdentity(os.getpid(), psutil.Process().create_time())
    targets = []
    for sid in ["A", "B"]:
        folder = workspace.work / ("agent-" + sid)
        folder.mkdir()
        environment = Environment.from_environ(
            {
                **workspace.environment,
                "GIT_HARNESS_DIR": "state-" + sid,
                "GIT_HARNESS_FILE": "session-" + sid + ".json",
            }
        )
        target = resolve_target(".", folder, environment, create=True)
        targets.append(target.path)
        adapter.expected = target.path
        owner = RuntimeOwner("", process, "synthetic-" + sid)
        register(target, NativeSession("alpha", sid, folder, owner=owner), adapter, 2)
        owner = registered_owner(target, read_registration(target))[0]
        adapter.active.add(sid)
        result = deliver(target, "literal", {"alpha": adapter}, 2, expected_owner=owner)
        assert result.status is DeliveryStatus.ACCEPTED
        spec = WorkerSpec(target, "timers", owner, {}, ("synthetic-worker",))
        assert WorkerSession(spec, {"alpha": adapter}, 2, None).check().available is True
    assert [request.registration_path for request in adapter.probes] == [
        targets[0],
        targets[0],
        targets[1],
        targets[1],
    ]


def test_resolved_alias_forwarding_uses_canonical_selected_file(workspace):
    original = workspace.work / "selected.json"
    target = Target(original, workspace.work)
    adapter = SelectedHarness("alpha", workspace.root / "native", original)
    owner = RuntimeOwner("", ProcessIdentity(os.getpid(), psutil.Process().create_time()))
    register(target, NativeSession("alpha", "A", workspace.work, owner=owner), adapter, 2)
    alias = workspace.work / "alias.json"
    alias.symlink_to(original)
    selected = resolve_target(
        str(alias), workspace.work, Environment.from_environ(workspace.environment)
    )
    check_registration(selected, {"alpha": adapter}, 2)
    assert adapter.probes[-1].registration_path == original
