"""Only positive MESSAGE gets case remainder/root file capture; no Native."""

import os
import subprocess
import sys
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from git_harness.harnesses.claude import read_context
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner
from tests.native.claude import controller, import_controller
from tests.unit.test_claude_inbox import recipient as recipient_fixture
from tests.unit.test_claude_managed import owned as owned_fixture

owned = owned_fixture
recipient = recipient_fixture


@pytest.mark.parametrize("kind", [controller.Scenario, import_controller.ImportedScenario])
@pytest.mark.parametrize(
    "command,expected,limit,spooled",
    [
        ("message", 0, 75, True),
        ("message", 3, 20, True),
        ("message", None, 8, True),
        ("check", 0, 20, False),
        ("sync", 0, 20, False),
    ],
)
def test_actual_inherited_cli_bound_arguments_stdio_and_single_clock(
    monkeypatch, tmp_path, kind, command, expected, limit, spooled
):
    case = kind.__new__(kind)
    case.started, case.deadline = 0, 80
    case.output, case.target = tmp_path, SimpleNamespace(path=tmp_path / "target")
    case.state = {"cli": []}
    clock = Mock(return_value=5)
    monkeypatch.setattr(controller.time, "monotonic", clock)
    stdout, stderr = "世界\r\nnext\r".encode(), b"PRIVATE_ERROR\r\n"

    def run(argv, **kwargs):
        assert argv == [
            sys.executable,
            "-I",
            "-B",
            "-m",
            "git_harness",
            command,
            "PRIVATE_PAYLOAD",
            "--target",
            str(case.target.path),
            "--timeout",
            "5s" if expected is None else "15s",
        ]
        assert "timeout" not in kwargs and kwargs["text"] is True and kwargs["input"] == ""
        if spooled:
            assert set(kwargs) == {"stdout", "stderr", "text", "input"}
            os.write(kwargs["stdout"].fileno(), stdout)
            os.write(kwargs["stderr"].fileno(), stderr)
            return subprocess.CompletedProcess(argv, expected or 0)
        assert set(kwargs) == {"capture_output", "text", "input"}
        assert kwargs["capture_output"] is True
        return subprocess.CompletedProcess(argv, expected or 0, "original", "original error")

    monkeypatch.setattr(controller.subprocess, "run", run)
    result = case.cli(command, "PRIVATE_PAYLOAD", expected=expected)
    assert result.stdout == ("世界\nnext\n" if spooled else "original")
    assert result.stderr == ("PRIVATE_ERROR\n" if spooled else "original error")
    assert case.state["cli"][0]["argv"] == (command, "PRIVATE_PAYLOAD")
    clock.assert_not_called()


@pytest.mark.parametrize("read_fails", [False, True])
def test_original_timeout_identity_cause_and_byte_partial_output_survive_optional_capture_failure(
    monkeypatch, tmp_path, read_fails
):
    original = subprocess.TimeoutExpired(["PRIVATE"], 3, output=b"old", stderr=b"old error")
    cause = ValueError("PRIVATE_CAUSE")
    original.__cause__ = cause

    def run(argv, **kwargs):
        os.write(kwargs["stdout"].fileno(), b"PARTIAL\r\n")
        os.write(kwargs["stderr"].fileno(), b"ERROR\r\n")
        raise original

    monkeypatch.setattr(controller.subprocess, "run", run)
    if read_fails:
        monkeypatch.setattr(controller.os, "pread", Mock(side_effect=OSError("capture failed")))
    with pytest.raises(subprocess.TimeoutExpired) as caught:
        controller._message_command(["PRIVATE"], tmp_path)
    assert caught.value is original and original.__cause__ is cause
    assert original.output == (b"old" if read_fails else b"PARTIAL\r\n")
    assert original.stderr == (b"old error" if read_fails else b"ERROR\r\n")


def test_completed_root_does_not_wait_for_descendant_pipe_eof_or_kill_descendant(tmp_path):
    import psutil

    pidfile = tmp_path / "ordinary-child"
    code = """import subprocess,sys
from pathlib import Path
p=subprocess.Popen([sys.executable,"-I","-B","-c","import threading;threading.Event().wait()"])
Path(sys.argv[1]).write_text(str(p.pid))
sys.stdout.write("ROOT\\r\\n");sys.stdout.flush()
sys.stderr.write("ERROR\\r\\n");sys.stderr.flush()
"""
    try:
        result = controller._message_command(
            [sys.executable, "-I", "-B", "-c", code, str(pidfile)], tmp_path
        )
        child = psutil.Process(int(pidfile.read_text()))
        assert result.returncode == 0 and result.stdout == "ROOT\n" and result.stderr == "ERROR\n"
        assert child.is_running()
    finally:
        if pidfile.exists():
            child = psutil.Process(int(pidfile.read_text()))
            child.terminate()
            child.wait()


def test_incomplete_success_snapshot_cannot_be_accepted(monkeypatch, tmp_path):
    def run(argv, **kwargs):
        os.write(kwargs["stdout"].fileno(), b"complete")
        return subprocess.CompletedProcess(argv, 0)

    monkeypatch.setattr(controller.subprocess, "run", run)
    monkeypatch.setattr(controller.os, "pread", lambda *args: b"")
    with pytest.raises(OSError, match="snapshot is incomplete"):
        controller._message_command(["fixture"], tmp_path)


@pytest.mark.parametrize("ends", [False, True])
def test_native_command_waits_for_input_echo_and_never_enters_after_terminal_end(monkeypatch, ends):
    case = controller.Scenario.__new__(controller.Scenario)
    case.remaining = lambda maximum: maximum
    writes = []
    frames = iter(
        [
            {"text": "partial /ex", "fields": ["1", "0"]},
            {"text": "❯\u00a0/exit", "fields": ["1", "1" if ends else "0"]},
        ]
    )
    case.keys = lambda *args: writes.append(args)
    case.wait_empty = lambda: None
    case.screen = lambda: next(frames)
    monkeypatch.setattr(controller.time, "sleep", lambda _: None)
    if ends:
        with pytest.raises(RuntimeError, match="ended before"):
            case.native_command("/exit")
    else:
        case.native_command("/exit")
    assert writes == [("type-native-command", "-l", "/exit")] + (
        [] if ends else [("submit-native-command", "Enter")]
    )


@pytest.fixture
def positive_message(tmp_path, monkeypatch):
    owner = RuntimeOwner("original-agent", ProcessIdentity(101, 1))
    native = NativeSession(
        "claude",
        "10000000-0000-4000-8000-000000000001",
        tmp_path,
        {"socket": "/tmp/owned-inbox.sock"},
        owner=owner,
    )
    native = replace(native, history_context=read_context.encode(native, tmp_path))
    identity = {
        "descriptor": {
            "agent_id": owner.agent_id,
            "harness": "claude",
            "claude": {"session_id": native.session_id, **native.endpoints},
        },
        "native": native,
        "alive": True,
    }
    case = controller.Scenario.__new__(controller.Scenario)
    case.target = SimpleNamespace(path=tmp_path / "target", launch_directory=tmp_path)
    case.state, case.home, case.output = {"cli": []}, tmp_path, tmp_path
    case.view = Mock(return_value=(native, SimpleNamespace(available=True, status="idle")))

    def wait(predicate):
        for _ in range(5):
            if predicate({}):
                return
        raise RuntimeError("controlled observation ended")

    case.wait_screen = wait
    case.cli = Mock(return_value=subprocess.CompletedProcess([], 0, "Message sent.\n", ""))
    monkeypatch.setattr(controller, "read_registration", lambda _: identity["descriptor"].copy())
    monkeypatch.setattr(controller, "current_session", lambda *args, **kwargs: identity["native"])
    monkeypatch.setattr(controller, "process_alive", lambda *_: identity["alive"])
    return SimpleNamespace(case=case, native=native, identity=identity)


def test_native_submission_once_without_claiming_receiving_or_model_completion(positive_message):
    f = positive_message
    result = f.case.message_when_ready(f.native, "PAYLOAD")
    assert result.returncode == 0
    f.case.cli.assert_called_once_with("message", "PAYLOAD", expected=0)


@pytest.mark.parametrize("when", ["before", "during"])
def test_owning_callback_refresh_keeps_actual_inbox_recipient(recipient, monkeypatch, when):
    import json
    import threading

    from git_harness.harnesses.claude.adapter import Adapter
    from git_harness.session import current_session, read_registration, register

    selected, listener = recipient.native, recipient.server
    adapter = Adapter()
    target, home = recipient.owned.target, recipient.owned.env["CLAUDE_CONFIG_DIR"]
    stopped = threading.Event()

    def accept():
        while not stopped.is_set():
            try:
                peer, _ = listener.accept()
            except TimeoutError:
                continue
            with peer:
                assert peer.recv(1) == b""  # Discovery never submits an Inbox frame.

    worker = threading.Thread(target=accept)
    worker.start()
    try:
        register(
            target,
            replace(
                selected,
                endpoints={
                    **selected.endpoints,
                    "tmux_socket": str(recipient.path),
                    "tmux_pane_id": "%0",
                },
            ),
            adapter,
            1,
        )
        before = read_registration(target)
        captured = current_session(target, {"claude": adapter}, 1, data=before)
        case = controller.Scenario.__new__(controller.Scenario)
        case.target, case.home, case.output, case.state = (
            target,
            Path(home),
            target.launch_directory,
            {},
        )
        case.cli = Mock(return_value=subprocess.CompletedProcess([], 0, "Message sent.\n", ""))
        refreshed = False

        def publish_callback():
            nonlocal refreshed
            from git_harness.harnesses.claude import history
            from tests.unit.test_claude_inbox_history import inbox, raw

            directory = (
                Path(home) / "projects" / history.project_directory_name(target.launch_directory)
            )
            directory.mkdir(parents=True, exist_ok=True)
            path = directory / (selected.session_id + ".jsonl")
            records = inbox(target.launch_directory)
            for record in records:
                record["sessionId"] = selected.session_id
            contents = raw(records)
            path.write_bytes(contents)
            decoded = history.decode(contents, selected.session_id, target.launch_directory)
            assert [event.role.value for event in decoded.events] == ["user", "assistant"]
            register(target, replace(selected, history_path=path), adapter, 1, select=False)
            refreshed = True

        discover = adapter.discover

        def discover_with_callback(request):
            observed = discover(request)
            if when == "during" and not refreshed:
                publish_callback()
            return observed

        adapter.discover = discover_with_callback

        pending = []

        def wait(predicate):
            if when == "before" and not refreshed:
                publish_callback()
            for _ in range(3):
                if predicate({}):
                    return
                pending.append(True)
                case.cli.assert_not_called()
            raise AssertionError("no fresh positive observation")

        def current(*args, **kwargs):
            data = kwargs.get("data", read_registration(target))
            return current_session(target, {"claude": adapter}, 1, data=data)

        case.wait_screen = wait
        case.view = lambda **kwargs: (current(), SimpleNamespace(available=True, status="idle"))
        monkeypatch.setattr(controller, "current_session", current)
        result = case.message_when_ready(captured, "PAYLOAD")
        actual = current_session(target, {"claude": adapter}, 1)
        assert pending == ([True] if when == "during" else [])
        assert captured != actual and before != read_registration(target)
        assert actual.owner == captured.owner and actual.endpoints == selected.endpoints
        assert result.returncode == 0
        case.cli.assert_called_once_with("message", "PAYLOAD", expected=0)
        report_path = case.output / "owned-controller.json"
        assert report_path.stat().st_mode & 0o777 == 0o600
        private = json.loads(report_path.read_bytes())
        assert private["recipient_comparison"]["observed"]["pid"] == actual.owner.process.pid
        from tests.support.native_isolation import record_failure

        public = record_failure(case.output, "claude-ordinary", {"controller": private})
        assert "recipient_comparison" not in json.dumps(public)
        assert str(home) not in json.dumps(public) and str(recipient.path) not in json.dumps(public)
    finally:
        stopped.set()
        worker.join(timeout=3)
        assert not worker.is_alive()


def test_waits_for_current_native_idle_not_terminal_readiness(positive_message):
    f = positive_message
    f.case.view.side_effect = [
        (f.native, SimpleNamespace(available=a, status=s))
        for a, s in [(None, "unknown"), (True, "busy"), (True, "idle")]
    ]
    assert f.case.message_when_ready(f.native, "PAYLOAD").returncode == 0
    assert f.case.view.call_count == 3
    f.case.cli.assert_called_once()


@pytest.mark.parametrize("change", ["missing_url", "offline", "unknown", "busy"])
def test_unavailable_native_never_attempts_notification(positive_message, change):
    f = positive_message
    if change == "missing_url":
        f.native = replace(f.native, endpoints={})
        f.identity["native"] = f.native
    f.case.view.return_value = (
        f.native,
        SimpleNamespace(
            available=True if change in {"busy", "missing_url"} else None,
            status="busy" if change == "busy" else "idle",
        ),
    )
    with pytest.raises(RuntimeError, match="controlled observation"):
        f.case.message_when_ready(f.native, "PAYLOAD")
    f.case.cli.assert_not_called()


@pytest.mark.parametrize(
    "field", ["descriptor", "owner", "sid", "pid", "runtime_context", "endpoint"]
)
@pytest.mark.parametrize("when", ["before", "after"])
def test_changed_runtime_never_adopted_or_retried(positive_message, field, when):
    f = positive_message

    def change():
        if field == "descriptor":
            f.identity["descriptor"]["changed"] = True
        elif field == "owner":
            f.identity["native"] = replace(
                f.native, owner=replace(f.native.owner, agent_id="successor")
            )
        elif field == "sid":
            f.identity["native"] = replace(f.native, session_id="successor")
        elif field == "pid":
            f.identity["native"] = replace(
                f.native, owner=replace(f.native.owner, process=ProcessIdentity(102, 2))
            )
        elif field == "runtime_context":
            f.identity["native"] = replace(f.native, runtime_context="other")
        else:
            f.identity["native"] = replace(f.native, endpoints={"socket": "/tmp/other-inbox.sock"})

    if when == "before":
        f.case.wait_screen = lambda predicate: (change(), predicate({}))
    else:

        def cli(*args, **kwargs):
            change()
            return subprocess.CompletedProcess([], 0, "Message sent.\n", "")

        f.case.cli.side_effect = cli
    with pytest.raises(AssertionError):
        f.case.message_when_ready(f.native, "PAYLOAD")
    assert f.case.cli.call_count == (when == "after")


def test_notification_error_is_never_retried(positive_message):
    f = positive_message
    error = RuntimeError("actual native CLI failure")
    f.case.cli.side_effect = error
    with pytest.raises(RuntimeError) as caught:
        f.case.message_when_ready(f.native, "PAYLOAD")
    assert caught.value is error
    f.case.cli.assert_called_once()


@pytest.mark.parametrize("change", ["home", "cwd", "unknown-action", "malformed-context"])
def test_data_refresh_never_changes_profile_or_action_target(positive_message, change):
    from git_harness.history import HistoryConflict

    f = positive_message

    def alter(predicate):
        if change == "home":
            f.identity["native"] = replace(
                f.native, history_context=read_context.encode(f.native, f.case.home / "foreign")
            )
        elif change == "cwd":
            f.identity["native"] = replace(f.native, launch_directory=f.case.home / "foreign")
        elif change == "unknown-action":
            f.identity["descriptor"]["claude"]["unknown_action"] = "foreign"
        else:
            f.identity["native"] = replace(f.native, history_context="not an origin")
        predicate({})

    f.case.wait_screen = alter
    with pytest.raises((AssertionError, HistoryConflict)):
        f.case.message_when_ready(f.native, "PAYLOAD")
    f.case.cli.assert_not_called()


@pytest.mark.parametrize("foreign", [False, True])
def test_comparison_export_error_cannot_replace_recipient_outcome(
    positive_message, monkeypatch, foreign
):
    f = positive_message
    monkeypatch.setattr(controller, "atomic_json", Mock(side_effect=OSError("private observer")))
    if foreign:
        f.identity["native"] = replace(f.native, endpoints={"socket": "/tmp/foreign.sock"})
        with pytest.raises(AssertionError):
            f.case.message_when_ready(f.native, "PAYLOAD")
        f.case.cli.assert_not_called()
    else:
        assert f.case.message_when_ready(f.native, "PAYLOAD").returncode == 0
        f.case.cli.assert_called_once()


@pytest.mark.parametrize("stdout,stderr", [("Message sent.\n", ""), ("", "unexpected detail")])
def test_wrong_native_result_text_is_not_success(positive_message, stdout, stderr):
    f = positive_message
    f.case.cli.return_value = subprocess.CompletedProcess([], 5, stdout, stderr)
    with pytest.raises(AssertionError):
        f.case.message_when_ready(f.native, "PAYLOAD")
    f.case.cli.assert_called_once()


@pytest.mark.parametrize("change", [None, "sid", "socket", "source", "import", "config", "helper"])
def test_actual_startup_pending_then_one_fresh_observation_before_probe_and_send(
    recipient, monkeypatch, change, probe_change=None
):
    import json
    import threading

    import psutil

    from git_harness import session
    from git_harness.harnesses.claude import history
    from git_harness.harnesses.claude.adapter import Adapter
    from tests.unit.test_claude_inbox_history import inbox, raw

    target, selected = recipient.owned.target, recipient.native
    adapter = Adapter()
    session.register(target, selected, adapter, 1)
    recipient.owned.data = session.read_registration(target)
    home = Path(recipient.owned.env["CLAUDE_CONFIG_DIR"])
    directory = home / "projects" / history.project_directory_name(target.launch_directory)
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / (selected.session_id + ".jsonl")
    rows = inbox(target.launch_directory)
    for row in rows:
        row["sessionId"] = selected.session_id
    contents = raw(rows)
    path.write_bytes(contents)
    assert len(history.decode(contents, selected.session_id, target.launch_directory).events) == 2
    identity = ProcessIdentity(os.getpid(), psutil.Process().create_time())
    stopped, calls, probes = threading.Event(), [], []

    def accept():
        while not stopped.is_set():
            try:
                peer, _ = recipient.server.accept()
            except TimeoutError:
                continue
            with peer:
                assert peer.recv(1) == b""

    worker = threading.Thread(target=accept)
    worker.start()
    try:
        discover = adapter.discover

        def callback(request):
            result = discover(request)
            calls.append(request)
            if len(calls) == 1:
                session.register(
                    target, replace(selected, history_path=path), adapter, 1, select=False
                )
                recipient.owned.data = session.read_registration(target)
            return result

        adapter.discover = callback
        monkeypatch.setitem(controller.HARNESSES, "claude", adapter)
        current = session.current_session

        def observe(*args, **kwargs):
            native = current(*args, **kwargs)
            if len(calls) == 2 and change not in {None, "helper"}:
                changed = session.read_registration(target)
                if change == "sid":
                    changed["claude"]["session_id"] = "30000000-0000-4000-8000-000000000000"
                elif change == "socket":
                    changed["claude"]["socket"] = "/foreign/inbox.sock"
                elif change == "source":
                    changed["claude"]["history_context"] = "foreign source"
                elif change == "import":
                    from git_harness.history_origins import native_location

                    changed["claude"]["history_import"] = json.dumps(
                        {
                            "imports": {
                                selected.session_id: {
                                    "canonical": ["foreign-canonical"],
                                    "native": {"foreign-native": "0" * 64},
                                    "location": native_location(
                                        replace(selected, history_path=path)
                                    ),
                                }
                            },
                            "unresolved": None,
                        }
                    )
                else:
                    changed["foreign_configuration"] = {"session_id": "other", "setting": "changed"}
                session.atomic_json(target.path, changed)
            return native

        monkeypatch.setattr(controller, "current_session", observe)
        case = controller.Scenario.__new__(controller.Scenario)
        case.target, case.home, case.adapter = target, home, adapter
        case.output = target.launch_directory / "startup-observation"
        case.output.mkdir()
        case.state = {"views": []}
        case.phase, case.previous = "fresh", None
        case.started = controller.time.monotonic()
        case.pane, case.known, case.socket = (
            identity.pid,
            {identity.pid: identity.created_at},
            str(recipient.path),
        )
        case.remaining = lambda _: None
        frames = iter([{"text": "live TUI", "fields": ["1", "0", "", "2", "9", "120", "40"]}] * 3)
        case.screen = lambda: next(frames)
        case.owned_pane = lambda *args: ("%0", case.socket)
        # Full helper argv qualification is independent; this controlled seam
        # binds the real peer's current process for the startup flow itself.
        monkeypatch.setattr(
            controller,
            "captured_launch",
            lambda *args: (
                None
                if change == "helper" and len(calls) >= 2
                else ProcessIdentity(identity.pid, identity.created_at + 1)
                if probe_change == "aba" and probes
                else identity
            ),
        )
        monkeypatch.setattr(controller.time, "sleep", lambda _: None)
        probe = adapter.probe

        callback_changes = []

        def observe_probe(request):
            probes.append(request)
            watched = (target.path, target.runtime_directory / "owners.json")

            def stable_snapshot():
                return tuple(
                    (item.read_bytes(), item.stat().st_mtime_ns) if item.exists() else None
                    for item in watched
                )

            readonly_before = stable_snapshot()
            state = probe(request)
            # This unit controls all writers: the separate callback is below.
            assert stable_snapshot() == readonly_before
            if probe_change is not None and not callback_changes:
                before_probe_callback = target.path.read_bytes()
                # A separate same-child callback runs inside the observation
                # interval, after the actual owning readonly probe returned.
                session.register(
                    target,
                    replace(
                        selected,
                        history_path=path,
                        endpoints={
                            **selected.endpoints,
                            **(
                                {"tmux_socket": str(recipient.path), "tmux_pane_id": "%0"}
                                if probe_change == "presentation"
                                else {}
                            ),
                        },
                    ),
                    adapter,
                    1,
                    select=False,
                )
                changed = session.read_registration(target)
                if probe_change == "sid":
                    changed["claude"]["session_id"] = "30000000-0000-4000-8000-000000000000"
                elif probe_change == "socket":
                    changed["claude"]["socket"] = str(path.with_name("foreign.sock"))
                elif probe_change == "history":
                    changed["claude"]["history_context"] = read_context.encode(
                        selected, home, client_version="2.1.358"
                    )
                elif probe_change == "config":
                    changed["foreign_configuration"] = {"session_id": "other", "setting": "changed"}
                if probe_change != "presentation":
                    session.atomic_json(target.path, changed)
                recipient.owned.data = session.read_registration(target)
                callback_changes.append(
                    (before_probe_callback, target.path.read_bytes(), request.session)
                )
            return state

        adapter.probe = observe_probe

        def observe_existing_probe(callback, diagnostic, package_root):
            diagnostic.update(events=[], errors=[])
            return callback()

        # The separate profiler's module-path oracle is outside this controlled
        # discovery flow; the actual owning Inbox probe still runs unchanged.
        monkeypatch.setattr(controller._probe_observer, "observe", observe_existing_probe)
        case.cli = Mock(return_value=subprocess.CompletedProcess([], 0, "Message sent.\n", ""))
        if probe_change in {"presentation", "history"}:
            native = case.wait_empty(startup=True)
            case.message_when_ready(native, "ONE_CONTROLLED_SUBMISSION")
            assert len(callback_changes) == 1
            assert callback_changes[0][0] != callback_changes[0][1]
            actual = session.current_session(target, {"claude": adapter}, 1)
            assert session.same_native_recipient(callback_changes[0][2], actual)
            case.cli.assert_called_once_with("message", "ONE_CONTROLLED_SUBMISSION", expected=0)
        elif probe_change is not None:
            with pytest.raises(AssertionError):
                case.wait_empty(startup=True)
            assert len(probes) == len(callback_changes) == 1
            case.cli.assert_not_called()
        elif change is not None:
            with pytest.raises(AssertionError):
                case.wait_empty(startup=True)
            assert len(calls) == 2
            assert len(probes) == int(change == "helper")
            case.cli.assert_not_called()
        else:
            native = case.wait_empty(startup=True)
            assert len(calls) == 2 and len(probes) == 1
            assert native.owner.process == identity
            assert session.read_registration(target)["claude"]["history_path"] == str(path)
            case.message_when_ready(native, "ONE_CONTROLLED_SUBMISSION")
            case.cli.assert_called_once_with("message", "ONE_CONTROLLED_SUBMISSION", expected=0)
        assert path.read_bytes() == contents
    finally:
        stopped.set()
        worker.join(timeout=3)
        assert not worker.is_alive()


@pytest.mark.parametrize(
    "outcome", ["fresh", "no-positive", "foreign", "aba", "source", "config", "other-error"]
)
def test_pending_current_get_requires_new_positive_original_recipient(
    positive_message, monkeypatch, outcome
):
    from git_harness.errors import GitHarnessError

    f = positive_message
    calls = []
    conflict = GitHarnessError("owner_changed", "controlled readonly conflict")
    other = GitHarnessError("controlled", "other failure")

    def current(*args, **kwargs):
        calls.append(True)
        if len(calls) == 1 or outcome == "no-positive":
            raise conflict
        if outcome == "other-error":
            raise other
        if outcome == "foreign":
            return replace(f.native, session_id="foreign")
        if outcome == "aba":
            return replace(
                f.native,
                owner=replace(
                    f.native.owner, process=ProcessIdentity(f.native.owner.process.pid, 2)
                ),
            )
        if outcome in {"source", "config"}:
            f.identity["descriptor"][outcome] = "foreign"
        return f.native

    monkeypatch.setattr(controller, "current_session", current)
    if outcome == "fresh":
        assert f.case.message_when_ready(f.native, "PAYLOAD").returncode == 0
        f.case.cli.assert_called_once()
        assert len(calls) == 4  # pending GET, fresh pre/probe/post pair, post-SEND GET
    else:
        with pytest.raises((AssertionError, RuntimeError, GitHarnessError)) as caught:
            f.case.message_when_ready(f.native, "PAYLOAD")
        f.case.cli.assert_not_called()
        if outcome == "other-error":
            assert caught.value is other


@pytest.mark.parametrize("site", ["send", "post-send"])
def test_owner_changed_during_actuation_is_never_pending_or_resent(
    positive_message, monkeypatch, site
):
    from git_harness.errors import GitHarnessError

    f = positive_message
    error = GitHarnessError("owner_changed", "controlled actuation conflict")
    if site == "send":
        f.case.cli.side_effect = error
    else:

        def sent(*args, **kwargs):
            monkeypatch.setattr(controller, "current_session", Mock(side_effect=error))
            return subprocess.CompletedProcess([], 0, "Message sent.\n", "")

        f.case.cli.side_effect = sent
    with pytest.raises(GitHarnessError) as caught:
        f.case.message_when_ready(f.native, "PAYLOAD")
    assert caught.value is error
    f.case.cli.assert_called_once()


@pytest.mark.parametrize("change", ["presentation", "history", "sid", "socket", "config", "aba"])
def test_separate_callback_during_owning_probe_rechecks_action_selection(
    recipient, monkeypatch, change
):
    test_actual_startup_pending_then_one_fresh_observation_before_probe_and_send(
        recipient, monkeypatch, None, probe_change=change
    )
