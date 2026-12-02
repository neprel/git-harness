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
        timeout=5,
    ) as response:
        return json.load(response)


def cli(args, environment):
    return subprocess.run(
        [sys.executable, "-I", "-m", "git_harness", *args],
        env=environment,
        input="",
        capture_output=True,
        text=True,
        timeout=12,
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
    deadline = time.monotonic() + 5
    while time.monotonic() < deadline:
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


def exercise(url, ids, target, environment):
    from git_harness.activation import binding
    from git_harness.harnesses.opencode.api import Client, Endpoint
    from git_harness.history import EventKind, Role
    from git_harness.processes import read_workers
    from git_harness.session import read_registration

    a, b, c, d = ids
    data = read_registration(target)
    assert data["opencode"]["session_id"] == a, data
    enrolled = binding(target, data)
    first = (target.path.read_bytes(), (target.runtime_directory / "owners.json").read_bytes())
    first_label = data["agent_id"]
    first_token = enrolled.owner.key.token
    first_endpoint = enrolled.responder
    caller = {**environment, "OPENCODE_PASSWORD": "unrelated-caller"}
    check(target, a, caller)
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
    report["preserved_timer"] = worker_id
    api = Client(Endpoint(url, password="local-dummy"), server.pid)
    texts = []

    def same_family():
        assert first == (
            target.path.read_bytes(),
            (target.runtime_directory / "owners.json").read_bytes(),
        )
        current = binding(target, read_registration(target))
        assert current == enrolled
        rows = read_workers(target, "timers")
        assert len(rows) == 1 and rows[0]["id"] == worker_id and rows[0]["status"] == "running", (
            rows
        )
        check(target, a, caller)

    def message(text):
        result = cli(["message", "--target", str(target.path), text], caller)
        assert result.returncode == 0, (result.stdout, result.stderr)
        texts.append(text)
        deadline = time.monotonic() + 12
        while api.busy(a, Path.cwd(), 3) and time.monotonic() < deadline:
            time.sleep(0.05)
        assert not api.busy(a, Path.cwd(), 3)

    same_family()
    message("ROOT_FAMILY_INITIAL_GRANDCHILD 世界")
    route("root", a, [a])
    same_family()
    background = request(url + "/api/session", {"title": "background-child", "parentID": a})[
        "data"
    ]["id"]
    time.sleep(0.3)
    same_family()
    report["background_child_not_registered"] = background
    route("child", c, [a, c])
    same_family()
    message("ROOT_FAMILY_CHILD_DELIVERY")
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
    route("unrelated", b, [b])
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline:
        current = read_registration(target)
        if current["opencode"]["session_id"] == b:
            break
        time.sleep(0.02)
    assert current["opencode"]["session_id"] == b, current
    second = binding(target, current)
    assert current["agent_id"] != first_label and second.owner.key.token != first_token
    assert second.responder == first_endpoint and not read_workers(target, "timers")
    report["unrelated_root_new_owner_and_old_timer_clean"] = True
    route("return", a, [a])
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline:
        current = read_registration(target)
        if current["opencode"]["session_id"] == a:
            break
        time.sleep(0.02)
    assert current["opencode"]["session_id"] == a, current
    last = binding(target, current)
    assert current["agent_id"] != first_label and last.owner.key.token != first_token
    check(target, a, caller)
    report["root_child_root_same_binding_trigger_endpoints"] = True
    report["initial_viewed_grandchild_registered_root"] = True
    report["retired_root_reentry_fresh_owner"] = True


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
    server = subprocess.Popen(
        [client, "serve", "--stdio", "--hostname", "127.0.0.1", "--port", str(port)],
        env=env,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    )
    assert (
        select.select([server.stdout], [], [], 20)[0]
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
    pid, master = pty.fork()
    if pid == 0:
        os.execve(client, [client, "--server", url, "--session", d], env)
    report["tui_pid"] = pid
    report["backend_pid"] = server.pid
    fcntl.ioctl(master, termios.TIOCSWINSZ, struct.pack("HHHH", 40, 120, 0, 0))
    drainer = threading.Thread(target=drain)
    drainer.start()
    start = time.monotonic()
    exercised = False
    exit_typed = None
    entered = False
    while time.monotonic() - start < 65:
        if not exercised and target.path.is_file():
            exercise(url, (a, b, c, d), target, env)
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
