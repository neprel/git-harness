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


@pytest.fixture
def managed_install(workspace, monkeypatch):
    from types import SimpleNamespace

    configuration.configure(
        ConfigureRequest(
            workspace.work,
            workspace.work,
            workspace.environment,
            installed_invocation(module="git_harness"),
        )
    )
    profile = workspace.root / "managed agent"
    wrapper = profile / "bin/pi"
    wrapper.parent.mkdir(parents=True)
    fixture = Path(__file__).parents[1] / "fixtures/pi-managed-launcher.sh"
    wrapper.write_bytes(fixture.read_bytes())
    wrapper.chmod(0o700)
    pointer = profile / "install/current-version"
    pointer.parent.mkdir()
    pointer.write_text("arbitrary-version-name\n")
    release = profile / "install/releases/arbitrary-version-name"
    package = release / "node_modules/@earendil-works/pi-coding-agent"
    (package / "dist").mkdir(parents=True)
    (package / "package.json").write_text(
        json.dumps(
            {
                "name": "@earendil-works/pi-coding-agent",
                "version": "synthetic-unpinned",
                "bin": {"pi": "dist/cli.js"},
            }
        )
    )
    entry = package / "dist/cli.js"
    entry.write_text("#!/usr/bin/env node\n// synthetic entry, not executed as JavaScript\n")
    entry.chmod(0o700)
    (release / "node_modules/.bin").mkdir()
    (release / "node_modules/.bin/pi").symlink_to(entry)
    node = workspace.executable(
        "node",
        """import json,os,sys
print(json.dumps({'argv':sys.argv[1:],'cwd':os.getcwd(),
'env':{k:os.environ.get(k) for k in ['PATH','PI_MANAGED_INSTALL_ROOT',
'PI_CODING_AGENT_DIR','_GIT_HARNESS_PI_REGISTRATION']}}))""",
    )
    environment = {**workspace.environment, "PATH": str(wrapper.parent) + ":" + str(workspace.bin)}
    request = LaunchRequest(workspace.work, workspace.work / "exact-custom.json", environment)
    return SimpleNamespace(**locals())


@pytest.mark.parametrize("managed_node", [False, True])
def test_managed_wrapper_exec_preserves_native_dispatch_environment_and_argv(
    managed_install, managed_node
):
    import subprocess

    f = managed_install
    if managed_node:
        payload = f.node.with_name("node-payload")
        f.node.rename(payload)  # no PATH Node; only the wrapper-managed Node exists
        node = Path(f.environment["XDG_DATA_HOME"]) / "pi-node/current/bin/node"
        node.parent.mkdir(parents=True)
        node.symlink_to(payload)
    plan = launch.plan(f.request)
    assert plan.argv == (
        str(f.wrapper),
        "--extension",
        str(f.workspace.work / ".pi/extensions/git-harness.ts"),
    )
    assert plan.environment["PATH"] == f.environment["PATH"]
    assert "PI_MANAGED_INSTALL_ROOT" not in plan.environment
    result = subprocess.run(
        plan.argv,
        cwd=plan.cwd,
        env=plan.environment,
        capture_output=True,
        text=True,
        timeout=5,
        check=True,
    )
    observed = json.loads(result.stdout)
    assert observed["argv"] == [str(f.release / "node_modules/.bin/pi"), *plan.argv[1:]]
    assert observed["cwd"] == str(f.request.launch_directory)
    assert observed["env"]["PI_MANAGED_INSTALL_ROOT"] == str(f.profile / "install")
    assert observed["env"]["PI_CODING_AGENT_DIR"] == f.environment["PI_CODING_AGENT_DIR"]
    assert observed["env"][native.REGISTRATION] == str(f.request.registration_path)
    assert observed["env"]["PATH"].endswith(f.environment["PATH"])
    assert (observed["env"]["PATH"] != f.environment["PATH"]) is managed_node


@pytest.mark.parametrize(
    "change,reason",
    [
        ("recipe", "recipe"),
        ("pointer-traversal", "pointer"),
        ("pointer-empty", "pointer"),
        ("pointer-no-lf", "pointer"),
        ("release-missing", "inputs"),
        ("package", "package"),
        ("entry", "package"),
        ("escape", "escapes"),
    ],
)
def test_managed_wrapper_refuses_changed_or_unverified_inputs(managed_install, change, reason):
    f = managed_install
    if change == "recipe":
        f.wrapper.write_text(
            f.wrapper.read_text().replace('exec "$pi_release_bin" "$@"', 'exec unexpected "$@"')
        )
    elif change.startswith("pointer"):
        f.pointer.write_text(
            {
                "pointer-traversal": "../outside\n",
                "pointer-empty": "\n",
                "pointer-no-lf": "arbitrary-version-name",
            }[change]
        )
    elif change == "release-missing":
        f.pointer.write_text("missing\n")
    elif change == "package":
        (f.package / "package.json").write_text(
            json.dumps({"name": "unrelated", "bin": {"pi": "dist/cli.js"}})
        )
    elif change == "entry":
        (f.package / "package.json").write_text(
            json.dumps({"name": "@earendil-works/pi-coding-agent", "bin": {"pi": "dist/other.js"}})
        )
    elif change == "escape":
        f.release.rename(f.workspace.root / "escaped")
        f.release.symlink_to(f.workspace.root / "escaped", target_is_directory=True)
    before = f.pointer.read_bytes(), f.wrapper.read_bytes()
    with pytest.raises(HistoryConflict, match=reason):
        launch.plan(f.request)
    assert (f.pointer.read_bytes(), f.wrapper.read_bytes()) == before


def test_managed_wrapper_symlink_and_captured_resume_keep_exact_profile_and_file(
    managed_install, monkeypatch
):
    f = managed_install
    alias = f.workspace.bin / "pi"
    alias.symlink_to(f.wrapper)
    request = replace(f.request, environment={**f.environment, "PATH": str(f.workspace.bin)})
    captured = f.workspace.root / "captured-profile/sessions"
    captured.mkdir(parents=True)
    file = captured / "synthetic.jsonl"
    file.write_text(
        json.dumps({"type": "session", "version": 3, "id": SID, "cwd": str(f.workspace.work)})
        + "\n"
    )
    session = NativeSession("pi", SID, f.workspace.work, history_path=file)
    session = replace(
        session,
        history_context=read_context.encode(
            session, agent_dir=captured.parent, session_file=file, session_dir=captured
        ),
    )
    monkeypatch.setattr(launch, "retained_native_sessions", lambda *_: (session,))
    plan = launch.plan(replace(request, session_id=SID))
    assert plan.argv[0] == str(f.wrapper)
    assert plan.argv[-2:] == ("--session", str(file))
    assert plan.environment["PI_CODING_AGENT_DIR"] == str(captured.parent)
    assert plan.environment[native.REGISTRATION] == str(request.registration_path)


def test_managed_preflight_never_executes_the_wrapper_or_node(managed_install, monkeypatch):
    import subprocess

    def forbidden(*args, **kwargs):
        pytest.fail("read-only preflight executed a subprocess")

    monkeypatch.setattr(subprocess, "Popen", forbidden)
    plan = launch.plan(managed_install.request)
    assert plan.argv[0] == str(managed_install.wrapper)


def test_managed_dispatch_resolves_relative_path_from_selected_launch_directory(managed_install):
    import os
    import subprocess

    f = managed_install
    cwd = f.workspace.work / "nested role"
    cwd.mkdir()
    relative = ":".join(os.path.relpath(p, cwd) for p in [f.wrapper.parent, f.workspace.bin])
    environment = {**f.environment, "PATH": relative}
    plan = launch.plan(replace(f.request, launch_directory=cwd, environment=environment))
    result = subprocess.run(
        plan.argv,
        cwd=plan.cwd,
        env=plan.environment,
        capture_output=True,
        text=True,
        timeout=5,
        check=True,
    )
    observed = json.loads(result.stdout)
    assert observed["cwd"] == str(cwd) and observed["env"]["PATH"] == relative
    assert observed["env"][native.REGISTRATION] == str(f.request.registration_path)
