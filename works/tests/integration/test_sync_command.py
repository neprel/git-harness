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
    atomic_json,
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
    # A restored offline source descriptor does not claim a live native process.
    atomic_json(
        target.path,
        {"agent_id": "fixture-source", "harness": "alpha", "alpha": {"session_id": "A"}},
    )
    monkeypatch.setitem(HARNESSES, "alpha", a)
    monkeypatch.setitem(HARNESSES, "beta", b)
    return target, a, b


def files(root):
    return {
        p: (p.is_dir(), p.stat().st_mtime_ns, p.read_bytes() if p.is_file() else None)
        for p in root.rglob("*")
    }


@pytest.mark.parametrize("harness", ["codex", "claude", "opencode", "pi", "antigravity"])
def test_native_required_data_error_ends_only_sync_command(
    context, workspace, monkeypatch, capsys, harness
):
    from pathlib import Path
    from unittest.mock import Mock

    from git_harness.harnesses.antigravity import history as agy
    from git_harness.harnesses.claude import history as claude
    from git_harness.harnesses.codex import history as codex
    from git_harness.harnesses.opencode import history as opencode
    from git_harness.harnesses.pi import history as pi
    from tests.unit.test_antigravity_history import SID as AGY_SID
    from tests.unit.test_antigravity_history import candidate, edited

    fixture = Path(__file__).parents[1] / "fixtures"
    if harness == "codex":
        rows = [
            json.loads(line)
            for line in (fixture / "codex-0.165.0/legacy.jsonl").read_bytes().splitlines()
        ]
        sid, cwd = rows[0]["payload"]["id"], Path(rows[0]["payload"]["cwd"])
        rows[0]["payload"].pop("id", None)
        rows[0]["payload"].pop("session_id", None)

        def broken():
            return codex.decode(b"".join(json.dumps(r).encode() + b"\n" for r in rows), sid, cwd)
    elif harness == "claude":
        rows = [
            json.loads(line)
            for line in (fixture / "v1/claude-2.1.209.jsonl").read_bytes().splitlines()
        ]
        sid, cwd = rows[0]["sessionId"], Path(rows[0]["cwd"])
        del rows[0]["cwd"]

        def broken():
            return claude.decode(b"".join(json.dumps(r).encode() + b"\n" for r in rows), sid, cwd)
    elif harness == "opencode":
        value = json.loads((fixture / "v1/opencode-2.0.23.json").read_bytes())
        sid, cwd = value["info"].pop("id"), Path(value["info"]["location"]["directory"])

        def broken():
            return opencode.decode(json.dumps(value).encode(), sid, cwd, native_version=None)
    elif harness == "pi":
        rows = [
            json.loads(line) for line in (fixture / "v1/pi-0.80.6.jsonl").read_bytes().splitlines()
        ]
        sid, cwd = rows[0].pop("id"), Path(rows[0]["cwd"])

        def broken():
            return pi.decode(
                b"".join(json.dumps(r).encode() + b"\n" for r in rows),
                sid,
                cwd,
                native_version=None,
                leaf_id="00000005",
            )
    else:
        data = edited(candidate(), "ALTER TABLE steps DROP COLUMN step_payload")

        def broken():
            return agy.decode(data, AGY_SID)

    target, source, _ = context
    registration = target.path.read_bytes()
    native_files = files(workspace.root / "native")
    stop = Mock(side_effect=AssertionError("unrelated workers must not be stopped"))
    monkeypatch.setattr("git_harness.processes.stop_workers", stop)
    monkeypatch.setattr(source, "read_history", lambda request: broken())
    assert main(["sync", "--target", str(target.path), "--json"]) == 6
    captured = capsys.readouterr()
    assert captured.out == "" and harness.lower() in captured.err.lower()
    assert target.path.read_bytes() == registration
    assert files(workspace.root / "native") == native_files
    stop.assert_not_called()
    assert psutil.Process().is_running()


def test_json_reports_metadata_and_structured_transfer_warning_without_stderr(context, capsys):
    target, _, b = context
    assert main(["sync", "--target", str(target.path), "--harness", "beta", "--json"]) == 0
    captured = capsys.readouterr()
    report = json.loads(captured.out)
    assert report["direction"] == "materialize" and report["source_session_id"] == "A"
    assert report["target_harness"] == "beta" and report["target_session_id"] == b.writes[0]
    assert report["added_count"] == 1 and not captured.err
    assert any("prior contents to its provider" in warning for warning in report["warnings"])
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
    assert output.out == "History synchronized. Added 1 event(s).\n"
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
        (replace(owner, agent_id="stale-hook"), 6),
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


def test_cumulative_adapter_loss_only_sync_preview_and_repeat_preserve_public_json(
    context, workspace, monkeypatch, capsys
):
    from git_harness.history import LossCounter

    target, adapter, _ = context
    original = adapter.read_history
    count = [4]

    def read(request):
        return replace(
            original(request),
            losses=(LossCounter("fixture.aux", count[0]),),
            losses_cumulative=True,
        )

    monkeypatch.setattr(adapter, "read_history", read)
    argv = ["sync", "--target", str(target.path), "--json"]
    assert main(argv) == 0
    first = json.loads(capsys.readouterr().out)
    assert first["source_omissions"] == [{"reason": "fixture.aux", "count": 4}]
    count[0] = 8
    before = files(workspace.root)
    assert main([*argv, "--dry-run"]) == 0
    preview = json.loads(capsys.readouterr().out)
    assert preview["changed"] and preview["added_count"] == 0
    assert preview["source_omissions"] == [{"reason": "fixture.aux", "count": 8}]
    assert files(workspace.root) == before
    assert main(argv) == 0
    actual = json.loads(capsys.readouterr().out)
    assert actual["added_count"] == 0 and actual["changed"]
    assert set(actual) == set(first) and "losses_cumulative" not in actual
    assert actual["source_omissions"] == preview["source_omissions"]
    before = files(workspace.root)
    assert main(argv) == 0
    repeated = json.loads(capsys.readouterr().out)
    assert not repeated["changed"] and repeated["added_count"] == 0
    assert files(workspace.root) == before


@pytest.mark.parametrize("mode", [None, 1, "cumulative"])
def test_invalid_adapter_loss_mode_refuses_without_changing_history(
    context, workspace, monkeypatch, capsys, mode
):
    target, adapter, _ = context
    argv = ["sync", "--target", str(target.path), "--json"]
    assert main(argv) == 0
    capsys.readouterr()
    before = files(workspace.root)
    original = adapter.read_history
    monkeypatch.setattr(
        adapter, "read_history", lambda request: replace(original(request), losses_cumulative=mode)
    )
    assert main(argv) == 6
    assert capsys.readouterr().out == "" and files(workspace.root) == before
