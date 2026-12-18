"""Run-gated cross-harness init rechecks the old native writer under its lock."""

import json
import sys
from dataclasses import asdict, replace

import psutil
import pytest

import git_harness.session as session
from git_harness.errors import GitHarnessError
from git_harness.harnesses.base import Activity, Capability, ProbeResult, Unsupported
from git_harness.processes import ProcessIdentity
from tests.support.history_harness import HistoryHarness

pytestmark = pytest.mark.integration


@pytest.fixture
def context(workspace, processes):
    target = session.Target(workspace.work / "agent.json", workspace.work)
    a, b = [HistoryHarness(name, workspace.root / "native") for name in ("alpha", "beta")]
    # Existing offline portable registration, not a current native init.
    session.atomic_json(
        target.path,
        {"agent_id": "fixture-source", "harness": "alpha", "alpha": {"session_id": "A"}},
    )
    child = processes.spawn(
        [sys.executable, "-c", "import time;import threading;threading.Event().wait()"]
    )
    process, parent = psutil.Process(child.pid), psutil.Process()
    identity = ProcessIdentity(process.pid, process.create_time())
    owner = session.RuntimeOwner("", identity, "owned-launch")
    native = session.NativeSession("beta", "B", workspace.work, owner=owner)
    intent = {
        "version": 1,
        "boot": session.local_boot(),
        "previous": session._digest(session.read_registration(target)),
        "harness": "beta",
        "session_id": "B",
        "child": asdict(identity),
        "parent": asdict(ProcessIdentity(parent.pid, parent.create_time())),
    }
    target.runtime_directory.mkdir(parents=True, exist_ok=True)
    session.atomic_json(target.runtime_directory / "launch.json", intent)
    return target, a, b, native, intent


def register(context):
    target, a, b, native, _ = context
    return session.register(target, native, b, 1, adapters={a.name: a, b.name: b})


@pytest.mark.parametrize("handoff", ["valid", "direct", "stale-child"])
def test_portable_descriptor_replacement_requires_exact_managed_handoff(context, tmp_path, handoff):
    from git_harness.history import HistoryStore, NativeCursor, SourceIdentity

    target, a, b, native, intent = context
    source = HistoryStore(session.Target(tmp_path / "source" / "agent.json", tmp_path / "source"))
    source.enable()
    with source.writer() as writer:
        writer.checkpoint(
            SourceIdentity("alpha", "A"), (), NativeCursor("alpha", "A", "synthetic", 0, "a" * 64)
        )
    receiving = HistoryStore(target)
    receiving.root.mkdir()
    receiving.index_path.write_bytes(source.index_path.read_bytes())
    assert session.portable_predecessor(target, session.read_registration(target))
    if handoff == "direct":
        (target.runtime_directory / "launch.json").unlink()
    elif handoff == "stale-child":
        intent["child"]["created_at"] += 1
        session.atomic_json(target.runtime_directory / "launch.json", intent)

    def forbidden(request):
        pytest.fail("remote provenance must not invoke a source adapter")

    a.probe = forbidden
    if handoff == "valid":
        result = register(context)
        assert result["harness"] == "beta"
        assert session.registered_owner(target, result)[0].process == native.owner.process
    else:
        before = target.path.read_bytes()
        with pytest.raises(GitHarnessError):
            register(context)
        assert target.path.read_bytes() == before


def test_valid_handoff_routes_fresh_probe_to_old_adapter_and_preserves_saved_ids(context):
    target, a, b, native, _ = context
    calls = []
    original = a.probe
    a.probe = lambda req: (calls.append(req.session), original(req))[1]
    b.probe = lambda _: pytest.fail("must not use incoming adapter for old session")
    result = register(context)
    assert result["harness"] == "beta" and result["alpha"]["session_id"] == "A"
    assert result["beta"]["session_id"] == "B" and len(calls) == 1
    assert (calls[0].harness, calls[0].session_id) == ("alpha", "A")
    assert session.registered_owner(target, result)[0].process == native.owner.process


@pytest.mark.parametrize(
    "result,code",
    [
        (ProbeResult(True, Activity.BUSY, "became active after preflight"), 6),
        (ProbeResult(None, Activity.UNKNOWN, "unknown"), 5),
        (Unsupported(Capability.PROBE, "unsupported"), 5),
        (object(), 5),
        (OSError("private marker"), 5),
        (ValueError("private marker"), 5),
    ],
)
def test_changed_native_activity_preserves_previous_descriptor(context, result, code):
    target, a, _, _, _ = context
    before = target.path.read_bytes()

    def probe(_):
        if isinstance(result, Exception):
            raise result
        return result

    a.probe = probe
    with pytest.raises(GitHarnessError) as error:
        register(context)
    assert error.value.exit_code == code and "private marker" not in str(error.value)
    assert target.path.read_bytes() == before


@pytest.mark.parametrize(
    "mode",
    [
        "previous",
        "harness",
        "session",
        "boot",
        "parent-reuse",
        "child-reuse",
        "same-process",
        "unrelated-owner",
        "invalid-child",
        "missing",
        "malformed",
    ],
)
def test_stale_or_unrelated_launch_proof_never_authorizes_probe(context, mode):
    target, a, _, native, intent = context
    if mode in {"previous", "harness", "session", "boot"}:
        key = "session_id" if mode == "session" else mode
        intent[key] = "unrelated"
    elif mode in {"parent-reuse", "child-reuse"}:
        intent[mode.split("-")[0]]["created_at"] += 1
    elif mode == "same-process":
        intent["parent"] = intent["child"]
    elif mode == "unrelated-owner":
        process = psutil.Process()
        native = replace(
            native,
            owner=replace(
                native.owner, process=ProcessIdentity(process.pid, process.create_time())
            ),
        )
        context = (*context[:3], native, intent)
    elif mode == "invalid-child":
        intent["child"] = {"pid": True, "created_at": 1}
    path = target.runtime_directory / "launch.json"
    session.atomic_json(path, intent)
    if mode == "missing":
        path.unlink()
    elif mode == "malformed":
        path.write_text("invalid json")
    a.probe = lambda _: pytest.fail("invalid handoff must not authorize old-adapter probe")
    before = target.path.read_bytes()
    with pytest.raises(GitHarnessError) as error:
        register(context)
    assert error.value.exit_code == 5 and target.path.read_bytes() == before


def test_changed_registration_during_old_probe_is_not_overwritten(context):
    target, a, _, _, _ = context

    def probe(_):
        data = session.read_registration(target)
        data["agent_id"] = "newer-owner"
        session.atomic_json(target.path, data)
        return ProbeResult(False, Activity.OFFLINE, "offline")

    a.probe = probe
    with pytest.raises(GitHarnessError) as error:
        register(context)
    assert error.value.exit_code == 6
    assert session.read_registration(target)["agent_id"] == "newer-owner"
    assert session.read_registration(target)["harness"] == "alpha"


def test_direct_cross_harness_init_still_refuses_unverified_old_owner(context):
    target, a, b, native, _ = context
    with pytest.raises(GitHarnessError) as error:
        session.register(target, native, b, 1)
    assert error.value.exit_code == 5
    assert session.read_registration(target)["harness"] == "alpha"


def test_handoff_accepts_descendant_and_rejects_sibling(context, processes):
    target, a, b, native, intent = context
    code = (
        "import subprocess,sys,psutil,json,time;"
        "p=subprocess.Popen([sys.executable,'-c',"
        "'import threading;threading.Event().wait()']);"
        "print(json.dumps({'pid':p.pid,'created_at':psutil.Process(p.pid).create_time()}),flush=True);"
        "import threading;threading.Event().wait()"
    )
    child = processes.spawn([sys.executable, "-c", code])
    descendant = ProcessIdentity(**json.loads(child.stdout.readline()))
    process = psutil.Process(child.pid)
    # Keep the old unrelated child as a sibling. It cannot represent this launch.
    unrelated = native.owner.process
    intent["child"] = asdict(ProcessIdentity(child.pid, process.create_time()))
    session.atomic_json(target.runtime_directory / "launch.json", intent)
    assert not session._launch_handoff(
        target,
        session.read_registration(target),
        replace(native, owner=replace(native.owner, process=unrelated)),
    )
    native = replace(native, owner=replace(native.owner, process=descendant))
    assert session._launch_handoff(target, session.read_registration(target), native)
    result = session.register(target, native, b, 1, adapters={a.name: a, b.name: b})
    assert session.registered_owner(target, result)[0].process == descendant


def stale_local_owner(context, processes, *, foreign_boot=False):
    target, a, _, _, intent = context
    path = target.runtime_directory / "launch.json"
    path.unlink()
    child = processes.spawn([sys.executable, "-c", "import time;time.sleep(0.1)"])
    process = psutil.Process(child.pid)
    owner = session.RuntimeOwner(
        "", ProcessIdentity(child.pid, process.create_time()), "old-runtime"
    )
    previous = session.register(
        target, session.NativeSession("alpha", "A", target.launch_directory, owner=owner), a, 1
    )
    child.wait()
    if foreign_boot:
        proofs = session._proofs(target)
        proofs[session._digest(previous)]["boot"] = "os-boot-v1:" + "0" * 64
        session.atomic_json(target.runtime_directory / "owners.json", proofs)
    assert session.registered_owner(target, previous)[1] is False
    intent["previous"] = session._digest(previous)
    session.atomic_json(path, intent)
    return previous


@pytest.mark.parametrize("foreign_boot", [False, True])
@pytest.mark.parametrize(
    "mode,code",
    [
        ("active", 6),
        ("unknown", 5),
        ("unsupported", 5),
        ("error", 5),
        ("offline", 0),
    ],
)
def test_stale_local_handoff_freshly_probes_native_after_preflight(
    context, processes, foreign_boot, mode, code
):
    from git_harness.launch import guard

    target, a, b, native, _ = context
    previous = stale_local_owner(context, processes, foreign_boot=foreign_boot)
    guard(target, previous, {a.name: a, b.name: b}, 1, ("beta", "B"))
    before = target.path.read_bytes()
    proofs = (target.runtime_directory / "owners.json").read_bytes()
    calls = []

    def probe(request):
        calls.append(request.session)
        if mode == "error":
            raise OSError("sensitive fake transport failure")
        return {
            "active": ProbeResult(True, Activity.BUSY, "became active after preflight"),
            "unknown": ProbeResult(None, Activity.UNKNOWN, "cannot verify"),
            "unsupported": Unsupported(Capability.PROBE, "unsupported"),
            "offline": ProbeResult(False, Activity.OFFLINE, "confirmed inactive"),
        }[mode]

    a.probe = probe
    if code:
        with pytest.raises(GitHarnessError) as error:
            register(context)
        assert error.value.exit_code == code and "sensitive" not in str(error.value)
        assert target.path.read_bytes() == before
        assert (target.runtime_directory / "owners.json").read_bytes() == proofs
    else:
        assert register(context)["harness"] == "beta"
    assert len(calls) == 1 and (calls[0].harness, calls[0].session_id) == ("alpha", "A")


@pytest.mark.parametrize("mode", ["wrong-session", "reused-child", "expired-parent"])
def test_stale_local_owner_does_not_bypass_invalid_run_intent(context, processes, mode):
    target, a, _, _, intent = context
    stale_local_owner(context, processes)
    if mode == "wrong-session":
        intent["session_id"] = "unrelated"
    elif mode == "reused-child":
        intent["child"]["created_at"] += 1
    else:
        intent["parent"]["created_at"] += 1
    session.atomic_json(target.runtime_directory / "launch.json", intent)
    a.probe = lambda _: pytest.fail("unverified run must fail before native proof")
    before = target.path.read_bytes()
    with pytest.raises(GitHarnessError) as error:
        register(context)
    assert error.value.exit_code == 5 and target.path.read_bytes() == before
