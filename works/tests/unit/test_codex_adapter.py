"""Core-facing candidate wiring with private fixtures and no native execution."""

import json
import subprocess
import sys
import tomllib
from dataclasses import replace
from pathlib import Path

import psutil
import pytest

from git_harness.cli import main
from git_harness.delivery import DeliveryStatus
from git_harness.harnesses import HARNESSES
from git_harness.harnesses.base import (
    Activity,
    Capabilities,
    Capability,
    ConfigureRequest,
    DiscoverRequest,
    DiscoverResult,
    LaunchPlan,
    LaunchRequest,
    ProbeRequest,
    ReadHistoryRequest,
    SendRequest,
    Unsupported,
    WriteHistoryRequest,
)
from git_harness.harnesses.codex import adapter, configuration, read_context, registration
from git_harness.history import HistoryConflict, ProjectionBoundary
from git_harness.invocation import installed_invocation
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner

pytestmark = pytest.mark.usefixtures("codex_import_provider")


@pytest.fixture
def candidate(monkeypatch):
    monkeypatch.setattr(adapter, "supported_platform", lambda: True)
    monkeypatch.setattr(
        HARNESSES["codex"],
        "capabilities",
        Capabilities(
            frozenset(Capability),
            tested_versions=(adapter.VERSION,),
            identity_environment=adapter.IDENTITY_ENVIRONMENT,
        ),
    )
    return HARNESSES["codex"]


def test_support_is_limited_to_pinned_platform_builds():
    expected = set(Capability) if sys.platform in {"linux", "darwin"} else set()
    assert adapter.Adapter.capabilities.supported == expected
    assert adapter.Adapter.capabilities.tested_versions == ((adapter.VERSION,) if expected else ())
    assert adapter.Adapter.capabilities.identity_environment == (
        registration.REGISTRATION,
        "CODEX_THREAD_ID",
    )
    assert adapter.Adapter().configure_options() == ()


def test_other_platform_does_not_touch_native_executable_or_user_configuration(
    workspace, monkeypatch
):
    monkeypatch.setattr(adapter, "supported_platform", lambda: False)
    monkeypatch.setattr(
        subprocess, "Popen", lambda *args, **kwargs: pytest.fail("no native launch")
    )
    native = NativeSession("codex", "synthetic", workspace.work)
    owner = RuntimeOwner("old", ProcessIdentity(123, 100), "unverified")
    requests = {
        "discover": DiscoverRequest(workspace.work, workspace.environment),
        "probe": ProbeRequest(native, 1),
        "launch": LaunchRequest(
            workspace.work, workspace.work / "selected.json", workspace.environment
        ),
        "send": SendRequest(native, "one", 1, owner),
        "read_history": ReadHistoryRequest(native, 1),
        "write_history": WriteHistoryRequest(
            workspace.work, workspace.environment, (), ProjectionBoundary(0, 0, None), 1
        ),
        "configure": ConfigureRequest(
            workspace.work,
            workspace.work,
            workspace.environment,
            installed_invocation(module="git_harness"),
        ),
    }
    for operation, request in requests.items():
        result = getattr(adapter.Adapter(), operation)(request)
        assert isinstance(result, Unsupported) and result.capability == operation
    assert not (workspace.work / ".codex").exists()


def test_candidate_unknown_context_never_starts_or_associates_a_native_session(
    candidate, workspace, monkeypatch
):
    monkeypatch.setattr(
        subprocess, "Popen", lambda *args, **kwargs: pytest.fail("no native launch")
    )
    sid = "01900000-0000-7000-8000-000000000001"
    request = DiscoverRequest(workspace.work, {**workspace.environment, "CODEX_THREAD_ID": sid})
    assert isinstance(candidate.discover(request), Unsupported)
    native = NativeSession("codex", sid, workspace.work)
    state = candidate.probe(ProbeRequest(native, 1))
    assert state.available is None and state.status == Activity.UNKNOWN
    owner = RuntimeOwner("expected", ProcessIdentity(123, 100), "codex:" + sid)
    assert candidate.send(SendRequest(native, "one", 1, owner)).status == DeliveryStatus.UNCERTAIN
    with pytest.raises(HistoryConflict, match="origin is missing"):
        candidate.read_history(ReadHistoryRequest(native, 1))


def test_public_candidate_reuses_captured_only_history_and_guarded_plan(
    candidate, workspace, monkeypatch
):
    from git_harness.defaults import DEFAULTS
    from git_harness.validation import duration

    timeout = duration(DEFAULTS.timeout)
    monkeypatch.setattr(
        subprocess, "Popen", lambda *args, **kwargs: pytest.fail("no native launch")
    )
    write = WriteHistoryRequest(
        workspace.work, workspace.environment, (), ProjectionBoundary(0, 0, None), timeout
    )
    native = candidate.write_history(write).session
    assert read_context.home(native) == Path(workspace.environment["CODEX_HOME"])
    monkeypatch.setenv("CODEX_HOME", str(workspace.root / "wrong-home"))
    assert (
        candidate.read_history(ReadHistoryRequest(native, timeout)).session.history_path
        == native.history_path
    )
    plan = candidate.launch(
        LaunchRequest(workspace.work, workspace.work / "selected.json", workspace.environment)
    )
    assert isinstance(plan, LaunchPlan)
    assert plan.environment[registration.REGISTRATION] == str(workspace.work / "selected.json")
    assert plan.argv[1:5] == ("-I", "-B", "-m", "git_harness.harnesses.codex.launch")


def test_public_discovery_delegates_only_verified_hook_context_and_preserves_original_guard(
    candidate, workspace, monkeypatch
):
    pid = psutil.Process()
    native = NativeSession(
        "codex",
        "01900000-0000-7000-8000-000000000001",
        workspace.work,
        owner=RuntimeOwner("", ProcessIdentity(pid.pid, pid.create_time()), "codex:source"),
        history_context="captured opaque source",
    )
    calls = []
    monkeypatch.setattr(
        registration,
        "discover_start",
        lambda request: calls.append(request) or DiscoverResult(native, ("verified hook",)),
    )
    empty = DiscoverRequest(workspace.work, workspace.environment)
    assert isinstance(candidate.discover(empty), Unsupported)
    request = replace(empty, hook_payload={"hook_event_name": "SessionStart"})
    assert candidate.discover(request).session is native and calls == [request]
    assert not registration._mode(
        ("codex", "app-server", "--listen", "unix:///tmp/private"), native.session_id, "startup"
    )


def test_ordinary_config_command_merges_user_hooks_and_preserves_trust(candidate, workspace):
    folder = workspace.work / ".codex"
    folder.mkdir()
    path = folder / "hooks.json"
    original = {
        "custom": {"keep": True},
        "hooks": {"SessionStart": [{"hooks": [{"type": "command", "command": "user-hook"}]}]},
    }
    path.write_text(json.dumps(original))
    trust = folder / "config.toml"
    trust.write_text("# existing user config and trust\nfeatures.hooks = true\n")
    before = trust.read_bytes()
    assert main(["config", "--harness", "codex", "--dry-run"]) == 0
    assert json.loads(path.read_text()) == original
    assert trust.read_bytes() == before
    assert main(["config", "--harness", "codex"]) == 0
    merged = json.loads(path.read_text())
    assert merged["custom"] == original["custom"]
    assert merged["hooks"]["SessionStart"][0] == original["hooks"]["SessionStart"][0]
    assert len(merged["hooks"]["SessionStart"]) == 2
    assert trust.read_bytes().startswith(before)
    settings = tomllib.loads(trust.read_text())
    assert settings.pop("mcp_servers")["git-harness-tools"]["command"] == installed_invocation()[0]
    assert settings == tomllib.loads(before.decode())
    assert (
        configuration.configure(
            ConfigureRequest(
                workspace.work,
                workspace.work,
                workspace.environment,
                installed_invocation(module="git_harness"),
            )
        )
        .changes[0]
        .action
        == "unchanged"
    )


def test_ordinary_run_print_uses_candidate_without_starting_native(
    candidate, workspace, monkeypatch, capsys
):
    monkeypatch.setenv("CODEX_THREAD_ID", "inherited-unrelated-thread")
    original = subprocess.Popen
    verified = []

    def preflight_only(command, *args, **kwargs):
        assert tuple(command) == (*installed_invocation(module="git_harness"), "prime"), (
            "print cannot launch Native"
        )
        verified.append(tuple(command))
        return original(command, *args, **kwargs)

    monkeypatch.setattr(subprocess, "Popen", preflight_only)
    assert main(["run", "--harness", "codex", "--print"]) == 0
    output = capsys.readouterr().out
    assert "git_harness.harnesses.codex.launch" in output
    assert len(verified) == 1
    assert not (workspace.work / ".harness" / "agent.json").exists()


def test_ordinary_init_preserves_existing_generic_discovery_fields_in_current_proof(
    workspace, monkeypatch
):
    from git_harness.harnesses.base import Harness
    from git_harness.session import Target, native_session, read_registration
    from tests.support.fake_harness import FakeHarness

    fake = FakeHarness()
    fake.name = "generic-origin"
    process = psutil.Process()
    native = NativeSession(
        fake.name,
        "source-session",
        workspace.work,
        owner=RuntimeOwner(
            "", ProcessIdentity(process.pid, process.create_time()), "verified-source"
        ),
        history_path=workspace.work / "private-native-history",
        history_context="opaque captured context",
    )
    fake.discover = lambda request: DiscoverResult(native, ("native identity",))
    assert isinstance(fake, Harness)
    monkeypatch.setitem(HARNESSES, fake.name, fake)
    captured = []
    import git_harness.commands.init as init_command

    original = init_command.register

    def record(target, discovered, *args, **kwargs):
        captured.append(discovered)
        return original(target, discovered, *args, **kwargs)

    monkeypatch.setattr(init_command, "register", record)
    assert main(["init", "--harness", fake.name, "--no-tmux"]) == 0
    assert captured[0].history_path == native.history_path
    assert captured[0].history_context == native.history_context
    target = Target(workspace.work / ".harness/agent.json", workspace.work)
    data = read_registration(target)
    assert native_session(target, data).history_context == native.history_context
