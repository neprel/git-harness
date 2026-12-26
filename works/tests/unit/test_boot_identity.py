"""OS boot identity remains stable across minimal-PATH child processes."""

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
    register,
)

pytestmark = pytest.mark.unit


@pytest.fixture
def registered_target(workspace, fake_harness):
    process = psutil.Process()
    target = Target(workspace.work / "agent.json", workspace.work)
    owner = RuntimeOwner("", ProcessIdentity(process.pid, process.create_time()))
    register(target, NativeSession("fake", "A", workspace.work, owner=owner), fake_harness, 1)
    return target


def test_current_os_boot_identity_is_stable_in_minimal_path(workspace):
    result = subprocess.run(
        [sys.executable, "-c", "from git_harness.session import local_boot; print(local_boot())"],
        env=workspace.environment,
        capture_output=True,
        text=True,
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


def test_real_child_cannot_revive_a_process_from_saved_registration(registered_target, workspace):
    code = """import sys
from pathlib import Path
from git_harness.session import Target, read_registration, native_session
path=Path(sys.argv[1]); target=Target(path,path.parent)
native=native_session(target,read_registration(target))
print(native.owner is None)
"""
    result = subprocess.run(
        [sys.executable, "-c", code, str(registered_target.path)],
        env=workspace.environment,
        capture_output=True,
        text=True,
        check=True,
    )
    assert result.stdout.strip() == "True"
