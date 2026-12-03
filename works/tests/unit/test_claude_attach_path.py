"""The ordinary fixture attaches with its same explicit PATH tool, before any child."""

from pathlib import Path
from types import SimpleNamespace

import pytest

from tests.native.claude import channel_controller, controller, import_controller

pytestmark = pytest.mark.unit


class StopBeforeChild(Exception):
    pass


@pytest.mark.parametrize("module", [controller, import_controller.base])
def test_attach_resolves_explicit_path_and_preserves_remaining_arguments(
    monkeypatch, tmp_path, module
):
    folder = tmp_path / "private tool path"
    folder.mkdir()
    tool = folder / "tmux"
    tool.write_text("#!/bin/sh\nexit 0\n")
    tool.chmod(0o700)
    monkeypatch.setenv("PATH", str(folder))
    monkeypatch.setenv("TERM", "dumb")
    seen = []

    def view(argv, environment, cwd):
        seen.append((argv, environment, cwd))
        raise StopBeforeChild

    monkeypatch.setattr(channel_controller, "View", view)
    case = SimpleNamespace(
        client=None,
        socket=str(tmp_path / "private.sock"),
        target=SimpleNamespace(launch_directory=tmp_path),
    )
    with pytest.raises(StopBeforeChild):
        module.Scenario.attach_client(case)
    argv, environment, cwd = seen[0]
    assert argv == [str(tool), "-u", "-N", "-S", case.socket, "attach-session", "-t", "only"]
    assert environment["PATH"] == str(folder) and environment["TERM"] == "xterm-256color"
    assert cwd == tmp_path and case.client is None


@pytest.mark.parametrize("path", [None, "", "empty_directory"])
def test_missing_fixture_tool_fails_before_view_or_fork(monkeypatch, tmp_path, path):
    if path is None:
        monkeypatch.delenv("PATH", raising=False)
    else:
        monkeypatch.setenv("PATH", "" if not path else str(tmp_path))
    calls = []
    monkeypatch.setattr(channel_controller, "View", lambda *args: calls.append(args))
    case = SimpleNamespace(client=None, target=SimpleNamespace(launch_directory=tmp_path))
    with pytest.raises(RuntimeError, match="unavailable in the fixture PATH"):
        controller.Scenario.attach_client(case)
    assert not calls and case.client is None


def test_available_linux_fixture_tool_keeps_prior_absolute_argv(monkeypatch, tmp_path):
    monkeypatch.setenv("PATH", "/usr/bin:/bin")
    lookup = []

    def which(name, *, path):
        lookup.append((name, path))
        return "/usr/bin/tmux"

    monkeypatch.setattr(controller.shutil, "which", which)
    argv_seen = []

    def view(argv, *_):
        argv_seen.append(argv)
        raise StopBeforeChild

    monkeypatch.setattr(channel_controller, "View", view)
    case = SimpleNamespace(
        client=None,
        socket="/private-fixture/only.sock",
        target=SimpleNamespace(launch_directory=Path("/private-fixture")),
    )
    with pytest.raises(StopBeforeChild):
        controller.Scenario.attach_client(case)
    assert lookup == [("tmux", "/usr/bin:/bin")]
    assert argv_seen[0][0] == "/usr/bin/tmux"
