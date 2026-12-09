import os
import sys

import pytest

from git_harness.diagnostics import run_with_diagnostics
from git_harness.errors import ExitCode, GitHarnessError
from git_harness.session import Target


@pytest.mark.parametrize("status", [0, 9])
def test_actual_closed_fd_write_keeps_operation_and_defers_error(tmp_path, capsys, status):
    target = Target(tmp_path / "selected.json", tmp_path)
    events = []

    def operation():
        try:
            os.close(sys.stderr.fileno())
            print("warning after actual fd failure", file=sys.stderr)
            sys.stderr.flush()
            assert capsys.readouterr().err == ""
            events.append("original operation continued")
            return status
        finally:
            events.append("original cleanup")

    assert run_with_diagnostics(target, operation) == (status or 1)
    assert events == ["original operation continued", "original cleanup"]
    assert "diagnostic file write or flush failed" in capsys.readouterr().err


@pytest.mark.parametrize("failure", [GitHarnessError("original", "conflict", ExitCode.CONFLICT), KeyboardInterrupt()])
def test_real_io_loss_retains_original_exception_and_cleanup(tmp_path, capsys, failure):
    target = Target(tmp_path / "selected.json", tmp_path)
    events = []

    def operation():
        try:
            os.close(sys.stderr.fileno())
            print("lost diagnostic", file=sys.stderr)
            raise failure
        finally:
            events.append("cleanup")

    with pytest.raises(type(failure)) as caught:
        run_with_diagnostics(target, operation)
    assert caught.value is failure
    assert events == ["cleanup"]
    assert "diagnostic file write or flush failed" in capsys.readouterr().err
