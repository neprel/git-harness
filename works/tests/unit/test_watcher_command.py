"""The public command forwards typed configuration to shared worker services."""

import psutil
import pytest

from git_harness.cli import build_parser
from git_harness.commands import watcher
from git_harness.defaults import Environment
from git_harness.errors import GitHarnessError
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner, Target, register

pytestmark = pytest.mark.unit


@pytest.fixture
def registered(workspace, fake_harness):
    process = psutil.Process()
    owner = RuntimeOwner("", ProcessIdentity(process.pid, process.create_time()), "native-runtime")
    target = Target(workspace.work / ".harness/agent.json", workspace.work)
    register(
        target, NativeSession("fake", "native-A", workspace.work, owner=owner), fake_harness, 1
    )
    return target


def arguments(workspace, target, *options):
    args = build_parser().parse_args(
        ["watcher", "--path", "tasks/**", "--target", str(target.path), *options]
    )
    args.environment = Environment.from_environ(workspace.environment)
    args.launch_directory = workspace.work
    return args


@pytest.mark.parametrize("quiet", [True, False])
def test_detached_invocation_preserves_cwd_and_only_removes_background_flag(
    workspace, registered, monkeypatch, capsys, quiet
):
    observed = ("python", "-m", "git_harness", "watcher", "-b", "--path", "tasks/**")
    monkeypatch.setattr(watcher.sys, "orig_argv", observed)
    calls = []

    def start(spec, child, timeout, **options):
        calls.append((spec, child, timeout, options))
        return {"id": "a" * 32, "record": {"pid": 42, "name": "observed"}}

    monkeypatch.setattr(watcher, "start_background", start)
    options = ["--background"] + (["--quiet"] if quiet else [])
    assert watcher.WatcherCommand().execute(arguments(workspace, registered, *options)) == 0
    spec, child, timeout, options = calls[0]
    assert spec.target.path == registered.path and spec.configuration["cwd"] == str(workspace.work)
    assert child == ("-m", "git_harness", "watcher", "--path", "tasks/**")
    assert timeout == 15 and options["cwd"] == workspace.work
    output = capsys.readouterr().out
    assert (output == "") is quiet
    if not quiet:
        assert "42" in output and "observed" in output and "a" * 32 in output


def test_foreground_bootstrap_and_quiet_reach_shared_lease(workspace, registered, monkeypatch):
    calls = []

    def foreground(spec, initialize, run, **options):
        calls.append((spec, initialize, run, options))

    monkeypatch.setattr(watcher, "run_foreground", foreground)
    args = arguments(workspace, registered, "--worker-bootstrap", "/private/ready.json", "--quiet")
    assert watcher.WatcherCommand().execute(args) == 0
    spec, initialize, run, options = calls[0]
    assert options["bootstrap"].as_posix() == "/private/ready.json" and options["quiet"] is True
    assert initialize.__self__ is run.__self__ and initialize.__self__.stopped
    assert spec.configuration["path"] == [str(workspace.work / "tasks/**")]


def test_owner_and_bootstrap_guards(workspace, registered, monkeypatch):
    args = arguments(
        workspace, registered, "--background", "--worker-bootstrap", "/private/ready.json"
    )
    with pytest.raises(GitHarnessError) as error:
        watcher.WatcherCommand().execute(args)
    assert error.value.exit_code == 2
    monkeypatch.setattr(watcher, "registered_owner", lambda *args: (None, None))
    with pytest.raises(GitHarnessError) as error:
        watcher.WatcherCommand().execute(arguments(workspace, registered))
    assert error.value.exit_code == 6


def test_current_enrollment_and_adapter_registry_reach_worker_gate(
    workspace, registered, monkeypatch
):
    expected = object()
    observed = []
    monkeypatch.setattr(watcher, "binding", lambda target, data: expected)
    monkeypatch.setattr(
        watcher, "run_foreground", lambda spec, *args, **kwargs: observed.append((spec, kwargs))
    )
    assert watcher.WatcherCommand().execute(arguments(workspace, registered)) == 0
    assert observed[0][0].enrollment is expected
    assert observed[0][1]["adapters"] is watcher.HARNESSES
