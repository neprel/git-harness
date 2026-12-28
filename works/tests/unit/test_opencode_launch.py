"""Canonical launch-file selection is separate from cwd and ownership proof."""

import json
import subprocess
from types import SimpleNamespace

import pytest

from git_harness.harnesses.base import LaunchRequest, clean_environment
from git_harness.harnesses.opencode.adapter import Adapter
from git_harness.harnesses.opencode.configuration import helper_invocation
from git_harness.harnesses.opencode.launch import REGISTRATION, plan
from git_harness.invocation import installed_invocation


@pytest.mark.parametrize("name", ["one.json", "two.json", "state/record", ".harness/agent.json"])
def test_exact_file_handoff_without_completion_or_parent_mutation(workspace, name):
    selected = workspace.work / name
    environment = {
        **workspace.environment,
        "GIT_HARNESS_DIR": "state",
        "GIT_HARNESS_FILE": "record",
        REGISTRATION: "/inherited/conflicting.json",
    }
    before = dict(environment)
    cleaned = clean_environment({"opencode": Adapter()}, environment)
    assert REGISTRATION not in cleaned
    prepared = plan(LaunchRequest(workspace.work, selected, cleaned))
    assert prepared.argv == ("opencode",) and prepared.cwd == workspace.work
    assert prepared.environment[REGISTRATION] == str(selected)
    completed = subprocess.run(
        helper_invocation(installed_invocation(module="git_harness"), "prepare"),
        cwd=workspace.work,
        env=prepared.environment,
        capture_output=True,
        text=True,
    )
    assert completed.returncode == 0, completed.stderr
    assert json.loads(completed.stdout) == {
        "target": str(selected),
        "launch_directory": str(workspace.work),
    }
    assert list(workspace.work.iterdir()) == []
    assert environment == before and REGISTRATION not in cleaned


@pytest.mark.parametrize("value", ["", "relative.json", "/tmp/../target.json"])
def test_invalid_selection_does_not_fall_back_to_native_defaults(workspace, value):
    environment = {**workspace.environment, REGISTRATION: value}
    completed = subprocess.run(
        helper_invocation(installed_invocation(module="git_harness"), "prepare"),
        cwd=workspace.work,
        env=environment,
        capture_output=True,
        text=True,
    )
    assert completed.returncode != 0 and not completed.stdout
    assert list(workspace.work.iterdir()) == []


def test_resume_argument_and_directory_selection_refusal(workspace):
    selected = workspace.work / "session.json"
    prepared = plan(LaunchRequest(workspace.work, selected, {}, "ses_saved"))
    assert prepared.argv == ("opencode", "--session", "ses_saved")
    with pytest.raises(ValueError):
        plan(LaunchRequest(workspace.work, workspace.work, {}))


def test_public_supported_launch_uses_exact_file(workspace, monkeypatch):
    from git_harness.harnesses.base import Unsupported
    from git_harness.harnesses.opencode import adapter

    request = LaunchRequest(workspace.work, workspace.work / "one.json", {})
    monkeypatch.setattr(adapter, "sys", SimpleNamespace(platform="linux"))
    assert Adapter().launch(request) == plan(request)
    monkeypatch.setattr(adapter, "sys", SimpleNamespace(platform="darwin"))
    assert Adapter().launch(request) == plan(request)
    assert Adapter().launch(request) == plan(request)
    monkeypatch.setattr(adapter, "sys", SimpleNamespace(platform="win32"))
    assert isinstance(Adapter().launch(request), Unsupported)


@pytest.mark.parametrize(
    "failure",
    [
        None,
        "environment",
        "native-error",
        "registration-refused",
        "helper-arguments",
        "unknown-shape",
    ],
)
def test_actual_cases_configuration_guard_retains_owning_caller_conjunct(
    workspace, monkeypatch, failure
):
    import ast
    import contextlib
    from pathlib import Path

    from git_harness.session import atomic_json
    from tests.support.native_isolation import record_failure

    source = Path(__file__).parents[1] / "native/opencode/cases_controller.py"
    function = next(
        node
        for node in ast.parse(source.read_text()).body
        if isinstance(node, ast.FunctionDef) and node.name == "launch_case"
    )
    start = next(
        i
        for i, node in enumerate(function.body)
        if isinstance(node, ast.Assign) and ast.unparse(node.targets[0]) == "configuration_rows"
    )
    consumer = compile(
        ast.Module(body=function.body[start : start + 4], type_ignores=[]), str(source), "exec"
    )
    environment = dict(workspace.environment)
    before = dict(environment)
    request = LaunchRequest(workspace.work, workspace.work / "record.json", environment)
    prepared = plan(request)
    completed = subprocess.run(
        helper_invocation(installed_invocation(module="git_harness"), "prepare"),
        cwd=workspace.work,
        env=prepared.environment,
        capture_output=True,
        text=True,
    )
    assert completed.returncode == 0 and environment == before
    actual_rows = [{"pid": 123, "directory": str(workspace.work)}]
    if failure == "environment":
        environment["OPENCODE_PASSWORD"] = "PRIVATE_CHANGED"
    elif failure == "native-error":
        # Controlled Native console boundary, using an actual rejected owning helper result.
        rejected = subprocess.run(
            helper_invocation(installed_invocation(module="git_harness"), "prepare"),
            cwd=workspace.work,
            env={**prepared.environment, REGISTRATION: "relative.json"},
            capture_output=True,
            text=True,
        )
        assert rejected.returncode != 0 and rejected.stderr
        actual_rows.append({"error": rejected.stderr})
    elif failure == "registration-refused":
        plugin = (source.parents[3] / "src/git_harness/harnesses/opencode/plugin.ts").read_text()
        assert 'console.error("git-harness registration refused: " + value.reason)' in plugin
        actual_rows.append({"error": "git-harness registration refused: PRIVATE_REASON"})
    elif failure == "helper-arguments":
        import io
        from contextlib import redirect_stderr

        from git_harness.harnesses.opencode import registration

        errors = io.StringIO()
        with redirect_stderr(errors):
            assert registration.main(["invalid"]) == 4
        actual_rows.append({"error": errors.getvalue().rstrip("\n")})
    elif failure == "unknown-shape":
        actual_rows.append({"error": {"PRIVATE_NATIVE": "unrecognized"}})
    reads = []
    report = {"cases": []}
    output = workspace.root / "evidence"
    output.mkdir()
    scope = dict(
        rows=lambda: reads.append(True) or actual_rows,
        contextlib=contextlib,
        report=report,
        env=environment,
        before=before,
        atomic_json=atomic_json,
        out=output,
    )
    if failure is None:
        exec(consumer, scope)
    else:
        message = (
            "caller environment changed"
            if failure == "environment"
            else "Native reported Core error rows"
        )
        with pytest.raises(AssertionError, match=message):
            exec(consumer, scope)
        scope["atomic_json"] = lambda *args: (_ for _ in ()).throw(OSError("PRIVATE_OBSERVER"))
        with pytest.raises(AssertionError, match=message):
            exec(consumer, scope)
    assert len(reads) == (1 if failure is None else 2)
    private = output / "controller.json"
    assert private.stat().st_mode & 0o777 == 0o600
    assert json.loads(private.read_text())["failure_observation"] == {
        "launch_environment_unchanged": failure != "environment",
        "launch_error_count": int(failure not in {None, "environment"}),
        "launch_registration_refused_count": int(failure == "registration-refused"),
        "launch_helper_arguments_count": int(failure == "helper-arguments"),
        "launch_unclassified_error_count": int(failure in {"native-error", "unknown-shape"}),
    }
    public = record_failure(output, "opencode-cases", {"controller": report})
    assert public["observation"] == report["failure_observation"]
    assert "PRIVATE" not in json.dumps(public) and str(workspace.root) not in json.dumps(public)
    assert not request.registration_path.exists() and not (workspace.work / ".harness").exists()
