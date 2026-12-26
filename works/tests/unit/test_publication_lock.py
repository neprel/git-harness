"""Stable short OS serialization without runtime directories or owner records."""

import os
import subprocess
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
    first = processes.spawn(
        [
            sys.executable,
            "-I",
            "-c",
            prelude + "\nwith mutation_lock(target,3):\n print('ready',flush=True);input()",
        ],
        stdin=subprocess.PIPE,
    )
    assert first.stdout.readline() == b"ready\n"
    anchor = workspace.work / ".agent.json.lock"
    inode = anchor.stat().st_ino
    waiter = processes.spawn(
        [
            sys.executable,
            "-I",
            "-c",
            prelude + "\nwith mutation_lock(target,3): print('acquired',flush=True)",
        ]
    )
    first.terminate()
    first.wait(timeout=3)
    output, errors = waiter.communicate(timeout=5)
    assert waiter.returncode == 0 and output == b"acquired\n" and errors == b""
    assert anchor.stat().st_ino == inode and anchor.read_bytes() == b""
    assert not (workspace.work / ".agent.json.runtime").exists()


def test_legacy_waiter_and_new_caller_share_inode_after_old_name_retirement(workspace, processes):
    target = Target(workspace.work / "agent.json", workspace.work)
    target.runtime_directory.mkdir(mode=0o700)
    legacy = target.runtime_directory / "mutation.lock"
    legacy.touch(mode=0o600)
    anchor = target.path.with_name("." + target.path.name + ".lock")
    source = str(Path(__file__).parents[2] / "src")
    with mutation_lock(target, 1):
        assert anchor.stat().st_ino == legacy.stat().st_ino
        old = processes.spawn(
            [
                sys.executable,
                "-I",
                "-c",
                (
                    "import os,sys,fcntl;"
                    f"fd=os.open({str(legacy)!r},os.O_RDWR);"
                    "print('opened',flush=True);fcntl.flock(fd,fcntl.LOCK_EX);"
                    "print('acquired',flush=True);input();os.close(fd)"
                ),
            ],
            stdin=subprocess.PIPE,
        )
        assert old.stdout.readline() == b"opened\n"
        legacy.unlink()
        target.runtime_directory.rmdir()
    assert old.stdout.readline() == b"acquired\n"
    prelude = (
        "import sys;from pathlib import Path;"
        f"sys.path.insert(0,{source!r});"
        "from git_harness.session import Target,mutation_lock;"
        f"target=Target(Path({str(target.path)!r}),Path({str(workspace.work)!r}));"
    )
    new = processes.spawn(
        [
            sys.executable,
            "-I",
            "-c",
            prelude + "\nprint('waiting',flush=True)"
            "\nwith mutation_lock(target,3): print('acquired',flush=True)",
        ]
    )
    assert new.stdout.readline() == b"waiting\n"
    with pytest.raises(GitHarnessError, match="busy"), mutation_lock(target, 0.03):
        pytest.fail("new caller entered while the old waiter held its original FD")
    output, errors = old.communicate(b"\n", timeout=3)
    assert old.returncode == 0 and output == b"" and errors == b""
    output, errors = new.communicate(timeout=3)
    assert new.returncode == 0 and output == b"acquired\n" and errors == b""
    assert not target.runtime_directory.exists() and anchor.read_bytes() == b""


def test_restart_after_link_retains_anchor_and_dual_different_inodes_refuse(tmp_path):
    target = Target(tmp_path / "agent.json", tmp_path)
    target.runtime_directory.mkdir(mode=0o700)
    old = target.runtime_directory / "mutation.lock"
    old.touch(mode=0o600)
    anchor = tmp_path / ".agent.json.lock"
    os.link(old, anchor)  # Simulated interruption immediately after linking.
    inode = anchor.stat().st_ino
    with mutation_lock(target, 1):
        assert anchor.stat().st_ino == old.stat().st_ino == inode
    anchor.unlink()  # Fixture only: construct the incompatible dual-anchor input.
    anchor.touch(mode=0o600)
    before = (old.stat().st_ino, anchor.stat().st_ino)
    with pytest.raises(GitHarnessError, match="different identities"), mutation_lock(target, 1):
        pytest.fail("different kernel anchors cannot authorize conversion")
    assert (old.stat().st_ino, anchor.stat().st_ino) == before


@pytest.mark.parametrize("kind", ["symlink", "fifo", "contents"])
def test_unsafe_old_anchor_never_links_or_removes_unknown_resource(tmp_path, kind):
    target = Target(tmp_path / "agent.json", tmp_path)
    target.runtime_directory.mkdir(mode=0o700)
    old = target.runtime_directory / "mutation.lock"
    if kind == "symlink":
        destination = tmp_path / "owner"
        destination.write_bytes(b"preserved")
        old.symlink_to(destination)
    elif kind == "fifo":
        os.mkfifo(old, 0o600)
    else:
        old.write_bytes(b"unknown contents")
        old.chmod(0o600)
    with (
        pytest.raises(GitHarnessError, match="legacy publication lock"),
        mutation_lock(target, 0.1),
    ):
        pytest.fail("unsafe old resource admitted")
    assert not (tmp_path / ".agent.json.lock").exists()
    assert old.is_symlink() or old.exists()
    if kind == "symlink":
        assert destination.read_bytes() == b"preserved"
