"""Interactive diagnostic I/O never changes the owned operation's lifetime."""

import sys

import pytest

from git_harness import diagnostics
from git_harness.defaults import Environment
from git_harness.errors import ExitCode, GitHarnessError
from git_harness.session import Target, resolve_target

pytestmark = pytest.mark.unit


@pytest.mark.parametrize(
    "directory,filename,explicit",
    [
        (".harness", "agent.json", False),
        ("custom", "worker.json", False),
        ("custom", "worker.json", True),
    ],
)
def test_target_derived_file_is_private_readable_and_append_only(
    tmp_path, capsys, directory, filename, explicit
):
    env = Environment.from_environ({"GIT_HARNESS_DIR": directory, "GIT_HARNESS_FILE": filename})
    value = str(tmp_path)
    if explicit:
        (tmp_path / "selected").mkdir()
        value = str(tmp_path / "selected" / "chosen.json")
    target = resolve_target(value, tmp_path, env, create=True)
    path = target.path.parent / "diagnostics.log"

    def operation():
        diagnostics.warn("warning: first 世界")
        assert "warning: first 世界" in path.read_text()
        return 0

    assert diagnostics.run_with_diagnostics(target, operation) == 0
    assert (
        diagnostics.run_with_diagnostics(target, lambda: diagnostics.warn("warning: second") or 0)
        == 0
    )
    assert path.read_text() == "warning: first 世界\nwarning: second\n"
    assert path.stat().st_mode & 0o777 == 0o600
    assert not target.runtime_directory.exists()
    assert not capsys.readouterr().err
    print("ordinary stderr", file=sys.stderr)
    assert capsys.readouterr().err == "ordinary stderr\n"


@pytest.mark.parametrize("status", [0, 7])
def test_open_failure_preserves_operation_and_reports_only_when_requested(tmp_path, status):
    target = Target(tmp_path / "agent.json", tmp_path)
    (target.path.parent / "diagnostics.log").mkdir()
    events, warnings = [], []

    def operation():
        events.append("run")
        diagnostics.warn("discarded diagnostic")
        return status

    assert diagnostics.run_with_diagnostics(target, operation, warning=warnings.append) == status
    assert events == ["run"] and warnings == ["Diagnostic logging is unavailable."]
    assert not target.runtime_directory.exists()


class FailingFile:
    def __init__(self, file, stage, failure):
        self.file, self.stage, self.failure = file, stage, failure

    def __getattr__(self, name):
        return getattr(self.file, name)

    def write(self, text):
        if self.stage[0] == self.failure:
            raise OSError("synthetic diagnostic write failure")
        return self.file.write(text)

    def flush(self):
        if self.failure == "final-flush":
            raise OSError("synthetic diagnostic flush failure")
        self.file.flush()

    def close(self):
        self.file.close()
        if self.failure == "close":
            raise OSError("synthetic final close/flush failure")


@pytest.mark.parametrize("failure", ["prepare", "native", "cleanup", "final-flush", "close"])
@pytest.mark.parametrize("status", [0, 7])
def test_all_post_open_failures_defer_without_changing_operation_or_cleanup(
    tmp_path, monkeypatch, capsys, failure, status
):
    target = Target(tmp_path / "agent.json", tmp_path)
    stage, events = ["prepare"], []
    original_stream = diagnostics._Stream
    monkeypatch.setattr(
        diagnostics, "_Stream", lambda file: original_stream(FailingFile(file, stage, failure))
    )

    def operation():
        try:
            events.append("prepare")
            print("prepare warning", file=sys.stderr)
            events.append("spawn")
            stage[0] = "native"
            print("native lifetime warning", file=sys.stderr)
            assert capsys.readouterr().err == ""
            events.append("native-exit")
            return status
        finally:
            stage[0] = "cleanup"
            print("cleanup warning", file=sys.stderr)
            events.append("cleanup")

    assert (
        diagnostics.run_with_diagnostics(
            target, operation, warning=lambda message: print(message, file=sys.stderr)
        )
        == status
    )
    assert events == ["prepare", "spawn", "native-exit", "cleanup"]
    error = capsys.readouterr().err
    assert error == "Diagnostic logging is unavailable.\n"


def test_diagnostic_loss_does_not_replace_other_pre_spawn_failure(tmp_path, monkeypatch, capsys):
    target = Target(tmp_path / "agent.json", tmp_path)
    original_stream = diagnostics._Stream
    monkeypatch.setattr(
        diagnostics,
        "_Stream",
        lambda file: original_stream(FailingFile(file, ["prepare"], "prepare")),
    )
    original = GitHarnessError("original_conflict", "original failure", ExitCode.CONFLICT)
    events = []

    def operation():
        try:
            print("warning", file=sys.stderr)
            raise original
        finally:
            events.append("original-cleanup")

    with pytest.raises(GitHarnessError) as error:
        diagnostics.run_with_diagnostics(target, operation)
    assert error.value is original and error.value.exit_code == ExitCode.CONFLICT
    assert events == ["original-cleanup"]
    assert not capsys.readouterr().err


def test_short_diagnostic_write_does_not_replace_success(tmp_path, monkeypatch, capsys):
    target = Target(tmp_path / "agent.json", tmp_path)
    original_stream = diagnostics._Stream

    class ShortFile(FailingFile):
        def write(self, text):
            return 0

    monkeypatch.setattr(
        diagnostics, "_Stream", lambda file: original_stream(ShortFile(file, [], "unused"))
    )
    assert (
        diagnostics.run_with_diagnostics(target, lambda: print("warning", file=sys.stderr) or 0)
        == 0
    )
    assert not capsys.readouterr().err


def test_nonfatal_warning_without_active_diagnostics_is_quiet_and_has_no_files(tmp_path, capsys):
    before = {p: (p.stat().st_mtime_ns, p.stat().st_size) for p in tmp_path.rglob("*")}
    diagnostics.warn("warning: compatible optional field")
    assert not capsys.readouterr().err
    assert {p: (p.stat().st_mtime_ns, p.stat().st_size) for p in tmp_path.rglob("*")} == before
    print("operation_failed: actual command error", file=sys.stderr)
    assert capsys.readouterr().err == "operation_failed: actual command error\n"


@pytest.mark.parametrize("active", [False, True])
@pytest.mark.parametrize("kind", ["conflict", "os", "value"])
def test_checkpoint_failure_keeps_closed_correlated_log_and_original_warning(
    tmp_path, monkeypatch, capsys, active, kind
):
    import os
    from types import SimpleNamespace
    from unittest.mock import Mock

    from git_harness import launch, processes
    from git_harness.history import HistoryConflict

    errors = {
        "conflict": HistoryConflict("PRIVATE history BODY"),
        "os": PermissionError(13, "PRIVATE history BODY"),
        "value": ValueError("PRIVATE history BODY"),
    }
    error = errors[kind]

    def rejected(*args, **kwargs):
        raise error

    monkeypatch.setattr(launch, "synchronize", rejected)
    stop = Mock()
    monkeypatch.setattr(processes, "stop_workers", stop)
    warnings = []
    target = Target(tmp_path / "selected.json", tmp_path)
    native = SimpleNamespace(
        owner=SimpleNamespace(agent_id="original"), harness="opencode", session_id="ses_test"
    )

    def operation():
        clean = launch.checkpoint_exit(
            target, object(), {}, {}, native, 3, warning=warnings.append, fresh=False, normal=True
        )
        return ExitCode.SUCCESS if clean else ExitCode.UNCERTAIN

    if active:
        assert diagnostics.run_with_diagnostics(target, operation) == ExitCode.UNCERTAIN
        text = (target.path.parent / "diagnostics.log").read_text()
        assert f"launcher_pid={os.getpid()}" in text
        assert f"exception_class={type(error).__name__}" in text
        assert "exception_file=launch.py" in text and "exception_function=checkpoint_exit" in text
        assert "PRIVATE" not in text and str(tmp_path) not in text
        assert f"exception_code={6 if kind == 'conflict' else 'unknown'}" in text
        assert f"exception_errno={13 if kind == 'os' else 'unknown'}" in text
    else:
        assert operation() == ExitCode.UNCERTAIN
        assert not (target.path.parent / "diagnostics.log").exists()
    assert warnings == ["original native history checkpoint failed"]
    stop.assert_not_called()  # Exit checkpoint cannot borrow today's workers.
    captured = capsys.readouterr()
    assert not captured.out and not captured.err
