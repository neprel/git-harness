"""Human presentation uses known outcomes, never rewrites adapter text."""

from types import SimpleNamespace

import pytest

from git_harness.cli import main
from git_harness.commands import COMMANDS
from git_harness.errors import ExitCode, GitHarnessError
from git_harness.harnesses.base import Activity, ProbeResult
from git_harness.launch import inactive
from git_harness.presentation import error_message
from git_harness.session import NativeSession


@pytest.mark.parametrize("code", [1, 2, 3, 4, 5, 6])
@pytest.mark.parametrize("mode", [[], ["--quiet"], ["--verbose"]])
def test_error_boundary_keeps_exit_and_only_verbose_diagnostics(monkeypatch, capsys, code, mode):
    def execute(args):
        raise GitHarnessError("synthetic_code", "private backend diagnostic", ExitCode(code))

    monkeypatch.setitem(
        COMMANDS,
        "synthetic",
        SimpleNamespace(
            name="synthetic", description="synthetic", configure=lambda p: None, execute=execute
        ),
    )
    assert main(["synthetic", *mode]) == code
    result = capsys.readouterr()
    assert not result.out and result.err
    assert ("synthetic_code: private backend diagnostic" in result.err) == (mode == ["--verbose"])


def test_typed_action_is_preserved_without_raw_reason():
    error = GitHarnessError(
        "internal", "private backend diagnostic", user_message="Close the session, then retry."
    )
    assert error_message(error) == "Close the session, then retry."
    assert str(error) == "private backend diagnostic" and error.code == "internal"


def test_surviving_writer_recovery_remains_actionable_without_default_diagnosis(workspace):
    native = NativeSession("synthetic", "selected", workspace.work)
    result = ProbeResult(True, Activity.BUSY, "bounded surviving backend reason")
    adapter = SimpleNamespace(name="synthetic", probe=lambda r: result)
    with pytest.raises(GitHarnessError) as caught:
        inactive(native, {"synthetic": adapter}, 1)
    assert caught.value.code == "live_owner" and caught.value.exit_code == 6
    assert "bounded surviving backend reason" in str(caught.value)
    assert "Finish or interrupt" in error_message(caught.value)
    assert "bounded surviving backend reason" not in error_message(caught.value)


@pytest.mark.parametrize("option", [["--json"], ["--hook", "synthetic"]])
def test_machine_and_hook_error_details_keep_existing_format(monkeypatch, capsys, option):
    def configure(parser):
        parser.add_argument("--json", action="store_true")
        parser.add_argument("--hook")

    def execute(args):
        raise GitHarnessError(
            "synthetic_code", "bounded reason", ExitCode.CONFLICT, user_message="Short action."
        )

    monkeypatch.setitem(
        COMMANDS,
        "synthetic",
        SimpleNamespace(
            name="synthetic", description="synthetic", configure=configure, execute=execute
        ),
    )
    assert main(["synthetic", *option]) == 6
    result = capsys.readouterr()
    assert not result.out and result.err == "synthetic_code: bounded reason\n"
