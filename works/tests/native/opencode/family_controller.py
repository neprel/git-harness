"""Actual child/root views preserve one root binding; unrelated roots retire it."""

import base64
import contextlib
import errno
import fcntl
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

sys.path.insert(0, os.environ["TASK013_TEST_ROOT"])
from scripts.run_native import write_incomplete_report
from tests.native.opencode.readiness import registration_bytes, wait_initial

progress_report = (
    Path(sys.argv[sys.argv.index("--progress-report") + 1])
    if "--progress-report" in sys.argv[2:]
    else None
)


def progress(phase):
    write_incomplete_report(progress_report, "opencode-family", phase)


out = Path(os.environ["TASK013_EVIDENCE"])
client = sys.argv[1]
server = None
pid = None
master = None
status = None
drainer = None
report = {"forced_tui": False, "forced_server": False}
transcript = bytearray()
closed = False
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
    return subprocess.run(
        [sys.executable, "-I", "-m", "git_harness", *args],
        env=environment,
        input="",
        capture_output=True,
        text=True,
    )


def drain():
    global closed
    while not stop_io.is_set():
        if closed:
            stop_io.wait(0.02)
            continue
        if not select.select([master], [], [], 0.02)[0]:
            continue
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


def route(phase, sid, hydrate):
    command = Path(os.environ["TASK013_FAMILY_ROUTE"])
    temporary = command.with_suffix(".pending")
    temporary.write_text(json.dumps({"phase": phase, "sid": sid, "hydrate": hydrate}))
    temporary.replace(command)
    while True:
        assert not closed, "TUI ended before route observation"
        path = out / "routes.jsonl"
        rows = [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []
        assert not any("error" in row for row in rows), rows
        if any(row.get("phase") == phase for row in rows):
            return
        time.sleep(0.02)
    raise AssertionError("native route did not change")


def check(target, sid, environment):
    result = cli(["check", "--target", str(target.path), "--json"], environment)
    assert result.returncode == 0, (result.stdout, result.stderr)
    value = json.loads(result.stdout)
    assert value["session_id"] == sid and value["available"] is True, value
    return value


def retire_external_timer(target, original, captured):
    from git_harness.history import HistoryStore
    from git_harness.processes import (
        ProcessIdentity,
        _worker_state,
        read_workers,
        stop_captured_workers,
    )
    from git_harness.session import atomic_json, process_alive

    identity = ProcessIdentity(original["pid"], original["created_at"])
    descriptor = registration_bytes(target)
    store = HistoryStore(target)
    pin = store.pin()
    while True:
        alive = process_alive(identity)
        rows = read_workers(target, "timers")
        facts = {
            "original": original,
            "current": rows[:2],
            "row_count": len(rows),
            "process_alive": alive,
            "captured": captured[1],
        }
        report["external_timer_observation"] = facts
        try:
            if rows:
                facts["current_proof"] = _worker_state(target, captured[0])
        except Exception as error:
            facts["proof_error_type"] = type(error).__name__
            raise
        finally:
            with contextlib.suppress(Exception):
                report["failure_observation"] = {
                    "timer_row_count": min(len(rows), 1_000_000),
                    "timer_running_count": min(
                        sum(row["status"] == "running" for row in rows), 1_000_000
                    ),
                    "timer_stale_count": min(
                        sum(row["status"] == "stale" for row in rows), 1_000_000
                    ),
                    "timer_unknown_count": min(
                        sum(row["status"] == "unknown" for row in rows), 1_000_000
                    ),
                    "timer_process_alive": alive,
                    "timer_proof_closed": (
                        facts["current_proof"]["state"] == "closed"
                        if "current_proof" in facts
                        else None
                    ),
                }
                atomic_json(out / "controller.json", report)
        assert not closed, "TUI ended before captured worker self-exit"
        assert registration_bytes(target) == descriptor and store.pin() == pin
        assert len(rows) <= 1 and all(row["status"] in {"running", "stale"} for row in rows)
        assert all(
            {k: v for k, v in row.items() if k != "status"}
            == {k: v for k, v in original.items() if k != "status"}
            for row in rows
        ), "captured fixture worker record changed"
        if alive is not True:
            break
        time.sleep(0.02)
    assert alive is False, "captured worker process is unknown"
    assert all(row["status"] == "stale" for row in rows)
    if rows:
        assert facts["current_proof"]["state"] == "closed"
        assert stop_captured_workers(target, [captured], 5) == [original["id"]]
    assert process_alive(identity) is False and read_workers(target, "timers") == []
    assert registration_bytes(target) == descriptor and store.pin() == pin
    report["external_timer_explicit_fixture_cleanup"] = bool(rows)


def exercise(url, ids, target, environment):
    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.opencode.api import Client, Endpoint
    from git_harness.harnesses.opencode.witness import reference
    from git_harness.history import EventKind, Role
    from git_harness.processes import WorkerRecord, _worker_state, read_workers
    from git_harness.session import current_session, read_registration

    a, b, c, d = ids
    data = read_registration(target)
    assert data["opencode"]["session_id"] == a, data
    first = registration_bytes(target)
    captured = current_session(target, HARNESSES, 15, data=data)
    owner = captured.owner
    assert owner is not None and owner.process.pid == pid
    assert first[1] is None
    first_label = data["agent_id"]
    first_reference, first_backend = reference(captured)
    first_endpoint = first_reference.get("view", first_reference.get("endpoint"))
    caller = {**environment, "OPENCODE_PASSWORD": "unrelated-caller"}
    progress("readiness")
    wait_initial(
        target,
        data,
        a,
        first,
        lambda: cli(["check", "--target", str(target.path), "--json"], caller),
    )
    progress("timer")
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
    initial_workers = read_workers(target, "timers")
    assert len(initial_workers) == 1 and initial_workers[0]["status"] == "running"
    worker_id = initial_workers[0]["id"]
    row = initial_workers[0]
    record = WorkerRecord(
        row["id"],
        "timers",
        row["pid"],
        row["created_at"],
        row["agent_id"],
        row["cwd"],
        tuple(row["command"]),
        row.get("name"),
    )
    timer_capture = (record, _worker_state(target, record))
    report["preserved_timer"] = worker_id
    api = Client(Endpoint(url, password="local-dummy"), server.pid)
    texts = []

    def same_family():
        assert first == registration_bytes(target)
        current = current_session(target, HARNESSES, 15)
        assert current == captured
        rows = read_workers(target, "timers")
        assert len(rows) == 1 and rows[0]["id"] == worker_id and rows[0]["status"] == "running", (
            rows
        )
        check(target, a, caller)

    def message(text):
        progress("message")
        result = cli(["message", "--target", str(target.path), text], caller)
        assert result.returncode == 0, (result.stdout, result.stderr)
        texts.append(text)
        progress("reply")
        while api.busy(a, Path.cwd(), 3):
            assert not closed, "TUI ended before reply completion"
            time.sleep(0.05)
        assert not api.busy(a, Path.cwd(), 3)

    same_family()
    message("ROOT_FAMILY_INITIAL_GRANDCHILD 世界")
    progress("route")
    route("root", a, [a])
    same_family()
    background = request(url + "/api/session", {"title": "background-child", "parentID": a})[
        "data"
    ]["id"]
    time.sleep(0.3)
    same_family()
    report["background_child_not_registered"] = background
    progress("route")
    route("child", c, [a, c])
    same_family()
    message("ROOT_FAMILY_CHILD_DELIVERY")
    progress("route")
    route("grandchild", d, [a, c, d])
    same_family()
    for sid in (c, d, background):
        snapshot = request(url + "/api/experimental/session/" + sid + "/export")["data"]
        assert snapshot["info"]["id"] == sid and snapshot["info"]["parentID"]
        assert not [row for row in snapshot["messages"] if row["type"] == "user"]
    root_snapshot = api.export(a, Path.cwd(), 5)
    assert [
        event.content.text
        for event in root_snapshot.events
        if event.kind == EventKind.MESSAGE and event.role == Role.USER
    ] == texts
    report["root_delivery_texts"] = texts
    report["children_have_no_user_input"] = True
    progress("route")
    route("unrelated", b, [b])
    progress("registration")
    while True:
        assert not closed, "TUI ended before registration transition"
        current = read_registration(target)
        if current["opencode"]["session_id"] == b:
            break
        time.sleep(0.02)
    assert current["opencode"]["session_id"] == b, current
    second = current_session(target, HARNESSES, 15, data=current)
    assert (
        current["agent_id"] == first_label
        and second.owner == captured.owner
        and second.session_id == b
        and second.session_id != captured.session_id
    )
    second_reference, second_backend = reference(second)
    assert second_backend == first_backend and second_reference["url"] == first_reference["url"]
    assert second_reference.get("view", second_reference.get("endpoint")) == first_endpoint
    retire_external_timer(target, initial_workers[0], timer_capture)
    report["unrelated_root_new_recipient_and_old_timer_clean"] = True
    progress("route")
    route("return", a, [a])
    progress("registration")
    while True:
        assert not closed, "TUI ended before registration transition"
        current = read_registration(target)
        if current["opencode"]["session_id"] == a:
            break
        time.sleep(0.02)
    assert current["opencode"]["session_id"] == a, current
    last = current_session(target, HARNESSES, 15, data=current)
    assert (
        current["agent_id"] == first_label
        and last.owner == captured.owner
        and last.session_id == captured.session_id
        and last.session_id != second.session_id
    )
    check(target, a, caller)
    report["root_child_root_same_binding_trigger_endpoints"] = True
    report["initial_viewed_grandchild_registered_root"] = True
    report["retired_root_reentry_same_native_process"] = True


try:
    import git_harness
    from git_harness.session import Target

    assert Path(git_harness.__file__).resolve() == Path(os.environ["TASK013_PACKAGE"]).resolve()
    env = {
        **os.environ,
        "OPENCODE_PASSWORD": "local-dummy",
        "GIT_HARNESS_DIR": "state",
        "GIT_HARNESS_FILE": "record",
    }
    progress("configure")
    configured = cli(["config", "--harness", "opencode"], env)
    assert configured.returncode == 0, (configured.stdout, configured.stderr)
    fixture = Path.cwd() / ".opencode/plugins/family-fixture/tui.ts"
    fixture.parent.mkdir(parents=True)
    fixture.write_bytes(Path(__file__).with_name("family_routes.ts").read_bytes())
    with socket.socket() as reserve:
        reserve.bind(("127.0.0.1", 0))
        port = reserve.getsockname()[1]
    url = f"http://127.0.0.1:{port}"
    report["backend_url"] = url
    progress("backend-start")
    server = subprocess.Popen(
        [client, "serve", "--stdio", "--hostname", "127.0.0.1", "--port", str(port)],
        env=env,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    )
    assert (
        select.select([server.stdout], [], [])[0]
        and json.loads(server.stdout.readline())["url"] == url
    )
    a = request(
        url + "/api/session", {"title": "root-a", "location": {"directory": str(Path.cwd())}}
    )["data"]["id"]
    b = request(
        url + "/api/session", {"title": "root-b", "location": {"directory": str(Path.cwd())}}
    )["data"]["id"]
    c = request(url + "/api/session", {"title": "child", "parentID": a})["data"]["id"]
    d = request(url + "/api/session", {"title": "grandchild", "parentID": c})["data"]["id"]
    env["TASK013_FAMILY_IDS"] = json.dumps({"initial": [a, c, d]})
    report["sessions"] = {"root_a": a, "root_b": b, "child": c, "grandchild": d}
    target = Target(Path.cwd() / "state/record", Path.cwd())
    progress("registration")
    pid, master = pty.fork()
    if pid == 0:
        os.execve(client, [client, "--server", url, "--session", d], env)
    report["tui_pid"] = pid
    report["backend_pid"] = server.pid
    fcntl.ioctl(master, termios.TIOCSWINSZ, struct.pack("HHHH", 40, 120, 0, 0))
    drainer = threading.Thread(target=drain)
    drainer.start()
    exercised = False
    exit_typed = None
    entered = False
    while True:
        if not exercised and target.path.is_file():
            exercise(url, (a, b, c, d), target, env)
            exercised = True
            progress("exit")
            exit_typed = len(transcript)
            os.write(master, b"/exit")
        if exit_typed is not None and b"/exit" in transcript[exit_typed:] and not entered:
            os.write(master, b"\r")
            entered = True
        waited, value = os.waitpid(pid, os.WNOHANG)
        if waited:
            status = value
            break
        time.sleep(0.02)
    assert status is not None and exercised and entered, "normal TUI exit missing"
    report["tui_exit"] = os.waitstatus_to_exitcode(status)
    assert report["tui_exit"] == 0
    report["backend_alive_after_view"] = server.poll() is None
    assert report["backend_alive_after_view"]
    report["result"] = "passed"
except Exception as error:
    import traceback

    report["result"] = "failed"
    report["error"] = repr(error)
    report["traceback"] = traceback.format_exc()
finally:
    progress("cleanup")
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
    (out / "controller.json").write_text(json.dumps(report, indent=2) + "\n")
    (out / "tui.bin").write_bytes(transcript)
write_incomplete_report(progress_report, "opencode-family", "controller-return", controller=report)
print(json.dumps(report, indent=2))
raise SystemExit(
    0
    if report["result"] == "passed" and not report["forced_tui"] and not report["forced_server"]
    else 1
)
