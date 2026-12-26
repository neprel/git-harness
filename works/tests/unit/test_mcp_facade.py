"""External CLI boundary and typed schema controls; no native clients."""

import asyncio
import json
import os
import sys

import pytest
from jsonschema import Draft202012Validator
from mcp.shared.exceptions import MCPError

from git_harness.mcp_server import OPERATIONS, Facade


@pytest.fixture
def facade(workspace):
    return Facade(workspace.work, "agents/recipient", dict(os.environ))


def test_all_advertised_schemas_and_property_defaults_are_valid(facade):
    for name, (_, schema, _) in facade.interfaces.items():
        Draft202012Validator.check_schema(schema)
        for key, property_schema in schema["properties"].items():
            if "default" in property_schema:
                assert Draft202012Validator(property_schema).is_valid(property_schema["default"]), (
                    name,
                    key,
                    property_schema,
                )
    assert facade.interfaces["watcher"][1]["properties"]["path"]["minItems"] == 1
    assert facade.interfaces["config"][1]["properties"]["harness"]["minItems"] == 1


def test_watcher_accepts_empty_ignore_and_advertised_event_default(facade):
    seen = []

    async def execute(arguments, *args, **kwargs):
        seen.append(arguments)
        return {"exit_code": 0, "stdout": "", "stderr": ""}

    facade.execute = execute
    events = facade.interfaces["watcher"][1]["properties"]["events"]["default"]
    result = asyncio.run(facade.call("watcher", {"path": ["."], "ignore": [], "events": events}))
    assert result["exit_code"] == 0
    assert "--events=created,modified,deleted,moved" in seen[0]
    assert not any(argument.startswith("--ignore") for argument in seen[0])


@pytest.mark.parametrize(
    "name,values",
    [
        ("config", {"harness": ["codex", "pi"], "dry_run": True}),
        ("prime", {}),
        ("init", {"harness": "codex", "session": "native"}),
        ("check", {"json": True}),
        ("message", {"message": "-b\n日本語 Ω\n", "sender": "."}),
        ("run", {"harness": "claude", "print_only": True}),
        ("sync", {"harness": "pi", "json": True, "dry_run": True}),
        (
            "watcher",
            {
                "path": ["--save", "dir a/**"],
                "ignore": ["**/secret"],
                "inactive_for": "1h",
                "name": "files",
                "save": True,
            },
        ),
        ("timer", {"every": "1h", "name": "tick", "save": True}),
        ("stop", {"timer": "tick", "agent_id": "expected"}),
    ],
)
def test_all_operational_tools_preserve_cli_arguments_and_private_input(facade, name, values):
    calls = []

    async def execute(arguments, incoming=b"", **kwargs):
        calls.append((arguments, incoming))
        return {"exit_code": 3, "stdout": '{"available": false}', "stderr": "unavailable"}

    facade.execute = execute
    result = asyncio.run(facade.call(name, values))
    assert result["exit_code"] == 3 and result["stderr"] == "unavailable"
    arguments, incoming = calls[0]
    assert arguments[: len(facade.invocation)] == facade.invocation
    assert arguments[len(facade.invocation)] == name
    if name == "message":
        assert incoming == values["message"].encode() and values["message"] not in arguments
        assert "--sender" not in arguments and "--from=." in arguments
    else:
        assert incoming == b""
    if name in {"watcher", "timer"}:
        assert "--background" in arguments
    if name not in {"config", "prime"}:
        assert "--target=" + facade.target in arguments
    if name in {"check", "sync"}:
        assert result["metadata"] == {"available": False}


@pytest.mark.parametrize(
    "name,values",
    [
        ("mcp", {}),
        ("message", {}),
        ("message", {"message": None}),
        ("message", {"message": "bad\x00message"}),
        ("message", {"message": "ok", "hook": "claude"}),
        ("check", {"timeout": True}),
        ("check", {"unexpected": "secret"}),
        ("timer", {}),
        ("timer", {"every": "1h", "cron": "* * * * *"}),
        ("watcher", {"path": []}),
        ("watcher", {"path": ["a"], "save": True}),
        ("watcher", {"remove": "saved", "path": ["a"]}),
        ("init", {"harness": "unknown"}),
        ("init", {"worker_bootstrap": "arbitrary"}),
    ],
)
def test_bad_protocol_arguments_never_invoke_an_operation(facade, name, values):
    async def forbidden(*args, **kwargs):
        pytest.fail("invalid schema invoked command")

    facade.execute = forbidden
    with pytest.raises(MCPError) as caught:
        asyncio.run(facade.call(name, values))
    assert "secret" not in str(caught.value)


def test_worker_removal_and_global_gc_keep_existing_scope_exceptions(facade):
    assert "--background" not in facade.arguments("timer", {"remove": "tick"})
    assert not any(a.startswith("--target") for a in facade.arguments("stop", {"gc": True}))
    assert facade.interfaces["message"][1]["properties"]["target"]["default"] == facade.target
    assert "default" not in facade.interfaces["stop"][1]["properties"]["target"]
    assert "--target=explicit" in facade.arguments("stop", {"gc": True, "target": "explicit"})
    assert asyncio.run(facade.call("timer", {"every": "1h", "background": False}))["exit_code"] == 4
    assert all(
        a.help != "==SUPPRESS=="
        for _, _, actions in facade.interfaces.values()
        for a in actions.values()
    )
    assert set(facade.interfaces) == set(OPERATIONS) and "mcp" not in facade.interfaces


@pytest.mark.parametrize("code", range(7))
def test_owned_child_exit_output_and_unicode_stdin_are_faithful(facade, code):
    text = "exact\n日本語 Ω\n"
    script = (
        "import sys;data=sys.stdin.buffer.read();sys.stdout.buffer.write(data);\n"
        "sys.stderr.write('named_error');raise SystemExit(" + str(code) + ")"
    )
    result = asyncio.run(facade.execute((sys.executable, "-I", "-c", script), text.encode()))
    assert result == {"exit_code": code, "stdout": text, "stderr": "named_error"}


def test_large_output_is_drained_and_explicitly_truncated(facade, monkeypatch):
    from git_harness import mcp_server

    monkeypatch.setattr(mcp_server, "OUTPUT_LIMIT", 32)
    result = asyncio.run(
        facade.execute(
            (
                sys.executable,
                "-I",
                "-c",
                "import sys;sys.stdout.write('x'*100000);sys.stderr.write('y'*100000)",
            )
        )
    )
    assert result["exit_code"] == 0 and result["output_truncated"] is True
    assert result["stdout"] == "x" * 32 and result["stderr"] == "y" * 32


def test_context_environment_and_default_target_are_captured_once(facade, monkeypatch):
    captured = facade.environment.copy()
    directory = facade.directory
    monkeypatch.setenv("GIT_HARNESS_DIR", "later")
    monkeypatch.chdir(directory.parent)
    script = (
        "import os,json;print(json.dumps({'cwd':os.getcwd(),"
        "'directory':os.environ.get('GIT_HARNESS_DIR')}))"
    )
    result = asyncio.run(facade.execute((sys.executable, "-I", "-c", script)))
    value = json.loads(result["stdout"])
    assert value["cwd"] == str(directory) and value["directory"] == captured.get("GIT_HARNESS_DIR")


def test_help_and_nonserver_imports_do_not_start_or_import_sdk(workspace, processes):
    script = (
        "import sys;from git_harness.cli import main;"
        "assert 'mcp' not in sys.modules;assert main(['mcp','--help'])==0;"
        "assert 'mcp' not in sys.modules"
    )
    result = processes.capture([sys.executable, "-I", "-c", script], timeout=10)
    assert result.returncode == 0 and b"--target" in result.stdout


def test_cancel_reaps_only_the_actual_inflight_cli_group(facade, tmp_path):
    import psutil

    ready = tmp_path / "child.json"
    script = (
        "import os,json,time,signal;from pathlib import Path;"
        "signal.signal(signal.SIGTERM,signal.SIG_IGN);Path("
        + repr(str(ready))
        + ").write_text(json.dumps({'pid':os.getpid()}));time.sleep(60)"
    )

    async def exercise():
        task = asyncio.create_task(facade.execute((sys.executable, "-I", "-c", script)))
        async with asyncio.timeout(10):
            while not ready.exists():
                await asyncio.sleep(0.01)
        child = psutil.Process(json.loads(ready.read_text())["pid"])
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
        assert not child.is_running()

    asyncio.run(exercise())


def test_missing_tmux_is_scoped_to_nonpreview_run(facade, monkeypatch):
    from git_harness import mcp_server

    monkeypatch.setattr(mcp_server.shutil, "which", lambda *a, **kw: None)
    assert asyncio.run(facade.call("run", {}))["exit_code"] == 4
    assert asyncio.run(facade.call("prime", {}))["exit_code"] == 0
    seen = []

    async def execute(args, *a, **kw):
        seen.append(args)
        return {"exit_code": 0, "stdout": "read-only preview", "stderr": ""}

    facade.execute = execute
    assert asyncio.run(facade.call("run", {"print_only": True}))["exit_code"] == 0
    assert seen and "--print" in seen[0]


def test_installed_interpreter_prefix_preserves_utf8_under_legacy_locale(facade):
    facade.environment["LC_ALL"] = "en_US.ISO8859-1"
    script = (
        "import sys,json;print(json.dumps({'text':sys.stdin.read(),'encoding':sys.stdin.encoding}))"
    )
    # Keep the actual installed interpreter options, replacing only -m/module.
    arguments = (*facade.invocation[:-2], "-c", script)
    message = "日本語 Ω\n"
    result = asyncio.run(facade.execute(arguments, message.encode()))
    value = json.loads(result["stdout"])
    assert value["text"] == message and value["encoding"].replace("-", "").lower() == "utf8"


@pytest.mark.parametrize(
    "mode",
    [
        "current-descendant",
        "unrelated-pane",
        "unavailable",
        "remote-view",
        "remote-wrong-sid",
        "remote-foreign-view",
        "remote-selection-changed",
    ],
)
def test_window_registration_uses_fresh_native_association_only(
    facade,
    processes,
    monkeypatch,
    mode,
):
    import stat
    from pathlib import Path

    import psutil

    from git_harness import mcp_server, session
    from git_harness.errors import GitHarnessError
    from git_harness.processes import ProcessIdentity

    child = processes.spawn(
        [
            sys.executable,
            "-I",
            "-c",
            "import threading;threading.Event().wait()",
        ]
    )
    identity = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
    pane_pid = os.getpid()
    if mode.startswith("remote"):
        pane_pid = child.pid
    if mode == "unrelated-pane":
        sibling = processes.spawn(
            [
                sys.executable,
                "-I",
                "-c",
                "import threading;threading.Event().wait()",
            ]
        )
        pane_pid = sibling.pid
    target = session.Target(facade.directory / "selected.json", facade.directory)
    data = {"agent_id": "stable-logical", "harness": "claude", "claude": {"session_id": "native"}}
    session.atomic_json(target.path, data)
    socket = Path("/tmp") / facade.tmux_name
    original = Path.lstat
    monkeypatch.setattr(
        Path,
        "lstat",
        lambda path, **kwargs: (
            type("SocketInfo", (), {"st_mode": stat.S_IFSOCK | 0o600, "st_uid": os.geteuid()})()
            if path == socket
            else original(path, **kwargs)
        ),
    )
    monkeypatch.setattr(mcp_server.shutil, "which", lambda *args, **kwargs: "/synthetic/tmux")
    stdout = f"{socket}\t$1\t@2\t%3\t{pane_pid}\n"
    calls = []

    async def execute(arguments, **kwargs):
        calls.append(arguments)
        return {"exit_code": 0, "stdout": stdout, "stderr": ""}

    facade.execute = execute
    captures = []
    native = None

    def current(selected, adapters, timeout, **kwargs):
        nonlocal native
        assert selected == target and 0 < timeout <= 1
        assert kwargs["data"] == data and kwargs["environment"] == facade.environment
        captures.append(selected)
        if mode == "unavailable":
            raise GitHarnessError("native_unavailable", "synthetic unavailable Native")
        backend = (
            ProcessIdentity(os.getpid(), psutil.Process().create_time())
            if mode.startswith("remote")
            else identity
        )
        native = session.NativeSession(
            "claude",
            "native",
            facade.directory,
            owner=session.RuntimeOwner(data["agent_id"], backend),
        )
        return native

    monkeypatch.setattr(session, "current_session", current)
    if mode.startswith("remote"):
        from dataclasses import replace

        from git_harness.harnesses import HARNESSES
        from git_harness.harnesses.base import DiscoverResult

        def discover(request):
            assert request.launch_process == identity and request.registration_path == target.path
            assert request.session_id == "native" and 0 < request.timeout <= 1
            observed = native
            frontend = identity
            if mode == "remote-wrong-sid":
                observed = replace(native, session_id="other")
            elif mode == "remote-foreign-view":
                frontend = native.owner.process
            elif mode == "remote-selection-changed":
                session.atomic_json(target.path, {**data, "claude": {"session_id": "new"}})
            return DiscoverResult(observed, ("owning observed remote view",), frontend)

        monkeypatch.setattr(HARNESSES["claude"], "discover", discover)
    result = asyncio.run(
        facade.run_window(
            ["git-harness", "run"],
            {
                "target": str(target.path),
                "timeout": "1s",
            },
        )
    )
    confirmed = mode in {"current-descendant", "remote-view"}
    assert result["exit_code"] == (0 if confirmed else 5)
    assert result["status"] == ("registered" if confirmed else "starting")
    assert len(captures) == 1 and len(calls) == 2
    assert session.read_registration(target) == (
        {**data, "claude": {"session_id": "new"}} if mode == "remote-selection-changed" else data
    )
