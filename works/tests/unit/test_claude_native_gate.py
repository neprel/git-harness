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
    declaration.write_text(json.dumps({"mcpServers": {"git-harness": entry}}))
    native = SimpleNamespace(
        owner=SimpleNamespace(
            runtime_id="claude-owned-v1:controlled", process=SimpleNamespace(pid=123)
        ),
        session_id="controlled-sid",
        endpoints={"url": "http://127.0.0.1/owned"},
    )
    descriptor = {"agent_id": "original"}
    case = controller.Scenario.__new__(controller.Scenario)
    case.remaining = lambda maximum: maximum
    case.target, case.state = SimpleNamespace(launch_directory=tmp_path), {}
    case.phase = "fresh"
    monkeypatch.setattr(
        controller.psutil,
        "Process",
        lambda pid: SimpleNamespace(
            cmdline=lambda: [
                "claude",
                "--dangerously-load-development-channels",
                "server:git-harness",
            ]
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
    monkeypatch.setattr(controller, "registered_owner", lambda *args: (native.owner, True))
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
    fixture.case.verify_managed_channel(fixture.native)
    assert not fixture.actions
    assert fixture.case.state["managed_channel"]["fresh"] == {
        "installed_declaration": True,
        "native_probe_idle": True,
        "channels_opt_in": True,
        "approval_scope": "generated_project_settings_owned_server_only",
        "consent_menu_coverage": False,
    }


@pytest.mark.parametrize(
    "change",
    [
        "disabled",
        "foreign_entry",
        "wrong_owner_mode",
        "unapproved",
        "all_servers",
        "foreign_approval",
    ],
)
def test_idle_mcp_requires_enabled_installed_declaration_and_ordinary_owner(idle_mcp_case, change):
    import json

    fixture = idle_mcp_case
    if change == "disabled":
        fixture.settings.write_text('{"disabledMcpjsonServers":["git-harness"]}')
    elif change == "foreign_entry":
        fixture.entry["args"][-1] = "unrelated.module"
        fixture.declaration.write_text(json.dumps({"mcpServers": {"git-harness": fixture.entry}}))
    elif change == "wrong_owner_mode":
        fixture.native.owner.runtime_id = "claude-channel-v1:controlled"
    else:
        settings = json.loads(fixture.settings.read_text())
        if change == "unapproved":
            settings.pop("enabledMcpjsonServers")
        elif change == "all_servers":
            settings["enableAllProjectMcpServers"] = True
        else:
            settings["enabledMcpjsonServers"].append("unrelated-server")
        fixture.settings.write_text(json.dumps(settings))
    with pytest.raises(AssertionError):
        fixture.case.verify_managed_channel(fixture.native)
    assert not fixture.actions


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
        fixture.case.verify_managed_channel(fixture.native)
    assert not fixture.actions and not fixture.case.state.get("managed_channel")


def test_channel_probe_cannot_adopt_a_changed_runtime(idle_mcp_case):
    fixture = idle_mcp_case
    fixture.case.view = lambda: (SimpleNamespace(owner=object(), session_id="replacement"), None)
    with pytest.raises(AssertionError):
        fixture.case.verify_managed_channel(fixture.native)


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
        endpoints={"url": "http://127.0.0.1/owned"},
    )
    case.view = lambda: (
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
    "change", [None, "missing", "published-race", "parent", "sid", "previous", "helper-ended"]
)
def test_pending_launch_reads_current_record_and_preserves_actual_actor_checks(
    workspace, processes, change
):
    import os
    from dataclasses import asdict

    import psutil

    from git_harness import local_state
    from git_harness.processes import ProcessIdentity
    from git_harness.session import Target, local_boot, mutation_lock
    from tests.native.claude.controller import Scenario

    target = Target(workspace.work / "current.json", workspace.work)
    parent = psutil.Process()
    helper = processes.spawn([sys.executable, "-c", "import threading; threading.Event().wait()"])
    identity = ProcessIdentity(helper.pid, psutil.Process(helper.pid).create_time())
    previous = {"agent_id": "saved", "harness": "claude", "claude": {"session_id": "saved-sid"}}
    record = dict(
        boot=local_boot(),
        parent=asdict(ProcessIdentity(parent.pid, parent.create_time())),
        child=asdict(identity),
        previous=previous,
        harness="claude",
        session_id="saved-sid",
        helper=asdict(identity),
        receipt=None,
    )
    if change == "parent":
        record["parent"] = {**record["parent"], "created_at": parent.create_time() - 1}
    elif change == "sid":
        record["session_id"] = "other"
    elif change == "previous":
        record["previous"] = None
    if change not in {"missing", "published-race"}:
        with mutation_lock(target, 1):
            local_state.write_launch(target, record)
    if change == "published-race":
        target.path.write_text("already published")
    # The retired file must neither supply authority nor override the current record.
    target.runtime_directory.mkdir(exist_ok=True)
    (target.runtime_directory / "launch.json").write_text('{"foreign": true}')
    case = Scenario.__new__(Scenario)
    case.target, case.previous, case.state, case.pane = target, previous, {}, os.getpid()
    case.known = {parent.pid: parent.create_time()}
    tracked = []
    case.track = lambda pid, birth: tracked.append((pid, birth))
    if change == "helper-ended":
        helper.terminate()
        helper.wait(timeout=2)
    if change not in {None, "published-race"}:
        with pytest.raises(RuntimeError):
            case.pending_launch()
        assert not tracked
    elif change == "published-race":
        assert case.pending_launch() is False and not tracked
    else:
        assert case.pending_launch() is True
        assert tracked == [(identity.pid, identity.created_at)]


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

        def action(self, name, raw):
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
        verify_managed_channel=reached_channel,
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
    from git_harness.harnesses.claude import managed, metadata, supervisor
    from git_harness.processes import ProcessIdentity
    from git_harness.tmux import TmuxTransport
    from tests.native.claude import controller

    home = tmp_path / "native-profile"
    binary = tmp_path / "official-claude"
    case = SimpleNamespace(home=home, socket=str(tmp_path / "private.sock"))
    original = SimpleNamespace(session_id="original", launch_directory=tmp_path)
    child = ProcessIdentity(700, 1.0)
    value = {"home": tmp_path / "foreign" if change == "profile" else home, "child": child}
    calls = []
    monkeypatch.setattr(
        managed,
        "scope",
        lambda native: value if native is original else pytest.fail("borrowed scope"),
    )

    def owned(native, captured):
        assert native is original and captured is value
        calls.append("owned")
        if change == "owner" or change == "replacement" and calls.count("owned") == 2:
            raise supervisor.OwnedUnknown("synthetic original owner changed")

    monkeypatch.setattr(managed, "_owned", owned)
    monkeypatch.setattr(controller.shutil, "which", lambda _: str(binary))
    monkeypatch.setattr(
        controller.psutil,
        "Process",
        lambda pid: SimpleNamespace(
            exe=lambda: str(tmp_path / "foreign-exe" if change == "exe" else binary)
        ),
    )

    def pane(transport, native, timeout):
        assert native is original
        calls.append("pane")
        if change == "tty":
            return None
        return (
            "%1" if change == "pane" else "%0",
            str(tmp_path / "foreign.sock") if change == "socket" else case.socket,
        )

    monkeypatch.setattr(TmuxTransport, "_pane", pane)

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
        assert calls == ["owned", "pane", "metadata", "owned", "pane"]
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
