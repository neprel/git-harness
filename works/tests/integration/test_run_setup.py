"""Selected setup through actual command dispatch, with owned fake foreground children."""

import json
import os
import shutil
import sys
from dataclasses import replace
from pathlib import Path

import pytest

from git_harness.cli import main
from git_harness.harnesses.base import LaunchPlan
from git_harness.invocation import installed_invocation
from git_harness.session import Target
from tests.integration.test_config_command import adapter as configuration_adapter
from tests.integration.test_config_command import tree
from tests.integration.test_run_command import context as run_context
from tests.integration.test_run_command import invoke

pytestmark = pytest.mark.integration
adapter = configuration_adapter
context = run_context


def test_run_ensures_only_selected_harness_at_target_cwd(context, monkeypatch):
    target, selected, other = context
    calls = []
    original = selected.configure

    def configure(request):
        calls.append(request)
        return original(request)

    monkeypatch.setattr(selected, "configure", configure)

    def foreign(request):
        pytest.fail("run configured a foreign harness")

    monkeypatch.setattr(other, "configure", foreign)
    assert invoke(target, "--harness", selected.name) == 0
    assert [request.dry_run for request in calls] == [True, False]
    assert all(request.launch_directory == target.launch_directory for request in calls)
    assert all(request.config_directory == target.launch_directory for request in calls)
    assert all(
        request.executable == installed_invocation(module="git_harness") for request in calls
    )


def test_config_required_native_setup_is_normal_stdout_not_warning(workspace, capsys):
    assert main(["config", "--harness", "codex"]) == 0
    report = capsys.readouterr()
    assert "trust" in report.out.lower()
    assert "warning:" not in report.out.lower() and report.err == ""


def test_saved_noop_and_explicit_switch_configure_only_the_chosen_adapter(context, monkeypatch):
    target, a, b = context
    calls = []
    for item in (a, b):
        original = item.configure

        def configure(request, method=original, name=item.name):
            calls.append((name, request.dry_run))
            return method(request)

        monkeypatch.setattr(item, "configure", configure)
    assert invoke(target, "--harness", "alpha") == 0
    assert not (target.launch_directory / "AGENTS.md").exists()
    resources = [target.launch_directory / ".gitignore"]
    before = [(path.read_bytes(), path.stat().st_mtime_ns) for path in resources]
    assert invoke(target) == 0
    assert [(path.read_bytes(), path.stat().st_mtime_ns) for path in resources] == before
    assert calls == [("alpha", True), ("alpha", False)] * 2
    assert invoke(target, "--harness", "beta") == 0
    assert calls[-2:] == [("beta", True), ("beta", False)]
    assert [(path.read_bytes(), path.stat().st_mtime_ns) for path in resources] == before


def test_missing_selection_does_not_configure_or_create_runtime(context, workspace, monkeypatch):
    target, a, b = context
    for item in (a, b):
        monkeypatch.setattr(item, "configure", lambda request: pytest.fail("unselected setup"))
    before = tree(workspace.root)
    assert invoke(target) == 2 and invoke(target, "--print") == 2
    assert tree(workspace.root) == before and not a.requests and not b.requests


@pytest.mark.parametrize("alias", [False, True])
def test_external_selected_target_configures_canonical_cwd_and_preserves_caller(
    context, workspace, monkeypatch, alias
):
    _, a, b = context
    directory = workspace.root / "external target"
    directory.mkdir()
    target = Target(directory / "selected.json", directory)
    a.target = b.target = target
    selected_path = target.path
    if alias:
        target.path.write_text(
            json.dumps({"agent_id": "saved", "harness": "alpha", "alpha": {"session_id": "A"}})
        )
        a.create("A")
        selected_path = workspace.work / "alias.json"
        selected_path.symlink_to(target.path)
    calls = []
    original = a.configure

    def configure(request):
        calls.append(request)
        return original(request)

    monkeypatch.setattr(a, "configure", configure)
    assert main(["run", "--target", str(selected_path), "--harness", "alpha"]) == 0
    assert all(
        request.launch_directory == directory == request.config_directory for request in calls
    )
    assert not (directory / "AGENTS.md").exists() and (directory / ".gitignore").exists()
    assert not (workspace.work / "AGENTS.md").exists()
    assert not (workspace.work / ".gitignore").exists()
    assert json.loads(a.capture.read_text())["cwd"] == str(directory)


def test_invalid_required_native_configuration_prevents_launch_without_overwrite(
    workspace, monkeypatch
):
    path = workspace.work / ".codex/hooks.json"
    path.parent.mkdir()
    path.write_text('{"hooks": invalid user JSON')
    before = path.read_bytes(), path.stat().st_mtime_ns
    monkeypatch.setattr(
        "git_harness.commands.run.interactive",
        lambda *a, **k: pytest.fail("launched after invalid setup"),
    )
    assert main(["run", "--harness", "codex"]) == 2
    assert (path.read_bytes(), path.stat().st_mtime_ns) == before
    assert not (workspace.work / "AGENTS.md").exists()
    assert not (workspace.work / ".gitignore").exists()
    assert not (workspace.work / ".harness/agent.json").exists()


@pytest.mark.parametrize("quiet", [False, True])
def test_run_print_describes_setup_and_launch_without_mutation(
    context, workspace, monkeypatch, capsys, quiet
):
    target, a, _ = context
    original = a.configure
    calls = []

    def configure(request):
        calls.append(request)
        return replace(
            original(request),
            warnings=("NONFATAL_SENTINEL",),
            setup_actions=("REQUIRED_SETUP_SENTINEL",),
        )

    monkeypatch.setattr(a, "configure", configure)
    monkeypatch.setattr(
        a,
        "launch",
        lambda request: LaunchPlan(
            ("literal-native",), request.launch_directory, request.environment
        ),
    )
    monkeypatch.setattr(
        "git_harness.commands.run.interactive", lambda *a, **k: pytest.fail("preview launched")
    )
    before = tree(workspace.root)
    assert invoke(target, "--harness", "alpha", "--print", *(["--quiet"] if quiet else [])) == 0
    output = capsys.readouterr()
    assert ("REQUIRED_SETUP_SENTINEL" in output.out) is not quiet
    assert "literal-native" in output.out and "NONFATAL_SENTINEL" not in output.out
    assert output.err == "" and tree(workspace.root) == before
    assert len(calls) == 1 and calls[0].dry_run is True


@pytest.mark.parametrize("quiet", [False, True])
def test_interactive_setup_actions_use_existing_diagnostics_without_terminal_chatter(
    context, monkeypatch, capsys, quiet
):
    target, a, _ = context
    original = a.configure
    monkeypatch.setattr(
        a,
        "configure",
        lambda request: replace(
            original(request),
            warnings=("NONFATAL_SENTINEL",),
            setup_actions=("REQUIRED_SETUP_SENTINEL",),
        ),
    )
    assert invoke(target, "--harness", "alpha", *(["--quiet"] if quiet else [])) == 0
    output = capsys.readouterr()
    assert output.out == output.err == ""
    log = (target.runtime_directory / "diagnostics.log").read_text()
    assert "REQUIRED_SETUP_SENTINEL" in log and "NONFATAL_SENTINEL" in log


@pytest.mark.parametrize("arguments", [[], ["--quiet"], ["--dry-run"], ["--dry-run", "--quiet"]])
def test_standalone_required_actions_are_separate_from_warnings(
    adapter, workspace, monkeypatch, capsys, arguments
):
    original = adapter.configure
    monkeypatch.setattr(
        adapter,
        "configure",
        lambda request: replace(
            original(request),
            warnings=("NONFATAL_SENTINEL",),
            setup_actions=("REQUIRED_SETUP_SENTINEL",),
        ),
    )
    before = tree(workspace.root)
    assert main(["config", "--harness", adapter.name, *arguments]) == 0
    output = capsys.readouterr()
    assert ("REQUIRED_SETUP_SENTINEL" in output.out) is ("--quiet" not in arguments)
    assert "NONFATAL_SENTINEL" not in output.out and output.err == ""
    if "--quiet" in arguments:
        assert output.out == ""
    if "--dry-run" in arguments:
        assert tree(workspace.root) == before


@pytest.mark.parametrize("name", ["codex", "claude", "opencode", "pi", "antigravity"])
def test_owning_config_output_has_required_trust_or_nested_action_without_warning(
    workspace, capsys, name
):
    before = tree(workspace.root)
    assert main(["config", "--harness", name, "--dry-run"]) == 0
    output = capsys.readouterr()
    assert "nested" in output.out.lower() or "launch directory" in output.out.lower()
    assert "warning:" not in output.out.lower() and output.err == ""
    assert tree(workspace.root) == before


@pytest.mark.parametrize("actions", [["bad-list"], ("",), ("bad\0action",), (None,)])
def test_invalid_required_setup_metadata_is_rejected_before_apply(
    adapter, workspace, monkeypatch, actions
):
    original = adapter.configure
    monkeypatch.setattr(
        adapter, "configure", lambda request: replace(original(request), setup_actions=actions)
    )
    before = tree(workspace.root)
    assert main(["config", "--harness", adapter.name]) == 6
    assert tree(workspace.root) == before


@pytest.mark.parametrize("entry", ["module", "standalone", "git"])
def test_installed_entrypoints_report_required_setup_outside_a_git_repo(
    workspace, processes, entry
):
    executable = Path(sys.executable).parent / "git-harness"
    assert executable.is_file()
    workspace.environment["PYTHONDONTWRITEBYTECODE"] = "1"
    workspace.environment["PATH"] = os.pathsep.join(
        (str(executable.parent), str(workspace.bin), os.defpath)
    )
    if entry == "module":
        command = installed_invocation(module="git_harness")
    elif entry == "standalone":
        command = (str(executable),)
    else:
        git = shutil.which("git", path=os.defpath)
        assert git is not None
        command = (git, "harness")
    before = tree(workspace.root)
    result = processes.capture([*command, "config", "--harness", "codex", "--dry-run"], timeout=5)
    assert result.returncode == 0 and result.stderr == b""
    assert b"trust" in result.stdout.lower() and b"warning:" not in result.stdout.lower()
    # The owned capture spools temporary files in work; only its directory mtime changes.
    after = tree(workspace.root)
    before.pop(Path("work"))
    after.pop(Path("work"))
    assert after == before and workspace.work.is_dir() and not (workspace.work / ".git").exists()
