"""Four installed public launches; selected files, cwd, names and actual delivery."""

import contextlib
import errno
import fcntl
import json
import os
import pty
import select
import signal
import struct
import subprocess
import sys
import termios
import threading
import time
from pathlib import Path

# Same public partial report as the parent fixture; never a test result.
sys.path.insert(0, os.environ["TASK013_TEST_ROOT"])
from scripts.run_native import write_incomplete_report
from tests.native.opencode.readiness import registration_bytes, wait_initial

progress_report = (
    Path(sys.argv[sys.argv.index("--progress-report") + 1])
    if "--progress-report" in sys.argv[2:]
    else None
)


def progress(phase):
    write_incomplete_report(progress_report, "opencode-cases", phase)


out = Path(os.environ["TASK013_EVIDENCE"])
client = sys.argv[1]
root = Path.cwd()
pid = None
master = None
status = None
drainer = None
report = {"forced_tui": False, "cases": []}
transcript = bytearray()
closed = False
stop_io = threading.Event()
base = dict(os.environ)


def cli(args, environment, cwd):
    if pid is not None and status is None and closed:
        raise RuntimeError("TUI ended before required Core observation")
    return subprocess.run(
        [sys.executable, "-I", "-m", "git_harness", *args],
        env=environment,
        cwd=cwd,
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


def wait_for(fn):
    while True:
        value = fn()
        if value:
            return value
        if pid is not None and status is None and closed:
            raise RuntimeError("TUI ended before required observation")
        time.sleep(0.02)


def exit_tui():
    global status
    if pid is None or status is not None:
        return
    mark = len(transcript)
    os.write(master, b"/exit")
    wait_for(lambda: b"/exit" in transcript[mark:])
    os.write(master, b"\r")
    while True:
        waited, value = os.waitpid(pid, os.WNOHANG)
        if waited:
            status = value
            return
        time.sleep(0.02)
    raise AssertionError("normal Core/native TUI exit missing")


def launch_case(label, cwd, argument, selected, names):
    global pid, master, status, drainer, transcript, closed, stop_io
    import psutil

    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.opencode.api import Client, Endpoint
    from git_harness.harnesses.opencode.launch import REGISTRATION
    from git_harness.harnesses.opencode.witness import reference
    from git_harness.history import EventKind, HistoryConflict, HistoryStore, Role
    from git_harness.processes import ProcessIdentity
    from git_harness.session import (
        Target,
        action_endpoints,
        atomic_json,
        current_session,
        process_alive,
        read_registration,
    )

    cwd.mkdir(parents=True, exist_ok=True)
    env = {**base, **names, "TASK013_LAUNCH_CASE": label, REGISTRATION: "/inherited/wrong.json"}
    before = dict(env)
    target = Target(selected, cwd)
    assert HistoryStore(target).snapshot() is None
    record = {"label": label, "target": str(selected), "cwd": str(cwd)}
    report["cases"].append(record)
    preview = cli(["run", "--target", str(argument), "--harness", "opencode", "--print"], env, cwd)
    assert preview.returncode == 0, (preview.stdout, preview.stderr)
    assert not target.path.exists() and not target.runtime_directory.exists()
    transcript = bytearray()
    closed = False
    stop_io = threading.Event()
    status = None
    progress("startup")
    pid, master = pty.fork()
    if pid == 0:
        os.chdir(cwd)
        os.execve(
            sys.executable,
            [
                sys.executable,
                "-I",
                "-m",
                "git_harness",
                "run",
                "--target",
                str(argument),
                "--harness",
                "opencode",
            ],
            env,
        )
    launcher = ProcessIdentity(pid, psutil.Process(pid).create_time())
    fcntl.ioctl(master, termios.TIOCSWINSZ, struct.pack("HHHH", 40, 120, 0, 0))
    drainer = threading.Thread(target=drain)
    drainer.start()

    def rows():
        path = out / "cases.jsonl"
        return (
            [
                json.loads(line)
                for line in path.read_text().splitlines()
                if json.loads(line).get("case") == label
            ]
            if path.exists()
            else []
        )

    native = wait_for(
        lambda: next((row for row in rows() if "pid" in row and "directory" in row), None)
    )
    record["native_pid"] = native["pid"]
    record["launcher_pid"] = pid
    assert native["directory"] == str(cwd) and psutil.Process(native["pid"]).ppid() == pid
    assert psutil.Process(native["pid"]).environ()[REGISTRATION] == str(selected)
    wait_for(lambda: b"Ask anything" in transcript and b"Build" in transcript)
    text = "LAUNCH_INPUT_" + label
    os.write(master, text.encode())
    wait_for(lambda: text.encode() in transcript)
    os.write(master, b"\r")
    wait_for(lambda: selected.is_file())
    progress("readiness")
    data = read_registration(target)
    original = registration_bytes(target)
    captured = current_session(target, HARNESSES, 15, data=data)
    owner = captured.owner
    assert original[1] is None
    sid = data["opencode"]["session_id"]
    record["session_id"] = sid
    record["agent_id"] = data["agent_id"]
    assert owner is not None and owner.process.pid == native["pid"]
    assert target.path == selected and captured.launch_directory == cwd
    wait_initial(
        target,
        data,
        sid,
        original,
        lambda: cli(["check", "--target", str(selected), "--json"], env, cwd),
    )
    connection = json.loads((Path(env["XDG_STATE_HOME"]) / "opencode/service.json").read_text())
    endpoint, backend = reference(captured)
    assert (
        connection["pid"] == backend.pid
        and connection["url"] == endpoint["url"]
        and isinstance(connection["version"], str)
        and connection["version"]
    )
    assert connection["password"] != env["OPENCODE_PASSWORD"]
    record["backend_pid"] = connection["pid"]
    api = Client(Endpoint(connection["url"], password=connection["password"]), connection["pid"])
    wait_for(lambda: not api.busy(sid, cwd, 3))
    message = "LAUNCH_CORE_MESSAGE_" + label
    progress("message")
    sent = cli(
        ["message", "--target", str(selected), message],
        {**env, "OPENCODE_PASSWORD": "unrelated-caller"},
        cwd,
    )
    assert sent.returncode == 0, (sent.stdout, sent.stderr)

    def texts():
        return [
            event.content.text
            for event in api.export(sid, cwd, 3).events
            if event.kind == EventKind.MESSAGE and event.role == Role.USER
        ]

    progress("reply")
    wait_for(lambda: texts() == [text, message])
    wait_for(lambda: not api.busy(sid, cwd, 3))
    configuration_rows = rows()
    with contextlib.suppress(Exception):
        errors = [row["error"] for row in configuration_rows if "error" in row][:1_000_000]
        refused = sum(
            isinstance(error, str) and error.startswith("git-harness registration refused: ")
            for error in errors
        )
        arguments = sum(
            error == "git-harness: OpenCode helper arguments are invalid" for error in errors
        )
        report["failure_observation"] = {
            "launch_environment_unchanged": env == before,
            "launch_error_count": len(errors),
            "launch_registration_refused_count": refused,
            "launch_helper_arguments_count": arguments,
            "launch_unclassified_error_count": len(errors) - refused - arguments,
        }
        atomic_json(out / "controller.json", report)
    assert env == before, "caller environment changed"
    assert not any("error" in row for row in configuration_rows), "Native reported Core error rows"

    def managed_history():
        assert process_alive(launcher) is True and process_alive(owner.process) is True
        selected_now = read_registration(target)
        assert selected_now["agent_id"] == data["agent_id"]
        assert selected_now["harness"] == "opencode"
        assert selected_now["opencode"]["session_id"] == sid
        assert action_endpoints(selected_now["opencode"]) == action_endpoints(data["opencode"])
        try:
            saved = HistoryStore(target).snapshot()
        except HistoryConflict as error:
            if str(error) in {
                "history changed while reading saved events",
                "history changed during read-only inspection",
            }:
                return None
            raise
        if saved is None or len(saved.events) < 4:
            return None
        assert len(saved.events) == 4 and len({event.event_id for event in saved.events}) == 4
        assert all(
            event.kind is EventKind.MESSAGE
            and event.provenance.harness == "opencode"
            and event.provenance.session_id == sid
            for event in saved.events
        )
        assert [(event.role, event.content.text) for event in saved.events] == [
            (Role.USER, text),
            (Role.ASSISTANT, "LAUNCH_CASE_FIXED_REPLY"),
            (Role.USER, message),
            (Role.ASSISTANT, "LAUNCH_CASE_FIXED_REPLY"),
        ]
        return saved

    progress("managed-history")
    wait_for(managed_history)
    other = None
    if label == "first-explicit":
        from git_harness.delivery import DeliveryStatus
        from git_harness.harnesses.opencode.api import _deadline

        created = api._request(
            "/api/session",
            _deadline(3),
            {
                "title": "isolated other-session preservation",
                "location": {"directory": str(cwd)},
            },
        )
        other = created["data"]["id"]
        assert other != sid
        assert api.queue(other, cwd, "LIFECYCLE_PENDING_OTHER", 3).status is DeliveryStatus.ACCEPTED
        assert (
            api.queue(sid, cwd, "LIFECYCLE_PENDING_ORIGINAL", 3).status is DeliveryStatus.ACCEPTED
        )
        wait_for(lambda: (out / "pending-other").exists() and (out / "pending-original").exists())
        assert api.busy(sid, cwd, 3) and api.busy(other, cwd, 3)
    exit_tui()
    record["run_exit"] = os.waitstatus_to_exitcode(status)
    assert record["run_exit"] == 0
    record["backend_alive_after_view"] = psutil.Process(connection["pid"]).is_running()
    assert record["backend_alive_after_view"]
    if other is not None:
        selected_busy, other_busy = api.busy(sid, cwd, 3), api.busy(other, cwd, 3)
        record["pending_quit_observation"] = {
            "selected_busy": selected_busy,
            "other_busy": other_busy,
        }
        assert selected_busy is False, "managed exit did not cancel the selected Native SID"
        assert other_busy is True, "managed exit interrupted another Native SID"
        record["pending_quit_cancelled_selected_sid_and_preserved_other"] = True
        # Only the unrelated held execution needs explicit fixture cleanup.
        api.interrupt(other, cwd, 3)
        wait_for(lambda: not api.busy(sid, cwd, 3) and not api.busy(other, cwd, 3))
        Path(env["TASK013_RELEASE"]).write_text("release fixture-only pending responses")
    assert b"native integration did not confirm init" not in transcript
    progress("cleanup-io")
    stop_io.set()
    drainer.join()
    os.close(master)
    (out / (label + ".tui.bin")).write_bytes(transcript)
    pid = None
    master = None
    drainer = None
    record["result"] = "passed"
    return target, env


progress("configure")
try:
    import git_harness
    from git_harness.defaults import DEFAULTS

    assert Path(git_harness.__file__).resolve() == Path(os.environ["TASK013_PACKAGE"]).resolve()
    bin_dir = Path(os.environ["TASK013_WORKSPACE"]) / "bin"
    (bin_dir / "opencode").symlink_to(client)
    base = {
        **os.environ,
        "PATH": str(bin_dir) + ":" + os.environ["PATH"],
        "OPENCODE_PASSWORD": "inherited-native-env-ignored-by-managed-mode",
    }
    base.pop("OPENCODE_SERVER_PASSWORD", None)
    subprocess.run(["git", "init", "-q", str(root)], env=base, check=True, capture_output=True)
    report["native_project_boundary"] = (
        "isolated Git root; same discovery fixture as earlier accepted public wiring"
    )
    configured = cli(["config", "--harness", "opencode"], base, root)
    assert configured.returncode == 0, (configured.stdout, configured.stderr)
    fixture = root / ".opencode/plugins/aaa-launch-cases/tui.ts"
    fixture.parent.mkdir(parents=True)
    fixture.write_bytes(Path(__file__).with_name("cases_fixture.ts").read_bytes())
    first_directory = root / "explicit-first"
    first, first_env = launch_case(
        "first-explicit",
        first_directory,
        first_directory / "one.json",
        first_directory / "one.json",
        {},
    )
    first_bytes = registration_bytes(first)
    second_directory = root / "explicit-second"
    launch_case(
        "second-explicit",
        second_directory,
        second_directory / "two.json",
        second_directory / "two.json",
        {},
    )
    assert first_bytes == registration_bytes(first)
    nested = root / "agents/default/1"
    launch_case(
        "default-directory", nested, ".", nested / DEFAULTS.session_dir / DEFAULTS.session_file, {}
    )
    nested = root / "agents/custom/1"
    launch_case(
        "custom-directory",
        nested,
        ".",
        nested / "state/record",
        {"GIT_HARNESS_DIR": "state", "GIT_HARNESS_FILE": "record"},
    )
    assert len({row["session_id"] for row in report["cases"]}) == 4
    assert len({Path(row["target"]).parent for row in report["cases"]}) == 4
    assert len({row["backend_pid"] for row in report["cases"]}) == 1
    assert not (root / DEFAULTS.session_dir / DEFAULTS.session_file).exists()
    resumed = cli(["run", "--target", str(first.path), "--print"], first_env, root)
    report["resume_preview_observation"] = {
        "exit": resumed.returncode,
        "stdout": resumed.stdout,
        "stderr": resumed.stderr,
        "spawned": False,
    }
    report["result"] = "passed"
except Exception as error:
    import traceback

    report["result"] = "failed"
    report["error"] = repr(error)
    report["traceback"] = traceback.format_exc()
finally:
    Path(base["TASK013_RELEASE"]).touch()  # Release owned mocks on failure, too.
    progress("cleanup")
    if pid and status is None:
        try:
            exit_tui()
        except Exception:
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
    progress("cleanup-server")
    stopped = subprocess.run([client, "service", "stop"], env=base, capture_output=True, text=True)
    report["native_service_stop_exit"] = stopped.returncode
    (out / "controller.json").write_text(json.dumps(report, indent=2) + "\n")
    if master is not None:
        (out / "failed-case.tui.bin").write_bytes(transcript)
progress("controller-return")
print(json.dumps(report, indent=2))
raise SystemExit(
    0
    if report["result"] == "passed"
    and not report["forced_tui"]
    and report["native_service_stop_exit"] == 0
    else 1
)
