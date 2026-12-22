"""Private Pi launch arrays and captured resume routing; no native process runs."""

import json
from dataclasses import replace
from pathlib import Path

import pytest

from git_harness.harnesses.base import ConfigureRequest, LaunchRequest, Unsupported
from git_harness.harnesses.pi import configuration, launch, managed, native, read_context
from git_harness.history import HistoryConflict
from git_harness.invocation import installed_invocation
from git_harness.session import NativeSession

pytestmark = pytest.mark.unit
SID = "10000000-0000-4000-8000-000000000000"


@pytest.fixture
def candidate(workspace, monkeypatch):
    configuration.configure(
        ConfigureRequest(
            workspace.work,
            workspace.work,
            workspace.environment,
            installed_invocation(module="git_harness"),
        )
    )
    node = workspace.executable("node", "raise RuntimeError('must not execute')")
    entry = workspace.executable("pi", "raise RuntimeError('must not execute')")
    monkeypatch.setattr(native, "supported_platform", lambda: True)
    checked = []
    monkeypatch.setattr(native, "client_files", lambda *values: checked.append(values))
    request = LaunchRequest(
        workspace.work,
        workspace.work / "exact-custom.json",
        {**workspace.environment, native.REGISTRATION: "/unrelated/inherited.json"},
    )
    return request, node, entry, checked


def test_direct_launch_preserves_exact_custom_file_and_caller_environment(candidate):
    request, node, entry, checked = candidate
    plan = launch.plan(request)
    assert plan.argv == (
        str(node),
        str(entry),
        "--extension",
        str(request.launch_directory / ".pi/extensions/git-harness.ts"),
    )
    assert plan.environment[native.REGISTRATION] == str(request.registration_path)
    assert request.environment[native.REGISTRATION] == "/unrelated/inherited.json"
    assert plan.cwd == request.launch_directory and checked == [(node, entry)]
    other = launch.plan(
        replace(request, registration_path=request.registration_path.with_name("other.json"))
    )
    assert other.environment[native.REGISTRATION] != plan.environment[native.REGISTRATION]


def test_launch_keeps_old_direct_resource_after_an_installed_template_update(
    candidate, monkeypatch
):
    request, _, _, _ = candidate
    extension = request.launch_directory / ".pi/extensions/git-harness.ts"
    before = extension.read_bytes()
    monkeypatch.setattr(
        configuration, "render", lambda executable: configuration.SIGNATURE + b"new template\n"
    )
    assert launch.extension_for(request.launch_directory) == extension
    assert extension.read_bytes() == before


@pytest.mark.parametrize("relative", ["agents/developer/1", "agents/reviewer/2"])
def test_nested_launch_uses_actual_cwd_and_explicit_root_extension(candidate, relative):
    request, _, _, _ = candidate
    nested = request.launch_directory / relative
    nested.mkdir(parents=True)
    plan = launch.plan(
        replace(request, launch_directory=nested, registration_path=nested / "agent.json")
    )
    assert plan.cwd == nested
    assert Path(plan.argv[3]) == request.launch_directory / ".pi/extensions/git-harness.ts"
    assert plan.environment[native.REGISTRATION] == str(nested / "agent.json")


def test_changed_closest_extension_does_not_fall_back_to_ancestor(candidate):
    request, _, _, _ = candidate
    nested = request.launch_directory / "nested"
    path = nested / ".pi/extensions/git-harness.ts"
    path.parent.mkdir(parents=True)
    path.write_text("// user extension")
    with pytest.raises(HistoryConflict, match="changed"):
        launch.plan(
            replace(request, launch_directory=nested, registration_path=nested / "agent.json")
        )


def test_captured_resume_uses_original_profile_file_and_sdk_header(
    candidate, workspace, monkeypatch
):
    request, _, _, _ = candidate
    folder = workspace.root / "old-profile/sessions/origin"
    folder.mkdir(parents=True)
    file = folder / "old.jsonl"
    file.write_text(
        json.dumps(
            {"type": "session", "version": 3, "id": SID, "cwd": str(request.launch_directory)}
        )
        + "\n"
    )
    session = NativeSession("pi", SID, request.launch_directory, history_path=file)
    session = replace(
        session,
        history_context=read_context.encode(
            session,
            agent_dir=folder.parent.parent,
            session_file=file,
            session_dir=folder,
        ),
    )
    monkeypatch.setattr(launch, "retained_native_sessions", lambda *_: (session,))
    plan = launch.plan(replace(request, session_id=SID))
    assert plan.argv[-2:] == ("--session", str(file))
    assert plan.environment["PI_CODING_AGENT_DIR"] == str(folder.parent.parent)
    file.unlink()
    assert isinstance(
        managed.ManagedAdapter().launch(replace(request, session_id=SID)), Unsupported
    )
    assert not file.exists()


def test_missing_saved_origin_is_unsupported_and_does_not_create_native(candidate):
    request, _, _, _ = candidate
    assert isinstance(
        managed.ManagedAdapter().launch(replace(request, session_id=SID)), Unsupported
    )
    assert not (request.registration_path.parent / "history").exists()


def test_missing_verified_native_executable_is_unsupported(candidate, monkeypatch):
    request, _, _, _ = candidate
    monkeypatch.setattr(launch.shutil, "which", lambda *_, **__: None)
    assert isinstance(managed.ManagedAdapter().launch(request), Unsupported)


@pytest.mark.parametrize("missing", ["executable", "extension"])
def test_preflight_preserves_named_setup_refusal(candidate, monkeypatch, missing):
    request, _, _, _ = candidate
    if missing == "executable":
        monkeypatch.setattr(launch.shutil, "which", lambda *a, **kw: None)
        expected = "Pi verified native entry or Node is missing"
    else:
        (request.launch_directory / ".pi/extensions/git-harness.ts").unlink()
        expected = "Pi explicit installed extension is missing; run config"
    result = managed.ManagedAdapter().launch(request)
    assert isinstance(result, Unsupported) and result.reason == expected
    assert not request.registration_path.exists()
