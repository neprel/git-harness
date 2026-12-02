"""Installed helper planning is exercised without a native client."""

import os
import subprocess
from dataclasses import replace
from pathlib import Path

import pytest

from git_harness.harnesses.base import LaunchRequest
from git_harness.harnesses.claude import launch, read_context, supervisor
from git_harness.history import HistoryConflict
from git_harness.session import NativeSession

pytestmark = pytest.mark.unit
SID = "10000000-0000-4000-8000-000000000000"


@pytest.fixture
def launch_request(workspace, monkeypatch):
    client = workspace.work / "claude"
    client.write_text("not executed")
    monkeypatch.setattr(supervisor, "supported_platform", lambda: True)
    monkeypatch.setattr(launch.shutil, "which", lambda *a, **k: str(client))
    monkeypatch.setattr(supervisor, "verify_client", lambda value, timeout: Path(value).resolve())
    return LaunchRequest(
        workspace.work.resolve(),
        (workspace.work / "custom-file.json").resolve(),
        {**workspace.environment, "CLAUDE_CODE_SESSION_ID": "stale", launch.REGISTRATION: "/stale"},
    )


def test_new_plan_fixes_selected_file_and_owns_one_requested_sid(launch_request):
    plan = launch.plan(launch_request)
    assert plan.cwd == launch_request.launch_directory
    assert plan.environment[launch.REGISTRATION] == str(launch_request.registration_path)
    assert "CLAUDE_CODE_SESSION_ID" not in plan.environment
    assert launch_request.environment[launch.REGISTRATION] == "/stale"
    assert plan.argv[4] == launch.ENTRY and plan.argv[-1] == "new"
    assert plan.argv[-5] == str(launch_request.registration_path)
    assert read_context.session_id(plan.argv[-2]) == plan.argv[-2]


def test_resume_routes_exact_captured_home_and_cwd(launch_request, monkeypatch):
    captured_cwd = launch_request.launch_directory / "original"
    captured_cwd.mkdir()
    home = launch_request.launch_directory / "original-home"
    native = NativeSession("claude", SID, captured_cwd)
    native = replace(native, history_context=read_context.encode(native, home))
    monkeypatch.setattr(launch, "retained_native_sessions", lambda *args: [native])
    monkeypatch.setattr(launch.HistoryStore, "snapshot", lambda self: None)
    plan = launch.plan(replace(launch_request, session_id=SID))
    assert plan.cwd == launch_request.launch_directory
    assert plan.argv[-4] == str(captured_cwd)
    assert plan.argv[-2:] == (SID, "resume")
    assert plan.environment["CLAUDE_CONFIG_DIR"] == str(home)


def test_missing_or_conflicting_origin_never_uses_caller_home(launch_request, monkeypatch):
    monkeypatch.setattr(launch, "retained_native_sessions", lambda *args: [])
    monkeypatch.setattr(launch.HistoryStore, "snapshot", lambda self: None)
    with pytest.raises(HistoryConflict, match="origin"):
        launch.plan(replace(launch_request, session_id=SID))


def test_installed_guarded_helper_refuses_bad_mode_without_native_spawn(launch_request):
    plan = launch.plan(launch_request)
    argv = (*plan.argv[:-1], "invalid-mode")
    result = subprocess.run(
        argv, env=plan.environment, cwd=plan.cwd, capture_output=True, text=True, timeout=5
    )
    assert result.returncode == 1 and result.stdout == ""
    assert "unverified" in result.stderr and "Traceback" not in result.stderr


def test_helper_main_preserves_exact_scope_and_candidate_registry(launch_request, monkeypatch):
    monkeypatch.setenv(launch.REGISTRATION, str(launch_request.registration_path))
    calls = []
    monkeypatch.setattr(supervisor, "supervise", lambda *args: calls.append(args) or 7)
    assert (
        launch.main(
            [
                str(launch_request.registration_path),
                str(launch_request.launch_directory),
                "/fixture-client",
                SID,
                "resume",
            ]
        )
        == 7
    )
    target, cwd, environment, client, sid, resumed, adapter, adapters = calls[0]
    assert (
        target.path == launch_request.registration_path and cwd == launch_request.launch_directory
    )
    assert sid == SID and resumed and adapter is adapters["claude"]
    assert environment is os.environ and str(client) == "/fixture-client"


def test_custom_project_layout_and_target_directory_refuse(launch_request):
    with pytest.raises(supervisor.OwnedUnknown):
        launch.plan(
            replace(
                launch_request,
                environment={
                    **launch_request.environment,
                    "CLAUDE_CODE_PROJECT_DIR_NAME": "custom",
                },
            )
        )
    with pytest.raises(supervisor.OwnedUnknown):
        launch.selected_file(str(launch_request.launch_directory))
