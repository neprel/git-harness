"""Imported fixture setup only; no Native execution or product state shortcuts."""

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from git_harness.errors import GitHarnessError
from git_harness.session import Target
from tests.native.claude import controller, import_capsule, import_controller


@pytest.mark.parametrize(
    "mode", ["default", "custom", "empty", "wrong", "alias", "home-alias", "uid"]
)
def test_native_decision_location_uses_exact_selected_default_or_custom(
    tmp_path, monkeypatch, mode
):
    parent = tmp_path / "home"
    parent.mkdir(exist_ok=True)
    default = parent / ".claude"
    default.mkdir(exist_ok=True)
    custom = tmp_path / "custom"
    custom.mkdir()
    env = {"HOME": str(parent)}
    home = default
    expected = parent / ".claude.json"
    if mode == "custom":
        home = custom
        env["CLAUDE_CONFIG_DIR"] = str(custom)
        expected = custom / ".claude.json"
    elif mode == "empty":
        env["CLAUDE_CONFIG_DIR"] = ""
    elif mode == "wrong":
        home = custom
    elif mode == "alias":
        alias = tmp_path / "alias"
        alias.symlink_to(custom, target_is_directory=True)
        home = custom
        env["CLAUDE_CONFIG_DIR"] = str(alias)
    elif mode == "home-alias":
        alias = tmp_path / "alias"
        alias.symlink_to(parent, target_is_directory=True)
        env["HOME"] = str(alias)
    elif mode == "uid":
        monkeypatch.setattr(controller.os, "geteuid", lambda: -1)
    before = dict(env)
    if mode in {"default", "custom"}:
        assert controller.native_project_config(home, env) == expected
    else:
        with pytest.raises((AssertionError, GitHarnessError)):
            controller.native_project_config(home, env)
    assert env == before and not expected.exists()


@pytest.mark.parametrize("failure", ["none", "prepare", "mutation", "source-sid", "import-sid"])
def test_imported_prep_precedes_actual_configure_then_seed_and_blocks_failures(
    workspace, tmp_path, monkeypatch, failure
):
    parent = Path(workspace.environment["HOME"])
    home = parent / ".claude"
    home.mkdir(exist_ok=True)
    decision = parent / ".claude.json"
    monkeypatch.setenv("HOME", str(parent))
    monkeypatch.delenv("CLAUDE_CONFIG_DIR", raising=False)
    target = Target(workspace.work / "owned-recipient.json", workspace.work)
    calls = []
    native_bytes = b'{"unknown":{"preserve":true},"native":"decision"}'

    class ReachedSeed(Exception):
        pass

    def prepare(observed, observed_home, output):
        calls.append("prepare")
        assert observed == target and observed_home == home
        assert not (workspace.work / ".claude").exists()
        assert not (workspace.work / ".mcp.json").exists()
        assert not target.path.exists() and not decision.exists()
        if failure == "prepare":
            raise ValueError("native preparation failed")
        decision.write_bytes(native_bytes)
        return "prep-sid", native_bytes

    configure = import_capsule.configure_imported_project

    def configured(directory, environment):
        calls.append("configure")
        assert "CLAUDE_CONFIG_DIR" not in environment
        value = configure(directory, environment)
        if failure == "mutation":
            decision.write_bytes(b"{}")
        return value

    def seed(*args):
        calls.append("seed")
        assert decision.read_bytes() == native_bytes
        settings = json.loads((workspace.work / ".claude/settings.json").read_text())
        assert settings["env"]["TASK012_USER_SETTING"] == "preserve"
        assert settings["hooks"]["SessionStart"][0]["hooks"][0]["command"] == "/usr/bin/true"
        assert settings["enabledMcpjsonServers"] == ["git-harness"]
        assert settings["disabledMcpjsonServers"] == ["git-harness-tools"]
        assert "CLAUDE_CONFIG_DIR" not in __import__("os").environ
        if failure in {"source-sid", "import-sid"}:
            return (
                SimpleNamespace(session_id="prep-sid" if failure == "source-sid" else "source"),
                SimpleNamespace(
                    session=SimpleNamespace(
                        session_id="prep-sid" if failure == "import-sid" else "import"
                    )
                ),
                object(),
            )
        raise ReachedSeed

    monkeypatch.setattr(import_controller.base, "prepare_native_project", prepare)
    monkeypatch.setattr(import_capsule, "configure_imported_project", configured)
    monkeypatch.setattr(import_controller, "seed_pending_import", seed)
    case = SimpleNamespace(
        target=target,
        home=home,
        output=tmp_path,
        state={},
        remaining=lambda seconds: seconds,
        progress=lambda *args: None,
    )
    expected = (
        ValueError if failure == "prepare" else ReachedSeed if failure == "none" else AssertionError
    )
    with pytest.raises(expected):
        import_controller.ImportedScenario.run(case)
    assert calls == (
        ["prepare"]
        if failure == "prepare"
        else ["prepare", "configure"]
        if failure == "mutation"
        else ["prepare", "configure", "seed"]
    )
    if failure == "none":
        assert case.state["configuration_preserved_user_entries"] is True
        assert case.state["native_preparation"]["descriptor_absent"] is True
    assert not target.path.exists()


def test_actual_fixture_candidate_recovers_through_core_once_without_checkpoint(
    workspace, monkeypatch
):
    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.claude import managed
    from git_harness.history import HistoryStore, SyncRequest, synchronize
    from git_harness.history_origins import import_metadata
    from git_harness.session import read_registration

    client = workspace.executable("claude", "raise SystemExit('must not execute')")
    monkeypatch.setattr(managed.supervisor, "verify_client", lambda *args: client)
    target = Target(workspace.work / "imported.json", workspace.work)
    source, written, initial = import_controller.seed_pending_import(
        target, workspace.environment, 5
    )
    native = written.session
    assert source.harness == "fixture" and native.harness == "claude"
    assert native.owner is None and native.session_id != source.session_id
    assert [event.content.text for event in initial.events] == [
        import_controller.PRIOR_USER,
        import_controller.PRIOR_REPLY,
    ]
    store = HistoryStore(target)
    metadata = import_metadata(read_registration(target)["claude"])
    assert metadata["unresolved"]["candidate"] == native.session_id
    assert not metadata["imports"]
    original = native.history_path.read_bytes()
    monkeypatch.setattr(
        HARNESSES["claude"],
        "write_history",
        lambda request: pytest.fail("duplicate import creation"),
    )
    recovered = synchronize(
        store, HARNESSES, workspace.environment, SyncRequest(5, harness="claude")
    )
    assert recovered.target_session_id == native.session_id
    metadata = import_metadata(read_registration(target)["claude"])
    assert metadata["unresolved"] is None
    assert metadata["imports"][native.session_id]["canonical"] == [
        event.event_id for event in initial.events
    ]
    assert store.snapshot().events == initial.events
    before = store.index_path.read_bytes(), target.path.read_bytes()
    repeated = synchronize(
        store, HARNESSES, workspace.environment, SyncRequest(5, harness="claude")
    )
    assert repeated.target_session_id == native.session_id and repeated.added_count == 0
    assert (store.index_path.read_bytes(), target.path.read_bytes()) == before
    assert native.history_path.read_bytes() == original
    assert not target.runtime_directory.exists() and not store.runtime.exists()
    case = import_controller.ImportedScenario.__new__(import_controller.ImportedScenario)
    case.previous = read_registration(target)
    case.import_sid = native.session_id
    assert case.expected_launch_sid() == native.session_id
    assert (store.index_path.read_bytes(), target.path.read_bytes()) == before


@pytest.mark.parametrize("failure", ["missing", "foreign-sid", "foreign-harness", "malformed"])
def test_imported_launch_selector_refuses_unconfirmed_or_other_selection(failure):
    case = import_controller.ImportedScenario.__new__(import_controller.ImportedScenario)
    case.import_sid = "actual-imported-sid"
    case.previous = {"harness": "claude", "claude": {"session_id": case.import_sid}}
    if failure == "missing":
        case.import_sid = None
    elif failure == "foreign-sid":
        case.previous["claude"]["session_id"] = "different-sid"
    elif failure == "foreign-harness":
        case.previous["harness"] = "pi"
    else:
        case.previous["claude"] = None
    with pytest.raises(RuntimeError):
        case.expected_launch_sid()
