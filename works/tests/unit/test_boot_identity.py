"""OS boot identity remains stable across minimal-PATH child processes."""

import json
import subprocess
import sys

import psutil
import pytest

from git_harness.errors import GitHarnessError
from git_harness.processes import ProcessIdentity
from git_harness.session import (
    NativeSession,
    RuntimeOwner,
    Target,
    local_boot,
    read_registration,
    register,
    registered_owner,
)

pytestmark = pytest.mark.unit


@pytest.fixture
def registered_target(workspace, fake_harness):
    process = psutil.Process()
    target = Target(workspace.work / "agent.json", workspace.work)
    owner = RuntimeOwner(
        "", ProcessIdentity(process.pid, process.create_time()), "synthetic-runtime"
    )
    register(target, NativeSession("fake", "A", workspace.work, owner=owner), fake_harness, 1)
    return target


def test_current_os_boot_identity_is_stable_in_minimal_path(workspace):
    result = subprocess.run(
        [sys.executable, "-c", "from git_harness.session import local_boot; print(local_boot())"],
        env=workspace.environment,
        capture_output=True,
        text=True,
        timeout=5,
        check=True,
    )
    assert result.stdout.strip() == local_boot()


@pytest.mark.parametrize("platform_name", ["unsupported-os", "win32"])
def test_boot_proof_failure_is_uncertain(monkeypatch, platform_name):
    from git_harness import session

    monkeypatch.setattr(session.sys, "platform", platform_name)
    with pytest.raises(GitHarnessError) as error:
        session.local_boot()
    assert error.value.exit_code == 5


@pytest.mark.parametrize("boot", ["a" * 64, "os-boot-v1:malformed"])
def test_old_random_node_proof_is_unknown_not_permission_to_replace(registered_target, boot):
    from git_harness.session import _digest, atomic_json

    target = registered_target
    data = read_registration(target)
    path = target.runtime_directory / "owners.json"
    proof = json.loads(path.read_text())
    proof[_digest(data)]["boot"] = boot
    atomic_json(path, proof)
    assert registered_owner(target, data) == (None, None)


@pytest.mark.parametrize("value", ["not-a-uuid", "00000000-0000-0000-0000-000000000000"])
def test_linux_boot_source_parser_fails_closed_on_invalid_id(monkeypatch, value):
    from pathlib import Path

    from git_harness import session

    session._os_boot.cache_clear()
    monkeypatch.setattr(Path, "read_text", lambda *a, **kw: value)
    with pytest.raises(GitHarnessError) as error:
        session._os_boot("linux")
    assert error.value.exit_code == 5
    session._os_boot.cache_clear()


def test_real_child_can_verify_parent_registration(registered_target, workspace):
    code = """import sys
from pathlib import Path
from git_harness.session import Target, read_registration, registered_owner
path=Path(sys.argv[1]); target=Target(path,path.parent)
owner,alive=registered_owner(target,read_registration(target))
print(owner is not None and alive is True)
"""
    result = subprocess.run(
        [sys.executable, "-c", code, str(registered_target.path)],
        env=workspace.environment,
        capture_output=True,
        text=True,
        timeout=5,
        check=True,
    )
    assert result.stdout.strip() == "True"


def test_foreign_valid_boot_cannot_become_a_live_owner(registered_target, monkeypatch):
    from git_harness import session

    data = read_registration(registered_target)
    monkeypatch.setattr(session, "local_boot", lambda: "os-boot-v1:" + "0" * 64)
    assert registered_owner(registered_target, data) == (None, False)
