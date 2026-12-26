"""Fixture terminal association is observed, never borrowed from action endpoints."""

import os
from types import SimpleNamespace

import pytest

from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner, Target
from tests.native.claude import controller


@pytest.mark.parametrize(
    "change",
    [
        "none",
        "socket",
        "pane",
        "missing",
        "replacement",
        "dead",
        "profile",
        "cwd",
        "uid",
        "ancestry",
        "environment",
    ],
)
def test_owned_pane_uses_actual_child_environment_and_refuses_change(tmp_path, monkeypatch, change):
    from git_harness.tmux import TmuxTransport

    binary = tmp_path / "claude"
    binary.touch()
    home = tmp_path / "native-profile"
    home.mkdir()
    child = ProcessIdentity(42, 1)
    native = NativeSession(
        "claude",
        "sid",
        tmp_path,
        {"socket": "actual-native-inbox"},
        owner=RuntimeOwner("logical", child),
    )
    case = controller.Scenario.__new__(controller.Scenario)
    case.target = Target(tmp_path / "agent.json", tmp_path)
    case.home, case.socket, case.pane, case.known = home, str(tmp_path / "tmux"), 41, {41: 0.5}
    environment = {"HOME": str(home), "TMUX": case.socket + ",1,0", "TMUX_PANE": "%0"}
    queries = []
    births = iter([1, 2 if change == "replacement" else 1])
    snapshots = iter(
        [
            environment,
            {**environment, "TMUX_PANE": "%1"} if change == "environment" else environment,
        ]
    )
    process = SimpleNamespace(
        create_time=lambda: next(births),
        exe=lambda: str(binary),
        uids=lambda: SimpleNamespace(real=os.geteuid() + (1 if change == "uid" else 0)),
        cwd=lambda: str(home if change == "cwd" else tmp_path),
        environ=lambda: next(snapshots),
    )
    monkeypatch.setattr(controller.psutil, "Process", lambda pid: process)
    monkeypatch.setattr(controller.shutil, "which", lambda _: str(binary))
    monkeypatch.setattr(
        controller, "native_home", lambda _: tmp_path if change == "profile" else home
    )
    monkeypatch.setattr(controller, "process_alive", lambda _: change != "dead")
    monkeypatch.setattr(controller, "process_descends", lambda *a: change != "ancestry")

    def discover(self, actual, env, timeout):
        assert actual is native and env is environment and 0 < timeout <= 1
        queries.append(1)
        if change == "missing":
            return {}
        return {
            "tmux_socket": "foreign" if change == "socket" else case.socket,
            "tmux_pane_id": "%1" if change == "pane" else "%0",
        }

    monkeypatch.setattr(TmuxTransport, "discover_current", discover)
    before = dict(native.endpoints)
    if change == "none":
        assert case.owned_pane(native, 1) == ("%0", case.socket)
        assert queries == [1]
    else:
        with pytest.raises(AssertionError):
            case.owned_pane(native, 1)
        if change in {"dead", "profile", "cwd", "uid", "ancestry"}:
            assert not queries
    assert native.endpoints == before and not case.target.path.exists()
