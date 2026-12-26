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


@pytest.mark.parametrize(
    "code,expected",
    [
        (1, "Operation failed."),
        (2, "Invalid arguments or configuration."),
        (3, "Session unavailable."),
        (4, "Operation unsupported."),
        (5, "Operation status unknown."),
        (6, "Cannot continue: session or history conflict."),
    ],
)
def test_common_error_text_is_brief_without_raw_reason_or_retry_sermon(code, expected):
    error = GitHarnessError("internal", "private receipt/owner/path", ExitCode(code))
    assert error_message(error) == expected
    assert str(error) == "private receipt/owner/path" and int(error.exit_code) == code


@pytest.mark.parametrize("mode", [[], ["--quiet"], ["--verbose"]])
def test_completed_void_submission_does_not_need_extra_receipt(
    monkeypatch,
    capsys,
    workspace,
    mode,
):
    import io

    from git_harness.commands import message
    from git_harness.delivery import DeliveryResult, DeliveryStatus

    calls = []

    def completed(*args):
        calls.append(args)
        return DeliveryResult(
            DeliveryStatus.ACCEPTED, "complete supported void API call; no extra receipt", "native"
        )

    monkeypatch.setattr(message, "deliver", completed)
    monkeypatch.setattr("sys.stdin", io.StringIO(""))
    assert main(["message", "literal input", "--target", str(workspace.work), *mode]) == 0
    output = capsys.readouterr()
    assert len(calls) == 1 and not output.err
    if mode == ["--quiet"]:
        assert output.out == ""
    else:
        assert output.out.startswith("Message sent.\n")
        assert ("no extra receipt" in output.out) == (mode == ["--verbose"])


@pytest.mark.parametrize("mode", [[], ["--quiet"], ["--verbose"]])
def test_native_process_streams_are_not_reformatted(monkeypatch, capfd, workspace, mode):
    import subprocess
    import sys

    output = "\x1b[31mDelivery not confirmed. Native bytes stay literal.\x1b[0m\n"
    errors = "native receipt/owner text stays literal\n"

    def execute(args):
        child = subprocess.run(
            [
                sys.executable,
                "-c",
                "import sys;sys.stdout.write(sys.argv[1]);sys.stderr.write(sys.argv[2])",
                output,
                errors,
            ],
            cwd=workspace.work,
            env=workspace.environment,
            check=False,
        )
        return child.returncode

    monkeypatch.setitem(
        COMMANDS,
        "native-bytes",
        SimpleNamespace(
            name="native-bytes",
            description="owned Python stream stand-in",
            configure=lambda parser: None,
            execute=execute,
        ),
    )
    assert main(["native-bytes", *mode]) == 0
    captured = capfd.readouterr()
    assert captured.out == output and captured.err == errors
