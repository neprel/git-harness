"""Stable short OS serialization without runtime directories or owner records."""

import os
import sys
from pathlib import Path

import pytest

from git_harness.errors import GitHarnessError
from git_harness.session import Target, mutation_lock

pytestmark = pytest.mark.unit


def test_anchor_is_empty_stable_and_exception_releases_without_runtime_family(tmp_path):
    target = Target(tmp_path / "agent.json", tmp_path)
    anchor = tmp_path / ".agent.json.lock"
    before = set(tmp_path.iterdir())
    with pytest.raises(RuntimeError), mutation_lock(target, 1):
        inode = anchor.stat().st_ino
        raise RuntimeError("original")
    with mutation_lock(target, 1):
        assert anchor.stat().st_ino == inode and anchor.read_bytes() == b""
    assert set(tmp_path.iterdir()) == before | {anchor}
    assert not target.runtime_directory.exists()


@pytest.mark.parametrize("kind", ["symlink", "fifo", "contents"])
def test_unsafe_anchor_refuses_before_blocking_or_overwriting(tmp_path, kind):
    target = Target(tmp_path / "agent.json", tmp_path)
    anchor = tmp_path / ".agent.json.lock"
    if kind == "symlink":
        destination = tmp_path / "owner-file"
        destination.write_text("unchanged")
        anchor.symlink_to(destination)
    elif kind == "fifo":
        os.mkfifo(anchor, 0o600)
    else:
        anchor.write_text("not a lock record")
        anchor.chmod(0o600)
    with pytest.raises((OSError, GitHarnessError)), mutation_lock(target, 0.1):
        pytest.fail("unsafe anchor acquired")
    if kind == "symlink":
        assert destination.read_text() == "unchanged"
    assert not target.runtime_directory.exists()


def test_process_death_releases_same_kernel_anchor_for_actual_waiter(workspace, processes):
    target = workspace.work / "agent.json"
    source = str(Path(__file__).parents[2] / "src")
    prelude = (
        "import sys;from pathlib import Path;"
        f"sys.path.insert(0,{source!r});"
        "from git_harness.session import Target,mutation_lock;"
        f"target=Target(Path({str(target)!r}),Path({str(workspace.work)!r}));"
    )
    first = processes.spawn([sys.executable, "-I", "-c", prelude +
                             "\nwith mutation_lock(target,3):\n print('ready',flush=True);input()"])
    assert first.stdout.readline() == b"ready\n"
    anchor = workspace.work / ".agent.json.lock"
    inode = anchor.stat().st_ino
    waiter = processes.spawn([sys.executable, "-I", "-c", prelude +
                              "\nwith mutation_lock(target,3): print('acquired',flush=True)"])
    first.terminate()
    first.wait(timeout=3)
    output, errors = waiter.communicate(timeout=5)
    assert waiter.returncode == 0 and output == b"acquired\n" and errors == b""
    assert anchor.stat().st_ino == inode and anchor.read_bytes() == b""
    assert not (workspace.work / ".agent.json.runtime").exists()
