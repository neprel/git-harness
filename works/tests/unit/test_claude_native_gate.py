"""Portable checks of the native gate's platform boundary; never execute a client."""

import shlex
import subprocess
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

import pytest

from tests.native.claude import capsule, channel_capsule, import_capsule

pytestmark = pytest.mark.unit


@pytest.mark.parametrize("gate", [capsule, channel_capsule, import_capsule])
def test_wrong_architecture_refuses_before_manifest_or_native_lookup(monkeypatch, tmp_path, gate):
    monkeypatch.setattr(gate.platform, "machine", lambda: "unverified-architecture")
    with pytest.raises(AssertionError, match="before client lookup"):
        gate.exercise(SimpleNamespace(), monkeypatch, tmp_path / "evidence", tmp_path / "native")
    assert not (tmp_path / "evidence").exists()
    assert not (tmp_path / "native").exists()


def test_channels_requires_private_canonical_hosts_before_native_lookup(monkeypatch, tmp_path):
    actual_path = channel_capsule.Path
    monkeypatch.setattr(channel_capsule.sys, "platform", "linux")
    monkeypatch.setattr(channel_capsule.platform, "machine", lambda: "aarch64")
    monkeypatch.setattr(
        channel_capsule,
        "Path",
        lambda value: (
            SimpleNamespace(is_file=lambda: True) if value == "/.dockerenv" else actual_path(value)
        ),
    )
    monkeypatch.setattr(channel_capsule.socket, "gethostbyname", lambda host: "198.51.100.1")
    with pytest.raises(AssertionError, match="before client lookup"):
        channel_capsule.exercise(
            SimpleNamespace(), monkeypatch, tmp_path / "evidence", tmp_path / "native"
        )
    assert not (tmp_path / "evidence").exists()
    assert not (tmp_path / "native").exists()


def test_channel_map_scopes_busy_deferral_and_dispatches_nested_cycle_only_once():
    import json
    from pathlib import Path

    from tests.support.acceptance import acceptance_nodes

    product = Path(__file__).parents[2]
    cases = json.loads((product / "tests/native/acceptance.json").read_text())["clients"]["claude"][
        "cases"
    ]
    assert cases["native_delivery"] == "tests/native/test_claude.py::test_channels_existing_tui"
    assert cases["busy_queue"] == cases["native_delivery"]
    assert cases["nested_layout"] == (
        "tests/native/test_cross_harness_cycle.py::"
        "test_one_core_cycle_loads_context_and_appends_at_each_switch"
    )
    assert cases["nested_layout"] not in acceptance_nodes("claude")


@pytest.mark.parametrize(
    "entrypoint", ["controller.py", "import_controller.py", "channel_controller.py"]
)
def test_isolated_controller_support_keeps_installed_product_origin(tmp_path, entrypoint):
    import git_harness

    controller = Path(capsule.__file__).with_name(entrypoint)
    script = """import runpy,sys
from pathlib import Path
scope=runpy.run_path(sys.argv[1],run_name='bootstrap_control_only')
assert Path(sys.modules['git_harness'].__file__).resolve()==Path(sys.argv[2]).resolve()
print('isolated helper import and installed product origin verified')
"""
    result = subprocess.run(
        [sys.executable, "-I", "-B", "-c", script, str(controller), git_harness.__file__],
        cwd=tmp_path,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "isolated helper import and installed product origin verified"


@pytest.mark.parametrize("negative", [False, True])
def test_cli_positive_allowance_and_unchanged_negative_bounds(monkeypatch, tmp_path, negative):
    from tests.native.claude import controller

    calls = []

    def run(argv, **kwargs):
        calls.append((argv, kwargs.get("timeout")))
        return SimpleNamespace(returncode=0, stdout="", stderr="")

    monkeypatch.setattr(controller.subprocess, "run", run)
    case = SimpleNamespace(
        target=SimpleNamespace(path=Path("/fixture/target.json")),
        state={"cli": []},
        remaining=lambda maximum: maximum,
        started=0,
        output=tmp_path,
    )
    controller.Scenario.cli(case, "message", "fixed fixture", expected=None if negative else 0)
    assert calls[0][0][-1] == ("5s" if negative else "15s")
    assert calls[0][1] is None


@pytest.mark.parametrize("system", ["darwin", "linux"])
@pytest.mark.parametrize("phase", ["fresh", "resume", "import"])
def test_deep_evidence_root_preserves_private_socket_commands_and_original_owner(
    monkeypatch, tmp_path, system, phase
):
    from tests.native.claude import controller, import_controller

    module = import_controller.base if phase == "import" else controller
    monkeypatch.setattr(module.sys, "platform", system)
    original, previous = object(), {"controlled_original_registration": True}
    monkeypatch.setattr(module, "read_registration", lambda target: previous)
    monkeypatch.setattr(module, "registered_owner", lambda *args: (original, False))
    with tempfile.TemporaryDirectory(prefix="gh-tsp-", dir="/tmp") as private:
        work = Path(private).resolve() / "work"
        work.mkdir(mode=0o700)
        output = tmp_path / ("deep" * 35) / "evidence"
        output.mkdir(parents=True)
        calls, attached = [], []
        target = SimpleNamespace(path=work / "owned-recipient.json", launch_directory=work)
        cls = import_controller.ImportedScenario if phase == "import" else controller.Scenario
        case = cls.__new__(cls)
        case.target, case.output = target, output
        case.tmux = lambda *args, **kwargs: calls.append((args, kwargs))
        case.attach_client = lambda: attached.append(True)
        case.onboard = lambda: "controlled non-Native launch observation"
        assert case.launch(phase, resume=phase == "resume") == (
            "controlled non-Native launch observation"
        )
        expected_root = work if system == "darwin" else output
        assert Path(case.socket) == expected_root / (phase + ".sock")
        assert len(str(output / (phase + ".sock")).encode()) > 104
        if system == "darwin":
            assert len(case.socket.encode()) < 104
            assert Path(case.socket).parent.stat().st_uid == Path(private).stat().st_uid
        assert case.previous is previous and case.previous_owner is original
        assert attached == [True] and len(calls) == 3
        assert calls[0][0][0:4] == ("-f", "/dev/null", "new-session", "-d")
        assert calls[0][1] == {"create": True}
        assert calls[0][0][-3:-1] == ("-c", str(work))
        command = calls[0][0][-1]
        assert "--timeout 15s" in command
        if system == "darwin":
            argv = shlex.split(command)[1:]
            assert argv[:4] == [sys.executable, "-I", "-B", "-c"]
            assert argv[4] == module._CORE_STDERR_ENTRY
            assert Path(argv[5]) == output / (phase + "-core.stderr")
            assert Path(argv[5]).stat().st_mode & 0o777 == 0o600
            assert argv[6:11] == ["run", "--target", str(target.path), "--timeout", "15s"]
        else:
            assert "git_harness run --target" in command
        assert ("--harness claude" in command) is (phase != "resume")
        assert calls[1:] == [
            (("set-option", "-g", "status", "off"), {}),
            (("set-window-option", "-t", "only", "remain-on-exit", "on"), {}),
        ]


@pytest.mark.parametrize("kind", ["owned", "imported"])
@pytest.mark.parametrize("custom", [False, True])
def test_existing_controller_home_uses_genuine_default_or_selected_custom_profile(
    workspace, monkeypatch, kind, custom
):
    from tests.native.claude import controller, import_controller

    if custom:
        expected = workspace.root / "distinct-custom-home"
        expected.mkdir()
        monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(expected))
    else:
        expected = Path(workspace.environment["HOME"]) / ".claude"
        monkeypatch.delenv("CLAUDE_CONFIG_DIR", raising=False)
    monkeypatch.setattr(sys, "argv", ["never-execute-native", str(workspace.root / "output")])
    scenario = controller.Scenario() if kind == "owned" else import_controller.ImportedScenario()
    assert scenario.home == expected.resolve()
    assert ("CLAUDE_CONFIG_DIR" in __import__("os").environ) is custom
    assert scenario.client is None and scenario.socket is None
    assert not (workspace.root / "output").exists()


@pytest.mark.parametrize("kind", ["owned", "imported"])
@pytest.mark.parametrize("startup,pending", [(True, True), (True, False), (False, True)])
def test_existing_startup_wait_reuses_permanent_failure_only_before_registration(
    tmp_path, monkeypatch, kind, startup, pending
):
    from git_harness.session import Target
    from tests.native.claude import controller, import_controller

    target = Target(tmp_path / "owned.json", tmp_path)
    target.runtime_directory.mkdir()
    (target.runtime_directory / "diagnostics.log").write_bytes(
        b"git-harness: Claude owned startup did not confirm init: private reason\n"
    )
    cls = controller.Scenario if kind == "owned" else import_controller.ImportedScenario
    case = cls.__new__(cls)
    case.target, case.state, case.phase = target, {}, kind
    case.remaining = lambda _: None
    case.screen = lambda: {"text": "live TUI", "fields": ["1", "0", "", "2", "9", "120", "40"]}
    case.startup_pending = lambda: pending
    native = SimpleNamespace(
        owner=SimpleNamespace(process=SimpleNamespace(pid=1)),
        session_id="controlled",
        launch_directory=tmp_path,
    )
    case.view = lambda: (native, SimpleNamespace(available=True, safe_terminal=True))
    monkeypatch.setattr(controller.time, "sleep", lambda _: pytest.fail("unnecessary startup wait"))
    if startup and pending:
        with pytest.raises(RuntimeError, match="owning helper permanently refused init") as error:
            case.wait_empty(startup=startup)
        assert "private reason" not in str(error.value)
        assert case.state["owned_startup_failure"] == "claude"
    else:
        assert case.wait_empty(startup=startup) is native
        assert "owned_startup_failure" not in case.state
