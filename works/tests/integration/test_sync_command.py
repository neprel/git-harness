"""Public sync CLI, private shutdown ownership, and read-only planning."""

import io
import json
from contextlib import contextmanager
from dataclasses import replace

import psutil
import pytest

import git_harness.session as session
from git_harness.cli import main
from git_harness.harnesses import HARNESSES
from git_harness.harnesses.base import DiscoverResult
from git_harness.history import (
    EventKind,
    HistoryConflict,
    HistoryStore,
    MessageContent,
    PortableEvent,
    Provenance,
    Role,
    SourceIdentity,
)
from git_harness.processes import ProcessIdentity
from git_harness.session import (
    NativeSession,
    RuntimeOwner,
    Target,
    read_registration,
    register,
    registered_owner,
)
from tests.support.history_harness import HistoryHarness

pytestmark = pytest.mark.integration


@pytest.fixture
def context(workspace, monkeypatch):
    a, b = (
        HistoryHarness("alpha", workspace.root / "native"),
        HistoryHarness("beta", workspace.root / "native"),
    )
    event = PortableEvent(
        "incoming",
        Provenance("fixture", "source", 0),
        EventKind.MESSAGE,
        MessageContent("private synthetic contents 世界"),
        Role.USER,
    )
    a.create("A", (event,))
    target = Target(workspace.work / "agent.json", workspace.work)
    register(target, NativeSession("alpha", "A", workspace.work), a, 1)
    monkeypatch.setitem(HARNESSES, "alpha", a)
    monkeypatch.setitem(HARNESSES, "beta", b)
    return target, a, b


def files(root):
    return {
        p: (p.is_dir(), p.stat().st_mtime_ns, p.read_bytes() if p.is_file() else None)
        for p in root.rglob("*")
    }


def test_json_reports_metadata_without_contents_and_warns_before_transfer(context, capsys):
    target, _, b = context
    assert main(["sync", "--target", str(target.path), "--harness", "beta", "--json"]) == 0
    captured = capsys.readouterr()
    report = json.loads(captured.out)
    assert report["direction"] == "materialize" and report["source_session_id"] == "A"
    assert report["target_harness"] == "beta" and report["target_session_id"] == b.writes[0]
    assert report["added_count"] == 1 and "warning:" in captured.err
    assert "private synthetic contents" not in captured.out + captured.err
    assert read_registration(target)["harness"] == "alpha"


def test_public_dry_run_leaves_every_target_and_native_file_unchanged(context, workspace, capsys):
    target, _, b = context
    before = files(workspace.root)
    assert (
        main(["sync", "--target", str(target.path), "--harness", "beta", "--dry-run", "--json"])
        == 0
    )
    report = json.loads(capsys.readouterr().out)
    assert report["would_materialize"] and report["history_status"] == "would_enable"
    assert files(workspace.root) == before and not b.writes


def test_human_and_quiet_output_preserve_common_defaults(context, capsys):
    target, a, _ = context
    assert main(["sync", "--target", str(target.path)]) == 0
    output = capsys.readouterr()
    assert "checkpoint" in output.out and "revision 1, added 1" in output.out
    assert a.reads[0].timeout == 15
    assert main(["sync", "--target", str(target.path), "--quiet"]) == 0
    assert capsys.readouterr().out == ""


def verified_hook(context):
    target, a, _ = context
    process = psutil.Process()
    owner = RuntimeOwner("", ProcessIdentity(process.pid, process.create_time()), "hook-runtime")
    register(target, NativeSession("alpha", "A", target.launch_directory, owner=owner), a, 1)
    return registered_owner(target, read_registration(target))[0]


def test_disabled_shutdown_hook_does_not_enable_history_or_read_native(
    context, workspace, monkeypatch, capsys
):
    target, a, _ = context
    before = files(workspace.root)
    monkeypatch.setattr("sys.stdin", io.StringIO("unused disabled hook input"))
    assert main(["sync", "--target", str(target.path), "--hook", "alpha", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["direction"] == "disabled"
    assert not a.reads and files(workspace.root) == before


def test_enabled_hook_requires_exact_cached_owner_and_valid_json(context, monkeypatch, capsys):
    target, a, _ = context
    owner = verified_hook(context)
    assert main(["sync", "--target", str(target.path), "--quiet"]) == 0
    a.discover = lambda request: DiscoverResult(
        NativeSession("alpha", "A", target.launch_directory, owner=owner), ("synthetic hook proof",)
    )
    monkeypatch.setattr("sys.stdin", io.StringIO("{}"))
    assert main(["sync", "--target", str(target.path), "--hook", "alpha", "--quiet"]) == 0
    monkeypatch.setattr("sys.stdin", io.StringIO("[]"))
    assert main(["sync", "--target", str(target.path), "--hook", "alpha"]) == 2
    assert "invalid_registration" in capsys.readouterr().err


def test_late_or_unlabelled_hook_preserves_enabled_history_and_new_owner(
    context, monkeypatch, workspace
):
    target, a, _ = context
    owner = verified_hook(context)
    store = HistoryStore(target)
    store.enable()
    before = files(workspace.root)
    for changed, code in [
        (replace(owner, runtime_id="stale-hook"), 6),
        (replace(owner, agent_id=""), 5),
    ]:
        a.discover = lambda request, changed=changed: DiscoverResult(
            NativeSession("alpha", "A", target.launch_directory, owner=changed),
            ("synthetic hook proof",),
        )
        monkeypatch.setattr("sys.stdin", io.StringIO("{}"))
        assert main(["sync", "--target", str(target.path), "--hook", "alpha"]) == code
        assert files(workspace.root) == before


def test_required_hook_owner_is_rechecked_after_history_lease_acquisition(context, monkeypatch):
    from git_harness.history import SyncRequest, synchronize

    target, a, b = context
    owner = verified_hook(context)
    store = HistoryStore(target)
    store.enable()
    original = store._recover
    called = []

    original_lock = session.mutation_lock

    @contextmanager
    def changing_lock(locked_target, timeout):
        with original_lock(locked_target, timeout):
            if locked_target == store.lock_target:
                data = read_registration(target)
                data["agent_id"] = "new-owner"
                session.atomic_json(target.path, data)
            yield

    def recover():
        called.append(True)
        return original()

    monkeypatch.setattr(session, "mutation_lock", changing_lock)
    monkeypatch.setattr(store, "_recover", recover)
    with pytest.raises(HistoryConflict) as error:
        synchronize(
            store,
            {a.name: a, b.name: b},
            {},
            SyncRequest(
                1,
                enable=False,
                expected_owner=owner,
                expected_source=SourceIdentity("alpha", "A"),
                require_owner=True,
            ),
        )
    assert error.value.exit_code == 6 and called == []
