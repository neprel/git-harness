"""Captured launch-tree socket lookup never enumerates unrelated processes or files."""

import os
import selectors
import socket
import subprocess
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

import psutil
import pytest

from git_harness import runtime, session
from git_harness.errors import GitHarnessError
from git_harness.processes import ProcessIdentity

pytestmark = pytest.mark.unit


@pytest.fixture
def tree(monkeypatch):
    class Process:
        def __init__(self, pid):
            self.pid = pid
            self.uid = os.geteuid()
            self.connections = []

        def uids(self):
            return SimpleNamespace(real=self.uid)

        def create_time(self):
            return self.pid / 10

        def children(self, recursive):
            assert recursive is True and self.pid == 100
            return [processes[101]]

        def net_connections(self, kind):
            assert kind == "unix"
            if isinstance(self.connections, Exception):
                raise self.connections
            return self.connections

    processes = {pid: Process(pid) for pid in (100, 101)}
    monkeypatch.setattr(psutil, "Process", lambda pid: processes[pid])
    monkeypatch.setattr(session, "process_alive", lambda identity: True)
    return processes


def connection(path, kind=socket.SOCK_STREAM):
    return SimpleNamespace(type=kind, laddr=path)


def find():
    return runtime.child_sockets(
        ProcessIdentity(100, 10),
        runtime.Budget(1),
        directory_prefix="gh-pi-",
        filename="native.sock",
    )


def test_only_kernel_reported_own_launch_tree_sockets_are_candidates(tree):
    tree[100].connections = [connection("/tmp/gh-pi-one/native.sock")]
    tree[101].connections = [
        connection("/tmp/gh-pi-two/native.sock"),
        connection("/tmp/gh-pi-two/native.sock"),
        connection("/tmp/other/native.sock"),
        connection("relative/gh-pi-x/native.sock"),
        connection("/tmp/gh-pi-one/unrelated.sock"),
        connection("/tmp/gh-pi-x/native.sock", 2),
        connection(""),
        connection(()),
    ]
    assert find() == (
        (ProcessIdentity(100, 10), runtime.Path("/tmp/gh-pi-one/native.sock")),
        (ProcessIdentity(101, 10.1), runtime.Path("/tmp/gh-pi-two/native.sock")),
    )


def test_foreign_uid_child_never_supplies_address(tree):
    tree[101].uid += 1
    tree[101].connections = [connection("/tmp/gh-pi-x/native.sock")]
    assert find() == ()


@pytest.mark.parametrize("error", [psutil.AccessDenied(101), NotImplementedError()])
def test_unsupported_or_uninspectable_tree_is_not_a_guessed_candidate(tree, error):
    tree[101].connections = error
    with pytest.raises(type(error)):
        find()


@pytest.mark.parametrize("alive", [False, None])
def test_dead_or_unknown_root_does_not_start_lookup(tree, monkeypatch, alive):
    monkeypatch.setattr(session, "process_alive", lambda _: alive)
    with pytest.raises(GitHarnessError, match="unavailable"):
        find()


def test_reused_root_pid_and_foreign_root_refuse(tree):
    tree[100].uid += 1
    with pytest.raises(GitHarnessError, match="changed"):
        find()
    tree[100].uid -= 1
    tree[100].create_time = lambda: 11
    with pytest.raises(GitHarnessError, match="changed"):
        find()


def test_root_end_during_observation_refuses_all_candidates(tree, monkeypatch):
    tree[100].connections = [connection("/tmp/gh-pi-x/native.sock")]
    observations = iter([True, True, False])
    monkeypatch.setattr(session, "process_alive", lambda _: next(observations))
    with pytest.raises(GitHarnessError, match="ended"):
        find()


def test_budget_applies_during_tree_lookup(tree):
    class Budget:
        def remaining(self):
            raise GitHarnessError("uncertain_owner", "expired", 5)

    with pytest.raises(GitHarnessError, match="expired"):
        runtime.child_sockets(
            ProcessIdentity(100, 10), Budget(), directory_prefix="gh-pi-", filename="native.sock"
        )


def test_actual_owned_python_child_socket_is_discovered_without_directory_search():
    with tempfile.TemporaryDirectory(prefix="gh-pi-") as directory:
        endpoint = Path(directory).resolve() / "native.sock"
        script = (
            "import socket,sys; s=socket.socket(socket.AF_UNIX,socket.SOCK_STREAM); "
            "s.bind(sys.argv[1]); s.listen(); print('ready',flush=True); sys.stdin.readline()"
        )
        child = subprocess.Popen(
            [sys.executable, "-c", script, str(endpoint)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
        )
        try:
            with selectors.DefaultSelector() as selector:
                selector.register(child.stdout, selectors.EVENT_READ)
                assert selector.select(timeout=3)
            assert child.stdout.readline() == "ready\n"
            identity = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
            assert runtime.child_sockets(
                identity,
                runtime.Budget(1),
                directory_prefix="gh-pi-",
                filename="native.sock",
            ) == ((identity, endpoint),)
        finally:
            child.stdin.close()
            try:
                child.wait(timeout=3)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait(timeout=3)
            child.stdout.close()
