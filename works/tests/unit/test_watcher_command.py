"""The public command forwards typed configuration to shared worker services."""

import psutil
import pytest

from git_harness.cli import build_parser
from git_harness.commands import watcher
from git_harness.defaults import Environment
from git_harness.errors import GitHarnessError
from git_harness.harnesses.base import DiscoverResult
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner, Target, register

pytestmark = pytest.mark.unit


@pytest.fixture
def registered(workspace, fake_harness, monkeypatch):
    process = psutil.Process()
    owner = RuntimeOwner("", ProcessIdentity(process.pid, process.create_time()))
    target = Target(workspace.work / ".harness/agent.json", workspace.work)
    native = NativeSession("fake", "native-A", workspace.work, owner=owner)
    register(target, native, fake_harness, 1)
    fake_harness.discover = lambda request: DiscoverResult(native, ("captured actual Python",))
    monkeypatch.setitem(watcher.HARNESSES, "fake", fake_harness)
    return target


def arguments(workspace, target, *options):
    application = ["watcher", "--path", "tasks/**", "--target", str(target.path), *options]
    args = build_parser().parse_args(application)
    args.application_arguments = tuple(application)
    args.environment = Environment.from_environ(workspace.environment)
    args.launch_directory = workspace.work
    return args


@pytest.mark.parametrize("quiet", [True, False])
@pytest.mark.parametrize("duplicate", [True, False])
def test_detached_invocation_preserves_cwd_and_only_removes_background_flag(
    workspace,
    registered,
    monkeypatch,
    capsys,
    quiet,
    duplicate,
):
    calls = []

    def start(spec, child, timeout, **options):
        calls.append((spec, child, timeout, options))
        return {"id": "a" * 32, "record": {"pid": 42, "name": "observed"}, "duplicate": duplicate}

    monkeypatch.setattr(watcher, "start_background", start)
    options = ["-b"] + (["--quiet"] if quiet else [])
    parsed = arguments(workspace, registered, *options)
    observed = ("python", "-m", "git_harness", *parsed.application_arguments)
    monkeypatch.setattr(watcher.sys, "orig_argv", observed)
    assert watcher.WatcherCommand().execute(parsed) == 0
    spec, child, timeout, options = calls[0]
    assert spec.target.path == registered.path and spec.configuration["cwd"] == str(workspace.work)
    assert child == (
        "-m",
        "git_harness",
        "watcher",
        "--path",
        "tasks/**",
        "--target",
        str(registered.path),
        *(["--quiet"] if quiet else []),
    )
    assert timeout == 15 and options["cwd"] == workspace.work
    output = capsys.readouterr().out
    assert (output == "") is quiet
    if not quiet:
        assert ("already running" if duplicate else "Watcher initialized") in output
        assert "observed" in output and "a" * 32 in output
        assert "PID" not in output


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

    def unknown(*args, **kwargs):
        raise GitHarnessError("uncertain_owner", "Native is unknown", 5)

    monkeypatch.setattr(watcher, "current_session", unknown)
    monkeypatch.setattr(
        watcher,
        "run_foreground",
        lambda *args, **kwargs: pytest.fail("unknown Native worker launch"),
    )
    with pytest.raises(GitHarnessError) as error:
        watcher.WatcherCommand().execute(arguments(workspace, registered))
    assert error.value.exit_code == 5


def test_captured_owner_and_adapter_registry_reach_worker_gate(workspace, registered, monkeypatch):
    expected = watcher.current_session(registered, watcher.HARNESSES, 1).owner
    observed = []
    monkeypatch.setattr(
        watcher, "run_foreground", lambda spec, *args, **kwargs: observed.append((spec, kwargs))
    )
    assert watcher.WatcherCommand().execute(arguments(workspace, registered)) == 0
    assert observed[0][0].owner == expected
    assert observed[0][1]["adapters"] is watcher.HARNESSES


@pytest.mark.parametrize("mode", ["directory-alias", "explicit-file-alias"])
def test_custom_target_alias_sets_output_base_without_changing_command_path_resolution(
    workspace, fake_harness, monkeypatch, mode
):
    launch = workspace.work / "agents/assistant/1"
    launch.mkdir(parents=True)
    target = Target(launch / "selected/recipient.json", launch)
    process = psutil.Process()
    owner = RuntimeOwner("", ProcessIdentity(process.pid, process.create_time()))
    native = NativeSession("fake", "native-A", launch, owner=owner)
    register(target, native, fake_harness, 1)
    fake_harness.discover = lambda request: DiscoverResult(native, ("captured actual Python",))
    monkeypatch.setitem(watcher.HARNESSES, "fake", fake_harness)
    alias = workspace.work / "recipient-alias"
    alias.symlink_to(launch, target_is_directory=True)
    args = arguments(workspace, target)
    args.target = str(alias if mode == "directory-alias" else alias / "selected/recipient.json")
    args.environment = Environment.from_environ(
        {
            **workspace.environment,
            "GIT_HARNESS_DIR": "selected",
            "GIT_HARNESS_FILE": "recipient.json",
        }
    )
    captured = []
    monkeypatch.setattr(
        watcher,
        "run_foreground",
        lambda spec, initialize, run, **kw: captured.append(
            (spec, initialize.__self__.settings.paths)
        ),
    )
    assert watcher.WatcherCommand().execute(args) == 0
    spec, paths = captured[0]
    assert spec.target.path == target.path and paths.directory == workspace.work
    assert paths.output_directory == launch and paths.patterns == ("../../../tasks/**",)
    assert paths.change("modified", "tasks/世界.md")["path"] == "../../../tasks/世界.md"
