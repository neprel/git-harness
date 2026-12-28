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


@pytest.mark.parametrize("expected_status", ["idle", "busy"])
def test_channels_readiness_waits_for_required_activity_while_live_input_is_unknown(
    tmp_path, monkeypatch, expected_status
):
    import json

    from tests.native.claude import channel_controller

    descriptor = {"agent_id": "fixture-owner"}
    native = SimpleNamespace(harness="claude", session_id="fixture-session")
    case = channel_controller.Scenario.__new__(channel_controller.Scenario)
    case.target = SimpleNamespace(path=tmp_path / "agent.json")
    case.report = {"original_descriptor": descriptor}
    case.view = SimpleNamespace(status=None, pump=lambda: None)
    case.remaining = lambda: None
    case.selected = lambda: native
    monkeypatch.setattr(channel_controller, "read_registration", lambda _: descriptor)
    sequence = [
        (None, "unknown", 5),
        (False, "offline", 3),
        (True, "unknown", 0),
        (True, "waiting", 0),
        (True, "busy" if expected_status == "idle" else "idle", 0),
        (True, expected_status, 0),
    ]
    observations, pending = [], iter(sequence)

    def core(*arguments, expected):
        assert arguments == ("check", "--json") and expected is None
        available, status, exit_code = next(pending)
        observations.append((available, status, exit_code))
        value = {
            "target": str(case.target.path),
            "agent_id": descriptor["agent_id"],
            "harness": native.harness,
            "session_id": native.session_id,
            "available": available,
            "status": status,
        }
        return subprocess.CompletedProcess(arguments, exit_code, json.dumps(value), "")

    case.core = core
    case.wait_ready(native, expected_status=expected_status)
    assert observations == sequence  # Unknown activity is not readiness or a failure.


@pytest.mark.parametrize(
    "available,status,exit_code",
    [(None, "unknown", 0), (False, "offline", 0), (True, "unknown", 5), (True, "PRIVATE", 0)],
)
def test_channels_readiness_still_rejects_invalid_public_check_results(
    tmp_path, monkeypatch, available, status, exit_code
):
    import json

    from tests.native.claude import channel_controller

    descriptor = {"agent_id": "fixture-owner"}
    native = SimpleNamespace(harness="claude", session_id="fixture-session")
    case = channel_controller.Scenario.__new__(channel_controller.Scenario)
    case.target = SimpleNamespace(path=tmp_path / "agent.json")
    case.report = {"original_descriptor": descriptor}
    case.view = SimpleNamespace(status=None, pump=lambda: None)
    case.remaining = lambda: None
    case.selected = lambda: native
    monkeypatch.setattr(channel_controller, "read_registration", lambda _: descriptor)
    value = {
        "target": str(case.target.path),
        "agent_id": descriptor["agent_id"],
        "harness": native.harness,
        "session_id": native.session_id,
        "available": available,
        "status": status,
    }
    case.core = lambda *a, **kw: subprocess.CompletedProcess(a, exit_code, json.dumps(value), "")
    with pytest.raises(AssertionError):
        case.wait_ready(native)


def mcp_menu(selected=2):
    from tests.native.claude import controller

    return "\n".join(
        (
            "New MCP server found in this project: git-harness",
            *[
                ("❯ " if index == selected else "") + option
                for index, option in enumerate(controller._MANAGED_MCP_OPTIONS)
            ],
            "Enter to confirm · Esc to cancel",
        )
    )


@pytest.mark.parametrize("selected", [0, 1, 2])
def test_scoped_ordinary_fixture_does_not_automate_an_unexpected_approval_menu(selected):
    from tests.native.claude import controller

    actions = []
    case = SimpleNamespace(case="ordinary", state={}, keys=lambda *args: actions.append(args))
    with pytest.raises(RuntimeError, match="project MCP approval did not apply"):
        controller.managed_mcp_consent(mcp_menu(selected), case)
    assert not actions


@pytest.mark.parametrize("method", ["onboard", "wait_screen"])
def test_onboarding_observation_loops_surface_existing_mock_error_before_more_input(
    tmp_path, method
):
    from tests.native.claude import controller

    case = controller.Scenario.__new__(controller.Scenario)
    case.output, case.state = tmp_path, {}
    (tmp_path / "unexpected-request").touch()
    case.screen = lambda: pytest.fail("mock failure must be checked before further observations")
    with pytest.raises(RuntimeError, match="unknown mock request"):
        case.onboard() if method == "onboard" else case.wait_screen(lambda row: False)


def test_selection_observation_stops_on_actual_pane_exit(tmp_path):
    from tests.native.claude import controller

    case = controller.Scenario.__new__(controller.Scenario)
    case.output = tmp_path
    case.screen = lambda: {"fields": ["pid", "1"], "text": ""}
    with pytest.raises(RuntimeError, match="Core/native ended"):
        case.wait_screen(lambda row: False)


@pytest.mark.parametrize("current", [False, True])
@pytest.mark.parametrize("selected_yes", [False, True])
def test_owned_onboarding_observes_current_and_legacy_trust_choice(
    monkeypatch, current, selected_yes
):
    from tests.native.claude import controller

    root = Path("/generated/private/work")
    header = "Trust this folder?" if current else "Accessing workspace:"
    affirmative = "❯ Yes, I trust this folder"
    negative = "❯ No, exit" if current else "❯ 2. No, exit"
    choice = affirmative if selected_yes else negative + "\n  Yes, I trust this folder"
    frames = iter(
        [
            {"text": f"{header}\n{root}\n{choice}", "fields": ["pid", "0"]},
            {"text": "normal startup", "fields": ["pid", "0"]},
        ]
    )
    case = controller.Scenario.__new__(controller.Scenario)
    case.remaining = lambda maximum: maximum
    case.target = SimpleNamespace(launch_directory=root)
    case.state = {}
    case.screen = lambda: next(frames)
    actions, verified, readiness = [], [], []
    case.keys = lambda *args: actions.append(args)

    def verify_selected(predicate):
        assert predicate({"text": f"{header}\n{root}\n{affirmative}"})
        assert not predicate({"text": f"{header}\n{root}\n{negative}"})
        verified.append(True)

    case.wait_screen = verify_selected
    case.wait_empty = lambda **kwargs: readiness.append(kwargs) or "verified-owned-ready"
    monkeypatch.setattr(controller.time, "sleep", lambda seconds: None)
    assert case.onboard() == "verified-owned-ready"
    expected = (
        [] if selected_yes else [("select-generated-workspace-trust", "Down" if current else "Up")]
    )
    assert actions == [*expected, ("confirm-generated-workspace-trust", "Enter")]
    assert verified == ([] if selected_yes else [True])
    assert readiness == [{"startup": True}]
    assert case.state["failure_observation"]["trust_action_sent"]


@pytest.mark.parametrize("header", ["Trust this folder?", "Accessing workspace:"])
def test_owned_onboarding_refuses_trust_for_another_directory(monkeypatch, header):
    from tests.native.claude import controller

    case = controller.Scenario.__new__(controller.Scenario)
    case.remaining = lambda maximum: maximum
    case.target = SimpleNamespace(launch_directory=Path("/generated/private/work"))
    case.state = {}
    case.screen = lambda: {
        "text": f"{header}\n/another/work\n❯ No, exit\nYes, I trust this folder",
        "fields": ["pid", "0"],
    }
    actions = []
    case.keys = lambda *args: actions.append(args)
    with pytest.raises(AssertionError):
        case.onboard()
    assert actions == []


@pytest.mark.parametrize(
    "text",
    [
        "Trust this folder?\n/generated/private/work\n❯ No, exit",
        "Accessing workspace:\n/generated/private/work\n❯ No, exit",
        "/generated/private/work\n❯ No, exit\nYes, I trust this folder",
    ],
)
def test_owned_onboarding_requires_header_and_affirmative_before_any_key(text):
    from tests.native.claude import controller

    case = controller.Scenario.__new__(controller.Scenario)
    case.remaining = lambda maximum: maximum
    case.target = SimpleNamespace(launch_directory=Path("/generated/private/work"))
    case.state = {}
    case.screen = lambda: {"text": text, "fields": ["pid", "1"]}
    actions = []
    case.keys = lambda *args: actions.append(args)
    with pytest.raises(RuntimeError, match="Core launch ended before ordinary startup"):
        case.onboard()
    assert actions == []


@pytest.mark.parametrize("gate", [capsule, channel_capsule, import_capsule])
def test_wrong_architecture_refuses_before_manifest_or_native_lookup(monkeypatch, tmp_path, gate):
    monkeypatch.setattr(gate.platform, "machine", lambda: "unverified-architecture")
    with pytest.raises(AssertionError, match="before client lookup"):
        gate.exercise(SimpleNamespace(), monkeypatch, tmp_path / "evidence", tmp_path / "native")
    assert not (tmp_path / "evidence").exists()
    assert not (tmp_path / "native").exists()


@pytest.fixture
def idle_mcp_case(tmp_path, monkeypatch):
    import json

    from tests.native.claude import controller

    project = tmp_path / ".claude"
    project.mkdir()
    settings = project / "settings.json"
    settings.write_text(
        '{"disabledMcpjsonServers":["unrelated-server"],"enabledMcpjsonServers":["git-harness"]}'
    )
    entry = {
        "command": sys.executable,
        "args": ["-I", "-B", "-m", "git_harness.harnesses.claude.channel_server"],
    }
    declaration = tmp_path / ".mcp.json"
    declaration.write_text(json.dumps({"mcpServers": {}}))
    native = SimpleNamespace(
        owner=SimpleNamespace(
            agent_id="original",
            runtime_id="claude-owned-v1:controlled",
            process=SimpleNamespace(pid=123, created_at=1),
        ),
        harness="claude",
        launch_directory=tmp_path,
        session_id="10000000-0000-4000-8000-000000000001",
        endpoints={"socket": "/tmp/owned-inbox.sock"},
        history_path=None,
        runtime_context=None,
    )
    from git_harness.harnesses.claude import read_context

    native.history_context = read_context.encode(native, tmp_path)
    descriptor = {
        "agent_id": "original",
        "harness": "claude",
        "claude": {"session_id": native.session_id, **native.endpoints},
    }
    case = controller.Scenario.__new__(controller.Scenario)
    case.remaining = lambda maximum: maximum
    case.target, case.state = SimpleNamespace(launch_directory=tmp_path), {}
    case.home, case.output = tmp_path, tmp_path
    case.phase = "fresh"
    monkeypatch.setattr(
        controller.psutil,
        "Process",
        lambda pid: SimpleNamespace(
            cmdline=lambda: ["claude"],
            environ=lambda: {
                "DISABLE_TELEMETRY": "1",
                "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
            },
        ),
    )
    actions = []
    case.native_command = lambda text: actions.append(("command", text))
    case.keys = lambda *args: actions.append(args)
    case.wait_empty = lambda: native
    case.view = lambda: (
        native,
        SimpleNamespace(available=True, status="idle", safe_terminal=False),
    )
    frame = {
        "text": "MCP servers\ngit-harness-tools · project · disabled\n"
        "git-harness · Connected · 0 tools\nEsc to close"
    }

    def observe(predicate):
        assert predicate(frame)
        return frame

    case.wait_screen = observe
    monkeypatch.setattr(controller, "read_registration", lambda _: descriptor)
    monkeypatch.setattr(controller, "current_session", lambda *args, **kwargs: native)
    monkeypatch.setattr(controller, "process_alive", lambda *args: True)
    return SimpleNamespace(
        case=case,
        native=native,
        actions=actions,
        settings=settings,
        declaration=declaration,
        entry=entry,
        frame=frame,
    )


def test_channel_proof_uses_current_native_probe_without_a_screen_or_model_turn(idle_mcp_case):
    fixture = idle_mcp_case
    fixture.case.wait_screen = lambda *_: pytest.fail("terminal screen is not Channel proof")
    fixture.case.verify_managed_inbox(fixture.native)
    assert not fixture.actions
    assert fixture.case.state["managed_inbox"]["fresh"] == {
        "legacy_channel_absent": True,
        "native_probe_idle": True,
        "development_channel_absent": True,
        "consent_ui_coverage": False,
    }


@pytest.mark.parametrize("change", ["foreign_entry", "ended_native", "missing_socket"])
def test_inbox_proof_requires_selected_owned_socket_and_legacy_cleanup(idle_mcp_case, change):
    import json

    fixture = idle_mcp_case
    if change == "foreign_entry":
        fixture.entry["args"][-1] = "unrelated.module"
        fixture.declaration.write_text(json.dumps({"mcpServers": {"git-harness": fixture.entry}}))
    elif change == "ended_native":
        fixture.native.owner = None
    else:
        fixture.native.endpoints.clear()
    with pytest.raises(AssertionError):
        fixture.case.verify_managed_inbox(fixture.native)
    assert not fixture.actions


@pytest.mark.parametrize(
    "settings",
    [
        {},
        {"disabledMcpjsonServers": ["git-harness"]},
        {"enabledMcpjsonServers": ["unrelated"]},
        {"enableAllProjectMcpServers": True},
    ],
)
def test_inbox_does_not_borrow_or_require_channel_mcp_approval(idle_mcp_case, settings):
    import json

    fixture = idle_mcp_case
    fixture.settings.write_text(json.dumps(settings))
    before = fixture.settings.read_bytes()
    fixture.case.verify_managed_inbox(fixture.native)
    assert fixture.settings.read_bytes() == before and not fixture.actions


@pytest.mark.parametrize(
    "available,status,safe", [(None, "unknown", False), (True, "busy", False), (True, "idle", True)]
)
def test_historical_connected_status_cannot_replace_current_native_idle(
    idle_mcp_case, available, status, safe
):
    fixture = idle_mcp_case
    fixture.case.historical_output = fixture.frame["text"]
    fixture.case.view = lambda: (
        fixture.native,
        SimpleNamespace(available=available, status=status, safe_terminal=safe),
    )
    with pytest.raises(AssertionError):
        fixture.case.verify_managed_inbox(fixture.native)
    assert not fixture.actions and not fixture.case.state.get("managed_inbox")


def test_channel_probe_cannot_adopt_a_changed_runtime(idle_mcp_case):
    fixture = idle_mcp_case
    fixture.case.view = lambda: (SimpleNamespace(owner=object(), session_id="replacement"), None)
    with pytest.raises(AssertionError):
        fixture.case.verify_managed_inbox(fixture.native)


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
    previous = {"controlled_original_registration": True}
    monkeypatch.setattr(module, "read_registration", lambda target: previous)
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
        assert case.previous is previous and not hasattr(case, "previous_owner")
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
    (target.path.parent / "diagnostics.log").write_bytes(
        b"git-harness: Claude owned startup did not confirm init: private reason\n"
    )
    cls = controller.Scenario if kind == "owned" else import_controller.ImportedScenario
    case = cls.__new__(cls)
    case.target, case.state, case.phase = target, {}, kind
    case.remaining = lambda _: None
    case.screen = lambda: {"text": "live TUI", "fields": ["1", "0", "", "2", "9", "120", "40"]}
    case.startup_pending = lambda observed=None: pending
    native = SimpleNamespace(
        owner=SimpleNamespace(process=SimpleNamespace(pid=1)),
        session_id="controlled",
        launch_directory=tmp_path,
        endpoints={"socket": "/tmp/owned-inbox.sock"},
    )
    case.view = lambda **kwargs: (
        native,
        SimpleNamespace(available=True, status="idle", safe_terminal=False),
    )
    monkeypatch.setattr(controller.time, "sleep", lambda _: pytest.fail("unnecessary startup wait"))
    if startup and pending:
        with pytest.raises(RuntimeError, match="owning helper permanently refused init") as error:
            case.wait_empty(startup=startup)
        assert "private reason" not in str(error.value)
        assert case.state["owned_startup_failure"] == "claude"
    else:
        assert case.wait_empty(startup=startup) is native
        assert "owned_startup_failure" not in case.state


@pytest.mark.parametrize(
    "change",
    [
        "current",
        "absent",
        "duplicate",
        "target",
        "home",
        "cwd",
        "sid",
        "mode",
        "root-birth",
        "ended",
        "argv0",
        "extra-entry",
    ],
)
def test_pending_launch_matches_exact_actual_helper_without_saved_receipt(
    workspace,
    processes,
    monkeypatch,
    change,
):
    import os

    import psutil

    from git_harness.processes import ProcessIdentity
    from git_harness.session import Target
    from tests.native.claude import controller

    target = Target(workspace.work / "selected.json", workspace.work)
    parent = psutil.Process()
    home = workspace.root / "claude-profile"
    home.mkdir()
    sid = "10000000-0000-4000-8000-000000000001"
    binary = Path(sys.executable).resolve()
    script = "import os,threading;"
    if change == "cwd":
        script += "os.chdir(" + repr(str(workspace.root)) + ");"
    script += "print('ready',flush=True);threading.Event().wait()"
    prefix = (sys.executable, "-I", "-c", script)
    argv = (
        *prefix,
        str(target.path) + (".other" if change == "target" else ""),
        str(workspace.work),
        str(binary),
        "20000000-0000-4000-8000-000000000002" if change == "sid" else sid,
        "new" if change == "mode" else "resume",
    )
    if change == "argv0":
        argv = (str(Path(sys.executable).with_name("foreign-python")), *argv[1:])
    elif change == "extra-entry":
        argv = (*argv, "foreign-entry")
    monkeypatch.setattr(controller, "installed_invocation", lambda **kwargs: prefix)
    monkeypatch.setattr(controller.shutil, "which", lambda name: str(binary))
    children = []
    if change != "absent":
        for _ in range(2 if change == "duplicate" else 1):
            previous = workspace.environment.get("CLAUDE_CONFIG_DIR")
            workspace.environment["CLAUDE_CONFIG_DIR"] = str(
                workspace.root if change == "home" else home,
            )
            try:
                child = processes.spawn(argv, executable=parent.exe())
            finally:
                if previous is None:
                    del workspace.environment["CLAUDE_CONFIG_DIR"]
                else:
                    workspace.environment["CLAUDE_CONFIG_DIR"] = previous
            assert child.stdout.readline() == b"ready\n"
            children.append(child)
    if change == "ended":
        children[0].terminate()
        children[0].wait(timeout=2)
    from tests.native.claude import import_controller

    if change == "current":
        monkeypatch.setattr(import_controller.base, "installed_invocation", lambda **kwargs: prefix)
    scenario = import_controller.ImportedScenario if change == "current" else controller.Scenario
    case = scenario.__new__(scenario)
    case.target, case.state, case.pane, case.home = target, {}, os.getpid(), home
    case.previous = {"harness": "claude", "claude": {"session_id": sid}}
    if change == "current":
        case.import_sid = sid
    case.known = {parent.pid: parent.create_time() + (1 if change == "root-birth" else 0)}
    tracked = []
    case.track = lambda pid, birth: tracked.append(ProcessIdentity(pid, birth))
    target.runtime_directory.mkdir()
    retired = target.runtime_directory / "launch.json"
    retired.write_text('{"foreign":true}')
    original = retired.read_bytes()
    if change == "current":
        assert case.pending_launch() is True
        actual = psutil.Process(children[0].pid)
        assert tracked == [ProcessIdentity(actual.pid, actual.create_time())]
    else:
        with pytest.raises(RuntimeError, match="unique current helper"):
            case.pending_launch()
        assert not tracked
    assert retired.read_bytes() == original and not target.path.exists()


@pytest.mark.parametrize("acknowledged", [True, False])
def test_managed_channels_development_choice_requires_fresh_departure_once(tmp_path, acknowledged):
    from tests.native.claude import controller

    case = controller.Scenario.__new__(controller.Scenario)
    case.target, case.phase, case.state = SimpleNamespace(launch_directory=tmp_path), "fresh", {}
    frame = {
        "text": (
            "WARNING: Loading development channels\n"
            "1. I am using this for local development\n2. Exit"
        )
    }
    actions = []
    case.keys = lambda *args: actions.append(args)

    def wait(predicate):
        assert not predicate(frame)
        assert not predicate({"text": "unrelated different text"})
        assert predicate({"text": "? for shortcuts"})
        if not acknowledged:
            raise RuntimeError("controlled no fresh acknowledgement")

    case.wait_screen = wait
    if acknowledged:
        assert case.development_consent(frame)
        assert case.state["managed_channels_consent"] == ["fresh"]
        # The same stale warning cannot authorize another keypress.
        assert case.development_consent(frame)
    else:
        with pytest.raises(RuntimeError, match="no fresh acknowledgement"):
            case.development_consent(frame)
        assert not case.state.get("managed_channels_consent")
    assert actions == [("normal-local-development-consent-once", "1")]


@pytest.mark.parametrize(
    "failure",
    [
        "none",
        "ready",
        "exit",
        "project",
        "unknown",
        "owner",
        "descriptor",
        "primary-cleanup",
        "model",
        "gateway",
    ],
)
@pytest.mark.parametrize("default_profile", [False, True])
def test_fresh_preparation_requires_native_decision_normal_exit_and_no_product_config(
    workspace, tmp_path, monkeypatch, failure, default_profile
):
    import json
    import os

    from git_harness.harnesses.claude import metadata
    from git_harness.session import Target
    from tests.native.claude import channel_controller, controller

    home = (
        Path(workspace.environment["HOME"]) / ".claude"
        if default_profile
        else workspace.root / "custom-native-claude"
    )
    home.mkdir(exist_ok=True)
    if default_profile:
        monkeypatch.delenv("CLAUDE_CONFIG_DIR", raising=False)
    else:
        monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(home))
    decision_path = (
        Path(workspace.environment["HOME"]) / ".claude.json"
        if default_profile
        else home / ".claude.json"
    )
    target = Target(workspace.work / "owned-recipient.json", workspace.work)
    binary = workspace.bin / "claude"
    binary.write_text("never executed")
    sid = "37000000-0000-4000-8000-000000000001"
    actions = []
    monkeypatch.setenv("HOME", workspace.environment["HOME"])
    wire = json.loads(Path(capsule.__file__).with_name("wire.json").read_text())
    monkeypatch.setenv("ANTHROPIC_MODEL", "unknown" if failure == "model" else wire["model"])
    monkeypatch.setenv("ANTHROPIC_BASE_URL", "http://127.0.0.1:4321")
    (home / "settings.json").write_text(
        json.dumps(
            {
                "forceLoginMethod": "gateway",
                "forceLoginGatewayUrl": "http://127.0.0.1:4322"
                if failure == "gateway"
                else "http://127.0.0.1:4321",
            }
        )
    )
    monkeypatch.setattr(controller.shutil, "which", lambda _: str(binary))

    class View:
        status = None
        pid = 900001
        birth = 1.0

        def __init__(self, argv, environment, cwd):
            assert argv == [str(binary)] and cwd == workspace.work
            assert not target.path.exists() and not (cwd / ".claude").exists()
            decision_path.write_text(
                json.dumps(
                    {
                        "unknown": {"preserve": True},
                        "projects": {
                            str(cwd) if failure != "project" else "/unrelated": {
                                "hasTrustDialogAccepted": True
                            }
                        },
                    }
                )
            )
            (home / "sessions").mkdir()
            (home / "sessions/900001.json").write_text(json.dumps({"sessionId": sid}))

        def screen(self):
            return "❯/exit"

        def pump(self):
            pass

        def close(self):
            actions.append("close")
            if failure == "primary-cleanup":
                raise OSError("synthetic cleanup failure")
            return self.status is None

    class Consent:
        def __init__(self, output, binary):
            self.view = None
            self.report = {}

        def onboard(self, *, ordinary):
            assert ordinary
            self.onboard_steps = {"trust"}
            return failure not in {"ready", "primary-cleanup"}

        def remaining(self, *args):
            pass

        def action(self, name, raw, expected=None):
            if expected is not None:
                assert expected("❯/exit") and not expected("permission modal")
            actions.append((name, raw))
            if name == "submit-native-exit":
                self.view.status = 5 if failure == "exit" else 0
                if failure == "descriptor":
                    target.path.write_text("{}")

        def wait(self, predicate):
            assert predicate()

        def save(self):
            actions.append("save")

    monkeypatch.setattr(channel_controller, "View", View)
    monkeypatch.setattr(channel_controller, "Scenario", Consent)
    monkeypatch.setattr(channel_controller, "process_alive", lambda *args: False)
    monkeypatch.setattr(
        controller.psutil,
        "Process",
        lambda _: SimpleNamespace(
            create_time=lambda: 2.0 if failure == "owner" else 1.0,
            exe=lambda: str(binary),
            cwd=lambda: str(workspace.work),
            uids=lambda: SimpleNamespace(real=os.geteuid()),
        ),
    )
    monkeypatch.setattr(
        metadata,
        "observe",
        lambda *args: SimpleNamespace(status="unknown" if failure == "unknown" else "idle"),
    )
    if failure != "none":
        with pytest.raises((AssertionError, KeyError)) as captured:
            controller.prepare_native_project(target, home, tmp_path / "evidence")
        if failure in {"model", "gateway"}:
            assert actions == []
        else:
            assert actions[-2:] == ["close", "save"]
        if failure == "primary-cleanup":
            assert isinstance(captured.value, AssertionError)
            assert "cleanup also raised OSError" in captured.value.__notes__[0]
        return
    preparation_sid, decision = controller.prepare_native_project(
        target, home, tmp_path / "evidence"
    )
    assert preparation_sid == sid and decision == decision_path.read_bytes()
    assert json.loads(decision)["unknown"] == {"preserve": True}
    assert not target.path.exists() and not (workspace.work / ".mcp.json").exists()
    assert actions == [
        ("type-native-exit", b"/exit"),
        ("submit-native-exit", b"\r"),
        "close",
        "save",
    ]
    with pytest.raises(AssertionError):
        controller.prepare_native_project(target, home, tmp_path / "second-evidence")


@pytest.mark.parametrize("failure", ["prepare", "mutation", "same-sid", "none"])
def test_standard_case_prepares_before_product_config_and_requires_distinct_fresh_sid(
    workspace, tmp_path, monkeypatch, failure
):
    from git_harness.session import Target
    from tests.native.claude import controller

    home = workspace.root / "custom-native-claude"
    home.mkdir()
    monkeypatch.setenv("HOME", workspace.environment["HOME"])
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(home))
    native = home / ".claude.json"
    target = Target(workspace.work / "owned-recipient.json", workspace.work)
    calls = []

    class StopAfterFresh(Exception):
        pass

    def prepare(observed_target, observed_home, output):
        assert observed_target == target and observed_home == home
        assert not (workspace.work / ".claude").exists() and not target.path.exists()
        calls.append("prepare")
        if failure == "prepare":
            raise ValueError("native preparation failed")
        native.write_bytes(b'{"native":"preserve"}')
        return "prep-sid", native.read_bytes()

    def configure(directory, environment):
        calls.append("configure")
        assert directory == workspace.work
        if failure == "mutation":
            native.write_bytes(b"{}")

    def launch(phase):
        calls.append(phase)
        return SimpleNamespace(
            session_id="prep-sid" if failure == "same-sid" else "fresh-sid",
            owner=SimpleNamespace(agent_id="fixture-agent"),
        )

    def reached_channel(native):
        calls.append("channel")
        raise StopAfterFresh

    case = SimpleNamespace(
        target=target,
        home=home,
        output=tmp_path,
        state={},
        launch=launch,
        verify_managed_inbox=reached_channel,
    )
    monkeypatch.setattr(controller, "prepare_native_project", prepare)
    monkeypatch.setattr(capsule, "configure_managed_project", configure)
    expected = (
        ValueError
        if failure == "prepare"
        else StopAfterFresh
        if failure == "none"
        else AssertionError
    )
    with pytest.raises(expected):
        controller.Scenario.run(case)
    assert (
        calls
        == {
            "prepare": ["prepare"],
            "mutation": ["prepare", "configure"],
            "same-sid": ["prepare", "configure", "fresh"],
            "none": ["prepare", "configure", "fresh", "channel"],
        }[failure]
    )


@pytest.mark.parametrize(
    "change",
    ["none", "absent", "nonzero", "false-exit", "forced", "descriptor", "same-sid", "invalid"],
)
def test_model_gate_requires_positive_preparation_and_distinct_managed_session(tmp_path, change):
    import json

    state = {
        "native_preparation": {
            "normal_exit": 0,
            "forced_cleanup": False,
            "descriptor_absent": True,
            "managed_sid_distinct": True,
        }
    }
    key_values = {
        "nonzero": ("normal_exit", 5),
        "false-exit": ("normal_exit", False),
        "forced": ("forced_cleanup", True),
        "descriptor": ("descriptor_absent", False),
        "same-sid": ("managed_sid_distinct", False),
    }
    if change in key_values:
        key, value = key_values[change]
        state["native_preparation"][key] = value
    if change != "absent":
        (tmp_path / "owned-controller.json").write_text(
            "unclosed" if change == "invalid" else json.dumps(state)
        )
    assert capsule.native_preparation_finished(tmp_path) is (change == "none")


@pytest.mark.parametrize(
    "change",
    [
        "none",
        "same-sid",
        "profile",
        "owner",
        "exe",
        "tty",
        "unknown",
        "birth",
        "busy",
        "replacement",
        "pane",
        "socket",
    ],
)
def test_cleared_native_lifecycle_reuses_original_scope_and_actual_changed_metadata(
    tmp_path, monkeypatch, change
):
    from git_harness.harnesses.claude import metadata, read_context, supervisor
    from git_harness.processes import ProcessIdentity
    from tests.native.claude import controller

    home = tmp_path / "native-profile"
    binary = tmp_path / "official-claude"
    import os

    case = SimpleNamespace(
        home=home, socket=str(tmp_path / "private.sock"), pane=600, known={600: 0.5}
    )
    child = ProcessIdentity(700, 1.0)
    original = SimpleNamespace(
        session_id="original", launch_directory=tmp_path, owner=SimpleNamespace(process=child)
    )
    calls = []
    monkeypatch.setattr(
        read_context,
        "home",
        lambda native: (tmp_path / "foreign" if change == "profile" else home,)[0],
    )
    monkeypatch.setattr(controller.shutil, "which", lambda _: str(binary))
    monkeypatch.setattr(controller, "process_alive", lambda identity: change != "owner")
    monkeypatch.setattr(controller, "process_descends", lambda *args: True)

    def process(pid):
        calls.append("process")
        replaced = change == "replacement" and calls.count("process") == 2
        return SimpleNamespace(
            create_time=lambda: 2.0 if replaced else child.created_at,
            exe=lambda: str(tmp_path / "foreign-exe" if change == "exe" else binary),
            uids=lambda: SimpleNamespace(real=os.geteuid()),
            cwd=lambda: str(tmp_path),
            environ=lambda: {"CLAUDE_CONFIG_DIR": str(home)},
        )

    monkeypatch.setattr(controller.psutil, "Process", process)

    def pane(transport, native, timeout):
        assert native is original
        calls.append("pane")
        if change == "tty":
            return None
        return (
            "%1" if change == "pane" else "%0",
            str(tmp_path / "foreign.sock") if change == "socket" else case.socket,
        )

    case.owned_pane = lambda native, timeout: pane(None, native, timeout)

    def observe(profile, pid, sid, cwd, timeout):
        assert profile == home and pid == child.pid and sid == "changed" and cwd == tmp_path
        calls.append("metadata")
        if change == "unknown":
            raise metadata.MetadataUnknown("synthetic unknown native state")
        return SimpleNamespace(
            created_at=2.0 if change == "birth" else child.created_at,
            status="busy" if change == "busy" else "idle",
        )

    monkeypatch.setattr(metadata, "observe", observe)
    if change == "none":
        assert controller.Scenario.cleared_native_idle(case, original, "changed") is True
        assert calls == ["process", "pane", "metadata", "process", "pane"]
    else:
        with pytest.raises((AssertionError, supervisor.OwnedUnknown, metadata.MetadataUnknown)):
            controller.Scenario.cleared_native_idle(
                case, original, "original" if change == "same-sid" else "changed"
            )
    assert original.session_id == "original"  # No fabricated positive replacement NativeSession.


@pytest.mark.parametrize(
    "change",
    [
        "none",
        "modal",
        "prompt",
        "draft",
        "extra",
        "echo",
        "before-echo",
        "before-enter",
        "exit",
        "signal",
    ],
)
def test_clear_quit_keeps_original_scope_finite_echo_separate_enter_and_normal_zero(
    monkeypatch, change
):
    from git_harness.harnesses.claude.supervisor import OwnedUnknown
    from tests.native.claude import controller

    original = object()
    calls, keys, closed = [], [], []
    live = ["123", "0", "", "0", "0", "120", "40", "456", ""]
    empty_text = "Known private fixture\n❯\u00a0\n? for shortcuts"
    echo_text = "Known private fixture\n❯\u00a0/exit\nEnter executes this fixed command"
    if change == "modal":
        empty_text += "\nTrust this folder?"
    elif change == "prompt":
        empty_text = "unknown prompt"
    elif change == "draft":
        empty_text = "❯\u00a0unsent text\n? for shortcuts"
    elif change == "extra":
        empty_text += "\n❯ Unknown selection"
    elif change == "echo":
        echo_text = "❯\u00a0/exit extra"
    frames = iter([{"fields": live, "text": empty_text}, {"fields": live, "text": echo_text}])

    def guarded(native, sid, *, timeout):
        assert native is original and sid == "observed-changed" and timeout > 0
        calls.append("association")
        if (
            change == "before-echo"
            and len(calls) == 2
            or change == "before-enter"
            and len(calls) == 3
        ):
            raise OwnedUnknown("synthetic association changed")
        return True

    def wait_screen(predicate):
        if not predicate(next(frames)):
            raise RuntimeError("unknown controlled prompt/echo; STOP")

    final = [
        "123",
        "1",
        "5" if change == "exit" else "0",
        "0",
        "0",
        "120",
        "40",
        "456",
        "TERM" if change == "signal" else "",
    ]
    case = SimpleNamespace(
        state={},
        phase="resume",
        cleared_native_idle=guarded,
        wait_screen=wait_screen,
        keys=lambda *args: keys.append(args),
        remaining=lambda _: None,
        screen=lambda **kwargs: {"fields": final},
        close_attached_client=lambda: closed.append(True),
    )
    monkeypatch.setattr(controller.time, "sleep", lambda _: None)
    if change == "none":
        controller.Scenario.exit_cleared_native(case, original, "observed-changed")
        assert len(calls) == 3 and case.state["normal_core_exit"] == {"resume": 0}
        assert keys == [
            ("type-native-exit-after-clear", "-l", "/exit"),
            ("submit-native-exit-after-clear", "Enter"),
        ]
        assert closed == [True]
    else:
        with pytest.raises((RuntimeError, AssertionError, OwnedUnknown)):
            controller.Scenario.exit_cleared_native(case, original, "observed-changed")
        assert "normal_core_exit" not in case.state and not closed
        assert len(keys) == (
            2
            if change in {"exit", "signal"}
            else 1
            if change in {"echo", "before-echo", "before-enter"}
            else 0
        )


@pytest.mark.parametrize("change", ["none", "sid", "owner", "profile", "pane", "lookup"])
def test_clear_refusal_targets_captured_recipient_before_adapter_write(
    tmp_path,
    monkeypatch,
    change,
):
    from dataclasses import replace
    from unittest.mock import Mock

    from git_harness import session
    from git_harness.harnesses.claude import read_context
    from git_harness.processes import ProcessIdentity
    from tests.native.claude import controller

    old = session.NativeSession(
        "claude",
        "old",
        tmp_path,
        {"socket": "actual-native-inbox"},
        owner=session.RuntimeOwner("stable", ProcessIdentity(123, 1)),
    )
    current = replace(old, session_id="changed")
    if change == "sid":
        current = replace(current, session_id="another")
    if change == "owner":
        current = replace(
            current,
            owner=session.RuntimeOwner("stable", ProcessIdentity(123, 2)),
        )
    target = session.Target(tmp_path / "selected.json", tmp_path)
    data = {"agent_id": "stable", "harness": "claude", "claude": {"session_id": "changed"}}
    adapter = SimpleNamespace(
        probe=Mock(
            return_value=SimpleNamespace(
                available=None,
                safe_terminal=False,
            )
        ),
        send=Mock(side_effect=AssertionError("wrong recipient reached Native write")),
    )
    monkeypatch.setitem(controller.HARNESSES, "claude", adapter)
    monkeypatch.setattr(controller, "read_registration", lambda *args: data)
    monkeypatch.setattr(session, "read_registration", lambda *args: data)

    def observe(*args, **kwargs):
        if change == "lookup":
            from git_harness.errors import GitHarnessError

            raise GitHarnessError("unknown", "current Native unavailable")
        return current

    monkeypatch.setattr(session, "current_session", observe)
    monkeypatch.setattr(
        read_context,
        "home",
        lambda *args: (tmp_path / "other" if change == "profile" else tmp_path,)[0],
    )
    case = controller.Scenario.__new__(controller.Scenario)
    case.target, case.home, case.socket, case.state = target, tmp_path, "private", {}
    case.adapter = adapter
    case.await_clear_publication = lambda *args: None
    case.view = lambda **kwargs: (current, None)
    case.owned_pane = lambda native, timeout: ("%1" if change == "pane" else "%0", "private")
    if change == "none":
        case.refuse_captured_recipient(old, "changed")
        assert case.state["captured_recipient_refused_after_clear"] is True
        adapter.probe.assert_called_once()
    else:
        with pytest.raises(AssertionError):
            case.refuse_captured_recipient(old, "changed")
        assert not case.state
    adapter.send.assert_not_called()


@pytest.mark.parametrize("flag", ["DISABLE_TELEMETRY", "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC"])
def test_inbox_native_gate_requires_actual_child_flags_off(idle_mcp_case, monkeypatch, flag):
    from tests.native.claude import controller

    monkeypatch.setattr(
        controller.psutil,
        "Process",
        lambda pid: SimpleNamespace(
            cmdline=lambda: ["claude"],
            environ=lambda: {
                name: "0" if name == flag else "1"
                for name in (
                    "DISABLE_TELEMETRY",
                    "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC",
                )
            },
        ),
    )
    with pytest.raises(AssertionError):
        idle_mcp_case.case.verify_managed_inbox(idle_mcp_case.native)
    assert not idle_mcp_case.actions
