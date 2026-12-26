"""Real idle/busy API admission and actual view retirement after a real receipt."""

import base64
import contextlib
import errno
import fcntl
import io
import json
import os
import pty
import select
import signal
import socket
import struct
import subprocess
import sys
import termios
import threading
import time
import urllib.request
from pathlib import Path

# Same public partial report as the parent fixture; never a test result.
sys.path.insert(0, os.environ["TASK013_TEST_ROOT"])
from scripts.run_native import write_incomplete_report
from tests.native.opencode.readiness import registration_bytes, wait_initial
from tests.support.native_isolation import FAILURE_REPORT_LIMIT

progress_report = (
    Path(sys.argv[sys.argv.index("--progress-report") + 1])
    if "--progress-report" in sys.argv[2:]
    else None
)


def progress(phase):
    write_incomplete_report(progress_report, "opencode-send", phase)


out = Path(os.environ["TASK013_EVIDENCE"])
client = sys.argv[1]
server = None
pid = None
master = None
status = None
report = {"forced_tui": False, "forced_server": False}
transcript = bytearray()
closed = False
drainer = None
stop_io = threading.Event()


def request(url, body=None):
    auth = base64.b64encode(b"opencode:local-dummy").decode()
    with urllib.request.urlopen(
        urllib.request.Request(
            url,
            data=None if body is None else json.dumps(body).encode(),
            headers={"Authorization": "Basic " + auth, "Content-Type": "application/json"},
        ),
    ) as response:
        return json.load(response)


def cli(args, environment):
    if pid is not None and status is None and closed:
        raise RuntimeError("TUI ended before required Core observation")
    before = len(transcript)
    started = time.monotonic()
    try:
        return subprocess.run(
            [sys.executable, "-I", "-m", "git_harness", *args],
            env=environment,
            input="",
            capture_output=True,
            text=True,
        )
    finally:
        report["cli_io"] = [
            {
                "command": args[0],
                "seconds": time.monotonic() - started,
                "tty_bytes_during_wait": len(transcript) - before,
            }
        ]


def private_opener(path, flags):
    return os.open(path, flags, 0o600)


def write_private():
    """Atomically replace only the existing bounded private observation files."""
    temporary = out / ".controller.json"
    with open(temporary, "w", encoding="utf-8", opener=private_opener) as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2)
    os.replace(temporary, out / "controller.json")
    temporary = out / ".tui.bin"
    with open(temporary, "wb", opener=private_opener) as stream:
        stream.write(transcript[-FAILURE_REPORT_LIMIT * 64 :])
    os.replace(temporary, out / "tui.bin")


def capture_readiness(result, target, captured):
    """Overwrite only the last private observation before any state validation."""

    def bounded(value):
        raw = value.encode("utf-8")
        limit = FAILURE_REPORT_LIMIT // 2
        return raw[:limit].decode("utf-8", errors="replace"), len(raw) > limit

    try:
        stdout, stdout_cut = bounded(result.stdout)
        stderr, stderr_cut = bounded(result.stderr)
        selected = registration_bytes(target)[0]
        descriptor, descriptor_cut = bounded(
            selected.decode("utf-8", errors="replace") if selected is not None else ""
        )
        report["readiness"] = {
            "exit": result.returncode,
            "stdout": stdout,
            "stderr": stderr,
            "stdout_truncated": stdout_cut,
            "stderr_truncated": stderr_cut,
            "registration": descriptor,
            "registration_truncated": descriptor_cut,
            "captured_native": {
                "session_id": captured.session_id,
                "pid": captured.owner.process.pid,
                "created_at": captured.owner.process.created_at,
                "endpoints": dict(captured.endpoints),
            },
        }
        write_private()
    except Exception as error:
        report["readiness_observer_error_type"] = type(error).__name__


def count():
    path = out / "provider-count.json"
    if not path.exists():
        return 0
    for _ in range(3):
        try:
            return json.loads(path.read_text())["requests"]
        except json.JSONDecodeError:
            time.sleep(0.01)
    raise AssertionError("provider counter unstable")


def drain_once(delay=0.02):
    global closed
    if closed:
        return
    if select.select([master], [], [], delay)[0]:
        try:
            chunk = os.read(master, 65536)
        except OSError as error:
            if error.errno != errno.EIO:
                raise
            chunk = b""
        if not chunk:
            closed = True
        transcript.extend(chunk)
        if b"\x1b[6n" in chunk:
            os.write(master, b"\x1b[1;1R")


def drain():
    while not stop_io.is_set():
        if closed:
            stop_io.wait(0.02)
        else:
            drain_once(0.02)


def pump(delay=0.02):
    if drainer is None:
        drain_once(delay)
    else:
        time.sleep(delay)


def cleanup_external_timer(target, original, captured, native):
    """Explicitly close only this fixture resource, preserving the live frontend."""
    from git_harness.history import HistoryStore
    from git_harness.processes import (
        ProcessIdentity,
        _resource_owner,
        _worker_state,
        read_workers,
        stop_captured_workers,
    )
    from git_harness.session import action_endpoints, atomic_json, process_alive, read_registration

    descriptor = registration_bytes(target)
    store = HistoryStore(target)
    pin = store.pin()
    identity = ProcessIdentity(original["pid"], original["created_at"])
    alive = process_alive(identity)
    rows = read_workers(target, "timers")
    assert native.owner is not None
    native_alive = process_alive(native.owner.process)
    facts = {
        "original_record": original,
        "original_proof": captured[1],
        "current": rows[:2],
        "row_count": len(rows),
        "process_alive": alive,
        "native_process_alive": native_alive,
    }
    try:
        if rows:
            facts["current_proof"] = _worker_state(target, captured[0])
    finally:
        with contextlib.suppress(Exception):
            atomic_json(out / "external-timer.private.json", facts)
    assert type(alive) is bool and native_alive is True
    data = read_registration(target)
    assert data["agent_id"] == native.owner.agent_id and data["harness"] == native.harness
    selected = data[native.harness]
    assert selected["session_id"] == native.session_id
    assert action_endpoints(selected) == action_endpoints(native.endpoints)
    assert _resource_owner(captured[1]["owner"]) == native.owner
    assert len(rows) <= 1 and all(
        {k: v for k, v in row.items() if k != "status"}
        == {k: v for k, v in original.items() if k != "status"}
        for row in rows
    ), "captured fixture worker record changed"
    assert rows or alive is False
    if rows:
        assert rows[0]["status"] == ("running" if alive else "stale")
        proof = facts["current_proof"]
        assert proof["state"] in {"running", "closed"}
        assert {k: v for k, v in proof.items() if k != "state"} == {
            k: v for k, v in captured[1].items() if k != "state"
        }
    assert registration_bytes(target) == descriptor and store.pin() == pin
    assert stop_captured_workers(target, [captured], 15) == [original["id"]]
    assert process_alive(identity) is False and read_workers(target, "timers") == []
    assert process_alive(native.owner.process) is True
    assert registration_bytes(target) == descriptor and store.pin() == pin
    report["external_timer_explicit_fixture_cleanup"] = True


def exercise(url, sid, target, environment):
    from git_harness.cli import main
    from git_harness.delivery import DeliveryStatus
    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.base import SendRequest
    from git_harness.harnesses.opencode import send as operation
    from git_harness.harnesses.opencode.api import Client, Endpoint
    from git_harness.harnesses.opencode.witness import current
    from git_harness.history import EventKind, Role
    from git_harness.processes import (
        _record,
        _worker_state,
        read_workers,
    )
    from git_harness.session import current_session, read_registration

    data = read_registration(target)
    readiness = registration_bytes(target)
    captured = current_session(target, HARNESSES, 15, data=data)
    assert captured.owner is not None and captured.owner.process.pid == pid
    assert readiness[1] is None
    caller = {**environment, "OPENCODE_PASSWORD": "unrelated-caller-password"}
    sender = Path.cwd() / "sender/state/record"
    sender.parent.mkdir(parents=True)
    sender.write_text(
        json.dumps(
            {"agent_id": "offline-sender", "harness": "codex", "codex": {"session_id": "offline"}}
        )
    )
    idle_text = "SEND_IDLE 世界\nquotes ' and $(data)\n"
    envelope = json.dumps({"from": str(sender), "message": idle_text}, ensure_ascii=False)
    busy_text = "SEND_BUSY\nUnicode 世界"
    transition_text = "SEND_TRANSITION_EXACTLY_ONCE"
    progress("readiness")
    check = wait_initial(
        target,
        data,
        sid,
        readiness,
        lambda: cli(["check", "--target", str(target.path), "--json"], caller),
        idle=True,
        observe=lambda result: capture_readiness(result, target, captured),
    )
    assert check.returncode == 0 and json.loads(check.stdout)["status"] == "idle", (
        check.stdout,
        check.stderr,
    )
    before = registration_bytes(target)
    progress("message")
    idle = cli(
        ["message", "--target", str(target.path), "--from", str(sender.parent.parent), idle_text],
        caller,
    )
    assert idle.returncode == 0, (idle.stdout, idle.stderr)
    report["idle_cli_admission_exit"] = idle.returncode
    while not (out / "provider-held").exists():
        assert not closed, "TUI ended before provider hold"
        pump()
    assert (out / "provider-held").exists(), "fixed main request not held"
    busy = cli(["check", "--target", str(target.path), "--json"], caller)
    assert busy.returncode == 0 and json.loads(busy.stdout)["status"] == "busy", (
        busy.stdout,
        busy.stderr,
    )
    timer = cli(
        [
            "timer",
            "--target",
            str(target.path),
            "--every",
            "1h",
            "--background",
            "--log-file",
            str(out / "timer.log"),
        ],
        caller,
    )
    assert timer.returncode == 0, (timer.stdout, timer.stderr)
    workers = read_workers(target, "timers")
    assert len(workers) == 1 and workers[0]["status"] == "running", workers
    report["owned_timer_before_retirement"] = workers[0]["id"]
    timer_record = _record(workers[0], "timers")
    timer_handle = (timer_record, _worker_state(target, timer_record))
    before_count = count()
    started = time.monotonic()
    admitted = cli(["message", "--target", str(target.path), busy_text], caller)
    duration = time.monotonic() - started
    assert admitted.returncode == 0, (admitted.stdout, admitted.stderr, duration)
    time.sleep(0.1)
    assert count() == before_count
    report["busy_cli_admission"] = {
        "exit": admitted.returncode,
        "seconds": duration,
        "provider_counts_before_release": [before_count, count()],
    }
    original = operation.native_client
    attempts = []

    def wrapped_client(captured):
        real, backend = original(captured)

        class ClientWithControlledReturn:
            def queue(self, *args):
                result = real.queue(*args)
                attempts.append(result.status.value)
                assert result.status.value == "accepted", "actual native receipt absent"
                report["transition_native_api_attempts"] = len(attempts)
                with contextlib.suppress(Exception):
                    write_private()
                Path(os.environ["TASK013_ROUTE_HOME"]).write_text(
                    "retire the actual native view after its real receipt"
                )
                while True:
                    pump()
                    state = current(captured, 0.25, target=target.path)
                    if state["state"] == "ended" or (
                        state["state"] == "root" and state["session_id"] != captured.session_id
                    ):
                        report["actual_view_revoked_after_real_receipt"] = True
                        return result
                raise AssertionError("actual view did not retire")

        return ClientWithControlledReturn(), backend

    progress("retirement")
    operation.native_client = wrapped_client
    output, error = io.StringIO(), io.StringIO()
    try:
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(error):
            exit_code = main(["message", "--target", str(target.path), transition_text])
    finally:
        operation.native_client = original
    assert exit_code == 0 and attempts == ["accepted"], (
        exit_code,
        output.getvalue(),
        error.getvalue(),
        attempts,
    )
    assert output.getvalue() == "Message sent.\n" and not error.getvalue()
    assert report.get("actual_view_revoked_after_real_receipt")
    assert count() == before_count
    report["transition_cli_exit"] = exit_code
    report["transition_native_api_attempts"] = len(attempts)

    def forbidden_client(native):
        raise AssertionError("retired route reached native queue client")

    operation.native_client = forbidden_client
    try:
        refused = operation.send(
            SendRequest(
                captured,
                "RETIRED_ROUTE_MUST_NOT_SUBMIT",
                15,
                expected_owner=captured.owner,
                registration_path=target.path,
            )
        )
    finally:
        operation.native_client = original
    assert refused.status is DeliveryStatus.UNCERTAIN
    report["retired_route_refused_without_queue"] = True
    with contextlib.suppress(Exception):
        write_private()
    cleanup_external_timer(target, workers[0], timer_handle, captured)
    Path(os.environ["TASK013_RELEASE"]).write_text("release fixed local response")
    progress("reply")
    api = Client(Endpoint(url, password="local-dummy"), server.pid)
    while True:
        assert not closed, "TUI ended before reply completion"
        pump()
        if not api.busy(sid, Path.cwd(), 3):
            break
    exported = api.export(sid, Path.cwd(), 5)
    texts = [
        event.content.text
        for event in exported.events
        if event.kind == EventKind.MESSAGE and event.role == Role.USER
    ]
    assert texts == [envelope, busy_text, transition_text], texts
    report["official_export_exact_user_texts"] = texts
    report["three_inputs_exactly_once"] = True
    report["provider_requests_after_release"] = count()
    assert before == registration_bytes(target)
    assert not (target.path.parent / "history").exists()
    report["registration_proof_unchanged"] = True


progress("configure")
try:
    import git_harness
    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.base import Capability
    from git_harness.session import Target

    assert Path(git_harness.__file__).resolve() == Path(os.environ["TASK013_PACKAGE"]).resolve()
    assert Capability.SEND in HARNESSES["opencode"].capabilities.supported
    env = {
        **os.environ,
        "OPENCODE_PASSWORD": "local-dummy",
        "GIT_HARNESS_DIR": "state",
        "GIT_HARNESS_FILE": "record",
    }
    configured = cli(["config", "--harness", "opencode"], env)
    assert configured.returncode == 0, (configured.stdout, configured.stderr)
    fixture = Path.cwd() / ".opencode/plugins/send-transition-fixture/tui.ts"
    fixture.parent.mkdir(parents=True)
    fixture.write_bytes(Path(__file__).with_name("send_transition.ts").read_bytes())
    with socket.socket() as reserve:
        reserve.bind(("127.0.0.1", 0))
        port = reserve.getsockname()[1]
    url = f"http://127.0.0.1:{port}"
    report["backend_url"] = url
    progress("startup")
    server = subprocess.Popen(
        [client, "serve", "--stdio", "--hostname", "127.0.0.1", "--port", str(port)],
        env=env,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    )
    assert select.select([server.stdout], [], [])[0]
    assert json.loads(server.stdout.readline())["url"] == url
    sid = request(
        url + "/api/session", {"title": "public-send", "location": {"directory": str(Path.cwd())}}
    )["data"]["id"]
    target = Target(Path.cwd() / "state/record", Path.cwd())
    pid, master = pty.fork()
    if pid == 0:
        os.execve(client, [client, "--server", url, "--session", sid], env)
    report["tui_pid"] = pid
    report["backend_pid"] = server.pid
    report["session_id"] = sid
    fcntl.ioctl(master, termios.TIOCSWINSZ, struct.pack("HHHH", 40, 120, 0, 0))
    drainer = threading.Thread(target=drain)
    drainer.start()
    exercised = False
    exit_typed = None
    entered = False
    while True:
        pump()
        if not exercised and target.path.is_file():
            exercise(url, sid, target, env)
            exercised = True
            exit_typed = len(transcript)
            os.write(master, b"/exit")
        if exit_typed is not None and b"/exit" in transcript[exit_typed:] and not entered:
            os.write(master, b"\r")
            entered = True
        waited, value = os.waitpid(pid, os.WNOHANG)
        if waited:
            status = value
            break
    assert status is not None and exercised and entered, "normal TUI exit missing"
    report["tui_exit"] = os.waitstatus_to_exitcode(status)
    assert report["tui_exit"] == 0
    report["backend_alive_after_view"] = server.poll() is None
    assert report["backend_alive_after_view"]
    report["result"] = "passed"
except Exception as exc:
    import traceback

    report["result"] = "failed"
    report["error"] = repr(exc)
    report["traceback"] = traceback.format_exc()
finally:
    with contextlib.suppress(Exception):
        write_private()
    progress("cleanup")
    Path(os.environ["TASK013_RELEASE"]).write_text(
        "always release own fixed response during cleanup"
    )
    if pid and status is None:
        report["forced_tui"] = True
        with contextlib.suppress(ProcessLookupError):
            os.kill(pid, signal.SIGKILL)
        with contextlib.suppress(ChildProcessError):
            os.waitpid(pid, 0)
    progress("cleanup-io")
    stop_io.set()
    if drainer:
        drainer.join()
    if master is not None:
        os.close(master)
    if server:
        progress("cleanup-server")
        server.stdin.close()
        try:
            report["server_exit"] = server.wait(
                timeout=None if report.get("result") == "passed" else 8
            )
        except subprocess.TimeoutExpired:
            report["forced_server"] = True
            server.terminate()
            try:
                server.wait(timeout=2)
            except subprocess.TimeoutExpired:
                server.kill()
                server.wait()
        server.stdout.close()
    write_private()
progress("controller-return")
print(json.dumps(report, indent=2))
raise SystemExit(
    0
    if report["result"] == "passed" and not report["forced_tui"] and not report["forced_server"]
    else 1
)
