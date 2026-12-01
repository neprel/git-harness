"""Control startup/consent/fixture boundaries without invoking Native programs."""

import os
import subprocess
from types import SimpleNamespace

import pytest

from git_harness.harnesses import HARNESSES
from git_harness.harnesses.antigravity import history
from git_harness.harnesses.base import ConfigureResult
from tests.native.cycle_controller import Cycle, claude_consent
from tests.native.cycle_profiles import prepare
from tests.native.cycle_protocol import UNRELATED


def test_profile_fixture_is_private_and_does_not_copy_host_secrets(tmp_path, monkeypatch):
    secret = "FORBIDDEN_HOST_CREDENTIAL"
    monkeypatch.setenv("ANTHROPIC_API_KEY", secret)
    monkeypatch.setenv("OPENAI_API_KEY", secret)
    monkeypatch.setattr(
        subprocess, "Popen", lambda *a, **k: pytest.fail("unexpected Native process")
    )
    for adapter in HARNESSES.values():
        monkeypatch.setattr(adapter, "configure", lambda request: ConfigureResult(()))
    clients = {}
    for name in HARNESSES:
        path = tmp_path / ("never-execute-" + name)
        path.write_text("data only")
        clients[name] = {"executable": str(path)}
    workspace = prepare(
        tmp_path / "private",
        {"clients": clients, "node": {"directory": str(tmp_path / "node")}},
        "http://127.0.0.1:12345",
    )
    assert workspace.work.relative_to(workspace.root).as_posix() == "work/agents/developer/1"
    assert secret not in str(workspace.environment)
    assert workspace.environment["ANTHROPIC_API_KEY"] == "local-dummy"
    assert "OPENAI_API_KEY" not in workspace.environment
    assert os.environ["OPENAI_API_KEY"] == secret
    assert all(
        secret.encode() not in path.read_bytes()
        for path in workspace.root.rglob("*")
        if path.is_file()
    )
    path = (
        workspace.root
        / "home/.gemini/antigravity-cli/conversations/15000000-0000-4000-8000-000000000001.db"
    )
    decoded = history.decode(path.read_bytes(), path.stem)
    assert [event.content.text for event in decoded.events] == [UNRELATED]


def test_claude_consent_requires_the_generated_workspace(tmp_path):
    frame = "Accessing workspace:\n/unrelated\n❯ Yes, I trust this folder"
    with pytest.raises(AssertionError):
        claude_consent(frame, [], tmp_path)
    frame = f"Accessing workspace:\n{tmp_path}\n❯ 2. No\n1. Yes, I trust this folder"
    assert claude_consent(frame, [], tmp_path) == ("trust-select", b"\x1b[A")


def test_mcp_consent_does_not_select_all_future_servers(tmp_path):
    frame = (
        "New MCP server found in this project: git-harness\n"
        "❯ Use this and all future MCP servers in this project"
    )
    assert claude_consent(frame, [], tmp_path) is None
    frame = (
        "New MCP server found in this project: git-harness\n"
        "❯ Continue without using this MCP server"
    )
    assert claude_consent(frame, [], tmp_path) == ("mcp-select", b"\x1b[A\x1b[A")


def test_consumed_but_still_visible_modal_cannot_be_treated_as_editor(tmp_path):
    frame = f"Accessing workspace:\n{tmp_path}\n❯ Yes, I trust this folder"
    written = []
    case = object.__new__(Cycle)
    case.cwd, case.responses = tmp_path, set()
    case.view = SimpleNamespace(
        pump=lambda: None,
        output=b"",
        screen=lambda: frame,
        renderer=SimpleNamespace(capture=lambda: frame),
        write=written.append,
    )
    assert case.frame("claude", ["trust"], {}) == ""
    assert not written


def test_public_run_keeps_nested_launch_cwd_separate_from_registration_parent(
    tmp_path, monkeypatch
):
    from git_harness.defaults import Environment
    from git_harness.history import EventKind, MessageContent, Role
    from git_harness.session import Target, resolve_target
    from tests.native import cycle_controller as controller

    cwd = tmp_path.resolve() / "work/agents/developer/1"
    cwd.mkdir(parents=True)
    (cwd / ".sessions").mkdir()
    case = object.__new__(Cycle)
    case.cwd, case.env = cwd, {"GIT_HARNESS_DIR": ".sessions", "GIT_HARNESS_FILE": "cycle.json"}
    case.target = Target(cwd / ".sessions/cycle.json", cwd)
    events = tuple(
        SimpleNamespace(kind=EventKind.MESSAGE, role=Role(role), content=MessageContent(text))
        for role, text in controller.pairs(0)
    )
    case.store = SimpleNamespace(snapshot=lambda: SimpleNamespace(events=events))
    case.report, case.deadline = {"phases": []}, float("inf")
    case.server = SimpleNamespace(requests=[])
    monkeypatch.setattr(controller, "seed_source", lambda *args: "fixture")
    observed = []

    class BeforeNative(Exception):
        pass

    def launch(argv, environment, launch_directory):
        observed.append((argv, environment, launch_directory))
        raise BeforeNative

    monkeypatch.setattr(controller, "View", launch)
    with pytest.raises(BeforeNative):
        case.run()
    argv, environment, actual_cwd = observed[0]
    option = argv[argv.index("--target") + 1]
    env = Environment.from_environ(environment)
    assert actual_cwd == cwd
    assert resolve_target(option, cwd, env, create=True) == case.target
    assert resolve_target(str(case.target.path), cwd, env, create=True).launch_directory != cwd


def test_cycle_view_writes_only_fixed_inputs_to_the_real_pipe():
    from tests.native.cycle_controller import View
    from tests.native.cycle_protocol import USERS

    read, write = os.pipe()
    view = object.__new__(View)
    view.master, view.status = write, None
    try:
        for value in (
            b"\x1b[?2026;0$y",
            b"2",
            b"/quit",
            b"\x04",
            b"\x1b[200~" + USERS[1].encode() + b"\x1b[201~",
        ):
            view.write(value)
            assert os.read(read, len(value)) == value
        with pytest.raises(ValueError):
            view.write(b"UNAPPROVED_INPUT")
        view.status = 0
        with pytest.raises(ValueError):
            view.write(b"\r")
    finally:
        os.close(read)
        os.close(write)


def test_failed_cycle_cleanup_includes_native_child_in_separate_session(monkeypatch):
    import signal
    import sys
    import time

    import psutil

    from git_harness.processes import ProcessIdentity
    from git_harness.session import process_alive
    from tests.native.cycle_controller import ClaudeView, View

    program = (
        "import subprocess,sys,time;"
        "p=subprocess.Popen([sys.executable,'-c','import time;time.sleep(30)'],"
        "start_new_session=True);"
        "print(p.pid,flush=True);time.sleep(30)"
    )
    parent = subprocess.Popen([sys.executable, "-c", program], stdout=subprocess.PIPE, text=True)
    child = None
    try:
        child_pid = int(parent.stdout.readline())
        child = ProcessIdentity(child_pid, psutil.Process(child_pid).create_time())
        view = object.__new__(View)
        view.pid, view.birth, view.status = (
            parent.pid,
            psutil.Process(parent.pid).create_time(),
            None,
        )

        def close_core(self):
            parent.kill()
            parent.wait(timeout=3)
            return True

        monkeypatch.setattr(ClaudeView, "close", close_core)
        assert view.close() is True
        until = time.monotonic() + 3
        while process_alive(child) is True and time.monotonic() < until:
            time.sleep(0.01)
        assert process_alive(child) is False
    finally:
        if parent.poll() is None:
            parent.kill()
            parent.wait(timeout=3)
        parent.stdout.close()
        if child and process_alive(child) is True:
            os.kill(child.pid, signal.SIGKILL)


def test_cycle_view_accepts_actual_known_gemini_consent_outputs(tmp_path):
    from tests.native.antigravity.oracle import DATA, consent
    from tests.native.cycle_controller import View

    terms = "Terms of Service & Data Use\n"
    frames = [
        terms + "❯ [x] " + DATA + "\nenter Toggle",
        terms + "[x] " + DATA + "\n❯ Previous [ Done ]\nenter Confirm",
        terms + "[x] " + DATA + "\nPrevious ❯ Done\nenter Confirm",
        "Choose your color scheme",
        str(tmp_path) + "\nTrust folder\n❯ Yes",
    ]
    read, write = os.pipe()
    view = object.__new__(View)
    view.master, view.status = write, None
    actions, observed = [], []
    try:
        for frame in frames:
            choice = consent(frame, actions, tmp_path)
            assert choice is not None
            label, raw = choice
            actions.append(label)
            view.write(raw)
            assert os.read(read, len(raw)) == raw
            observed.append((label, raw))
        assert observed == [
            ("terms_focus", b"\x1b[B"),
            ("terms_right", b"\x1b[C"),
            ("terms", b"\r"),
            ("theme", b"\r"),
            ("trust", b"\r"),
        ]
    finally:
        os.close(read)
        os.close(write)
