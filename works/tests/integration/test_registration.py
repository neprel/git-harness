"""Synthetic adapter exercises real init/check dispatch without native clients."""

import json
from dataclasses import replace

import psutil
import pytest

from git_harness.cli import main
from git_harness.defaults import Environment
from git_harness.errors import GitHarnessError
from git_harness.harnesses import HARNESSES
from git_harness.harnesses.base import (
    Activity,
    Capability,
    DiscoverResult,
    ProbeResult,
    Unsupported,
)
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner, discover_session, resolve_target

pytestmark = pytest.mark.integration


@pytest.fixture
def registration_harness(fake_harness, monkeypatch):
    def discover(request):
        process = psutil.Process()
        return DiscoverResult(
            NativeSession(
                "fake",
                "native-A",
                request.launch_directory,
                {"socket": "/verified/current"},
                owner=RuntimeOwner("", ProcessIdentity(process.pid, process.create_time())),
            ),
            ("synthetic process identity",),
        )

    monkeypatch.setattr(fake_harness, "discover", discover)
    monkeypatch.setitem(HARNESSES, "fake", fake_harness)
    return fake_harness


def snapshot(root):
    return {str(p): (p.stat().st_mtime_ns, p.read_bytes()) for p in root.rglob("*") if p.is_file()}


def test_init_then_check_read_only_and_exit_mapping(
    workspace, registration_harness, capsys, monkeypatch
):
    assert main(["init", "--verbose"]) == 0
    assert ".harness/agent.json" in capsys.readouterr().out
    before = snapshot(workspace.work)
    assert main(["init", "--quiet"]) == 0
    capsys.readouterr()
    # A repeated init retains descriptor identity, but may rewrite atomic files.
    before = snapshot(workspace.work)
    for available, status, code in (
        (True, Activity.IDLE, 0),
        (False, Activity.OFFLINE, 3),
        (None, Activity.UNKNOWN, 5),
    ):
        monkeypatch.setattr(
            registration_harness,
            "probe",
            lambda request, a=available, s=status: ProbeResult(a, s, "test"),
        )
        assert main(["check", "--json"]) == code
        output = capsys.readouterr()
        assert not output.err
        data = json.loads(output.out)
        assert data["available"] is available and data["status"] == status
        assert data["harness"] == "fake" and data["session_id"] == "native-A"
        assert data["watchers"] == [] and data["timers"] == []
        assert data["history"]["status"] == "disabled"
        assert snapshot(workspace.work) == before
    assert main(["check", "--quiet"]) == 5
    assert capsys.readouterr().out == ""


def test_builtins_explicit_init_and_unknown_check(workspace, capsys, monkeypatch):
    monkeypatch.setenv("CODEX_THREAD_ID", "caller-not-target")
    monkeypatch.setenv("TMUX_PANE", "%123")
    assert main(["init", "--harness", "codex", "--session", "explicit-other"]) == 0
    data = json.loads((workspace.work / ".harness/agent.json").read_text())
    assert data["codex"] == {
        "session_id": "explicit-other",
        "history_cwd": str(workspace.work),
    }
    assert "tmux" not in data
    capsys.readouterr()
    before = snapshot(workspace.work)
    assert main(["check", "--json"]) == 5
    assert json.loads(capsys.readouterr().out)["available"] is None
    assert snapshot(workspace.work) == before
    assert main(["init", "--harness", "codex", "--session", "explicit-other"]) == 0
    assert json.loads((workspace.work / ".harness/agent.json").read_text()) == data


def test_custom_names_and_explicit_endpoints(workspace, monkeypatch):
    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.base import Capabilities

    # Exercise the shared explicit legacy descriptor path, independently of
    # the native OpenCode plugin's required enrollment channel.
    monkeypatch.setattr(HARNESSES["opencode"], "capabilities", Capabilities())
    monkeypatch.setenv("GIT_HARNESS_DIR", "custom")
    monkeypatch.setenv("GIT_HARNESS_FILE", "record")
    assert (
        main(
            [
                "init",
                "--harness",
                "pi",
                "--session",
                "pi-B",
                "--pi-socket",
                "/p",
                "--tmux-pane",
                "%2",
                "--tmux-socket",
                "/t",
            ]
        )
        == 0
    )
    path = workspace.work / "custom/record"
    data = json.loads(path.read_text())
    assert data["pi"] == {"session_id": "pi-B", "socket": "/p"}
    assert data["tmux"] == {"pane_id": "%2", "socket": "/t"}
    assert (
        main(
            [
                "init",
                "--target",
                "direct.json",
                "--harness",
                "opencode",
                "--session",
                "ses_C",
                "--opencode-url",
                "http://localhost:1234",
                "--no-tmux",
                "--tmux-pane",
                "%4",
            ]
        )
        == 0
    )
    direct = json.loads((workspace.work / "direct.json").read_text())
    assert direct["opencode"]["url"] == "http://localhost:1234" and "tmux" not in direct


def test_ambiguous_discovery_leaves_no_files(workspace, registration_harness, monkeypatch):
    class Second:
        name = "second"

        def discover(self, request):
            result = registration_harness.discover(request)
            return replace(result, session=replace(result.session, harness=self.name))

        def configure_options(self):
            return ()

    monkeypatch.setitem(HARNESSES, "second", Second())
    assert main(["init"]) == 6
    assert not list(workspace.work.iterdir())


def test_discovery_rejects_bad_proof_and_target(workspace, registration_harness, monkeypatch):
    target = resolve_target(".", workspace.work, Environment.from_environ({}), create=True)
    original = registration_harness.discover
    for change in ({"owner": None}, {"launch_directory": workspace.root}, {"harness": "other"}):
        monkeypatch.setattr(
            registration_harness,
            "discover",
            lambda r, c=change: replace(original(r), session=replace(original(r).session, **c)),
        )
        with pytest.raises(GitHarnessError):
            discover_session(target, {"fake": registration_harness}, {})
    monkeypatch.setattr(
        registration_harness, "discover", lambda r: replace(original(r), evidence=())
    )
    with pytest.raises(GitHarnessError):
        discover_session(target, {"fake": registration_harness}, {})
    assert not list(workspace.work.iterdir())


def test_explicit_other_session_never_inherits_discovered_endpoints(
    workspace, registration_harness
):
    assert main(["init", "--harness", "fake", "--session", "different"]) == 0
    data = json.loads((workspace.work / ".harness/agent.json").read_text())
    assert data["fake"] == {"session_id": "different", "history_cwd": str(workspace.work)}


def test_hook_requires_matching_harness_and_runtime_evidence(
    workspace, monkeypatch, registration_harness
):
    import io
    import sys

    monkeypatch.setattr(sys, "stdin", io.StringIO("{}"))
    assert main(["init", "--hook", "fake"]) == 0
    monkeypatch.setattr(sys, "stdin", io.StringIO("{}"))
    assert main(["init", "--hook", "fake", "--harness", "pi"]) == 2
    monkeypatch.setattr(sys, "stdin", io.StringIO("[]"))
    assert main(["init", "--hook", "fake"]) == 2


def test_unsupported_probe_and_saved_unknown_harness(
    workspace, registration_harness, monkeypatch, capsys
):
    assert main(["init"]) == 0
    capsys.readouterr()
    monkeypatch.setattr(
        registration_harness, "probe", lambda r: Unsupported(Capability.PROBE, "none")
    )
    assert main(["check", "--json"]) == 5
    assert json.loads(capsys.readouterr().out)["status"] == "unknown"
    monkeypatch.delitem(HARNESSES, "fake")
    assert main(["check", "--json"]) == 5
    assert json.loads(capsys.readouterr().out)["status"] == "unknown"


def test_missing_target_and_tmux_ambiguity(workspace):
    assert main(["check"]) == 2
    assert main(["init", "--tmux-socket", "/t"]) == 2
    assert not list(workspace.work.iterdir())


def test_automatic_harness_gets_its_explicit_endpoint_override(
    workspace, registration_harness, monkeypatch
):
    from git_harness.harnesses.base import Option

    monkeypatch.setattr(
        registration_harness,
        "configure_options",
        lambda: (Option("init", ("--fake-socket",), "synthetic endpoint", "path"),),
    )
    assert main(["init", "--fake-socket", "/explicit"]) == 0
    data = json.loads((workspace.work / ".harness/agent.json").read_text())
    assert data["fake"]["socket"] == "/explicit"
    assert main(["init", "--harness", "pi", "--session", "pi-B", "--fake-socket", "/wrong"]) == 2


def test_check_human_output_and_tmux_unknown(workspace, capsys):
    assert main(["init", "--harness", "pi", "--session", "pi-B", "--tmux-pane", "%7"]) == 0
    capsys.readouterr()
    before = snapshot(workspace.work)
    assert main(["check"]) == 5
    output = capsys.readouterr()
    assert not output.out and "unknown" in output.err and "pi-B" not in output.err
    assert main(["check", "--json"]) == 5
    report = json.loads(capsys.readouterr().out)
    assert report["transports"][-1] == {"name": "tmux", "available": None}
    assert snapshot(workspace.work) == before


@pytest.mark.parametrize(
    "folder,filename", [(".harness", "agent.json"), ("custom-state", "custom.json")]
)
def test_conventional_directory_target_discovery_uses_project_root(
    workspace, registration_harness, folder, filename
):
    directory = workspace.work / folder
    directory.mkdir()
    path = directory / filename
    path.write_text(
        json.dumps({"agent_id": "old", "harness": "fake", "fake": {"session_id": "native-A"}})
    )
    settings = Environment.from_environ({"GIT_HARNESS_DIR": folder, "GIT_HARNESS_FILE": filename})
    for value in (str(workspace.work), str(directory)):
        target = resolve_target(value, workspace.work, settings)
        assert target.path == path and target.launch_directory == workspace.work
        discovered = discover_session(target, {"fake": registration_harness}, {})
        assert discovered.launch_directory == workspace.work
    explicit = resolve_target(str(path), workspace.work, settings)
    assert explicit.path == path and explicit.launch_directory == directory


def test_check_rejects_selected_tmux_as_configuration_error(workspace, capsys):
    path = workspace.work / "invalid.json"
    path.write_text('{"agent_id":"a","harness":"tmux","tmux":{"pane_id":"%1"}}')
    before = snapshot(workspace.work)
    assert main(["check", "--target", str(path), "--json"]) == 2
    output = capsys.readouterr()
    assert output.out == "" and output.err.startswith("invalid_registration:")
    assert "KeyError" not in output.err
    assert snapshot(workspace.work) == before
