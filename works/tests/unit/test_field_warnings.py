"""Field diagnostics stay content-free and scoped, not persisted across commands."""

import io
import json
import sys
import threading
from contextvars import copy_context
from types import SimpleNamespace

import pytest

from git_harness import diagnostics
from git_harness.cli import COMMANDS, main
from git_harness.harnesses.claude import hooks
from git_harness.harnesses.claude.history import _warn_fields
from git_harness.session import Target


def test_repeated_field_warning_logs_once_in_each_diagnostic_scope(workspace):
    target = Target(workspace.work / "agent.json", workspace.work)

    def command():
        for _ in range(3):
            _warn_fields({"new_optional": "PRIVATE_NATIVE_VALUE"}, set())
        return 0

    assert diagnostics.run_with_diagnostics(target, command) == 0
    path = target.runtime_directory / "diagnostics.log"
    assert path.read_text().count("new_optional") == 1
    assert diagnostics.run_with_diagnostics(target, command) == 0
    assert path.read_text().count("new_optional") == 2
    assert "PRIVATE_NATIVE_VALUE" not in path.read_text()


def test_field_scope_distinguishes_harness_operation_and_field(workspace):
    target = Target(workspace.work / "agent.json", workspace.work)

    def command():
        for harness, operation, field in [
            ("Claude", "read", "future"),
            ("Claude", "read", "future"),
            ("Codex", "read", "future"),
            ("Claude", "hook", "future"),
            ("Claude", "read", "another"),
        ]:
            diagnostics.native_fields(harness, {field: "PRIVATE_VALUE"}, set(), operation=operation)
        return 0

    diagnostics.run_with_diagnostics(target, command)
    log = (target.runtime_directory / "diagnostics.log").read_text()
    assert len(log.splitlines()) == 4 and "PRIVATE_VALUE" not in log


def test_separate_real_cli_scopes_remain_visible_in_one_outer_log(workspace, monkeypatch):
    target = Target(workspace.work / "agent.json", workspace.work)

    def command(args):
        _warn_fields({}, set(), ("timestamp",))
        _warn_fields({}, set(), ("timestamp",))
        return 0

    monkeypatch.setattr(COMMANDS["check"], "execute", command)
    diagnostics.run_with_diagnostics(target, lambda: main(["check"]) or main(["check"]))
    assert (target.runtime_directory / "diagnostics.log").read_text().count("timestamp") == 2


def test_helper_scope_resets_and_essential_error_does_not_leak_cache(workspace, monkeypatch):
    target = Target(workspace.work / "agent.json", workspace.work)
    payload = {
        "hook_event_name": "SessionStart",
        "session_id": "11111111-1111-4111-8111-111111111111",
        "cwd": str(workspace.work),
        "futureField": "PRIVATE_VALUE",
    }
    monkeypatch.setattr(hooks.channel_binding, "starting", lambda *args: None)

    def operation():
        for _ in range(2):
            monkeypatch.setattr(
                sys, "stdin", SimpleNamespace(buffer=io.BytesIO(json.dumps(payload).encode()))
            )
            assert hooks.main() == 0
        return 0

    diagnostics.run_with_diagnostics(target, operation)
    assert (target.runtime_directory / "diagnostics.log").read_text().count("futureField") == 2


def test_readonly_field_warning_creates_no_log_and_later_diagnostics_still_record(
    workspace, capsys
):
    target = Target(workspace.work / "agent.json", workspace.work)
    before = sorted(str(path) for path in workspace.root.rglob("*"))
    with diagnostics.warning_scope():
        _warn_fields({"future": "PRIVATE_VALUE"}, set())
        assert sorted(str(path) for path in workspace.root.rglob("*")) == before
        diagnostics.run_with_diagnostics(target, lambda: _warn_fields({"future": None}, set()) or 0)
    assert (target.runtime_directory / "diagnostics.log").read_text().count("future") == 1
    captured = capsys.readouterr()
    assert captured.out == captured.err == ""


def test_existing_helper_threads_share_only_their_copied_warning_scope(workspace):
    target = Target(workspace.work / "agent.json", workspace.work)

    def operation():
        _warn_fields({"future": "PRIVATE_VALUE"}, set())
        threads = [
            threading.Thread(
                target=copy_context().run, args=(lambda: _warn_fields({"future": None}, set()),)
            )
            for _ in range(2)
        ]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(timeout=2)
            assert not thread.is_alive()
        return 0

    diagnostics.run_with_diagnostics(target, operation)
    assert (target.runtime_directory / "diagnostics.log").read_text().count("future") == 1


def test_warning_scope_resets_on_exception(workspace):
    target = Target(workspace.work / "agent.json", workspace.work)

    def fail():
        _warn_fields({"future": None}, set())
        raise ValueError("essential field failure")

    with pytest.raises(ValueError, match="essential field failure"):
        diagnostics.run_with_diagnostics(target, fail)
    diagnostics.run_with_diagnostics(target, lambda: _warn_fields({"future": None}, set()) or 0)
    assert (target.runtime_directory / "diagnostics.log").read_text().count("future") == 2


@pytest.mark.parametrize("name", ["claude", "codex", "pi", "opencode", "antigravity"])
def test_each_owning_codec_uses_one_field_key_per_scope(workspace, name):
    from importlib import import_module

    codec = import_module(f"git_harness.harnesses.{name}.history")
    target = Target(workspace.work / "agent.json", workspace.work)

    def command():
        for _ in range(3):
            codec._warn_fields({"future": "PRIVATE_VALUE"}, set(), ("missing",))
        return 0

    diagnostics.run_with_diagnostics(target, command)
    log = (target.runtime_directory / "diagnostics.log").read_text()
    assert log.count("future") == log.count("missing optional native field missing") == 1
    assert "PRIVATE_VALUE" not in log
