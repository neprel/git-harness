"""Registration-only successor checks, Python flocks and actual Core handoff IO."""

import os
import signal
import sys
from dataclasses import asdict, replace
from types import SimpleNamespace

import psutil
import pytest

from git_harness import activation
from git_harness import launch as core_launch
from git_harness.activation import Budget
from git_harness.errors import GitHarnessError
from git_harness.harnesses.base import ProbeRequest, WriteHistoryRequest
from git_harness.harnesses.codex import api, handoff, owned, read_context, runtime, storage
from git_harness.history import ProjectionBoundary
from git_harness.processes import ProcessIdentity
from git_harness.session import (
    RuntimeOwner,
    Target,
    _digest,
    atomic_json,
    local_boot,
    native_session,
    read_registration,
    register,
)
from tests.support.fake_harness import FakeHarness

pytestmark = pytest.mark.usefixtures("codex_import_provider")


def identity(pid=None):
    process = psutil.Process(pid)
    return ProcessIdentity(process.pid, process.create_time())


def lock_record(process, info, **changes):
    values = {
        "kind": "FLOCK",
        "access": "WRITE",
        "pid": process.pid,
        "device": f"{os.major(info.st_dev):x}:{os.minor(info.st_dev):x}:{info.st_ino}",
        "start": "0",
        "end": "EOF",
        **changes,
    }
    return "lock: 1: {kind} ADVISORY {access} {pid} {device} {start} {end}\n".format(**values)


def fake_fdinfo(root, process, writer, line=None):
    directory = root / str(process.pid) / "fdinfo"
    directory.mkdir(parents=True, exist_ok=True)
    fd = directory.parent / "fd"
    fd.mkdir(exist_ok=True)
    if not (fd / "3").exists():
        (fd / "3").symlink_to(writer)
    (directory / "3").write_text(lock_record(process, writer.stat()) if line is None else line)
    return directory


@pytest.fixture
def state(workspace, processes, monkeypatch, fake_clock):
    controlled_time = SimpleNamespace(monotonic=fake_clock.monotonic)
    monkeypatch.setattr(activation, "time", controlled_time)
    monkeypatch.setattr(storage, "time", controlled_time)
    # These records intentionally exercise the Linux procfs owner proof on any
    # test host; real Darwin FD observations have separate controls.
    monkeypatch.setattr(runtime, "sys", SimpleNamespace(platform="linux"))
    source = storage.materialize(
        WriteHistoryRequest(
            workspace.work, workspace.environment, (), ProjectionBoundary(0, 0, None), 1
        )
    ).session
    directory = read_context.home(source) / "thread-writer-locks"
    directory.mkdir()
    coordinator = directory / ".coordination.lock"
    writer = directory / (source.session_id + ".lock")
    coordinator.touch()
    writer.touch()
    old = processes.spawn(
        [
            sys.executable,
            "-I",
            "-c",
            "import time;print('ready',flush=True);import threading;threading.Event().wait()",
        ]
    )
    assert old.stdout.readline().strip() == b"ready"
    old_native = replace(
        source, owner=RuntimeOwner("", identity(old.pid), "codex:" + source.session_id)
    )
    target = Target(workspace.work / "selected.json", workspace.work)
    fake = FakeHarness()
    fake.name = "codex"
    previous = register(target, old_native, fake, 1)
    old.terminate()
    old.wait()
    child = processes.spawn(
        [
            sys.executable,
            "-I",
            "-c",
            "import fcntl,signal,sys,time;f=open(sys.argv[1],'rb');fcntl.flock(f,fcntl.LOCK_EX);"
            "signal.signal(signal.SIGUSR1,lambda *args:f.close());"
            "print('ready',flush=True);import threading;threading.Event().wait()",
            str(writer),
        ]
    )
    assert child.stdout.readline().strip() == b"ready"
    process = identity(child.pid)
    candidate = replace(
        source,
        owner=RuntimeOwner("", process, "codex:" + source.session_id),
        endpoints={"socket": "/tmp/private-verified-codex/control.sock"},
    )
    proof = {
        "version": 1,
        "boot": local_boot(),
        "parent": asdict(identity()),
        "child": asdict(process),
        "previous": _digest(previous),
        "harness": "codex",
        "session_id": source.session_id,
    }
    core_launch.publish_intent(target, proof)
    calls = []
    state = SimpleNamespace(
        target=target,
        candidate=candidate,
        previous=previous,
        child=child,
        writer=writer,
        coordinator=coordinator,
        proof=proof,
        calls=calls,
        loaded=(source.session_id,),
        row=api.Thread(
            source.session_id,
            source.launch_directory,
            source.history_path,
            "idle",
            (),
            True,
            True,
            None,
            False,
        ),
        root_reads=0,
        changed=None,
        process=process,
        fdinfo=None,
    )
    monkeypatch.setattr(owned.registration, "_supported_platform", lambda: True)
    if not sys.platform.startswith("linux"):
        # Linux uses the real owned Python child's kernel FD metadata. macOS
        # supplies only that unavailable Linux syscall surface in a private tree.
        state.fdinfo = fake_fdinfo(workspace.root / "private-proc", process, writer)
        monkeypatch.setattr(
            runtime,
            "_fdinfo_directory",
            lambda incoming: (
                state.fdinfo if incoming == process else pytest.fail("known new PID only")
            ),
        )

    def facts(incoming, endpoint, cwd, home, budget, **kwargs):
        assert incoming == process and home == read_context.home(candidate)
        assert kwargs == {"selected": target.path}
        calls.append("process")

    monkeypatch.setattr(owned, "server", facts)
    monkeypatch.setattr(owned, "endpoint_identity", lambda path: "same-alias-and-physical-inodes")

    class Client:
        def __init__(self, endpoint, incoming, home, timeout):
            calls.append("peer")
            assert incoming == process and home == read_context.home(candidate)

        def __enter__(self):
            return self

        def __exit__(self, *args):
            calls.append("close")

        def loaded(self):
            state.root_reads += 1
            calls.append("root")
            if state.root_reads == 2 and state.changed:
                state.changed()
            return state.loaded

        def thread(self, sid, cwd):
            assert sid == source.session_id and cwd == source.launch_directory
            return state.row

    monkeypatch.setattr(api, "Client", Client)
    state.old = native_session(target, previous)
    return state


def adapter(state):
    return handoff.RegistrationAdapter(state.target, state.candidate, Budget(2))


def release(state):
    state.child.send_signal(signal.SIGUSR1)
    # The actual flock transition is observed without relying on a fixed sleep.
    import fcntl

    while True:
        try:
            with state.writer.open("rb") as stream:
                fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            break
        except BlockingIOError:
            import time

            time.sleep(0.002)
    if state.fdinfo:
        (state.fdinfo / "3").write_text("pos: 0\n")


def test_generic_successor_self_conflict_then_registration_only_exact_core_handoff(state):
    generic = runtime.OwnedAdapter()
    assert generic.probe(ProbeRequest(state.old, 1)).available is True
    before = state.target.path.read_bytes()
    (state.target.runtime_directory / "launch.json").unlink()
    with core_launch.launch_lease(state.target):
        core_launch.publish_intent(state.target, state.proof)
        with pytest.raises(GitHarnessError, match="reachable native session"):
            register(state.target, state.candidate, generic, 1, adapters={"codex": generic})
        assert state.target.path.read_bytes() == before
        scoped = adapter(state)
        receipt = register(
            state.target,
            state.candidate,
            scoped,
            1,
            adapters={"codex": scoped},
            return_receipt=True,
        )
    assert receipt.descriptor["agent_id"] != state.previous["agent_id"]
    assert receipt.descriptor["codex"]["session_id"] == state.candidate.session_id
    assert receipt.enrollment is None
    assert not (state.target.runtime_directory / "launch.json").exists()
    selected = native_session(state.target, read_registration(state.target))
    assert selected.owner.process == state.process
    assert selected.history_context == state.candidate.history_context
    assert state.calls == ["process", "peer", "root", "root", "process", "close"]
    # The scoped answer has not changed ordinary source writer observations.
    assert generic.probe(ProbeRequest(state.old, 1)).available is True


@pytest.mark.parametrize("old_lifetime", [True, None])
def test_alive_or_unknown_predecessor_cannot_use_successor_exception(
    state, monkeypatch, old_lifetime
):
    monkeypatch.setattr(handoff, "process_alive", lambda process: old_lifetime)
    result = adapter(state).probe(ProbeRequest(state.old, 1))
    assert result.available is None and not state.calls


@pytest.mark.parametrize("wrong", ["home", "cwd", "owner", "missing-context", "no-handoff"])
def test_wrong_or_missing_origin_owner_and_handoff_never_attribute_writer(state, workspace, wrong):
    native = state.old
    if wrong == "home":
        native = replace(native, history_context=read_context.encode(native, workspace.root))
    elif wrong == "cwd":
        native = replace(native, launch_directory=workspace.root)
    elif wrong == "owner":
        native = replace(native, owner=replace(native.owner, agent_id="changed-owner"))
    elif wrong == "missing-context":
        native = replace(native, history_context=None)
    else:
        (state.target.runtime_directory / "launch.json").unlink()
    assert adapter(state).probe(ProbeRequest(native, 1)).available is None
    assert not state.calls


@pytest.mark.parametrize(
    "root_change", ["wrong-sid", "unloaded", "readonly", "ephemeral", "subagent", "no-local-path"]
)
def test_candidate_root_countercases_never_use_local_writer_exception(state, root_change):
    if root_change == "wrong-sid":
        state.loaded = ("01900000-0000-7000-8000-000000000002",)
    elif root_change == "unloaded":
        state.loaded = ()
    else:
        changes = {
            "readonly": {"direct_input": False},
            "ephemeral": {"ephemeral": True},
            "subagent": {"parent_id": "other"},
            "no-local-path": {"path": None},
        }
        state.row = replace(state.row, **changes[root_change])
    assert adapter(state).probe(ProbeRequest(state.old, 1)).available is None


def test_loaded_inmemory_style_root_without_current_candidate_flock_is_unknown(state):
    release(state)
    assert state.child.poll() is None  # Metadata may still describe a loaded root.
    assert runtime.OwnedAdapter().probe(ProbeRequest(state.old, 1)).available is False
    result = adapter(state).probe(ProbeRequest(state.old, 1))
    assert result.available is None


def test_other_pid_holding_same_sid_cannot_be_attributed_to_loaded_candidate(state, processes):
    release(state)
    child = processes.spawn(
        [
            sys.executable,
            "-I",
            "-c",
            "import fcntl,sys,time;f=open(sys.argv[1],'rb');fcntl.flock(f,fcntl.LOCK_EX);"
            "print('ready',flush=True);import threading;threading.Event().wait()",
            str(state.writer),
        ]
    )
    assert child.stdout.readline().strip() == b"ready"
    assert runtime.OwnedAdapter().probe(ProbeRequest(state.old, 1)).available is True
    assert adapter(state).probe(ProbeRequest(state.old, 1)).available is None


@pytest.mark.parametrize(
    "changed", ["root-unloaded", "descriptor", "intent", "endpoint", "new-process"]
)
def test_successor_or_core_changes_after_writer_check_refuse_without_repair(
    state, monkeypatch, changed
):
    before = state.target.path.read_bytes()

    def change():
        if changed == "root-unloaded":
            state.loaded = ()
        elif changed == "descriptor":
            atomic_json(state.target.path, {**state.previous, "agent_id": "newer-owner"})
        elif changed == "intent":
            atomic_json(
                state.target.runtime_directory / "launch.json", {**state.proof, "previous": "wrong"}
            )
        elif changed == "endpoint":
            monkeypatch.setattr(owned, "endpoint_identity", lambda path: "replacement")
        else:
            state.child.terminate()
            state.child.wait()

    state.changed = change
    result = adapter(state).probe(ProbeRequest(state.old, 1))
    assert result.available is None
    if changed == "descriptor":
        assert read_registration(state.target)["agent_id"] == "newer-owner"
    else:
        assert state.target.path.read_bytes() == before


def test_wrong_peer_refuses_before_native_writer_attribution(state, monkeypatch):
    def wrong(*args):
        raise api.APIError("wrong peer")

    monkeypatch.setattr(api, "Client", wrong)
    assert adapter(state).probe(ProbeRequest(state.old, 1)).available is None
    assert state.calls == ["process"]


@pytest.mark.parametrize("change", ["kind", "read", "pid", "inode", "range", "fd-target"])
def test_exact_kernel_flock_owner_shape_is_required(state, workspace, monkeypatch, change):
    info = state.writer.stat()
    values = {
        "kind": {"kind": "POSIX"},
        "read": {"access": "READ"},
        "pid": {"pid": state.process.pid + 1},
        "inode": {
            "device": f"{os.major(info.st_dev):x}:{os.minor(info.st_dev):x}:{info.st_ino + 1}"
        },
        "range": {"start": "1"},
        "fd-target": {},
    }
    directory = fake_fdinfo(
        workspace.root / "controlled-proc",
        state.process,
        state.writer,
        lock_record(state.process, info, **values[change]),
    )
    if change == "fd-target":
        other = workspace.root / "other-inode"
        other.touch()
        link = directory.parent / "fd" / "3"
        link.unlink()
        link.symlink_to(other)
    monkeypatch.setattr(
        runtime,
        "_fdinfo_directory",
        lambda incoming: (
            directory if incoming == state.process else pytest.fail("known candidate only")
        ),
    )
    assert (
        runtime.writer_active(state.candidate, Budget(1), expected_process=state.process) is False
    )
    assert runtime.writer_active(state.old, Budget(1)) is True


def test_fd_metadata_scan_has_deadline_and_finite_inventory(state, monkeypatch):
    class Inventory:
        def iterdir(self):
            return iter([SimpleNamespace(name="not-an-fd")] * 4097)

    monkeypatch.setattr(runtime, "_fdinfo_directory", lambda process: Inventory())
    with pytest.raises(api.APIError, match="bounded"):
        runtime.writer_active(state.candidate, Budget(1), expected_process=state.process)
    with pytest.raises(GitHarnessError, match="time budget"):
        runtime.writer_active(state.candidate, Budget(0), expected_process=state.process)


@pytest.mark.parametrize("change", [None, "writer", "coordinator"])
def test_darwin_successor_observation_keeps_coordinator_and_namespace_fences(
    state, monkeypatch, change
):
    import fcntl

    monkeypatch.setattr(runtime, "sys", SimpleNamespace(platform="darwin"))
    observed = []

    def writer(info, process, budget):
        assert process == state.process
        assert (info.st_dev, info.st_ino) == (
            state.writer.stat().st_dev,
            state.writer.stat().st_ino,
        )
        assert state.calls.count("process") == 1  # Exact server already checked.
        with state.coordinator.open("rb") as coordinate, pytest.raises(BlockingIOError):
            fcntl.flock(coordinate, fcntl.LOCK_EX | fcntl.LOCK_NB)
        observed.append(True)
        if change:
            path = getattr(state, change)
            path.rename(path.with_name(path.name + ".old"))
            path.touch()
        return True

    monkeypatch.setattr(runtime, "_darwin_fd_owned", writer)
    result = adapter(state).probe(ProbeRequest(state.old, 1))
    assert observed == [True]
    assert result.available is (False if change is None else None)
    assert state.calls.count("process") == (2 if change is None else 1)


def test_registration_exception_is_not_installed_in_public_or_ordinary_adapters():
    from git_harness.harnesses import HARNESSES

    assert type(HARNESSES["codex"]) is runtime.Adapter
    assert not HARNESSES["codex"].capabilities.activation_ownership
    assert not hasattr(runtime.OwnedAdapter(), "candidate")


def historical_boot(state, *, coincident_process=False):
    import json

    from git_harness.session import registered_owner

    path = state.target.runtime_directory / "owners.json"
    proofs = json.loads(path.read_text())
    entry = proofs[_digest(state.previous)]
    different = "os-boot-v1:" + ("b" if local_boot().endswith("a" * 64) else "a") * 64
    entry["boot"] = different
    slot = entry["native_contexts"]["codex"]
    slot["boot"] = different
    if coincident_process:
        entry["owner"]["process"] = asdict(state.process)
        slot["owner"]["process"] = asdict(state.process)
    atomic_json(path, proofs)
    state.old = native_session(state.target, state.previous)
    assert state.old.owner is None
    assert registered_owner(state.target, state.previous) == (None, False)
    return path


def test_different_boot_resumes_without_reviving_or_inspecting_historical_pid(state, monkeypatch):
    from git_harness.session import registered_owner

    historical_boot(state, coincident_process=True)
    # A historical raw PID/birth can equal the incoming current-boot process.
    # That data is not restored as a current RuntimeOwner or consulted for liveness.
    monkeypatch.setattr(
        handoff,
        "process_alive",
        lambda process: pytest.fail("historical PID must not be inspected"),
    )
    scoped = adapter(state)
    assert scoped.probe(ProbeRequest(state.old, 1)).available is False
    assert state.old.owner is None
    assert registered_owner(state.target, state.previous) == (None, False)
    result = register(state.target, state.candidate, scoped, 1, adapters={"codex": scoped})
    assert result["agent_id"] != state.previous["agent_id"]
    assert native_session(state.target, result).owner.process == state.process
    assert state.old.owner is None


def test_historical_boot_is_not_writer_inactivity_without_new_candidate_flock(state):
    historical_boot(state)
    release(state)
    assert adapter(state).probe(ProbeRequest(state.old, 1)).available is None
    assert state.old.owner is None


def test_changed_historical_owner_is_refused_even_with_same_none_false_and_descriptor(state):
    import json

    from git_harness.session import registered_owner

    path = historical_boot(state)

    def change():
        proofs = json.loads(path.read_text())
        entry = proofs[_digest(state.previous)]
        entry["owner"]["process"]["pid"] += 10000
        entry["native_contexts"]["codex"]["owner"]["process"]["pid"] += 10000
        atomic_json(path, proofs)
        assert registered_owner(state.target, state.previous) == (None, False)

    state.changed = change
    before = state.target.path.read_bytes()
    assert adapter(state).probe(ProbeRequest(state.old, 1)).available is None
    assert state.target.path.read_bytes() == before and state.old.owner is None
    assert registered_owner(state.target, state.previous) == (None, False)


@pytest.mark.parametrize(
    "invalid",
    [
        "missing-proof",
        "missing-slot",
        "invalid-boot",
        "slot-boot",
        "slot-owner",
        "slot-target",
        "same-boot-none",
    ],
)
def test_different_boot_requires_exact_current_original_slot_and_never_repairs_authority(
    state, invalid
):
    import json

    from git_harness.processes import stop_workers

    path = historical_boot(state)
    proofs = json.loads(path.read_text())
    key = _digest(state.previous)
    entry = proofs[key]
    slot = entry["native_contexts"]["codex"]
    if invalid == "missing-proof":
        del proofs[key]
    elif invalid == "missing-slot":
        del entry["native_contexts"]
    elif invalid == "invalid-boot":
        entry["boot"] = slot["boot"] = "old-unverified-boot"
    elif invalid == "slot-boot":
        slot["boot"] = local_boot()
    elif invalid == "slot-owner":
        slot["owner"]["runtime_id"] = "different-original-owner"
    elif invalid == "slot-target":
        slot["target"] = str(state.target.path.with_name("different.json"))
    else:
        entry["boot"] = slot["boot"] = local_boot()
    atomic_json(path, proofs)
    before = path.read_bytes()
    assert adapter(state).probe(ProbeRequest(state.old, 1)).available is None
    assert state.old.owner is None and path.read_bytes() == before
    # Optional origin or a historical proof never becomes a new explicit-stop gate.
    assert stop_workers(state.target, 1) == []
