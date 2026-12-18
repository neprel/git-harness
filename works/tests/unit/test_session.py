"""Registration core: isolated files, OS identities, failures and contention."""

import json
import os
import stat
import sys
from dataclasses import replace

import psutil
import pytest

from git_harness import session as service
from git_harness.defaults import Environment
from git_harness.errors import GitHarnessError
from git_harness.harnesses.base import Activity, ProbeResult
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner, Target

pytestmark = pytest.mark.unit


def owner(pid=None, token="runtime-A"):
    process = psutil.Process(pid or os.getpid())
    return RuntimeOwner("", ProcessIdentity(process.pid, process.create_time()), token)


def native(workspace, **kwargs):
    return NativeSession("fake", "native-A", workspace.work, owner=owner(), **kwargs)


def descriptor(harness="fake", identifier="old-agent"):
    return {"agent_id": identifier, "harness": harness, harness: {"session_id": "native-A"}}


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data))


@pytest.mark.parametrize(
    "names",
    [
        ({}, ".harness", "agent.json"),
        ({"GIT_HARNESS_DIR": "state", "GIT_HARNESS_FILE": "session"}, "state", "session"),
    ],
)
def test_three_target_forms_precedence_and_canonical_aliases(workspace, names):
    settings, folder, filename = names
    env = Environment.from_environ(settings)
    nested = workspace.work / folder / filename
    direct = workspace.work / filename
    write(nested, descriptor())
    found = service.resolve_target(".", workspace.work, env)
    assert found == Target(nested, workspace.work)
    assert (
        service.resolve_target(str(nested), workspace.work, env).launch_directory == nested.parent
    )
    write(direct, descriptor(identifier="priority"))
    assert service.resolve_target(".", workspace.work, env).path == direct
    assert service.resolve_target(str(nested), workspace.work, env).path == nested
    link = workspace.work / "alias"
    link.symlink_to(nested)
    assert service.resolve_target(str(link), workspace.work, env).runtime_directory == (
        service.resolve_target(str(nested), workspace.work, env).runtime_directory
    )
    direct.write_text("invalid")
    with pytest.raises(GitHarnessError):
        service.read_registration(service.resolve_target(".", workspace.work, env))


@pytest.mark.parametrize("key", ["GIT_HARNESS_DIR", "GIT_HARNESS_FILE"])
@pytest.mark.parametrize("value", ["", ".", "..", "a/b", "a\\b", "\x00"])
def test_environment_invalid_components(key, value):
    with pytest.raises(GitHarnessError) as error:
        Environment.from_environ({key: value})
    assert error.value.exit_code == 2


def test_target_creation_and_missing_targets(workspace):
    env = Environment.from_environ({})
    target = service.resolve_target(".", workspace.work, env, create=True)
    assert target.path == workspace.work / ".harness/agent.json"
    assert not target.path.parent.exists()
    explicit = service.resolve_target("new.json", workspace.work, env, create=True)
    assert explicit.path == workspace.work / "new.json"
    for path, suffix in (
        (".", ".harness/agent.json"),
        ("absent", "absent/.harness/agent.json"),
        ("new.json", "new.json"),
        ("missing/a.json", "missing/a.json"),
        (".harness", ".harness/agent.json"),
        ("agent.json", "agent.json"),
    ):
        completed = service.resolve_target(path, workspace.work, env)
        assert completed.path == workspace.work / suffix
        assert not completed.path.exists()
        with pytest.raises(GitHarnessError, match="no registration"):
            service.read_registration(completed)
    for path in ("absent", "missing/a.json"):
        with pytest.raises(GitHarnessError):
            service.resolve_target(path, workspace.work, env, create=True)
    (workspace.work / ".harness/agent.json").mkdir(parents=True)
    with pytest.raises(GitHarnessError):
        service.resolve_target(".", workspace.work, env, create=True)


def test_configured_completion_is_bounded_and_frozen_without_creation(workspace):
    settings = {"GIT_HARNESS_DIR": "state", "GIT_HARNESS_FILE": "record"}
    env = Environment.from_environ(settings)
    settings.update(GIT_HARNESS_DIR="other", GIT_HARNESS_FILE="different")
    for value, result in (
        (".", "state/record"),
        ("state", "state/record"),
        ("record", "record"),
        ("absent/state", "absent/state/record"),
        ("absent/record", "absent/record"),
        ("absent/explicit.json", "absent/explicit.json"),
        ("absent", "absent/state/record"),
    ):
        assert service.resolve_target(value, workspace.work, env).path == workspace.work / result
    assert list(workspace.work.iterdir()) == []
    with pytest.raises(GitHarnessError):
        service.resolve_target("record", workspace.work, env, create=True)
    assert service.resolve_target(".", workspace.work, env, create=True).path == (
        workspace.work / "state/record"
    )
    # A first selected invalid file must not fall through to the nested registration.
    write(workspace.work / "state/record", descriptor())
    (workspace.work / "record").write_text("invalid")
    target = service.resolve_target(".", workspace.work, env)
    assert target.path == workspace.work / "record"
    with pytest.raises(GitHarnessError):
        service.read_registration(target)


@pytest.mark.parametrize(
    "directory,folder,filename",
    [
        ("project.json", ".harness", "agent.json"),
        ("1", ".harness", "1"),
        ("state", "state", "state"),
    ],
)
def test_existing_directory_precedes_filename_inference(workspace, directory, folder, filename):
    env = Environment.from_environ({"GIT_HARNESS_DIR": folder, "GIT_HARNESS_FILE": filename})
    launch = workspace.work / directory
    launch.mkdir()
    expected = launch / filename if directory == folder else launch / folder / filename
    for create in (False, True):
        assert (
            service.resolve_target(str(launch), workspace.work, env, create=create).path == expected
        )
    write(expected, descriptor())
    for create in (False, True):
        found = service.resolve_target(str(launch), workspace.work, env, create=create)
        assert found.path == expected and service.read_registration(found) == descriptor()
    if directory != folder:
        direct = launch / filename
        write(direct, descriptor(identifier="first-file"))
        found = service.resolve_target(str(launch), workspace.work, env)
        assert found.path == direct and service.read_registration(found)["agent_id"] == "first-file"


@pytest.mark.parametrize(
    "raw",
    [
        "[]",
        "null",
        "{}",
        '{"agent_id":"a","agent_id":"b"}',
        '{"agent_id":1}',
        '{"agent_id":"a","harness":"fake"}',
        '{"agent_id":"a","harness":"fake","fake":{"session_id":""}}',
    ],
)
def test_invalid_descriptors_fail_closed(workspace, raw):
    path = workspace.work / "agent.json"
    path.write_text(raw)
    with pytest.raises(GitHarnessError):
        service.read_registration(Target(path, workspace.work))


def test_non_utf8_and_bad_fields(workspace):
    target = Target(workspace.work / "agent.json", workspace.work)
    target.path.write_bytes(b"\xff")
    with pytest.raises(GitHarnessError):
        service.read_registration(target)
    for key, value in (
        ("session_id", "bad"),
        ("transports", []),
        ("tmux", {}),
        ("other", []),
        ("fake", {"session_id": "a", "url": "http://u:p@host"}),
    ):
        write(target.path, {**descriptor(), key: value})
        with pytest.raises(GitHarnessError):
            service.read_registration(target)


def test_same_runtime_idempotence_and_private_proof(workspace, fake_harness):
    target = Target(workspace.work / ".harness/agent.json", workspace.work)
    current = native(workspace, endpoints={"socket": "/private/current", "tmux_pane_id": "%7"})
    first = service.register(target, current, fake_harness, 1)
    second = service.register(target, current, fake_harness, 1)
    assert first == second
    suffix = first["agent_id"].rsplit("-", 1)[-1]
    assert len(suffix) == 4 and suffix.isalnum()
    assert set(first) == {"agent_id", "harness", "fake", "tmux"}
    assert service.registered_owner(target, first)[1] is True
    assert service.registered_owner(target, first)[0].agent_id == first["agent_id"]
    assert (target.runtime_directory / ".gitignore").read_text() == "*\n"
    assert stat.S_IMODE(target.path.stat().st_mode) == 0o600
    assert stat.S_IMODE(target.runtime_directory.stat().st_mode) == 0o700


def test_different_process_even_same_native_id_cannot_replace_live_owner(
    workspace, fake_harness, processes
):
    target = Target(workspace.work / "agent.json", workspace.work)
    current = native(workspace)
    first = service.register(target, current, fake_harness, 1)
    child = processes.spawn(
        [sys.executable, "-I", "-c", "import threading; threading.Event().wait()"]
    )
    with pytest.raises(GitHarnessError) as error:
        service.register(target, replace(current, owner=owner(pid=child.pid)), fake_harness, 1)
    assert error.value.exit_code == 6
    assert service.read_registration(target) == first


def test_stale_process_resume_replaces_label_and_preserves_all_ids(
    workspace, fake_harness, processes
):
    process = processes.spawn(
        [sys.executable, "-c", "import time; import threading;threading.Event().wait()"]
    )
    target = Target(workspace.work / "agent.json", workspace.work)
    old = replace(native(workspace), owner=owner(process.pid))
    first = service.register(target, old, fake_harness, 1)
    # Add other saved IDs before publishing a new boot-bound proof.
    first.update(
        claude={"session_id": "claude-B", "socket": "/obsolete"},
        codex={"session_id": "codex-C"},
        opencode={"session_id": "ses_D", "url": "http://localhost:1234"},
        pi={"session_id": "pi-E", "socket": "/old-pi"},
    )
    write(target.path, first)
    proof = {"boot": service.local_boot(), "owner": service.asdict(old.owner)}
    proof["owner"]["agent_id"] = first["agent_id"]
    service.atomic_json(target.runtime_directory / "owners.json", {service._digest(first): proof})
    process.terminate()
    process.wait()
    new = service.register(target, native(workspace), fake_harness, 1)
    assert new["agent_id"] != first["agent_id"]
    assert new["fake"]["session_id"] == first["fake"]["session_id"]
    assert new["claude"] == {"session_id": "claude-B"}
    assert new["codex"] == {"session_id": "codex-C"}
    assert new["opencode"] == {"session_id": "ses_D"}
    assert new["pi"] == {"session_id": "pi-E"}
    with pytest.raises(GitHarnessError) as error:
        service.register(target, old, fake_harness, 1)
    assert error.value.exit_code == 5
    assert service.read_registration(target) == new


def test_stale_pid_reuse_and_foreign_boot(workspace, fake_harness, monkeypatch):
    target = Target(workspace.work / "agent.json", workspace.work)
    first = service.register(target, native(workspace), fake_harness, 1)
    proof_path = target.runtime_directory / "owners.json"
    proofs = json.loads(proof_path.read_text())
    proofs["current"]["entry"]["owner"]["process"]["created_at"] -= 1
    write(proof_path, proofs)
    assert service.registered_owner(target, first)[1] is False
    monkeypatch.setattr(service, "local_boot", lambda: "foreign")
    assert service.registered_owner(target, first) == (None, False)


def test_failure_keeps_descriptor_and_old_proof(workspace, fake_harness, monkeypatch):
    target = Target(workspace.work / "agent.json", workspace.work)
    first = service.register(target, native(workspace), fake_harness, 1)
    original = target.path.read_bytes()
    replace_file = os.replace

    def fail(source, destination):
        if destination == target.path:
            raise OSError("simulated failure")
        replace_file(source, destination)

    monkeypatch.setattr(os, "replace", fail)
    with pytest.raises(OSError):
        service.register(
            target, native(workspace, endpoints={"socket": "changed"}), fake_harness, 1
        )
    assert target.path.read_bytes() == original
    assert service.registered_owner(target, first)[1] is True
    assert list(target.path.parent.glob(".agent.json.*")) == [target.runtime_directory]


def test_unowned_descriptor_live_unknown_and_offline(workspace, fake_harness, monkeypatch):
    target = Target(workspace.work / "agent.json", workspace.work)
    write(target.path, descriptor())
    for probe, code in (
        (ProbeResult(True, Activity.IDLE, "live"), 6),
        (ProbeResult(None, Activity.UNKNOWN, "unknown"), 5),
    ):
        monkeypatch.setattr(fake_harness, "probe", lambda request, p=probe: p)
        with pytest.raises(GitHarnessError) as error:
            service.register(target, native(workspace), fake_harness, 1)
        assert error.value.exit_code == code
    monkeypatch.setattr(
        fake_harness, "probe", lambda r: ProbeResult(False, Activity.OFFLINE, "dead")
    )
    assert service.register(target, native(workspace), fake_harness, 1)["agent_id"] != "old-agent"


def test_lock_timeout_and_os_release(workspace):
    target = Target(workspace.work / "agent.json", workspace.work)
    with service.mutation_lock(target, 1):
        with pytest.raises(GitHarnessError) as error, service.mutation_lock(target, 0.02):
            pytest.fail("second lock acquired")
        assert error.value.exit_code == 5
    with service.mutation_lock(target, 0.02):
        pass


def test_collision_retry_and_exhaustion(monkeypatch):
    values = iter(["old", "new"])
    monkeypatch.setattr(service.namer, "generate", lambda **kwargs: next(values))
    assert service._new_id("old") == "new"
    monkeypatch.setattr(service.namer, "generate", lambda **kwargs: "old")
    with pytest.raises(GitHarnessError):
        service._new_id("old")


def test_access_denied_and_dead_identity(monkeypatch):
    def denied(pid):
        raise psutil.AccessDenied(pid)

    monkeypatch.setattr(psutil, "Process", denied)
    assert service.process_alive(ProcessIdentity(1, 1)) is None


def test_ambiguous_symlink_layout_requires_direct_file(workspace):
    external = workspace.root / "external/agent.json"
    write(external, descriptor())
    (workspace.work / "agent.json").symlink_to(external)
    env = Environment.from_environ({})
    with pytest.raises(GitHarnessError) as error:
        service.resolve_target(".", workspace.work, env)
    assert error.value.exit_code == 2
    assert service.resolve_target("agent.json", workspace.work, env).path == external


def test_changed_harness_after_verified_stale_owner(workspace, fake_harness, monkeypatch):
    target = Target(workspace.work / "agent.json", workspace.work)
    current = native(workspace)
    first = service.register(target, current, fake_harness, 1)
    monkeypatch.setattr(service, "registered_owner", lambda t, d: (None, False))
    monkeypatch.setattr(fake_harness, "name", "second")
    second = service.register(target, replace(current, harness="second"), fake_harness, 1)
    assert second["agent_id"] != first["agent_id"]
    assert second["harness"] == "second"
    assert second["fake"] == first["fake"]


def test_malformed_proof_fails_closed(workspace, fake_harness):
    target = Target(workspace.work / "agent.json", workspace.work)
    first = service.register(target, native(workspace), fake_harness, 1)
    write(
        target.runtime_directory / "owners.json",
        {service._digest(first): {"boot": service.local_boot()}},
    )
    with pytest.raises(GitHarnessError):
        service.registered_owner(target, first)
    assert service.read_registration(target) == first


def test_unowned_other_harness_blocks_and_never_probes_wrong_adapter(workspace, fake_harness):
    target = Target(workspace.work / "agent.json", workspace.work)
    write(target.path, descriptor("other"))
    with pytest.raises(GitHarnessError) as error:
        service.register(target, native(workspace), fake_harness, 1)
    assert error.value.exit_code == 5


def test_lock_releases_after_actual_process_death(workspace, processes):
    import select

    target = Target(workspace.work / "agent.json", workspace.work)
    code = """
from pathlib import Path
import sys, time
from git_harness.session import Target, mutation_lock
with mutation_lock(Target(Path(sys.argv[1]), Path(sys.argv[1]).parent), 1):
    print("locked", flush=True)
    import threading;threading.Event().wait()
"""
    process = processes.spawn([sys.executable, "-c", code, str(target.path)])
    assert select.select([process.stdout], [], [])[0], "child did not acquire lock"
    assert process.stdout.readline() == b"locked\n"
    with pytest.raises(GitHarnessError), service.mutation_lock(target, 0.02):
        pytest.fail("lock acquired from a live process")
    process.terminate()
    process.wait()
    with service.mutation_lock(target, 0.1):
        pass
