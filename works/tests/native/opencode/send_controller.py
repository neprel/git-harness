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
import uuid
from decimal import Decimal
from pathlib import Path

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
        timeout=5,
    ) as response:
        return json.load(response)


def cli(args, environment, *, timeout=10):
    before = len(transcript)
    started = time.monotonic()
    try:
        return subprocess.run(
            [sys.executable, "-I", "-m", "git_harness", *args],
            env=environment,
            input="",
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    finally:
        report.setdefault("cli_io", []).append(
            {
                "command": args[0],
                "seconds": time.monotonic() - started,
                "tty_bytes_during_wait": len(transcript) - before,
            }
        )


def wait_initial_idle(target, caller, until, data, sid, original):
    paths = target.path, target.runtime_directory / "owners.json"
    assert json.loads(original[0]) == data
    assert data["harness"] == "opencode" and data["opencode"]["session_id"] == sid
    while True:
        left = until - time.monotonic()
        if left <= 0:
            raise TimeoutError("initial idle readiness exceeded existing controller end")
        assert tuple(path.read_bytes() for path in paths) == original
        limit = min(10, left)
        check = cli(
            [
                "check",
                "--target",
                str(target.path),
                "--json",
                "--timeout",
                format(Decimal(str(limit)), "f") + "s",
            ],
            caller,
            timeout=limit,
        )
        if time.monotonic() >= until:
            raise TimeoutError("initial idle readiness exceeded existing controller end")
        assert tuple(path.read_bytes() for path in paths) == original
        payload = json.loads(check.stdout)
        assert isinstance(payload, dict)
        assert payload["target"] == str(target.path)
        assert payload["agent_id"] == data["agent_id"] and payload["harness"] == "opencode"
        assert payload["session_id"] == sid
        assert payload["available"] is None or type(payload["available"]) is bool
        state = check.returncode, payload["available"], payload["status"]
        assert state in {
            (5, None, "unknown"),
            (3, False, "offline"),
            (0, True, "busy"),
            (0, True, "idle"),
        }
        if state == (0, True, "idle"):
            return check
        left = until - time.monotonic()
        if left <= 0:
            raise TimeoutError("initial idle readiness exceeded existing controller end")
        time.sleep(min(0.05, left))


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


def exercise(url, sid, target, environment, until):
    from git_harness.activation import ActivationState, EnrollmentRequest, binding
    from git_harness.cli import main
    from git_harness.harnesses.opencode import send as operation
    from git_harness.harnesses.opencode.api import Client, Endpoint
    from git_harness.harnesses.opencode.witness import verify
    from git_harness.history import EventKind, Role
    from git_harness.processes import read_workers
    from git_harness.session import read_registration

    data = read_registration(target)
    readiness = target.path.read_bytes(), (target.runtime_directory / "owners.json").read_bytes()
    binding(target, data)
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
    check = wait_initial_idle(target, caller, until, data, sid, readiness)
    assert check.returncode == 0 and json.loads(check.stdout)["status"] == "idle", (
        check.stdout,
        check.stderr,
    )
    before = target.path.read_bytes(), (target.runtime_directory / "owners.json").read_bytes()
    idle = cli(
        ["message", "--target", str(target.path), "--from", str(sender.parent.parent), idle_text],
        caller,
    )
    assert idle.returncode == 0, (idle.stdout, idle.stderr)
    report["idle_cli_admission_exit"] = idle.returncode
    deadline = time.monotonic() + 10
    while not (out / "provider-held").exists() and time.monotonic() < deadline:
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
    before_count = count()
    started = time.monotonic()
    admitted = cli(["message", "--target", str(target.path), busy_text], caller)
    duration = time.monotonic() - started
    assert admitted.returncode == 0 and duration < 5, (admitted.stdout, admitted.stderr, duration)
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
                Path(os.environ["TASK013_ROUTE_HOME"]).write_text(
                    "retire the actual native view after its real receipt"
                )
                deadline = time.monotonic() + 2
                while time.monotonic() < deadline:
                    pump()
                    state = verify(EnrollmentRequest(captured, uuid.uuid4().hex, 0.25)).state
                    if state == ActivationState.REVOKED:
                        report["actual_view_revoked_after_real_receipt"] = True
                        return result
                raise AssertionError("actual view did not retire")

        return ClientWithControlledReturn(), backend

    operation.native_client = wrapped_client
    output, error = io.StringIO(), io.StringIO()
    try:
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(error):
            exit_code = main(["message", "--target", str(target.path), transition_text])
    finally:
        operation.native_client = original
    assert exit_code == 5 and attempts == ["accepted"], (
        exit_code,
        output.getvalue(),
        error.getvalue(),
        attempts,
    )
    assert report.get("actual_view_revoked_after_real_receipt")
    assert count() == before_count
    report["transition_cli_exit"] = exit_code
    report["transition_native_api_attempts"] = len(attempts)
    deadline = time.monotonic() + 6
    while read_workers(target, "timers") and time.monotonic() < deadline:
        pump()
    assert not read_workers(target, "timers"), "retired activation did not clean its own timer"
    report["retired_activation_cleaned_own_timer"] = True
    Path(os.environ["TASK013_RELEASE"]).write_text("release fixed local response")
    api = Client(Endpoint(url, password="local-dummy"), server.pid)
    deadline = time.monotonic() + 20
    while time.monotonic() < deadline:
        pump()
        if not api.busy(sid, Path.cwd(), 3):
            break
    else:
        raise AssertionError("native backend remained busy")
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
    assert before == (
        target.path.read_bytes(),
        (target.runtime_directory / "owners.json").read_bytes(),
    )
    assert not (target.path.parent / "history").exists()
    report["registration_proof_unchanged"] = True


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
    server = subprocess.Popen(
        [client, "serve", "--stdio", "--hostname", "127.0.0.1", "--port", str(port)],
        env=env,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    )
    assert select.select([server.stdout], [], [], 20)[0]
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
    start = time.monotonic()
    exercised = False
    exit_typed = None
    entered = False
    while time.monotonic() - start < 65:
        pump()
        if not exercised and target.path.is_file():
            exercise(url, sid, target, env, start + 65)
            exercised = True
            os.write(master, b"/exit")
            exit_typed = time.monotonic()
        if exit_typed is not None and time.monotonic() - exit_typed > 0.5 and not entered:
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
    Path(os.environ["TASK013_RELEASE"]).write_text(
        "always release own fixed response during cleanup"
    )
    if pid and status is None:
        report["forced_tui"] = True
        with contextlib.suppress(ProcessLookupError):
            os.kill(pid, signal.SIGKILL)
        with contextlib.suppress(ChildProcessError):
            os.waitpid(pid, 0)
    stop_io.set()
    if drainer:
        drainer.join(timeout=2)
    if master is not None:
        os.close(master)
    if server:
        server.stdin.close()
        try:
            report["server_exit"] = server.wait(timeout=8)
        except subprocess.TimeoutExpired:
            report["forced_server"] = True
            server.terminate()
            try:
                server.wait(timeout=2)
            except subprocess.TimeoutExpired:
                server.kill()
                server.wait()
        server.stdout.close()
    (out / "controller.json").write_text(json.dumps(report, indent=2) + "\n")
    (out / "tui.bin").write_bytes(transcript)
print(json.dumps(report, indent=2))
raise SystemExit(
    0
    if report["result"] == "passed" and not report["forced_tui"] and not report["forced_server"]
    else 1
)
