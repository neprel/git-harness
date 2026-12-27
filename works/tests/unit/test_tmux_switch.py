"""Focused composition guards; Python/tmux controls are not native qualification."""

import asyncio
import os
import shutil
import sys
from dataclasses import replace
from pathlib import Path

import pytest

from git_harness.processes import ProcessIdentity
from git_harness.session import (
    NativeSession,
    RuntimeOwner,
    Target,
    _new_id,
    atomic_json,
    process_alive,
)
from git_harness.tmux import TmuxTransport
from tests.native.tmux_switch import Pane, visible_owner

pytestmark = pytest.mark.unit


@pytest.mark.parametrize(
    "form", ["fresh", "resume", "wrong_sid", "wrong_endpoint", "wrong_binary", "extra", "duplicate"]
)
def test_visible_codex_tui_requires_exact_fresh_or_current_resume_argv(
    workspace, monkeypatch, form
):
    from types import SimpleNamespace

    from tests.native import tmux_switch

    backend = ProcessIdentity(101, 1)
    remote = ProcessIdentity(102, 2)
    sid = "10000000-0000-4000-8000-000000000000"
    socket = "/tmp/owned-fixture/control.sock"
    native = NativeSession(
        "codex",
        sid,
        workspace.work,
        owner=RuntimeOwner(_new_id(None), backend),
        endpoints={
            "tmux_pane_id": "%0",
            "tmux_socket": "/tmp/owned-fixture/tmux",
            "socket": socket,
        },
    )
    pane = SimpleNamespace(
        pid=100,
        birth=1,
        pane="%0",
        socket=Path("/tmp/owned-fixture/tmux"),
        environment=workspace.environment,
    )
    target = Target(workspace.work / "agent.json", workspace.work)
    atomic_json(
        target.path,
        {
            "agent_id": native.owner.agent_id,
            "harness": "codex",
            "codex": {"session_id": sid, **native.endpoints},
        },
    )
    argv = [sys.executable, "--remote", "unix://" + socket]
    if form != "fresh":
        argv += ["resume", sid if form != "wrong_sid" else "20000000-0000-4000-8000-000000000000"]
    if form == "wrong_endpoint":
        argv[2] += "-foreign"
    elif form == "wrong_binary":
        argv[0] = "/wrong/binary"
    elif form == "extra":
        argv.append("--unverified")
    children = [
        SimpleNamespace(pid=remote.pid, create_time=lambda: remote.created_at, cmdline=lambda: argv)
    ]
    if form == "duplicate":
        children.append(SimpleNamespace(pid=103, create_time=lambda: 3, cmdline=lambda: argv))
    monkeypatch.setattr(
        tmux_switch.psutil,
        "Process",
        lambda pid: SimpleNamespace(
            children=lambda **kwargs: children,
            create_time=lambda: 1 if pid == pane.pid else remote.created_at,
            exe=lambda: sys.executable,
            uids=lambda: SimpleNamespace(real=os.geteuid()),
            cwd=lambda: str(workspace.work),
            environ=lambda: workspace.environment,
        ),
    )
    monkeypatch.setattr(tmux_switch, "process_alive", lambda identity: True)
    monkeypatch.setattr(tmux_switch, "process_descends", lambda child, parent: child == remote)
    monkeypatch.setattr(
        TmuxTransport,
        "discover_current",
        lambda *args: {"tmux_pane_id": pane.pane, "tmux_socket": str(pane.socket.resolve())},
    )
    verified = []

    def foreground(_self, current, timeout):
        verified.append(current.owner.process)
        return pane.pane, str(pane.socket.resolve())

    monkeypatch.setattr(TmuxTransport, "_pane", foreground)
    if form in {"fresh", "resume"}:
        visible = visible_owner(native, pane, sys.executable, target)
        assert visible.owner.process == remote and native.owner.process == backend
        assert verified == [remote]
    else:
        with pytest.raises(AssertionError, match="no unique actual Codex remote TUI"):
            visible_owner(native, pane, sys.executable, target)
        assert not verified


def test_attached_client_is_closed_even_if_final_drain_fails():
    from types import SimpleNamespace

    calls = []

    def fail():
        calls.append("pump")
        raise RuntimeError("drain failure")

    pane = object.__new__(Pane)
    pane.started = False
    pane.client = SimpleNamespace(pump=fail, close=lambda: calls.append("client-close"))
    pane.temporary = SimpleNamespace(cleanup=lambda: calls.append("temporary-cleanup"))
    with pytest.raises(RuntimeError, match="drain failure"):
        pane.dispose()
    assert calls == ["pump", "client-close", "temporary-cleanup"]


@pytest.mark.native
def test_owned_attached_client_preserves_pane_foreground_and_logical_input(workspace):
    from types import SimpleNamespace

    import psutil

    executable = shutil.which("tmux", path="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin")
    assert executable
    environment = dict(
        workspace.environment,
        PATH=str(Path(executable).parent) + os.pathsep + os.defpath,
        TERM="xterm-256color",
    )
    program = (
        "import os,tty;tty.setraw(0);os.write(1,b'\\x1b[?1hREADY');"
        "value=b''\nwhile len(value)<3:value+=os.read(0,3-len(value))\n"
        "os.write(1,b'\\r\\nGOT:'+value.hex().encode()+b'\\r\\n')"
    )
    pane = Pane(environment)

    async def wait(predicate):
        async with asyncio.timeout(10):
            while True:
                pane.pump()
                if predicate():
                    return
                await asyncio.sleep(0.01)

    try:
        pane.start([sys.executable, "-I", "-c", program], workspace.work)
        asyncio.run(wait(lambda: "READY" in pane.capture()))
        clients = pane.tmux("list-clients", "-F", "#{client_pid}").splitlines()
        assert len(clients) == 1
        assert int(clients[0]) == pane.client.pid
        assert process_alive(ProcessIdentity(pane.client.pid, pane.client.birth)) is True
        client_tty = pane.tmux("list-clients", "-F", "#{client_tty}").strip()
        assert client_tty == psutil.Process(pane.client.pid).terminal()
        tty = pane.tmux("display-message", "-p", "-t", pane.pane, "#{pane_tty}").strip()
        assert psutil.Process(pane.pid).terminal() == tty
        owner = SimpleNamespace(process=ProcessIdentity(pane.pid, pane.birth))
        assert TmuxTransport()._foreground(SimpleNamespace(owner=owner), pane.pid, tty)
        modes = pane.tmux(
            "display-message",
            "-p",
            "-t",
            pane.pane,
            "#{session_attached}:#{pane_input_off}:#{pane_in_mode}:#{keypad_cursor_flag}",
        ).strip()
        assert modes == "1:0:0:1"
        pane.write(b"\x1b[B")
        asyncio.run(wait(lambda: pane.status is not None))
        assert pane.status == 0 and "GOT:1b4f42" in pane.capture()
        # A later foreground can erase its error from the final alternate screen.
        # The same attached, owned PTY still contains the already observed bytes.
        clear = workspace.root / "clear-alternate-screen"
        marker = b"SYNTHETIC_PRIVATE_TERMINAL_CONFLICT"
        program = (
            "import os,sys,time;from pathlib import Path;"
            "os.write(1,b'\\x1b[?1049h\\x1b[2J" + marker.decode() + "');"
            "clear=Path(sys.argv[1])\n"
            "while not clear.exists():time.sleep(.01)\n"
            "os.write(1,b'\\x1b[2J\\x1b[?1049l');raise SystemExit(6)"
        )
        pane.start([sys.executable, "-I", "-c", program, str(clear)], workspace.work)
        asyncio.run(wait(lambda: marker in pane.client.output))
        clear.touch()
        asyncio.run(wait(lambda: pane.status is not None))
        assert pane.status == 6 and marker.decode() not in pane.capture()
        from tests.native.cycle_controller import Cycle

        case = object.__new__(Cycle)
        case.out = workspace.root / "evidence"
        case.out.mkdir()
        case.view, case.server, case.report = pane, SimpleNamespace(rejections=[]), {}
        case.frame = lambda *_: ""
        with pytest.raises(AssertionError, match="Core/native exited before required evidence"):
            case.wait("codex", [], {}, lambda _: False)
        private = case.out / "premature-core.private.txt"
        retained = private.read_bytes()
        assert marker in retained
        import hashlib

        assert case.report["premature_output_sha256"] == hashlib.sha256(retained).hexdigest()
        assert private.stat().st_mode & 0o777 == 0o600
    finally:
        pane.dispose()


@pytest.mark.native
def test_real_pane_replaces_owned_python_and_refuses_stale_identity(workspace, monkeypatch):
    executable = shutil.which("tmux", path="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin")
    assert executable, "real tmux prerequisite is required"
    environment = dict(
        workspace.environment,
        PATH=str(Path(executable).parent) + os.pathsep + os.defpath,
        TERM="xterm-256color",
    )
    monkeypatch.setenv("PATH", environment["PATH"])
    monkeypatch.setenv("LC_ALL", "C")
    pane = Pane(environment)
    program = [sys.executable, "-I", "-c", "print('OWNED_READY',flush=True); input()"]

    async def wait(predicate):
        async with asyncio.timeout(10):
            while True:
                pane.pump()
                if predicate():
                    return
                await asyncio.sleep(0.01)

    try:
        pane.start(program, workspace.work)
        asyncio.run(wait(lambda: "OWNED_READY" in pane.capture()))
        first = ProcessIdentity(pane.pid, pane.birth)
        owner = RuntimeOwner(_new_id(None), first)
        target = Target(workspace.work / "agent.json", workspace.work)
        native = NativeSession(
            "claude",
            "10000000-0000-4000-8000-000000000000",
            workspace.work,
            owner=owner,
            endpoints={"socket": str(workspace.root / "native-inbox.sock")},
        )
        atomic_json(
            target.path,
            {
                "agent_id": owner.agent_id,
                "harness": "claude",
                "tmux": {"pane_id": pane.pane},
                "claude": {"session_id": native.session_id, **native.endpoints},
            },
        )
        from types import SimpleNamespace

        from git_harness.harnesses.base import DiscoverResult
        from git_harness.session import current_session

        native = current_session(
            target,
            {
                "claude": SimpleNamespace(
                    name="claude",
                    discover=lambda request: DiscoverResult(native, ("controlled SDK",)),
                )
            },
            5,
            environment=environment,
        )
        assert native.endpoints["tmux_pane_id"] == pane.pane
        descriptor = target.path.read_bytes()
        bound = replace(
            native,
            endpoints={
                **native.endpoints,
                "tmux_pane_id": pane.pane,
                "tmux_socket": str(pane.socket),
            },
        )
        stale = replace(
            bound, owner=replace(owner, process=replace(first, created_at=first.created_at + 1))
        )
        assert TmuxTransport()._pane(stale, 5) is None
        observations = []
        assert visible_owner(native, pane, sys.executable, target, observations.append) == bound
        assert observations[-1]["expected"] == observations[-1]["actual"] == native.endpoints
        assert observations[-1]["declared_tmux"] == {"pane_id": pane.pane}
        from git_harness.session import read_registration, register

        register(
            target,
            replace(native, endpoints={"socket": native.endpoints["socket"]}),
            SimpleNamespace(name="claude"),
            5,
            select=False,
        )
        assert "tmux" not in read_registration(target)
        assert visible_owner(native, pane, sys.executable, target, observations.append) == bound
        socket_only = replace(native, endpoints={"socket": native.endpoints["socket"]})
        register(target, native, SimpleNamespace(name="claude"), 5, select=False)
        assert read_registration(target)["tmux"] == {"pane_id": pane.pane}
        assert (
            visible_owner(socket_only, pane, sys.executable, target, observations.append) == bound
        )
        target.path.write_bytes(descriptor)
        changed = read_registration(target)
        changed["tmux"]["unknown"] = "unexpected"
        atomic_json(target.path, changed)
        with pytest.raises(AssertionError):
            visible_owner(native, pane, sys.executable, target, observations.append)
        target.path.write_bytes(descriptor)
        with pytest.raises(AssertionError):
            visible_owner(
                replace(native, endpoints={**native.endpoints, "tmux_pane_id": "%999999"}),
                pane,
                sys.executable,
                target,
            )
        with pytest.raises(AssertionError):
            visible_owner(
                replace(native, endpoints={**native.endpoints, "tmux_unknown": "foreign"}),
                pane,
                sys.executable,
                target,
                observations.append,
            )
        assert observations[-1]["actual"]["tmux_unknown"] == "foreign"
        changed = read_registration(target)
        changed["tmux"]["pane_id"] = "%999999"
        atomic_json(target.path, changed)
        with pytest.raises(AssertionError):
            visible_owner(native, pane, sys.executable, target, observations.append)
        changed = read_registration(target)
        changed["tmux"]["pane_id"] = pane.pane
        changed["claude"]["tmux_pane_id"] = "%999999"
        atomic_json(target.path, changed)
        with pytest.raises(AssertionError):
            visible_owner(native, pane, sys.executable, target, observations.append)
        changed["claude"].pop("tmux_pane_id")
        changed["claude"]["foreign_action"] = "unexpected"
        atomic_json(target.path, changed)
        with pytest.raises(AssertionError):
            visible_owner(native, pane, sys.executable, target, observations.append)
        target.path.write_bytes(descriptor)

        def observer_error(facts):
            raise OSError("private observer failed")

        assert visible_owner(native, pane, sys.executable, target, observer_error) == bound
        with pytest.raises(AssertionError):
            visible_owner(
                replace(native, endpoints={**native.endpoints, "foreign_action": "unexpected"}),
                pane,
                sys.executable,
                target,
                observer_error,
            )
        actual_discover = TmuxTransport.discover_current

        def callback_drop(transport, current, environment, timeout):
            result = actual_discover(transport, current, environment, timeout)
            register(target, socket_only, SimpleNamespace(name="claude"), 5, select=False)
            return result

        with monkeypatch.context() as scoped:
            scoped.setattr(TmuxTransport, "discover_current", callback_drop)
            assert visible_owner(native, pane, sys.executable, target, observations.append) == bound
        assert "tmux" not in read_registration(target)

        def callback_add(transport, current, environment, timeout):
            result = actual_discover(transport, current, environment, timeout)
            register(target, native, SimpleNamespace(name="claude"), 5, select=False)
            return result

        with monkeypatch.context() as scoped:
            scoped.setattr(TmuxTransport, "discover_current", callback_add)
            assert (
                visible_owner(socket_only, pane, sys.executable, target, observations.append)
                == bound
            )
        target.path.write_bytes(descriptor)

        def changed_top(transport, current, environment, timeout):
            result = actual_discover(transport, current, environment, timeout)
            changed = read_registration(target)
            changed["tmux"]["pane_id"] = "%999999"
            atomic_json(target.path, changed)
            return result

        with monkeypatch.context() as scoped:
            scoped.setattr(TmuxTransport, "discover_current", changed_top)
            with pytest.raises(AssertionError):
                visible_owner(native, pane, sys.executable, target, observations.append)
        target.path.write_bytes(descriptor)

        def changed_action(transport, current, environment, timeout):
            result = actual_discover(transport, current, environment, timeout)
            changed = read_registration(target)
            changed["claude"]["socket"] = str(workspace.root / "different-inbox.sock")
            atomic_json(target.path, changed)
            return result

        with monkeypatch.context() as scoped:
            scoped.setattr(TmuxTransport, "discover_current", changed_action)
            with pytest.raises(AssertionError):
                visible_owner(native, pane, sys.executable, target, observations.append)
        target.path.write_bytes(descriptor)

        def changed_recipient(transport, current, environment, timeout):
            result = actual_discover(transport, current, environment, timeout)
            changed = read_registration(target)
            changed["claude"]["session_id"] = "20000000-0000-4000-8000-000000000000"
            atomic_json(target.path, changed)
            return result

        with monkeypatch.context() as scoped:
            scoped.setattr(TmuxTransport, "discover_current", changed_recipient)
            with pytest.raises(AssertionError):
                visible_owner(native, pane, sys.executable, target, observations.append)
        target.path.write_bytes(descriptor)
        assert native.endpoints == {
            "socket": str(workspace.root / "native-inbox.sock"),
            "tmux_pane_id": pane.pane,
        }
        assert target.path.read_bytes() == descriptor
        with pytest.raises(AssertionError):
            visible_owner(replace(native, owner=stale.owner), pane, sys.executable, target)
        from types import SimpleNamespace

        wrong_pane = SimpleNamespace(**{**vars(pane), "pane": "%999999"})
        with pytest.raises(AssertionError):
            visible_owner(native, wrong_pane, sys.executable, target)
        wrong_socket = SimpleNamespace(
            **{**vars(pane), "socket": workspace.root / "foreign.socket"}
        )
        with pytest.raises(AssertionError):
            visible_owner(native, wrong_socket, sys.executable, target)
        wrong_profile = SimpleNamespace(
            **{
                **vars(pane),
                "environment": {
                    **environment,
                    "CLAUDE_CONFIG_DIR": str(workspace.root / "foreign-profile"),
                },
            }
        )
        with pytest.raises(AssertionError):
            visible_owner(native, wrong_profile, sys.executable, target)
        from tests.native import tmux_switch

        actual_environ = tmux_switch.psutil.Process.environ
        observations = []

        def changed_environ(process):
            result = actual_environ(process)
            if process.pid == native.owner.process.pid:
                observations.append(process.pid)
                if len(observations) > 1:
                    result["TMUX_PANE"] = "%999999"
            return result

        with monkeypatch.context() as scoped:
            scoped.setattr(tmux_switch.psutil.Process, "environ", changed_environ)
            with pytest.raises(AssertionError):
                visible_owner(native, pane, sys.executable, target)
        assert len(observations) >= 2 and target.path.read_bytes() == descriptor
        assert process_alive(first) is True and pane.status is None
        with pytest.raises(AssertionError):
            visible_owner(
                replace(native, endpoints={**native.endpoints, "tmux_pane_id": "%999999"}),
                pane,
                sys.executable,
                target,
            )
        with pytest.raises(ValueError):
            pane.write(b"unapproved text")
        with pytest.raises(AssertionError, match="previous foreground"):
            pane.start(program, workspace.work)
        pane.write(b"\r")
        asyncio.run(wait(lambda: pane.status is not None))
        assert pane.status == 0 and not pane.close()
        pane.start(program, workspace.work)
        asyncio.run(wait(lambda: "OWNED_READY" in pane.capture()))
        assert ProcessIdentity(pane.pid, pane.birth) != first
        assert process_alive(first) is False
        assert TmuxTransport()._pane(native, 5) is None
        pane.write(b"\r")
        asyncio.run(wait(lambda: pane.status is not None))
        assert pane.status == 0
    finally:
        pane.dispose()


def switch_request(phase, directory, *, result=False):
    import json

    from tests.native.cycle_protocol import CLAUDE, REPLIES, USERS

    tools = [{"name": "mcp__git-harness-tools__config"}]
    body = {
        "model": CLAUDE["model"],
        "messages": [{"role": "user", "content": USERS[1]}],
        "tools": tools,
    }
    if phase:
        body = {
            "model": "fixture-model",
            "stream": True,
            "tools": tools,
            "input": [
                {"role": "user", "content": USERS[1]},
                {"role": "assistant", "content": REPLIES[1]},
                {"role": "user", "content": USERS[0]},
            ],
            "client_metadata": {
                "thread_id": "codex",
                "session_id": "codex",
                "turn_id": "turn",
                "x-codex-turn-metadata": json.dumps(
                    {
                        "thread_id": "codex",
                        "session_id": "codex",
                        "turn_id": "turn",
                        "request_kind": "turn",
                    }
                ),
            },
        }
    if result:
        output = json.dumps(
            {"exit_code": 0, "stdout": "create: " + str(directory / "tool-preview/file")}
        )
        messages = body["input" if phase else "messages"]
        if phase:
            messages.append({"type": "function_call_output", "call_id": "call_3", "output": output})
        else:
            messages.append(
                {
                    "role": "user",
                    "content": [
                        {"type": "tool_result", "tool_use_id": "call_1", "content": output}
                    ],
                }
            )
    return body


def test_actual_tool_result_and_receiving_context_required_for_each_side(tmp_path):
    import json

    from tests.native.mcp_switch import SwitchState
    from tests.native.mcp_tools import ARGUMENTS

    state = SwitchState(tmp_path)
    for phase, protocol in enumerate(("messages", "responses")):
        state.begin(phase, "codex" if phase else "claude")
        step, _ = state.reply(switch_request(phase, tmp_path), protocol, 2 * phase + 1)
        assert step.kind == "tool" and json.loads(step.arguments) == ARGUMENTS
        step, _ = state.reply(switch_request(phase, tmp_path, result=True), protocol, 2 * phase + 2)
        assert step.kind == "text"
    assert state.exposed == state.results == [True, True]
    assert state.main == [2, 2]


def test_default_claude_search_must_expose_actual_config_before_current_result(tmp_path):
    import json

    from tests.native.mcp_switch import SwitchState

    search = {
        "name": "ToolSearch",
        "input_schema": {
            "type": "object",
            "required": ["query"],
            "properties": {"query": {"type": "string"}, "max_results": {"type": "number"}},
            "additionalProperties": False,
        },
    }
    first = switch_request(0, tmp_path)
    first["tools"] = [search]
    state = SwitchState(tmp_path)
    state.begin(0, "claude")
    step, namespace = state.reply(first, "messages", 1)
    assert namespace is None and step.tool_name == "ToolSearch"
    assert json.loads(step.arguments) == {
        "query": "select:mcp__git-harness-tools__config",
        "max_results": 1,
    }
    assert state.searched == [True, False] and not any(state.exposed + state.results)
    with pytest.raises(ValueError):
        state.reply(first, "messages", 2)  # Search alone never qualifies actual exposure.
    with pytest.raises(ValueError):
        state.begin(1, "codex")
    configured = switch_request(0, tmp_path)
    configured["messages"].append(
        {
            "role": "user",
            "content": [
                {
                    "type": "tool_result",
                    "tool_use_id": "call_1",
                    "content": [
                        {"type": "tool_reference", "tool_name": "mcp__git-harness-tools__config"}
                    ],
                }
            ],
        }
    )
    step, _ = state.reply(configured, "messages", 2)
    assert step.tool_name == "mcp__git-harness-tools__config"
    result = switch_request(0, tmp_path, result=True)
    result["messages"][-1]["content"][0]["tool_use_id"] = "call_2"
    state.reply(result, "messages", 3)
    assert state.results == state.exposed == [True, False] and state.main == [3, 0]
    state.begin(1, "codex")


@pytest.mark.parametrize(
    "damage",
    [
        None,
        "owner",
        "unknown_owner",
        "definition",
        "missing",
        "duplicate",
        "unknown",
        "association",
        "worker_id",
    ],
)
def test_saved_timer_requires_current_owner_definition_and_verified_execution(monkeypatch, damage):

    from tests.native import mcp_switch

    owner = RuntimeOwner("fixture", ProcessIdentity(101, 1))
    definition = {"every": 3600.0}
    data = {"triggers": {"timers": {mcp_switch.SAVED_TIMER: dict(definition)}}}
    worker = {"id": "worker", "pid": 102, "created_at": 2, "status": "running"}
    reports = [worker]
    native = NativeSession(
        "claude", "selected", Path("/synthetic"), {"socket": "/synthetic/socket"}, owner=owner
    )
    current = native
    summary = {"name": mcp_switch.SAVED_TIMER, "status": "running", "worker_ids": ["worker"]}
    if damage == "owner":
        current = replace(native, owner=replace(owner, process=ProcessIdentity(103, 3)))
    elif damage == "unknown_owner":
        current = replace(native, owner=None)
    elif damage == "definition":
        data["triggers"]["timers"][mcp_switch.SAVED_TIMER]["every"] = 7200.0
    elif damage == "missing":
        reports = []
    elif damage == "duplicate":
        reports = [worker, dict(worker)]
    elif damage == "unknown":
        worker["status"] = "unknown"
    elif damage == "association":
        summary["status"] = "unknown"
    elif damage == "worker_id":
        summary["worker_ids"] = ["foreign"]
    monkeypatch.setattr(mcp_switch, "read_registration", lambda target: data)
    monkeypatch.setattr(mcp_switch, "current_session", lambda *args, **kwargs: current)
    monkeypatch.setattr(
        mcp_switch, "read_workers", lambda target, kind: reports if kind == "timers" else []
    )
    monkeypatch.setattr(mcp_switch, "saved_summaries", lambda *args: {"timers": [summary]})
    result = mcp_switch.saved_timer_execution(object(), native, definition)
    assert result == (ProcessIdentity(102, 2) if damage is None else None)


@pytest.mark.parametrize(
    "damage",
    [
        "duplicate_search",
        "unknown_schema",
        "missing_result",
        "foreign_result",
        "failed_result",
        "duplicate_result",
        "empty_result",
        "missing_config",
    ],
)
def test_default_search_cannot_substitute_for_real_catalog_or_current_result(tmp_path, damage):
    from tests.native.mcp_switch import SwitchState

    first = switch_request(0, tmp_path)
    search = {
        "name": "ToolSearch",
        "input_schema": {
            "type": "object",
            "required": ["query"],
            "properties": {"query": {"type": "string"}, "max_results": {"type": "number"}},
        },
    }
    first["tools"] = [search]
    state = SwitchState(tmp_path)
    state.begin(0, "claude")
    if damage == "duplicate_search":
        first["tools"].append(search)
    elif damage == "unknown_schema":
        search["input_schema"]["required"].append("unavailable_argument")
    if damage in {"duplicate_search", "unknown_schema"}:
        with pytest.raises(ValueError):
            state.reply(first, "messages", 1)
        return
    state.reply(first, "messages", 1)
    body = switch_request(0, tmp_path)
    result = {"type": "tool_result", "tool_use_id": "call_1", "content": "native search result"}
    if damage == "foreign_result":
        result["tool_use_id"] = "foreign"
    elif damage == "failed_result":
        result["is_error"] = True
    elif damage == "empty_result":
        result["content"] = []
    results = [] if damage == "missing_result" else [result]
    if damage == "duplicate_result":
        results.append(result)
    if damage == "missing_config":
        body["tools"] = [search]
    body["messages"].append({"role": "user", "content": results})
    with pytest.raises(ValueError):
        state.reply(body, "messages", 2)
    assert not any(state.exposed + state.results)


@pytest.mark.parametrize(
    "damage",
    [
        "missing_catalog",
        "wrong_role",
        "missing_context",
        "duplicate_context",
        "wrong_model",
        "missing_result",
    ],
)
def test_switch_property_loss_is_refused_before_reply(tmp_path, damage):
    from tests.native.mcp_switch import SwitchState

    state = SwitchState(tmp_path)
    state.begin(0, "claude")
    state.reply(switch_request(0, tmp_path), "messages", 1)
    state.reply(switch_request(0, tmp_path, result=True), "messages", 2)
    state.begin(1, "codex")
    body = switch_request(1, tmp_path)
    if damage == "missing_catalog":
        body["tools"] = []
    elif damage == "wrong_role":
        body["input"][0]["role"] = "assistant"
    elif damage == "missing_context":
        body["input"].pop(0)
    elif damage == "duplicate_context":
        body["input"].insert(0, body["input"][0])
    elif damage == "wrong_model":
        body["model"] = "other"
    else:
        state.reply(body, "responses", 3)
    with pytest.raises(ValueError):
        state.reply(body, "responses", 3)


def test_missing_source_result_blocks_the_managed_switch(tmp_path):
    from tests.native.mcp_switch import SwitchState

    state = SwitchState(tmp_path)
    with pytest.raises(ValueError, match="incomplete"):
        state.begin(1, "codex")


@pytest.mark.parametrize(
    "damage", [None, "wrong_target", "foreign_home", "profile_override", "untrusted"]
)
def test_fixture_trust_is_exact_private_project_and_preserves_other_decisions(tmp_path, damage):
    import json
    import tomllib
    from types import SimpleNamespace

    from tests.native.mcp_switch import Switch

    root = tmp_path / "private"
    cwd, home = root / "work/agents/developer/1", root / "home"
    cwd.mkdir(parents=True)
    (home / ".codex").mkdir(parents=True)
    profile = home / ".codex/config.toml"
    other = str(root / "unrelated")
    original = '# preserve profile comments\nmodel="fixture"\n'
    original += "[projects." + json.dumps(other) + ']\ntrust_level="untrusted"\n'
    if damage == "untrusted":
        original += "[projects." + json.dumps(str(cwd.resolve())) + ']\ntrust_level="untrusted"\n'
    profile.write_text(original)
    local = cwd / ".codex/config.toml"
    local.parent.mkdir()
    local.write_text('[mcp_servers.git-harness-tools]\ncommand="unchanged"\n')
    before = local.read_bytes()
    case = object.__new__(Switch)
    case.workspace, case.cwd = SimpleNamespace(root=root, work=cwd), cwd
    case.env, case.report = {"HOME": str(home)}, {}
    if damage == "wrong_target":
        case.cwd = root / "other-target"
    elif damage == "foreign_home":
        case.env["HOME"] = str(tmp_path / "different-private-home")
    elif damage == "profile_override":
        case.env["CODEX_HOME"] = str(home / ".codex")
    if damage:
        with pytest.raises(AssertionError):
            case.trust_disposable_project()
        assert profile.read_text() == original and not case.report
    else:
        case.trust_disposable_project()
        first = profile.read_bytes()
        case.trust_disposable_project()
        assert profile.read_bytes() == first and profile.read_text().startswith(original)
        parsed = tomllib.loads(profile.read_text())
        assert parsed["model"] == "fixture" and set(parsed) == {"model", "projects"}
        assert parsed["projects"] == {
            other: {"trust_level": "untrusted"},
            str(cwd.resolve()): {"trust_level": "trusted"},
        }
        assert case.report["fixture_exact_project_trust"] is True
    assert local.read_bytes() == before


@pytest.mark.parametrize(
    "damage",
    [
        None,
        "missing_history",
        "divergent_history",
        "missing_pair",
        "exit_error",
        "missing_tool",
        "missing_reply",
        "not_idle",
    ],
)
def test_switch_checks_durable_history_after_normal_managed_exit(tmp_path, monkeypatch, damage):
    from types import SimpleNamespace

    from git_harness.harnesses import HARNESSES
    from git_harness.history import EventKind, HistoryConflict, Role
    from tests.native import mcp_switch
    from tests.native.cycle_protocol import REPLIES, USERS
    from tests.native.mcp_tools import ARGUMENTS

    case = object.__new__(mcp_switch.Switch)
    case.cwd, case.target, case.report = tmp_path, object(), {"phases": []}
    case.workspace = SimpleNamespace(root=tmp_path, work=tmp_path)
    case.env = {"HOME": str(tmp_path / "home")}
    (tmp_path / "home/.codex").mkdir(parents=True, exist_ok=True)
    (tmp_path / "home/.codex/config.toml").write_text('model="fixture"\n')
    for directory in (".claude", ".codex"):
        (tmp_path / directory).mkdir()
    (tmp_path / ".claude/settings.json").write_text("{}")
    (tmp_path / ".codex/config.toml").write_text("[mcp_servers.git-harness-tools]\n")
    native = SimpleNamespace(
        session_id="owned",
        owner=SimpleNamespace(process=ProcessIdentity(101, 1), agent_id="fixture-label"),
    )
    state = SimpleNamespace(
        begin=lambda *args: None,
        results=[True, False],
        exposed=[True, False],
        searched=[False, False],
        main=[2, 0],
        call_ids=["call_1", None],
    )
    timeline = []
    closed = False
    definition = {"every": 3600.0}
    registration = {"triggers": {"timers": {mcp_switch.SAVED_TIMER: definition}}}

    def cli(*args):
        if args[0] == "timer":
            if "--remove" in args:
                registration["triggers"]["timers"].clear()
            else:
                assert "--save" in args and mcp_switch.SAVED_TIMER in args

    def history():
        timeline.append("postexit-history" if closed else "initial-history")
        events = []
        if closed:
            pairs = [(Role.USER, USERS[1]), (Role.ASSISTANT, REPLIES[1])]
            if damage == "divergent_history":
                pairs[-1] = (Role.ASSISTANT, "wrong durable reply")
            for role, text in pairs[: 1 if damage == "missing_history" else 2]:
                events.append(
                    SimpleNamespace(
                        kind=EventKind.MESSAGE,
                        role=role,
                        content=SimpleNamespace(text=text),
                        provenance=SimpleNamespace(harness="claude", session_id="owned"),
                    )
                )
            for kind in (EventKind.TOOL_CALL, EventKind.TOOL_RESULT):
                if damage == "missing_pair" and kind == EventKind.TOOL_RESULT:
                    continue
                events.append(
                    SimpleNamespace(
                        kind=kind,
                        content=SimpleNamespace(
                            call_id="call_1", arguments=ARGUMENTS, is_error=False
                        ),
                        provenance=SimpleNamespace(harness="claude", session_id="owned"),
                    )
                )
        return SimpleNamespace(events=tuple(events))

    def preexit_read(_request):
        raise HistoryConflict("active tool branch is not durably checkpointed yet")

    def close(*args):
        nonlocal closed
        timeline.append("normal-exit")
        if damage == "exit_error":
            raise RuntimeError("normal managed exit failed")
        closed = True

    def wait(_client, _actions, _seen, predicate):
        value = predicate("" if damage == "missing_reply" else REPLIES[1])
        assert value, "actual tool/reply/idle did not permit normal exit"
        return value

    cleanup_calls = []

    def cleanup(_case, current, worker, original, captured, parent_created):
        assert closed and "postexit-history" in timeline and not parent_created
        cleanup_calls.append(worker)
        return "external_fixture"

    monkeypatch.setattr(
        mcp_switch.Switch,
        "capture_saved_worker",
        lambda *args: ({"id": "controlled-worker"}, object()),
    )
    monkeypatch.setattr(mcp_switch.Switch, "finish_saved_worker", cleanup)
    monkeypatch.setattr(mcp_switch, "ORDER", ("claude",))
    monkeypatch.setattr(mcp_switch, "visible_owner", lambda *args: native)
    monkeypatch.setattr(mcp_switch, "process_alive", lambda *args: False)
    monkeypatch.setattr(mcp_switch, "read_registration", lambda *args: registration)
    monkeypatch.setattr(mcp_switch, "saved_timer_execution", lambda *args: ProcessIdentity(102, 1))
    monkeypatch.setattr(
        mcp_switch,
        "read_workers",
        lambda *args: [] if closed else [{"status": "running", "pid": 102, "created_at": 1}],
    )
    monkeypatch.setitem(HARNESSES, "claude", SimpleNamespace(read_history=preexit_read))
    case.server = SimpleNamespace(state=state, assert_clean=lambda: None)
    case.manifest = {"clients": {"claude": {"executable": "owned-native"}}}

    def start(*args):
        import tomllib

        profile = tomllib.loads((tmp_path / "home/.codex/config.toml").read_text())
        assert profile.get("projects", {}).get(str(tmp_path.resolve()), {}).get("trust_level") == (
            "trusted"
        ), "selected private project must be trusted before Native launch"

    case.pane = SimpleNamespace(start=start)
    case.store = SimpleNamespace(snapshot=history)
    case.current = lambda *args: native
    case.receiving_idle = lambda *args: damage != "not_idle"
    if damage == "missing_tool":
        state.results[0] = False
    case.cli = cli
    case.progress = case.enter = lambda *args, **kwargs: None
    case.close_normally, case.wait = close, wait
    if damage == "exit_error":
        with pytest.raises(RuntimeError, match="normal managed exit failed"):
            case.run()
        assert timeline == ["initial-history", "normal-exit"]
    elif damage in {"missing_tool", "missing_reply", "not_idle"}:
        with pytest.raises(AssertionError, match="did not permit normal exit"):
            case.run()
        assert timeline == ["initial-history"] and not closed
    elif damage in {"missing_history", "divergent_history", "missing_pair"}:
        with pytest.raises(AssertionError):
            case.run()
        assert closed
    else:
        case.run()
        assert timeline == ["initial-history", "normal-exit", "postexit-history"]
    assert bool(cleanup_calls) is (damage is None)


def test_existing_closed_startup_reason_is_captured_before_cleanup(tmp_path):
    import json
    from types import SimpleNamespace

    from git_harness.session import Target
    from tests.native.mcp_switch import capture_failure
    from tests.support.native_isolation import record_failure
    from tests.unit.test_claude_failure_evidence import OWNED_METADATA_WARNING

    target = Target(tmp_path / "agent.json", tmp_path)
    target.runtime_directory.mkdir()
    log = target.path.parent / "diagnostics.log"
    log.write_text(OWNED_METADATA_WARNING + "\nPRIVATE_BUFFER\n")
    case = SimpleNamespace(target=target, report={"phases": [{"harness": "claude"}]})
    primary = AssertionError("primary refusal must remain")
    capture_failure(case, primary)
    log.unlink()  # Projection after cleanup must use the already captured receipt.
    out = tmp_path / "out"
    out.mkdir()
    result = record_failure(out, "native-mcp-tmux", {"controller": case.report})
    assert result["error_type"] == "AssertionError"
    warning = result["observation"]["retained_owned_startup_warning"]
    assert "metadata_cause=FileNotFoundError" in warning
    assert "metadata_entry=owner-publication" in warning
    assert "PRIVATE_BUFFER" not in json.dumps(result)
    capture_failure(case, primary)
    assert "retained_owned_startup_warning" not in case.report["failure_observation"]


@pytest.mark.parametrize("cleanup_error", [False, True])
def test_controller_captures_primary_receipt_before_pane_cleanup(
    tmp_path, monkeypatch, cleanup_error
):
    import json
    from types import SimpleNamespace

    from git_harness.session import Target
    from tests.native import mcp_switch
    from tests.unit.test_claude_failure_evidence import OWNED_METADATA_WARNING

    target = Target(tmp_path / "agent.json", tmp_path)
    target.runtime_directory.mkdir()
    log = target.path.parent / "diagnostics.log"
    log.write_text(OWNED_METADATA_WARNING + "\n")
    primary = AssertionError("keep original refusal")
    report = {"phases": [{"harness": "claude"}]}

    def refuse():
        raise primary

    output = tmp_path / "out"
    from tests.native.cycle_controller import Cycle

    def dispose():
        retained = json.loads((output / "controller.json").read_bytes())
        assert retained["error_type"] == "AssertionError"
        log.unlink()
        if cleanup_error:
            raise OSError("secondary cleanup")

    case = SimpleNamespace(
        target=target, report=report, run=refuse, pane=SimpleNamespace(dispose=dispose), out=output
    )
    case.capture_report = lambda: Cycle.capture_report(case)
    monkeypatch.setattr(mcp_switch, "Switch", lambda *args: case)
    manifest = tmp_path / "manifest.json"
    manifest.write_text("{}")
    output = tmp_path / "out"
    monkeypatch.setattr(sys, "argv", ["controller", str(tmp_path), str(output), str(manifest)])
    with pytest.raises(AssertionError) as caught:
        mcp_switch.main()
    assert caught.value is primary and not log.exists()
    captured = json.loads((output / "controller.json").read_text())
    assert captured["error_type"] == "AssertionError"
    assert (
        "metadata_entry=owner-publication"
        in captured["failure_observation"]["retained_owned_startup_warning"]
    )


@pytest.mark.parametrize(
    "mode", ["reason", "unknown", "unavailable", "collection_error", "success"]
)
def test_codex_failure_reuses_closed_diagnostics_before_cleanup(tmp_path, monkeypatch, mode):
    import json
    from types import SimpleNamespace

    from git_harness.session import Target
    from tests.native import mcp_switch
    from tests.support import codex_progress
    from tests.support.native_isolation import record_failure

    target = Target(tmp_path / "agent.json", tmp_path)
    target.runtime_directory.mkdir()
    log = target.path.parent / "diagnostics.log"
    log.write_text(
        "PRIVATE_TRANSCRIPT /private/foreign\n"
        + (
            "git-harness: Codex shutdown is uncertain (tui_stop=True, backend_stop=True, "
            "final_sync=False, backend_reaped=True, backend_returncode=0)\n"
            if mode == "reason"
            else "foreign: git-harness: Codex shutdown is uncertain (SECRET)\n"
        )
    )
    if mode == "unavailable":
        log.unlink()
    exported = []
    original = codex_progress.exported_close_details

    def collect(path):
        exported.append(path)
        if mode == "collection_error":
            raise OSError("collection must not replace primary")
        return original(path)

    monkeypatch.setattr(codex_progress, "exported_close_details", collect)
    primary = AssertionError("normal foreground/native exit missing")
    report = {
        "phases": [{"harness": "codex"}],
        "closing_foreground": {
            "harness": "codex",
            "pid": 101,
            "created_at": 1,
            "expected_exit": 0,
            "exit": 5,
        },
    }

    def run():
        if mode == "success":
            report.update(result="passed")
        else:
            raise primary

    case = SimpleNamespace(
        target=target,
        report=report,
        run=run,
        pane=SimpleNamespace(dispose=lambda: log.unlink(missing_ok=True)),
    )
    from tests.native.cycle_controller import Cycle

    case.out = tmp_path / "out"
    case.capture_report = lambda: Cycle.capture_report(case)
    monkeypatch.setattr(mcp_switch, "Switch", lambda *args: case)
    manifest = tmp_path / "manifest.json"
    manifest.write_text("{}")
    output = tmp_path / "out"
    monkeypatch.setattr(sys, "argv", ["controller", str(tmp_path), str(output), str(manifest)])
    if mode == "success":
        mcp_switch.main()
        assert not exported
        assert "retained_target_diagnostics_unattributed" not in report
    else:
        with pytest.raises(AssertionError) as caught:
            mcp_switch.main()
        assert caught.value is primary
        assert exported == [log]
    assert not log.exists()
    captured = json.loads((output / "controller.json").read_text())
    facts = record_failure(
        output, "native-mcp-tmux", {"result": captured["result"], "controller": captured}
    )
    if mode == "success":
        assert facts == {}
        return
    assert facts["error_type"] == "AssertionError"
    assert facts["cycle_details"]["closing_foreground"]["exit"] == 5
    retained = facts.get("retained_target_diagnostics_unattributed", {})
    if mode == "collection_error":
        assert retained == {}
    else:
        detail = retained["target_a"]
        assert detail["status"] == ("unavailable" if mode == "unavailable" else "present")
        if mode == "reason":
            assert detail["last_retained_shutdown"] == {
                "tui_stop": True,
                "backend_stop": True,
                "final_sync": False,
                "backend_reaped": True,
                "backend_returncode": 0,
            }
        else:
            assert "last_retained_shutdown" not in detail
    assert "PRIVATE_TRANSCRIPT" not in json.dumps(facts)
    assert "SECRET" not in json.dumps(facts) and "/private/foreign" not in json.dumps(facts)


def test_refusal_reuses_selected_owner_metadata_observer(workspace, processes, monkeypatch):
    import json
    from types import SimpleNamespace

    import psutil

    from git_harness.session import Target
    from tests.native.mcp_switch import capture_failure
    from tests.support.native_isolation import record_failure
    from tests.unit.test_claude_failure_evidence import OWNED_METADATA_WARNING

    child = processes.spawn(
        [sys.executable, "-I", "-c", "import signal; print('ready',flush=True); signal.pause()"]
    )
    assert child.stdout.readline() == b"ready\n"
    process = psutil.Process(child.pid)
    # Model the selected Native binary with our owned Python; this is not Native proof.
    (workspace.bin / "claude").symlink_to(process.exe())
    target = Target(workspace.work / "agent.json", workspace.work)
    target.runtime_directory.mkdir()
    (target.path.parent / "diagnostics.log").write_text(OWNED_METADATA_WARNING + "\n")
    output = workspace.root / "observations"
    output.mkdir()
    case = SimpleNamespace(
        target=target,
        out=output,
        env=workspace.environment,
        pane=SimpleNamespace(pid=child.pid, birth=process.create_time()),
        report={"phases": [{"harness": "claude"}]},
    )
    capture_failure(case, AssertionError("primary"))
    facts = case.report["failure_observation"]["startup_association"]
    assert facts["complete"] is True and facts["native_count"] == 1
    assert facts["home_match_count"] == facts["cwd_match_count"] == 1
    assert facts["publication_present_count"] == 0
    assert (output / "owned-metadata.jsonl").is_file()
    exported = record_failure(output, "native-mcp-tmux", {"controller": case.report})
    assert exported["observation"]["startup_association"] == facts
    assert workspace.environment["HOME"] not in json.dumps(exported)


@pytest.mark.native
@pytest.mark.parametrize("application_cursor,expected", [(False, "1b5b42"), (True, "1b4f42")])
def test_real_pane_sends_logical_arrow_in_current_terminal_mode(
    workspace, application_cursor, expected
):
    executable = shutil.which("tmux", path="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin")
    assert executable
    environment = dict(
        workspace.environment,
        PATH=str(Path(executable).parent) + os.pathsep + os.defpath,
        TERM="xterm-256color",
    )
    mode = "h" if application_cursor else "l"
    program = (
        "import os,tty;tty.setraw(0);"
        f"os.write(1,b'\\x1b[?1{mode}READY');"
        "value=b''\nwhile len(value)<3:value+=os.read(0,3-len(value))\n"
        "os.write(1,b'\\r\\nGOT:'+value.hex().encode()+b'\\r\\n')"
    )
    pane = Pane(environment)

    async def wait(predicate):
        async with asyncio.timeout(10):
            while True:
                pane.pump()
                if predicate():
                    return
                await asyncio.sleep(0.01)

    try:
        pane.start([sys.executable, "-I", "-c", program], workspace.work)
        asyncio.run(wait(lambda: "READY" in pane.capture()))
        pane.write(b"\x1b[B")
        asyncio.run(wait(lambda: pane.status is not None))
        assert pane.status == 0 and "GOT:" + expected in pane.capture()
    finally:
        pane.dispose()


def test_imported_source_tool_success_cannot_mask_receiving_tool_failure(tmp_path):
    import json

    from tests.native.mcp_switch import SwitchState

    state = SwitchState(tmp_path)
    state.begin(0, "claude")
    state.reply(switch_request(0, tmp_path), "messages", 1)
    state.reply(switch_request(0, tmp_path, result=True), "messages", 2)
    state.begin(1, "codex")
    body = switch_request(1, tmp_path)
    body["input"].append(
        {
            "type": "function_call_output",
            "call_id": "call_1",
            "output": json.dumps(
                {"exit_code": 0, "stdout": "create: " + str(tmp_path / "tool-preview/file")}
            ),
        }
    )
    state.reply(body, "responses", 3)
    body["input"].append(
        {
            "type": "function_call_output",
            "call_id": "call_3",
            "output": json.dumps({"exit_code": 1, "stdout": ""}),
        }
    )
    with pytest.raises(ValueError, match="missing actual"):
        state.reply(body, "responses", 3)


@pytest.mark.parametrize(
    "suffix,accepted",
    [
        (
            "\n\n<system-reminder>\n<total_tokens>123 tokens left</total_tokens>"
            "\n</system-reminder>",
            True,
        ),
        (
            "\n\n<system-reminder>\n<total_tokens>-1 tokens left</total_tokens>"
            "\n</system-reminder>",
            False,
        ),
        ("\n\n<system-reminder>\n<other>123 tokens left</other>\n</system-reminder>", False),
        (
            "\n\n<system-reminder>\n<total_tokens>123 tokens left</total_tokens>"
            "\n</system-reminder>EXTRA",
            False,
        ),
        ("\nPRIVATE_TRAILING_DATA", False),
    ],
)
def test_current_claude_result_accepts_only_observed_native_token_envelope(
    tmp_path, suffix, accepted
):
    from tests.native.mcp_switch import current_result

    body = switch_request(0, tmp_path, result=True)
    block = body["messages"][-1]["content"][0]
    block["content"] += suffix
    assert current_result(body, "messages", "call_1", tmp_path) is accepted
    assert current_result(body, "messages", "foreign", tmp_path) is False
    block["is_error"] = True
    assert current_result(body, "messages", "call_1", tmp_path) is False


def test_visible_selection_is_bounded_private_and_excluded_from_public_report(tmp_path):
    import json
    import stat

    from tests.native.mcp_switch import DIAGNOSTIC_LIMIT, Switch
    from tests.support.native_isolation import record_failure

    case = object.__new__(Switch)
    case.out, case.report = tmp_path, {"result": "failed", "phases": []}
    facts = {"expected": {"socket": "/private/SECRET"}, "actual": {"socket": "different"}}
    case.visible_selection(facts)
    path = tmp_path / "controller.json"
    assert stat.S_IMODE(path.stat().st_mode) == 0o600
    assert json.loads(path.read_text())["visible_selection"] == facts
    public = record_failure(tmp_path, "native-mcp-tmux", {"controller": case.report})
    assert "SECRET" not in json.dumps(public) and "visible_selection" not in json.dumps(public)
    before = path.read_bytes()
    with pytest.raises(AssertionError):
        case.visible_selection({"actual": "x" * DIAGNOSTIC_LIMIT})
    assert path.read_bytes() == before


@pytest.mark.parametrize(
    "state",
    [
        "active",
        "ended",
        "unknown-worker",
        "unknown-native",
        "replacement",
        "foreign-row",
        "refused",
        "restored-survived",
        "foreign-selection",
    ],
)
def test_mcp_external_timer_cleanup_uses_actual_saved_handle(
    workspace,
    processes,
    monkeypatch,
    state,
):
    import copy
    import json
    import select
    import subprocess
    from types import SimpleNamespace

    import psutil

    from git_harness import processes as service
    from git_harness.errors import GitHarnessError
    from git_harness.history import HistoryStore
    from git_harness.session import read_registration, register
    from tests.native import mcp_switch
    from tests.support.fake_harness import FakeHarness
    from tests.support.worker_program import native_arguments
    from tests.unit.test_trigger_definitions import timer

    native_child = processes.spawn(
        [sys.executable, "-c", "import threading;threading.Event().wait()"]
    )
    native = NativeSession(
        "fake",
        "A",
        workspace.work,
        owner=RuntimeOwner(
            "", ProcessIdentity(native_child.pid, psutil.Process(native_child.pid).create_time())
        ),
    )
    target = Target(workspace.work / "record.json", workspace.work)
    data = register(target, native, FakeHarness(), 5)
    native = replace(native, owner=replace(native.owner, agent_id=data["agent_id"]))
    definition = timer(every=3600, check_interval=3600)
    data["triggers"] = {"timers": {mcp_switch.SAVED_TIMER: definition}}
    atomic_json(target.path, data)
    script = """import json,sys
from pathlib import Path
sys.path.insert(0,sys.argv[1])
from git_harness.processes import WorkerSpec,worker
from git_harness.session import Target
from tests.support.worker_program import native_from_capture
native=native_from_capture(json.loads(sys.argv[3])); definition=json.loads(sys.argv[4])
target=Target(Path(sys.argv[2]),native.launch_directory)
name=sys.argv[5]
spec=WorkerSpec(target,'timers',native.owner,definition,('owned-saved-worker',),name,
 {'name':name,'configuration':definition},native)
with worker(spec,lambda:None) as (record,duplicate):
 print(json.dumps(record.public()),flush=True)
 sys.stdin.buffer.read(1)
"""
    child = processes.spawn(
        [
            sys.executable,
            "-I",
            "-c",
            script,
            str(Path(__file__).parents[2]),
            str(target.path),
            native_arguments(native)[1],
            json.dumps(definition),
            mcp_switch.SAVED_TIMER,
        ],
        stdin=subprocess.PIPE,
    )
    assert select.select([child.stdout], [], [], 3)[0]
    child.stdout.readline()
    worker = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
    case = object.__new__(mcp_switch.Switch)
    case.target, case.store = target, HistoryStore(target)
    case.out, case.report = workspace.root, {"phases": []}
    original, captured = case.capture_saved_worker(native, worker, definition, False)
    case.pane = SimpleNamespace(pid=os.getpid(), birth=psutil.Process().create_time())
    assert case.capture_saved_worker(native, worker, definition, True, "previous-worker") == (
        original,
        captured,
    )
    with pytest.raises(AssertionError, match="restored worker UUID was reused"):
        case.capture_saved_worker(native, worker, definition, True, original["id"])
    case.pane.birth += 1
    with pytest.raises(AssertionError):
        case.capture_saved_worker(native, worker, definition, True, "previous-worker")
    captured = (captured[0], copy.deepcopy(captured[1]))
    native_child.terminate()
    native_child.wait(timeout=3)
    assert process_alive(native.owner.process) is False
    path = service._record_path(target, captured[0])
    if state == "ended":
        child.terminate()
        child.wait(timeout=3)
    elif state == "replacement":
        value = json.loads(path.read_text())
        value["created_at"] += 1
        atomic_json(path, value)
    elif state == "foreign-row":
        atomic_json(
            path.with_name("22222222222242228222222222222222.pid"), json.loads(path.read_text())
        )
    elif state == "foreign-selection":
        data = read_registration(target)
        data["fake"]["session_id"] = "B"
        atomic_json(target.path, data)
    actual_alive = mcp_switch.process_alive
    if state in {"unknown-worker", "unknown-native"}:
        unknown = worker if state == "unknown-worker" else native.owner.process
        monkeypatch.setattr(
            mcp_switch,
            "process_alive",
            lambda current: None if current == unknown else actual_alive(current),
        )
    before, pin = target.path.read_bytes(), case.store.pin()
    records = {p: p.read_bytes() for p in path.parent.glob("*.pid")}
    stop = mcp_switch.stop_captured_workers
    calls = []
    primary = GitHarnessError("controlled", "captured cleanup refused")

    def cleanup(selected, handles, timeout):
        facts = json.loads((case.out / "controller.json").read_text())["worker_observation"]
        assert type(facts["worker_alive"]) is bool and facts["native_alive"] is False
        assert selected == target and handles == [captured]
        calls.append(handles)
        if state == "refused":
            raise primary
        return stop(selected, handles, timeout)

    monkeypatch.setattr(mcp_switch, "stop_captured_workers", cleanup)
    if state in {"active", "ended"}:
        assert (
            case.finish_saved_worker(native, worker, original, captured, False)
            == "external_fixture"
        )
        assert calls == [[captured]] and actual_alive(worker) is False
        assert service.read_workers(target, "timers") == []
        calls.clear()
        assert (
            case.finish_saved_worker(native, worker, original, captured, True) == "parent_restored"
        )
        assert calls == []
    else:
        with pytest.raises((AssertionError, GitHarnessError)) as error:
            case.finish_saved_worker(
                native, worker, original, captured, state == "restored-survived"
            )
        if state == "refused":
            assert error.value is primary and calls == [[captured]]
        else:
            assert calls == []
        assert all(p.read_bytes() == raw for p, raw in records.items())
    assert target.path.read_bytes() == before and case.store.pin() == pin
    assert (case.out / "controller.json").stat().st_mode & 0o777 == 0o600
    if state == "unknown-worker":

        def observer_error(*args):
            raise OSError("private observer failed")

        monkeypatch.setattr(mcp_switch, "atomic_json", observer_error)
        with pytest.raises(AssertionError):
            case.finish_saved_worker(native, worker, original, captured, False)
        assert calls == []
    assert read_registration(target)["triggers"]["timers"][mcp_switch.SAVED_TIMER] == definition


@pytest.fixture
def closed_mcp_tool_graph(workspace, processes, monkeypatch, request):
    """Actual owning read/final collection; no Native SDK/model process."""
    import copy
    import subprocess

    import psutil

    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.claude import read_context, storage, supervisor
    from git_harness.history import HistoryStore
    from tests.native.mcp_tools import ARGUMENTS
    from tests.unit.test_claude_history import SID, raw, records

    child = processes.spawn(
        [sys.executable, "-c", "import sys;sys.stdin.buffer.read(1)"], stdin=subprocess.PIPE
    )
    owner = RuntimeOwner(
        "mcp-final", ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
    )
    home = storage.native_home(workspace.environment)
    native = NativeSession(
        "claude",
        SID,
        workspace.work,
        {"socket": str(workspace.root / "ended-inbox.sock")},
        owner=owner,
    )
    path = home / storage._relative({}, workspace.work, SID)
    path.parent.mkdir(parents=True)
    native = replace(native, history_context=read_context.encode(native, home), history_path=path)
    rows = records()[:4]
    for row in rows:
        row["cwd"] = str(workspace.work)
    from tests.native.cycle_protocol import REPLIES, USERS

    rows[0]["message"]["content"] = USERS[1]
    rows[1]["message"]["content"] = [rows[1]["message"]["content"][-1]]
    rows[1]["message"]["content"][0]["input"] = ARGUMENTS
    rows[2]["message"]["content"][0]["content"] = "controlled config preview"
    rows[3]["message"]["content"][0]["text"] = REPLIES[1]
    rows.append({"type": "last-prompt", "leafUuid": rows[3]["uuid"], "sessionId": SID})
    path.write_bytes(raw(rows))
    target = Target(workspace.work / "selected.json", workspace.work)
    atomic_json(
        target.path,
        {
            "agent_id": owner.agent_id,
            "harness": "claude",
            "claude": {
                "session_id": SID,
                **native.endpoints,
                "history_context": native.history_context,
                "history_path": str(path),
                "history_cwd": str(workspace.work),
            },
        },
    )
    if getattr(request, "param", None) == "callback-drop":
        from git_harness.session import read_registration, register
        from tests.unit.test_claude_channel_history import CodecHarness

        native = replace(
            native,
            endpoints={
                **native.endpoints,
                "tmux_pane_id": "%0",
                "tmux_socket": str(workspace.root / "presentation.sock"),
            },
        )
        data = read_registration(target)
        data["tmux"] = {"pane_id": "%0", "socket": native.endpoints["tmux_socket"]}
        atomic_json(target.path, data)
        callback = replace(native, endpoints={"socket": native.endpoints["socket"]})
        registered = register(
            target, callback, CodecHarness(workspace.environment), 5, select=False
        )
        assert registered["claude"]["session_id"] == native.session_id
        assert registered["claude"]["socket"] == native.endpoints["socket"]
        assert "tmux" not in registered
    store = HistoryStore(target)
    with store.writer(create=True) as writer:
        writer.collect(None, ())
    baseline = store.snapshot()
    adapter = copy.copy(HARNESSES["claude"])
    calls = []
    actual_read = adapter.read_history

    def read(request):
        calls.append(request)
        return actual_read(request)

    def no_rpc(*args, **kwargs):
        pytest.fail("final collection queried Native SDK/action")

    monkeypatch.setattr(adapter, "read_history", read)
    for name in ("discover", "probe", "send", "write_history"):
        monkeypatch.setattr(adapter, name, no_rpc)
    child.communicate(input=b"\n", timeout=3)
    assert child.returncode == 0 and process_alive(owner.process) is False
    receipt = supervisor.Receipt(target, SID, owner, native=native)
    assert supervisor.finalize(receipt, {"claude": adapter}, workspace.environment, timeout=5)
    assert len(calls) == 1 and len(store.snapshot().events) == 4
    return native, store, baseline, path, home, calls


@pytest.mark.parametrize(
    "outcome",
    ["success", "missing", "tool_pair", "observer_error", "report_error", "unsafe_source"],
)
def test_mcp_postexit_guard_captures_existing_dtos_and_selected_file_before_cleanup(
    closed_mcp_tool_graph,
    workspace,
    monkeypatch,
    outcome,
):
    import json
    import stat
    import tempfile

    from scripts.run_native import retain_private_evidence
    from tests.native import mcp_switch
    from tests.native.cycle_protocol import REPLIES, USERS
    from tests.support.native_isolation import record_failure

    native, store, baseline, path, home, calls = closed_mcp_tool_graph
    full = store.snapshot()
    after = full
    if outcome in {"missing", "observer_error", "report_error", "unsafe_source"}:
        after = replace(full, events=full.events[:-1])
    elif outcome == "tool_pair":
        after = replace(
            full,
            events=tuple(
                event for event in full.events if event.kind != mcp_switch.EventKind.TOOL_RESULT
            ),
        )
    if outcome == "unsafe_source":
        other = path.with_name("foreign.jsonl")
        other.write_text("DO_NOT_CAPTURE_FOREIGN")
        path.unlink()
        path.symlink_to(other)
    original_read_count = len(calls)
    capture = mcp_switch.retain_closed_native_history
    captures = []

    def retained(*args):
        assert args == (native, after, baseline, home, case.out)
        captures.append(sys.exc_info()[1])
        if outcome == "observer_error":
            raise OSError("observer copy failed")
        return capture(*args)

    monkeypatch.setattr(mcp_switch, "retain_closed_native_history", retained)
    known_pairs = mcp_switch.known_pairs

    def checked(events):
        facts = (
            case.report["postexit_history"]
            if outcome == "report_error"
            else json.loads((case.out / "controller.json").read_text())["postexit_history"]
        )
        assert facts["after"] == [mcp_switch.event_record(event) for event in after.events]
        assert facts["prior"] == [] and facts["native"]["session_id"] == native.session_id
        if outcome != "report_error":
            assert stat.S_IMODE((case.out / "controller.json").stat().st_mode) == 0o600
        return known_pairs(events)

    monkeypatch.setattr(mcp_switch, "known_pairs", checked)
    if outcome == "report_error":

        def report_error(*args):
            raise OSError("private report failed")

        monkeypatch.setattr(mcp_switch, "atomic_json", report_error)
    retained_root = workspace.root / "retained.private"
    with tempfile.TemporaryDirectory(dir=workspace.root) as temporary:
        case = object.__new__(mcp_switch.Switch)
        case.out = Path(temporary)
        case.env, case.report = workspace.environment, {"result": "failed", "phases": []}
        wanted = [("user", USERS[1]), ("assistant", REPLIES[1])]
        if outcome == "success":
            case.verify_postexit_history(
                "claude", native, after, baseline, (), wanted, "toolu_fixture_1"
            )
            assert captures == [] and "postexit_history" not in case.report
            assert not (case.out / "closed-native-history.private").exists()
        else:
            with pytest.raises(AssertionError) as primary:
                case.verify_postexit_history(
                    "claude", native, after, baseline, (), wanted, "toolu_fixture_1"
                )
            assert captures == [primary.value]
            assert str(primary.value) in {
                "postexit canonical conversation incomplete",
                "postexit current config pair missing",
            }
            public = record_failure(case.out, "native-mcp-tmux", {"controller": case.report})
            assert "postexit_history" not in json.dumps(
                public
            ) and native.session_id not in json.dumps(public)
            retain_private_evidence(case.out, retained_root)
    assert len(calls) == original_read_count
    if outcome not in {"success", "observer_error"}:
        evidence = retained_root / "closed-native-history.private"
        if outcome == "unsafe_source":
            assert not (evidence / "native.jsonl").exists()
            assert json.loads((evidence / "basis.json").read_text())["native_read_error_type"]
        else:
            assert (evidence / "native.jsonl").read_bytes() == path.read_bytes()
            assert (
                json.loads((evidence / "basis.json").read_text())["current"]["checkpoint"] is None
            )
    assert not Path(temporary).exists()


@pytest.mark.parametrize("closed_mcp_tool_graph", ["callback-drop"], indirect=True)
def test_actual_inbox_finalization_survives_same_frontend_presentation_callback(
    closed_mcp_tool_graph,
):
    from tests.native.cycle_protocol import REPLIES, USERS
    from tests.native.mcp_switch import known_pairs

    native, store, baseline, path, home, calls = closed_mcp_tool_graph
    assert len(calls) == 1 and baseline.events == ()
    assert known_pairs(store.snapshot().events) == [("user", USERS[1]), ("assistant", REPLIES[1])]


def test_actual_mcp_main_keeps_provider_primary_through_pane_and_capture_failure(
    tmp_path, monkeypatch
):
    import json
    from contextlib import contextmanager
    from types import SimpleNamespace

    from tests.native import mcp_switch
    from tests.native.cycle_controller import Cycle

    original = RuntimeError("original provider exit")
    cause = ValueError("original cause")
    original.__cause__ = cause
    out = tmp_path / "out"
    report = {"phases": [], "stage": "completion-wait"}
    disposed = []
    case = SimpleNamespace(report=report, out=out)

    def capture():
        if disposed:
            raise OSError("secondary report observer")
        Cycle.capture_report(case)

    def dispose():
        saved = json.loads((out / "controller.json").read_bytes())
        assert saved["error_type"] == "RuntimeError" and saved["result"] == "failed"
        disposed.append(True)
        raise OSError("secondary pane cleanup")

    case.capture_report = capture
    case.pane = SimpleNamespace(dispose=dispose)
    case.run = lambda: report.update(result="passed")

    @contextmanager
    def provider(server):
        try:
            yield server
        finally:
            server.server_close()
            raise original

    manifest = tmp_path / "manifest.json"
    manifest.write_text("{}")
    monkeypatch.setattr(mcp_switch, "Switch", lambda *args: case)
    monkeypatch.setattr(mcp_switch, "running_provider", provider)
    monkeypatch.setattr(sys, "argv", ["controller", str(tmp_path), str(out), str(manifest)])
    with pytest.raises(RuntimeError) as caught:
        mcp_switch.main()
    assert caught.value is original and caught.value.__cause__ is cause
    assert disposed == [True]
    saved = json.loads((out / "controller.json").read_bytes())
    assert saved["result"] == "failed" and saved["error_type"] == "RuntimeError"
    assert (out / "controller.json").stat().st_mode & 0o777 == 0o600
