"""Real official-SDK stdio, isolated CLI children and target-owned workers."""

import asyncio
import json
import os
import re
import stat
import sys
import traceback
from contextlib import suppress
from pathlib import Path

import psutil
import pytest
from mcp import Client, StdioServerParameters

from git_harness.processes import ProcessIdentity, read_workers, stop_workers
from git_harness.session import RuntimeOwner, Target, atomic_json, process_alive, read_registration

pytestmark = pytest.mark.integration
PROGRAM = Path(__file__).parents[1] / "support/mcp_program.py"


def owned_window_failure_observation(targets, states):
    """Read only the two known target logs; values never admit a recipient or exit."""
    facts = {}
    for index, label in enumerate(("first", "second")):
        state = states[index] if index < len(states) else None
        matched = re.fullmatch(r"([01]):(-?[0-9]{1,3})", state) if type(state) is str else None
        facts[label + "_core_dead"] = (
            True if matched and matched[1] == "1" else False if state == "0:" else None
        )
        facts[label + "_core_exit_status"] = (
            int(matched[2])
            if matched and matched[1] == "1" and -255 <= int(matched[2]) <= 255
            else None
        )
        for category in ("missing", "unsafe", "read_error", "overbound", "unknown", "readable"):
            facts[label + "_diagnostic_" + category] = False
        markers = {
            "retained_capture_unconfirmed": (
                b"warning: Native integration did not confirm the launched selection"
            ),
            "retained_checkpoint_failed": b"warning: original native history checkpoint failed",
            "retained_capture_child_ended": (
                b"warning: launched Native capture unconfirmed [child_ended]"
            ),
        }
        for key in markers:
            facts[label + "_" + key] = None
        if index >= len(targets):
            facts[label + "_diagnostic_unknown"] = True
            continue
        path = targets[index].path.parent / "diagnostics.log"
        try:
            before = path.lstat()
            if (
                not stat.S_ISREG(before.st_mode)
                or before.st_uid != os.geteuid()
                or path.resolve() != path
            ):
                facts[label + "_diagnostic_unsafe"] = True
                continue
            flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
            with os.fdopen(os.open(path, flags), "rb") as stream:
                opened = os.fstat(stream.fileno())
                if (opened.st_dev, opened.st_ino) != (before.st_dev, before.st_ino):
                    facts[label + "_diagnostic_unknown"] = True
                    continue
                raw = stream.read(2 * 1024 * 1024 + 1)
                after = os.fstat(stream.fileno())
            if len(raw) > 2 * 1024 * 1024:
                facts[label + "_diagnostic_overbound"] = True
                continue
            final = path.lstat()
            if any(
                (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns)
                != (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns)
                for info in (opened, after, final)
            ):
                facts[label + "_diagnostic_unknown"] = True
                continue
            facts[label + "_diagnostic_readable"] = True
            lines = raw.splitlines()
            for key, marker in markers.items():
                facts[label + "_" + key] = marker in lines
        except FileNotFoundError:
            facts[label + "_diagnostic_missing"] = True
        except OSError:
            facts[label + "_diagnostic_read_error"] = True
    return facts


@pytest.fixture
def context(workspace, processes, request):
    from scripts.run_native import write_incomplete_report

    progress = request.config.getoption("--native-progress-report", default=None)
    observed = request.node.name == "test_explicit_run_owns_new_windows_and_continues_after_mcp_eof"
    if observed:
        with suppress(Exception):
            write_incomplete_report(progress, "mcp-owned-windows", "entry")
    owner = processes.spawn(
        [sys.executable, "-I", "-c", "import signal;print('ready',flush=True);signal.pause()"]
    )
    assert owner.stdout.readline() == b"ready\n"
    root = workspace.root / "mcp-control"
    root.mkdir()
    atomic_json(
        root / "owner.json",
        {"pid": owner.pid, "created_at": psutil.Process(owner.pid).create_time()},
    )
    environment = dict(os.environ, GIT_HARNESS_MCP_TEST_ROOT=str(root))
    target = Target(workspace.work / ".harness/agent.json", workspace.work)
    params = StdioServerParameters(
        command=sys.executable, args=[str(PROGRAM), "mcp"], cwd=str(workspace.work), env=environment
    )
    try:
        yield params, target, root
    finally:
        if observed:
            with suppress(Exception):
                write_incomplete_report(progress, "mcp-owned-windows", "workspace-teardown")
        if target.path.exists():
            stop_workers(target, 5)


@pytest.mark.parametrize("mode", ["2026-07-28", "legacy"])
def test_real_protocol_and_cli_tools_preserve_data_then_workers_survive_eof(
    context, processes, mode
):
    params, target, root = context

    async def exercise():
        async with Client(params, mode=mode) as client:
            tools = await client.list_tools()
            assert {t.name for t in tools.tools} == {
                "config",
                "prime",
                "init",
                "check",
                "message",
                "run",
                "sync",
                "watcher",
                "timer",
                "stop",
            }
            assert not {"hook", "worker_bootstrap"} & {
                k for t in tools.tools for k in t.input_schema["properties"]
            }
            prime = await client.call_tool("prime", {})
            assert prime.structured_content["exit_code"] == 0 and prime.structured_content[
                "stdout"
            ].startswith("# Git Harness")
            config = await client.call_tool("config", {"harness": ["fake"], "dry_run": True})
            assert config.structured_content["exit_code"] == 0 and not target.path.exists()
            init = await client.call_tool("init", {"harness": "fake"})
            assert init.structured_content["exit_code"] == 0
            check = await client.call_tool("check", {"json": True})
            assert check.structured_content["metadata"]["available"] is True
            text = "--background\n日本語 Ω\nexact trailing newline\n"
            message = await client.call_tool("message", {"message": text})
            assert message.structured_content["exit_code"] == 0
            assert json.loads((root / "messages.jsonl").read_text())["message"] == text
            sync = await client.call_tool("sync", {"dry_run": True, "json": True})
            assert sync.structured_content["exit_code"] == 0
            assert sync.structured_content["metadata"]["dry_run"] is True
            assert not (target.path.parent / "history/index.json").exists()
            before_preview = target.path.read_bytes()
            preview = await client.call_tool("run", {"print_only": True, "harness": "fake"})
            assert preview.structured_content["exit_code"] == 0
            assert preview.structured_content["stdout"]
            assert "window" not in preview.structured_content
            assert target.path.read_bytes() == before_preview
            assert not (root / "run-capture.json").exists()
            watcher = await client.call_tool(
                "watcher", {"path": ["."], "inactive_for": "1h", "name": "files", "save": True}
            )
            assert watcher.structured_content["exit_code"] == 0
            timer = await client.call_tool("timer", {"every": "1h", "name": "hourly", "save": True})
            assert timer.structured_content["exit_code"] == 0
            stopped = await client.call_tool("stop", {"watcher": "files"})
            assert stopped.structured_content["exit_code"] == 0, stopped.structured_content
            assert (
                read_workers(target, "watchers") == [] and len(read_workers(target, "timers")) == 1
            )
        records = read_workers(target, "timers")
        assert len(records) == 1 and records[0]["status"] == "running"
        identity = ProcessIdentity(**json.loads((root / "owner.json").read_text()))
        assert process_alive(identity) is True
        assert read_registration(target)["fake"]["session_id"] == "owned-synthetic"
        assert not (target.runtime_directory / "owners.json").exists()
        assert set(read_registration(target)["triggers"]["timers"]) == {"hourly"}

    asyncio.run(exercise())


@pytest.mark.native
def test_explicit_run_owns_new_windows_and_continues_after_mcp_eof(context, request):
    import fcntl
    import shutil
    import subprocess

    from git_harness.session import process_alive

    params, _, root = context
    from scripts.run_native import write_incomplete_report
    from tests.support.native_isolation import record_failure

    progress = request.config.getoption("--native-progress-report", default=None)
    failure_observation = {}

    def checkpoint(phase, controller=None):
        with suppress(Exception):
            write_incomplete_report(progress, "mcp-owned-windows", phase, controller=controller)

    try:
        binary = shutil.which("tmux", path="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin")
        assert binary is not None
        params.env["PATH"] = str(Path(binary).parent) + os.pathsep + params.env.get("PATH", "")
        release = root / "release"
        release.touch()
        socket = None
        owners = []
        targets = []
        windows = []
        last_states = []

        async def exercise():
            nonlocal socket
            results = []
            async with Client(params, mode="2026-07-28") as client:
                for name in ("recipient $(touch injected)", "another recipient"):
                    directory = Path(params.cwd) / name
                    directory.mkdir()
                    reply = await client.call_tool(
                        "run", {"target": str(directory), "harness": "fake"}
                    )
                    result = reply.structured_content
                    assert result["exit_code"] in (0, 5) and result["status"] in (
                        "starting",
                        "registered",
                    ), result
                    socket = result["socket"]
                    windows.append(result["window"])
                    subprocess.run(
                        [
                            binary,
                            "-S",
                            socket,
                            "set-window-option",
                            "-t",
                            result["window"],
                            "remain-on-exit",
                            "on",
                        ],
                        check=True,
                        capture_output=True,
                    )
                    results.append(result)
                    target = Target(directory / ".harness/agent.json", directory)
                    targets.append(target)
                    async with asyncio.timeout(10):
                        while not target.path.exists():
                            await asyncio.sleep(0.01)
                    pane_pid = int(
                        subprocess.check_output(
                            [
                                binary,
                                "-S",
                                socket,
                                "display-message",
                                "-p",
                                "-t",
                                result["pane"],
                                "#{pane_pid}",
                            ],
                            text=True,
                        )
                    )
                    pane = psutil.Process(pane_pid)
                    pane_identity = ProcessIdentity(pane.pid, pane.create_time())
                    expected_program = str(PROGRAM.with_name("run_program.py"))
                    candidates = []
                    for process in [pane, *pane.children(recursive=True)]:
                        argv = process.cmdline()
                        if (
                            process.uids().real != os.getuid()
                            or str(directory) != process.cwd()
                            or len(argv) != 4
                            or argv[1] != expected_program
                            or argv[3] != "new-owned"
                        ):
                            continue
                        plan = Path(argv[2])
                        assert plan.parent == root and plan.resolve() == plan
                        request = json.loads(plan.read_bytes())
                        assert (
                            request["target"] == str(target.path) and request["harness"] == "fake"
                        )
                        assert request["native"] == str(root / "native")
                        assert process.environ()["HOME"] == params.env["HOME"]
                        runtime_image = process.exe()
                        assert argv[0] in {sys.executable, runtime_image}
                        assert process.cmdline() == argv
                        candidates.append(process)
                    assert len(candidates) == 1
                    process = candidates[0]
                    identity = ProcessIdentity(process.pid, process.create_time())
                    from git_harness.session import process_descends

                    assert process_descends(identity, pane_identity)
                    assert process_alive(identity) is True
                    assert read_registration(target)["fake"]["session_id"] == "new-owned"
                    owners.append(RuntimeOwner(read_registration(target)["agent_id"], identity))
                assert (
                    results[0]["session"] == results[1]["session"]
                    and results[0]["window"] != results[1]["window"]
                )
                assert results[0]["pane"] != results[1]["pane"]
                assert not (Path(params.cwd) / "injected").exists()
            assert all(process_alive(owner.process) is True for owner in owners)

        with release.open("rb") as gate:
            fcntl.flock(gate, fcntl.LOCK_EX)
            primary = None
            try:
                checkpoint("controller-wait")
                asyncio.run(exercise())
                checkpoint("controller-return")
                fcntl.flock(gate, fcntl.LOCK_UN)

                async def completed():
                    nonlocal last_states
                    async with asyncio.timeout(10):
                        while True:
                            states = [
                                subprocess.check_output(
                                    [
                                        binary,
                                        "-S",
                                        socket,
                                        "display-message",
                                        "-p",
                                        "-t",
                                        window,
                                        "#{pane_dead}:#{pane_dead_status}",
                                    ],
                                    text=True,
                                ).strip()
                                for window in windows
                            ]
                            last_states = states
                            if all(state == "1:0" for state in states):
                                return
                            await asyncio.sleep(0.01)

                try:
                    checkpoint("oracles")
                    asyncio.run(completed())
                except TimeoutError as error:
                    raise AssertionError(f"owned window exit states: {last_states!r}") from error
            except BaseException as error:
                primary = error
                with suppress(BaseException):
                    failure_observation = owned_window_failure_observation(targets, last_states)
                raise
            finally:
                checkpoint("workspace-teardown")
                try:
                    fcntl.flock(gate, fcntl.LOCK_UN)
                    if socket is not None:
                        subprocess.run(
                            [binary, "-S", socket, "kill-server"], capture_output=True, check=False
                        )
                except BaseException:
                    if primary is None:
                        raise

    except BaseException as error:
        with suppress(Exception):
            facts = record_failure(
                root,
                "mcp-owned-windows",
                {
                    "error": type(error).__name__,
                    "traceback": traceback.format_exc(),
                    "controller": {"failure_observation": failure_observation},
                },
            )
            checkpoint("workspace-teardown", facts)
        raise


@pytest.mark.parametrize("change", [None, "sid", "birth", "target", "home", "entry"])
def test_window_sdk_revalidates_current_child_without_borrowing_static_owner(
    context, processes, change
):
    import ast
    import fcntl
    import uuid
    from dataclasses import replace

    from git_harness.harnesses.base import (
        DiscoverRequest,
        DiscoverResult,
        LaunchPlan,
        LaunchRequest,
        Unsupported,
    )
    from git_harness.session import NativeSession
    from tests.support.history_harness import HistoryHarness

    params, target, root = context
    tree = ast.parse(PROGRAM.read_text())
    definition = next(node for node in tree.body if isinstance(node, ast.ClassDef))
    namespace = dict(
        root=root,
        psutil=psutil,
        os=os,
        json=json,
        sys=sys,
        uuid=uuid,
        Path=Path,
        __file__=str(PROGRAM),
        HistoryHarness=HistoryHarness,
        LaunchPlan=LaunchPlan,
        ProcessIdentity=ProcessIdentity,
        RuntimeOwner=RuntimeOwner,
        NativeSession=NativeSession,
    )
    exec(compile(ast.Module(body=[definition], type_ignores=[]), str(PROGRAM), "exec"), namespace)
    adapter = namespace["Harness"]("fake", root / "native")
    static = (root / "owner.json").read_bytes()
    release = root / "release"
    release.touch()
    plan = adapter.launch(LaunchRequest(target.launch_directory, target.path, params.env))
    processes.workspace.environment["GIT_HARNESS_MCP_TEST_ROOT"] = str(root)
    with release.open("rb") as gate:
        fcntl.flock(gate, fcntl.LOCK_EX)
        argv = (*plan.argv, "foreign-entry") if change == "entry" else plan.argv
        child = processes.spawn(argv)
        try:
            process = psutil.Process(child.pid)
            identity = ProcessIdentity(child.pid, process.create_time())
            request = DiscoverRequest(
                target.launch_directory,
                params.env,
                registration_path=target.path,
                launch_process=identity,
            )
            # A real launch observation binds the subsequent no-launch current lookup.
            found = adapter.discover(request)
            if change == "entry":
                assert isinstance(found, Unsupported)
                assert found.reason == "owned window child is not current [entry_length]"
            else:
                assert isinstance(found, DiscoverResult) and found.session.owner.process == identity
                current = replace(request, launch_process=None, session_id="new-owned")
                if change == "sid":
                    current = replace(current, session_id="foreign")
                elif change == "birth":
                    adapter.observed = ProcessIdentity(identity.pid, identity.created_at + 1)
                elif change == "target":
                    current = replace(
                        current, registration_path=target.path.with_name("other.json")
                    )
                elif change == "home":
                    current = replace(current, environment={**params.env, "HOME": str(root)})
                result = adapter.discover(current)
                if change is None:
                    assert (
                        isinstance(result, DiscoverResult)
                        and result.session.owner.process == identity
                    )
                else:
                    assert isinstance(result, Unsupported)
                    predicate = {
                        "sid": "sid",
                        "birth": "birth",
                        "target": "target",
                        "home": "home",
                    }[change]
                    assert result.reason == "owned window child is not current [" + predicate + "]"
            assert (root / "owner.json").read_bytes() == static
        finally:
            fcntl.flock(gate, fcntl.LOCK_UN)
            child.wait(timeout=5)


@pytest.mark.parametrize("bad_version", [False, True])
def test_protocol_refusals_never_reach_cli(context, bad_version):
    params, _, root = context

    async def exchange():
        child = await asyncio.create_subprocess_exec(
            params.command,
            *params.args,
            cwd=params.cwd,
            env=params.env,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        try:
            meta = {
                "io.modelcontextprotocol/protocolVersion": "2099-01-01"
                if bad_version
                else "2026-07-28",
                "io.modelcontextprotocol/clientCapabilities": {},
            }
            request = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "_meta": meta,
                    "name": "prime",
                    "arguments": {} if bad_version else {"raw_exec": "private marker"},
                },
            }
            child.stdin.write((json.dumps(request) + "\n").encode())
            await child.stdin.drain()
            response = json.loads(await asyncio.wait_for(child.stdout.readline(), 10))
            assert response["id"] == 1 and "error" in response
            assert "private marker" not in json.dumps(response)
            assert not (root / "calls.jsonl").exists()
        finally:
            child.stdin.close()
            try:
                await asyncio.wait_for(child.wait(), 10)
            except TimeoutError:
                child.kill()
                await child.wait()

    asyncio.run(exchange())


@pytest.mark.parametrize("mode", ["2026-07-28", "legacy"])
def test_sdk_cancellation_stops_only_inflight_cli_not_target_worker(context, mode):
    params, target, root = context
    params.env["GIT_HARNESS_MCP_TEST_WAIT"] = "prime"

    async def exercise():
        async with Client(params, mode=mode) as client:
            assert (await client.call_tool("init", {"harness": "fake"})).structured_content[
                "exit_code"
            ] == 0
            assert (await client.call_tool("timer", {"every": "1h"})).structured_content[
                "exit_code"
            ] == 0
            task = asyncio.create_task(client.call_tool("prime", {}))
            async with asyncio.timeout(10):
                while not (root / "inflight.json").exists():
                    await asyncio.sleep(0.01)
            process = psutil.Process(json.loads((root / "inflight.json").read_text())["pid"])
            task.cancel()
            with pytest.raises(asyncio.CancelledError):
                await task
            async with asyncio.timeout(10):
                while process.is_running():
                    await asyncio.sleep(0.01)
            records = read_workers(target, "timers")
            assert len(records) == 1 and records[0]["status"] == "running"
        assert read_workers(target, "timers")[0]["status"] == "running"

    asyncio.run(exercise())


@pytest.mark.darwin_kernel
@pytest.mark.parametrize("refuse_capture", [False, True])
def test_owned_window_core_exit_is_distinct_from_actual_native_exit(
    context, tmp_path, refuse_capture
):
    """Real SDK/tmux/Core/helper; only the parent capture boundary is controlled."""
    import fcntl
    import shutil
    import subprocess
    import textwrap

    params, _, root = context
    binary = shutil.which("tmux", path="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin")
    assert binary is not None
    params.env["PATH"] = str(Path(binary).parent) + os.pathsep + params.env.get("PATH", "")
    program = tmp_path / "controlled-core.py"
    program.write_text(
        textwrap.dedent("""
            import sys
            from pathlib import Path
            sys.path.insert(0, SOURCE)
            namespace={'__file__': PROGRAM, '__name__': 'controlled_mcp_entry'}
            source=Path(PROGRAM).read_text()
            assert source.endswith('raise SystemExit(main())\\n')
            exec(compile(source.rsplit('raise SystemExit(main())',1)[0],PROGRAM,'exec'),namespace)
            from git_harness import launch,mcp_server
            from git_harness.session import atomic_json
            root=namespace['root']
            original_capture=launch.wait_registration
            def capture(*args,**kwargs):
                result=None if REFUSE else original_capture(*args,**kwargs)
                atomic_json(root/'parent-capture.json',{'captured':result is not None})
                return result
            launch.wait_registration=capture
            original_wait=launch.wait_with_checkpoints
            def wait(*args,**kwargs):
                result=original_wait(*args,**kwargs)
                atomic_json(root/'native-exit.json',{'exit':result})
                return result
            launch.wait_with_checkpoints=wait
            mcp_server.installed_invocation=lambda:(sys.executable,__file__)
            raise SystemExit(namespace['main']())
        """)
        .replace("SOURCE", repr(str(PROGRAM.parents[2])))
        .replace("PROGRAM", repr(str(PROGRAM)))
        .replace("REFUSE", repr(refuse_capture))
    )
    params.args = [str(program), "mcp"]
    release = root / "release"
    release.touch()
    selected = None

    async def exercise():
        nonlocal selected
        async with Client(params, mode="2026-07-28") as client:
            reply = await client.call_tool(
                "run", {"target": str(Path(params.cwd)), "harness": "fake"}
            )
            selected = reply.structured_content
            assert selected["exit_code"] in (0, 5)
            subprocess.run(
                [
                    binary,
                    "-S",
                    selected["socket"],
                    "set-window-option",
                    "-t",
                    selected["window"],
                    "remain-on-exit",
                    "on",
                ],
                check=True,
                capture_output=True,
            )
            async with asyncio.timeout(10):
                while not (root / "parent-capture.json").exists():
                    await asyncio.sleep(0.01)
            assert json.loads((root / "parent-capture.json").read_bytes()) == {
                "captured": not refuse_capture
            }
        assert not (root / "native-exit.json").exists()

    async def completed():
        async with asyncio.timeout(10):
            while True:
                state = subprocess.check_output(
                    [
                        binary,
                        "-S",
                        selected["socket"],
                        "display-message",
                        "-p",
                        "-t",
                        selected["pane"],
                        "#{pane_dead}:#{pane_dead_status}",
                    ],
                    text=True,
                ).strip()
                if state.startswith("1:"):
                    return state
                await asyncio.sleep(0.01)

    with release.open("rb") as gate:
        fcntl.flock(gate, fcntl.LOCK_EX)
        try:
            asyncio.run(exercise())
            fcntl.flock(gate, fcntl.LOCK_UN)
            assert asyncio.run(completed()) == ("1:1" if refuse_capture else "1:0")
            assert json.loads((root / "native-exit.json").read_bytes()) == {"exit": 0}
            output = subprocess.check_output(
                [
                    binary,
                    "-S",
                    selected["socket"],
                    "capture-pane",
                    "-p",
                    "-S",
                    "-200",
                    "-t",
                    selected["pane"],
                ]
            )
            assert len(output) <= 2 * 1024 * 1024
            # Core warnings already belong to the target diagnostic file, not
            # the detached pane's final screen. No new terminal collector.
            diagnostic = Path(params.cwd) / ".harness/diagnostics.log"
            retained = diagnostic.read_bytes()
            assert len(retained) <= 2 * 1024 * 1024
            assert diagnostic.stat().st_mode & 0o777 == 0o600
            warning = b"Native integration did not confirm the launched selection"
            assert warning not in output
            assert (warning in retained) == (refuse_capture)
            facts = owned_window_failure_observation(
                [Target(Path(params.cwd) / ".harness/agent.json", Path(params.cwd))],
                ["1:1" if refuse_capture else "1:0"],
            )
            assert facts["first_diagnostic_readable"] is True
            assert facts["first_retained_capture_unconfirmed"] is refuse_capture
            assert facts["first_core_exit_status"] == int(refuse_capture)
            assert facts["second_diagnostic_unknown"] is True
            if refuse_capture:
                from scripts.run_native import retain_private_evidence

                # The existing whole-basetemp archive already includes this log.
                archive = tmp_path.with_name(tmp_path.name + "-private-archive")
                try:
                    retain_private_evidence(tmp_path, archive)
                    assert (archive / diagnostic.relative_to(tmp_path)).read_bytes() == retained
                finally:
                    shutil.rmtree(archive)
        finally:
            fcntl.flock(gate, fcntl.LOCK_UN)
            if selected is not None:
                subprocess.run(
                    [binary, "-S", selected["socket"], "kill-server"],
                    capture_output=True,
                    check=False,
                )
