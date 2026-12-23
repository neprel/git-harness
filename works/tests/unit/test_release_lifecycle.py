"""Changed-property native-fixture controls; not native qualification."""

import json
from dataclasses import replace
from pathlib import Path

import pytest

from git_harness.harnesses.base import ConfigureRequest, LaunchRequest
from git_harness.harnesses.pi import configuration, launch
from git_harness.invocation import installed_invocation
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner
from tests.native.mcp_switch import stable_runtime
from tests.native.pi.capsule import digest, managed_layout


@pytest.mark.parametrize("change", [None, "label", "same-generation", "legacy"])
def test_switch_oracle_requires_stable_label_and_fresh_private_generation(change):
    first = NativeSession(
        "claude",
        "A",
        Path("/synthetic"),
        owner=RuntimeOwner("stable-label", ProcessIdentity(100, 1), "first", "a" * 32),
    )
    second = replace(
        first,
        harness="codex",
        session_id="B",
        owner=replace(first.owner, process=ProcessIdentity(101, 2), generation="b" * 32),
    )
    if change == "label":
        second = replace(second, owner=replace(second.owner, agent_id="changed-label"))
    elif change == "same-generation":
        second = replace(second, owner=replace(second.owner, generation=first.owner.generation))
    elif change == "legacy":
        second = replace(second, owner=replace(second.owner, generation=""))
    if change is None:
        stable_runtime(None, first)
        stable_runtime(first, second)
    else:
        with pytest.raises(AssertionError):
            stable_runtime(first, second)


@pytest.mark.parametrize("changed", [False, True])
def test_managed_native_fixture_copies_verified_tree_and_routes_through_supported_wrapper(
    workspace, changed
):
    prefix = workspace.root / "provisioned"
    package = prefix / "node_modules/@earendil-works/pi-coding-agent"
    entry = package / "dist/cli.js"
    entry.parent.mkdir(parents=True)
    entry.write_text("#!/usr/bin/env node\n// Synthetic fixture entry; not executed.\n")
    entry.chmod(0o700)
    (package / "package.json").write_text(
        json.dumps(
            {
                "name": "@earendil-works/pi-coding-agent",
                "version": "synthetic",
                "bin": {"pi": "dist/cli.js"},
            }
        )
    )
    binary = prefix / "node_modules/.bin/pi"
    binary.parent.mkdir()
    binary.symlink_to("../@earendil-works/pi-coding-agent/dist/cli.js")
    lock = prefix / "package-lock.json"
    lock.write_text("{}")
    record = {"lock_file": str(lock), "version": "synthetic", "sha256": digest(entry)}
    if changed:
        entry.write_text("changed after manifest verification")
    node = workspace.executable("node", "raise AssertionError('preflight must not execute Node')")
    if changed:
        with pytest.raises(AssertionError):
            managed_layout(workspace, record, entry, node)
        return
    copied = managed_layout(workspace, record, entry, node)
    assert copied.read_bytes() == entry.read_bytes() and copied != entry
    configuration.configure(
        ConfigureRequest(
            workspace.work,
            workspace.work,
            workspace.environment,
            installed_invocation(module="git_harness"),
        )
    )
    request = LaunchRequest(workspace.work, workspace.work / "agent.json", workspace.environment)
    planned = launch.plan(request)
    assert planned.argv[0] == str(Path(workspace.environment["PI_CODING_AGENT_DIR"]) / "bin/pi")
    assert "--extension" in planned.argv and "--session" not in planned.argv
    assert not request.registration_path.exists()


def test_locator_only_retired_in_memory_backend_cannot_reconnect(monkeypatch):
    from git_harness.harnesses.opencode import origin, read_context
    from git_harness.harnesses.opencode.api import APIError

    native = NativeSession(
        "opencode",
        "ses_retired",
        Path("/synthetic"),
        owner=None,
        runtime_context=json.dumps(
            {
                "backend": {"pid": 100, "created_at": 1},
                "url": "http://127.0.0.1:1",
                "view": "/synthetic/view.sock",
                "origin": {
                    "version": 1,
                    "mode": "managed",
                    "database": ":memory:",
                    "service_file": "/synthetic/service.json",
                },
            }
        ),
    )
    monkeypatch.setattr(
        origin, "connect", lambda *a, **k: pytest.fail("unowned memory must not reconnect")
    )
    with pytest.raises(APIError, match="instance is unverified"):
        read_context.bound_client(native)


@pytest.mark.parametrize("platform", ["darwin", "linux"])
@pytest.mark.parametrize("birth", ["same", "changed-before", "changed-after"])
def test_pi_native_environment_observation_uses_correct_os_and_exact_birth(platform, birth):
    import ast
    from types import SimpleNamespace

    path = Path(__file__).parents[1] / "native/pi/controller.py"
    function = next(
        node
        for node in ast.parse(path.read_text()).body
        if isinstance(node, ast.FunctionDef) and node.name == "runtime_environment"
    )
    calls = []
    times = iter([2 if birth == "changed-before" else 1, 2 if birth == "changed-after" else 1])

    def read(kind):
        calls.append(kind)
        return {"PI_MANAGED_INSTALL_ROOT": "/synthetic/managed"}

    process = SimpleNamespace(create_time=lambda: next(times), environ=lambda: read("linux"))
    namespace = {
        "psutil": SimpleNamespace(Process=lambda pid: process),
        "native": SimpleNamespace(_darwin_environment=lambda pid: read("darwin")),
        "sys": SimpleNamespace(platform=platform),
    }
    exec(compile(ast.Module(body=[function], type_ignores=[]), str(path), "exec"), namespace)
    if birth == "same":
        assert namespace["runtime_environment"](ProcessIdentity(100, 1)) == {
            "PI_MANAGED_INSTALL_ROOT": "/synthetic/managed"
        }
    else:
        with pytest.raises(AssertionError):
            namespace["runtime_environment"](ProcessIdentity(100, 1))
    assert calls == ([] if birth == "changed-before" else [platform])


def test_pi_first_managed_argv_selects_directory_before_registration_parent_exists(
    workspace, monkeypatch, capsys
):
    import ast
    import sys

    from git_harness.cli import main
    from git_harness.defaults import DEFAULTS
    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.base import LaunchPlan
    from git_harness.session import Target
    from tests.support.fake_harness import FakeHarness

    target = Target(workspace.work / "selected/agent.json", workspace.work)
    assert not target.path.parent.exists()
    monkeypatch.setenv("GIT_HARNESS_DIR", "selected")
    adapter = FakeHarness()
    adapter.name = "pi"
    adapter.launch = lambda request: LaunchPlan(
        ("fake-executable",), request.launch_directory, request.environment
    )
    monkeypatch.setitem(HARNESSES, "pi", adapter)
    source = Path(__file__).parents[1] / "native/pi/controller.py"
    call = next(
        node
        for node in ast.walk(ast.parse(source.read_text()))
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "View"
        and isinstance(node.args[0], ast.Constant)
        and node.args[0].value == "A"
    )
    arguments = eval(
        compile(ast.Expression(call.args[1]), str(source), "eval"),
        {"sys": sys, "target": target, "DEFAULTS": DEFAULTS},
    )
    result = main([*arguments[4:], "--print"])
    output = capsys.readouterr()
    assert result == 0, "fresh managed invocation must plan before DIR exists"
    assert "fake-executable" in output.out and not output.err
    assert not target.path.parent.exists(), "read-only planning must not create registration state"
