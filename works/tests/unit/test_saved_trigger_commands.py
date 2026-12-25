"""CLI save/remove adapts typed configuration to the existing worker mechanism."""

import sys

import pytest

from git_harness.cli import main
from git_harness.errors import GitHarnessError
from git_harness.harnesses import HARNESSES
from git_harness.session import read_registration
from tests.unit.test_trigger_definitions import current as current


@pytest.fixture
def invoke(current, monkeypatch):
    target, native, adapter, _ = current
    monkeypatch.setitem(HARNESSES, "fake", adapter)
    monkeypatch.chdir(target.launch_directory)

    def call(*arguments):
        app = (arguments[0], "--target", str(target.path), *arguments[1:])
        monkeypatch.setattr(sys, "orig_argv", (sys.executable, "-m", "git_harness", *app))
        return main(app)

    return call


@pytest.mark.parametrize(
    "command,options",
    [
        ("timer", ["--every", "1h"]),
        (
            "watcher",
            ["--path", "../tasks/**", "--ignore", "../private/**", "--inactive-for", "30m"],
        ),
    ],
)
def test_save_publishes_typed_config_then_starts_with_existing_background_proof(
    invoke, current, monkeypatch, command, options
):
    module = __import__("git_harness.commands." + command, fromlist=["unused"])
    target, native, _, _ = current
    calls = []

    def start(spec, child, timeout, **kwargs):
        kind = spec.kind
        assert (
            read_registration(target)["triggers"][kind]["named"] == spec.definition["configuration"]
        )
        assert "--save" in child and "--background" not in child
        assert spec.owner == native.owner
        assert read_registration(target)["agent_id"] == native.owner.agent_id
        calls.append(spec)
        return {"id": "synthetic", "record": {"pid": 42}}

    monkeypatch.setattr(module, "start_background", start)
    assert invoke(command, *options, "--name", "named", "--save", "--background") == 0
    assert len(calls) == 1
    configuration = calls[0].definition["configuration"]
    assert (
        not {"pid", "owner", "command", "argv", "environment", "background", "cwd"}
        & configuration.keys()
    )
    if command == "watcher":
        assert configuration["path"] == ["../tasks/**"]
    else:
        assert configuration["every"] == 3600 and configuration["timezone"] is None


@pytest.mark.parametrize(
    "command,options", [("timer", ["--every", "1h"]), ("watcher", ["--path", "tasks/**"])]
)
def test_start_failure_retains_saved_definition_and_original_named_error(
    invoke, current, monkeypatch, capsys, command, options
):
    module = __import__("git_harness.commands." + command, fromlist=["unused"])

    def fail(*a, **kw):
        raise GitHarnessError("worker_start_failed", "controlled original startup", 5)

    monkeypatch.setattr(module, "start_background", fail)
    assert invoke(command, *options, "--name", "named", "--save", "--background") == 5
    assert "named" in read_registration(current[0])["triggers"][command + "s"]
    error = capsys.readouterr().err
    assert "Trigger named saved, but startup was not confirmed" in error
    assert "worker_start_failed" not in error and "controlled original startup" not in error
    assert invoke(command, *options, "--name", "named", "--save", "--background", "--verbose") == 5
    detail = capsys.readouterr().err
    assert "worker_start_failed" in detail and "definition saved" in detail
    assert "controlled original startup" in detail


@pytest.mark.parametrize("command", ["timer", "watcher"])
def test_remove_needs_no_schedule_and_rejects_even_explicit_execution_defaults(
    invoke, current, command
):
    before = current[0].path.read_bytes()
    assert invoke(command, "--remove", "absent") == 0
    assert invoke(command, "--remove", "absent", "--check-interval", "30s") == 2
    assert invoke(command, "--remove", "absent", "--background") == 2
    assert current[0].path.read_bytes() == before


@pytest.mark.parametrize(
    "arguments",
    [
        ["timer", "--every", "1h", "--save"],
        ["watcher", "--path", "x", "--save"],
        ["timer", "--every", "1h", "--add"],
        ["watcher", "--path", "x", "--add"],
        ["timer", "--save", "--remove", "x"],
    ],
)
def test_invalid_saved_forms_do_not_write(invoke, current, arguments):
    before = current[0].path.read_bytes()
    assert invoke(*arguments) == 2
    assert current[0].path.read_bytes() == before
