"""Installed cold CLI history and ordinary same-SID Core resume oracle."""

import contextlib
import errno
import fcntl
import hashlib
import json
import os
import pty
import re
import select
import signal
import stat
import struct
import subprocess
import sys
import termios
import threading
import time
from pathlib import Path
from urllib.parse import urlsplit

import psutil

# Same public partial report as the parent fixture; never a test result.
sys.path.insert(0, os.environ["TASK013_TEST_ROOT"])
from scripts.run_native import write_incomplete_report
from tests.native.opencode.readiness import registration_bytes
from tests.support.native_isolation import FAILURE_REPORT_LIMIT

progress_report = (
    Path(sys.argv[sys.argv.index("--progress-report") + 1])
    if "--progress-report" in sys.argv[2:]
    else None
)


def progress(phase):
    write_incomplete_report(progress_report, "opencode-cold", phase)


out = Path(os.environ["TASK013_EVIDENCE"])
client = sys.argv[1]
root = Path.cwd()
pid = None
launcher = None
master = None
status = None
drainer = None
report = {"forced_tui": False, "cases": []}
transcript = bytearray()
closed = False
stop_io = threading.Event()
base = dict(os.environ)


def startup_diagnostic(environment, executable, failure=None):
    """Informative owned-state/selected-port snapshot; never a startup gate."""
    facts = {"informative_only": True, "owned_state": {}, "port": None}
    try:
        config = (
            Path(environment["OPENCODE_CONFIG_DIR"])
            if environment.get("OPENCODE_CONFIG_DIR")
            else Path(environment["XDG_CONFIG_HOME"]) / "opencode"
        )
        roots = {"config": config, "registration": Path(environment["XDG_STATE_HOME"]) / "opencode"}
        source = None
        for kind, directory in roots.items():
            row = {}
            facts["owned_state"][kind] = row
            try:
                descriptor = os.open(
                    directory / "service.json", os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW
                )
            except FileNotFoundError:
                row["status"] = "absent"
                continue
            with os.fdopen(descriptor, "rb") as stream:
                if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                    row["status"] = "nonregular"
                    continue
                raw = stream.read(65537)
            if len(raw) > 65536:
                row["status"] = "oversized"
                continue
            row["sha256"] = hashlib.sha256(raw).hexdigest()
            try:
                value = json.loads(raw)
            except ValueError:
                row["status"] = "malformed"
                continue
            if not isinstance(value, dict):
                row["status"] = "malformed"
                continue
            row["status"] = "present"
            if kind == "config":
                port = value.get("port")
            else:
                if type(value.get("pid")) is int and value["pid"] > 0:
                    row["pid"] = value["pid"]
                address = urlsplit(value.get("url", ""))
                port = (
                    address.port
                    if address.hostname in {"127.0.0.1", "::1", "0.0.0.0", "::"}
                    else None
                )
            if type(port) is int and 1 <= port <= 65535:
                row["port"] = port
                if facts["port"] is None:
                    facts["port"], source = port, "owned_" + kind
        if failure is not None:
            match = re.search(
                rb"Managed service port ([0-9]{1,5}) on "
                rb"(?:127\.0\.0\.1|\[?::1\]?) is already in use",
                failure[-16384:],
            )
            facts["port"] = int(match[1]) if match and 1 <= int(match[1]) <= 65535 else None
            source = "native_error" if facts["port"] is not None else None
        facts["port_source"] = source
        if facts["port"] is None:
            facts["status"] = "unknown_no_selected_port"
            return facts
        listeners = {}
        for connection in psutil.net_connections(kind="tcp"):
            if connection.status != psutil.CONN_LISTEN or not connection.laddr:
                continue
            if connection.laddr.port != facts["port"] or connection.laddr.ip not in {
                "127.0.0.1",
                "::1",
                "0.0.0.0",
                "::",
            }:
                continue
            listeners[connection.pid] = {"pid": connection.pid}
        for pid, row in listeners.items():
            if pid is None:
                row["status"] = "unknown_pid"
                continue
            try:
                process = psutil.Process(pid)
                row.update(
                    status="observed",
                    birth=process.create_time(),
                    ppid=process.ppid(),
                    official_executable=Path(process.exe()).resolve() == Path(executable).resolve(),
                )
            except (OSError, psutil.Error):
                row["status"] = "unknown_process"
        facts.update(status="observed_point_in_time", listeners=list(listeners.values()))
    except Exception as error:
        # Optional evidence must not replace the actual native startup failure.
        facts.update(status="unknown_observation", error_type=type(error).__name__)
    return facts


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


def start_view(label, target, resume=False):
    from git_harness.processes import ProcessIdentity

    global pid, launcher, master, status, drainer, transcript, closed, stop_io
    env = {**base, "TASK013_LAUNCH_CASE": label}
    args = ["run", "--target", str(target.path)] + ([] if resume else ["--harness", "opencode"])
    transcript = bytearray()
    closed = False
    stop_io = threading.Event()
    status = None
    progress("startup")
    pid, master = pty.fork()
    if pid == 0:
        os.chdir(target.launch_directory)
        os.execve(sys.executable, [sys.executable, "-I", "-m", "git_harness", *args], env)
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
    assert native["directory"] == str(target.launch_directory)
    assert psutil.Process(native["pid"]).ppid() == pid
    if resume:
        wait_for(
            lambda: (
                any(row.get("route", {}).get("type") == "session" for row in rows())
                and b"COLD_SCOPE_OLD_CONTEXT" in transcript
                and b"Build" in transcript
            )
        )
    else:
        wait_for(lambda: b"Ask anything" in transcript and b"Build" in transcript)
    return native, rows


def managed_history(target, native, expected):
    """Observe normal-parent collection before any explicit sync can create it."""
    from git_harness.history import EventKind, HistoryConflict, HistoryStore
    from git_harness.session import action_endpoints, process_alive, read_registration

    assert process_alive(launcher) is True
    assert native.owner is not None and process_alive(native.owner.process) is True
    selected = read_registration(target)
    assert selected["agent_id"] == native.owner.agent_id and selected["harness"] == "opencode"
    assert selected["opencode"]["session_id"] == native.session_id
    assert action_endpoints(selected["opencode"]) == action_endpoints(native.endpoints)
    try:
        saved = HistoryStore(target).snapshot()
    except HistoryConflict as error:
        if str(error) in {
            "history changed while reading saved events",
            "history changed during read-only inspection",
        }:
            return None
        raise
    if saved is None or len(saved.events) < len(expected):
        return None
    assert saved.events == tuple(expected)
    assert len({event.event_id for event in saved.events}) == len(expected)
    assert all(
        event.kind is EventKind.MESSAGE
        and event.provenance.harness == "opencode"
        and event.provenance.session_id == native.session_id
        for event in saved.events
    )
    after = read_registration(target)
    assert after["agent_id"] == selected["agent_id"] and after["harness"] == selected["harness"]
    assert after["opencode"]["session_id"] == native.session_id
    assert action_endpoints(after["opencode"]) == action_endpoints(selected["opencode"])
    assert process_alive(launcher) is True and process_alive(native.owner.process) is True
    return saved


def finish_view(label):
    global pid, master, drainer
    from git_harness.session import atomic_json

    exit_tui()
    code = os.waitstatus_to_exitcode(status)
    assert label in {"initial", "resumed"}
    report["first_exit" if label == "initial" else "second_exit"] = code
    with contextlib.suppress(Exception):
        atomic_json(out / "controller.json", report)
    try:
        progress("cleanup-io")
        stop_io.set()
        drainer.join()
        # The child has ended. Drain only already available bytes, with the
        # existing tail bound; no EOF wait or second input action.
        remaining = FAILURE_REPORT_LIMIT * 64
        os.set_blocking(master, False)
        while remaining and select.select([master], [], [], 0)[0]:
            try:
                chunk = os.read(master, min(65536, remaining))
            except BlockingIOError:
                break
            except OSError as error:
                if error.errno != errno.EIO:
                    raise
                break
            if not chunk:
                break
            transcript.extend(chunk)
            remaining -= len(chunk)
        (out / (label + ".tui.bin")).write_bytes(transcript[-FAILURE_REPORT_LIMIT * 64 :])
        os.close(master)
        pid = None
        master = None
        drainer = None
    except Exception as error:
        if code != 0:
            raise AssertionError(code) from error
        raise
    assert code == 0, code
    return code


progress("configure")
try:
    import git_harness
    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.base import LaunchRequest, ProbeRequest
    from git_harness.harnesses.opencode import read_context as opencode_read_context
    from git_harness.harnesses.opencode.api import APIError, Client, Endpoint
    from git_harness.history import EventKind, HistoryStore, Role
    from git_harness.session import (
        NativeSession,
        Target,
        atomic_json,
        current_session,
        process_alive,
        read_registration,
        register,
    )

    assert Path(git_harness.__file__).resolve() == Path(os.environ["TASK013_PACKAGE"]).resolve()
    from tests.support.history_harness import HistoryHarness

    bin_dir = Path(os.environ["TASK013_WORKSPACE"]) / "bin"
    wrapper = bin_dir / "opencode"
    wrapper.write_text(
        "#!"
        + sys.executable
        + "\nimport json,os,sys\n"
        + f"with open({str(out / 'native-commands.jsonl')!r},'a') as output:\n"
        + " output.write(json.dumps(sys.argv[1:])+'\\n')\n"
        + "os.execve("
        + repr(client)
        + ",["
        + repr(client)
        + ",*sys.argv[1:]],dict(os.environ))\n"
    )
    wrapper.chmod(0o700)
    base = {
        **os.environ,
        "PATH": str(bin_dir) + ":" + os.environ["PATH"],
        "OPENCODE_PASSWORD": "inherited-env-is-not-managed-auth",
    }
    subprocess.run(["git", "init", "-q", str(root)], env=base, check=True, capture_output=True)
    configured = cli(["config", "--harness", "opencode"], base, root)
    assert configured.returncode == 0, (configured.stdout, configured.stderr)
    fixture = root / ".opencode/plugins/aaa-launch-cases/tui.ts"
    fixture.parent.mkdir(parents=True)
    fixture.write_bytes(Path(__file__).with_name("cases_fixture.ts").read_bytes())
    launch = root / "agents/resume/1"
    launch.mkdir(parents=True)
    target = Target(launch / "resume.json", launch)
    report["startup_diagnostics"] = {"before_initial": startup_diagnostic(base, client)}
    (out / "controller.json").write_text(json.dumps(report, indent=2) + "\n")
    first, first_rows = start_view("initial", target)
    text = "COLD_SCOPE_OLD_CONTEXT"
    os.write(master, text.encode())
    wait_for(lambda: text.encode() in transcript)
    os.write(master, b"\r")
    wait_for(lambda: target.path.is_file())
    old_data = read_registration(target)
    old = current_session(target, HARNESSES, 15, data=old_data)
    sid = old_data["opencode"]["session_id"]
    assert old.owner.process.pid == first["pid"]
    info = json.loads((Path(base["XDG_STATE_HOME"]) / "opencode/service.json").read_text())
    api = Client(Endpoint(info["url"], password=info["password"]), info["pid"])

    def messages():
        return [
            event.content.text
            for event in api.export(sid, launch, 3).events
            if event.kind == EventKind.MESSAGE and event.role == Role.USER
        ]

    wait_for(
        lambda: (
            messages() == [text]
            and len(api.export(sid, launch, 3).events) >= 2
            and not api.busy(sid, launch, 3)
        ),
    )
    original = api.export(sid, launch, 5)
    wait_for(lambda: managed_history(target, old, original.events))
    checkpointed = cli(["sync", "--target", str(target.path), "--json"], base, launch)
    assert checkpointed.returncode == 0, (checkpointed.stdout, checkpointed.stderr)
    store = HistoryStore(target)
    canonical = store.snapshot().events
    assert len(canonical) == 2
    report["first_exit"] = finish_view("initial")
    assert process_alive(old.owner.process) is False
    stopped = subprocess.run(
        [client, "service", "stop"], env=base, cwd=root, capture_output=True, text=True
    )
    assert stopped.returncode == 0
    wait_for(lambda: not psutil.pid_exists(info["pid"]))
    service_file = Path(base["XDG_STATE_HOME"]) / "opencode/service.json"

    def service_bytes():
        return service_file.read_bytes() if service_file.exists() else None

    absent_service = service_bytes()

    def native_processes():
        found = []
        for process in psutil.process_iter():
            try:
                if (
                    process.pid != os.getpid()
                    and process.uids().real == os.getuid()
                    and process.is_running()
                    and process.status() != psutil.STATUS_ZOMBIE
                    and Path(process.exe()).name == "opencode"
                ):
                    found.append(process.pid)
            except psutil.NoSuchProcess:
                pass
        return found

    wait_for(lambda: not native_processes())

    def commands():
        return [
            json.loads(line) for line in (out / "native-commands.jsonl").read_text().splitlines()
        ]

    def files():
        import hashlib

        return {
            str(p): ("link", os.readlink(p))
            if p.is_symlink()
            else ("file", p.stat().st_mtime_ns, hashlib.sha256(p.read_bytes()).hexdigest())
            if p.is_file()
            else ("dir", p.stat().st_mtime_ns)
            for p in Path(os.environ["TASK013_WORKSPACE"]).rglob("*")
        }

    before_provider = json.loads((out / "provider-count.json").read_text())["requests"]
    from git_harness.history_origins import import_metadata

    identity = import_metadata(read_registration(target)["opencode"])
    assert not identity["imports"] and identity["unresolved"] is None
    preview_basis = store.snapshot()
    assert preview_basis.events == canonical
    proof = (
        *registration_bytes(target),
        store.index_path.read_bytes(),
    )
    before_files = files()
    before_commands = commands()
    preview = cli(["run", "--target", str(target.path), "--print"], base, launch)
    assert preview.returncode == 0, (preview.returncode, preview.stdout, preview.stderr)
    assert not preview.stderr
    assert preview.stdout.splitlines()[-2:] == [
        f"materialize revision {preview_basis.revision} into a new opencode session",
        f"launch opencode with the verified returned native ID in {launch}",
    ]
    assert files() == before_files and commands() == before_commands and not native_processes()
    assert proof == (
        *registration_bytes(target),
        store.index_path.read_bytes(),
    )
    progress("history-read")
    # Attest the two historical reads below inside the same fixture wrapper.
    # Later imports retain their own receiving-profile selection.
    selected_database = opencode_read_context.parse(old.history_context, sid).origin["database"]
    wrapper_before = wrapper.read_text()
    header, body = wrapper_before.split("\n", 1)
    wrapper.write_text(
        header
        + "\nimport os,sys\n"
        + "if sys.argv[1:3]==['session','export']: assert os.environ.get('OPENCODE_DB')=="
        + repr(selected_database)
        + "\n"
        + body
    )
    config_file = Path(base["XDG_CONFIG_HOME"]) / "opencode/service.json"
    config_before = config_file.read_bytes() if config_file.exists() else None
    settings = json.loads(config_before) if config_before is not None else {}
    wrong_database = Path(os.environ["TASK013_WORKSPACE"]) / "unrequested-cold.sqlite"
    settings["env"] = {**settings.get("env", {}), "OPENCODE_DB": str(wrong_database)}
    atomic_json(config_file, settings)
    before_commands = commands()
    for _ in range(2):
        # The historical read stays bound to its captured database. Reuse the
        # two existing sync calls; this adds no Native command or model turn.
        repeated = cli(["sync", "--target", str(target.path), "--json"], base, launch)
        observation = (
            repeated.returncode,
            repeated.stdout,
            repeated.stderr,
            commands()[len(before_commands) :],
        )
        assert repeated.returncode == 0, observation
        assert json.loads(repeated.stdout)["added_count"] == 0, observation
        assert proof == (*registration_bytes(target), store.index_path.read_bytes()), observation
        assert service_bytes() == absent_service and not native_processes(), observation
        assert not wrong_database.exists(), observation
    assert (
        commands()[len(before_commands) :]
        == [
            ["--version"],
            ["session", "export", sid, "--standalone"],
        ]
        * 2
    )
    report["captured_source_read_under_receiving_profile_change"] = True
    # Receiving launch is a distinct admission boundary: it may not resume
    # this saved SID against a different current profile or start a helper.
    before_commands = commands()
    try:
        HARNESSES["opencode"].launch(LaunchRequest(launch, target.path, base, sid, 3))
    except APIError as error:
        assert str(error) == "native receiving profile differs from saved origin"
    else:
        raise AssertionError("receiving profile mismatch was admitted")
    assert commands() == before_commands and not wrong_database.exists()
    if config_before is None:
        config_file.unlink()
    else:
        config_file.write_bytes(config_before)
    assert service_bytes() == absent_service and not native_processes()
    wrapper.write_text(wrapper_before)
    # Separate ordinary CLI target with explicit synthetic source, real cold writer.
    import_launch = root / "agents/cold-import/1"
    import_launch.mkdir(parents=True)
    imported_target = Target(import_launch / "import.json", import_launch)
    source_root = root / "synthetic-source"
    source = HistoryHarness("fixture", source_root)
    source.create("A", canonical)
    register(
        imported_target,
        NativeSession("fixture", "A", import_launch),
        source,
        3,
        descriptor_only=True,
    )
    source_bytes = source.path("A").read_bytes()

    def child(mode, selected):
        result = subprocess.run(
            [
                sys.executable,
                "-I",
                str(Path(__file__).with_name("cold_child.py")),
                mode,
                str(selected.path),
                str(selected.launch_directory),
                str(source_root),
            ],
            env=base,
            cwd=root,
            capture_output=True,
            text=True,
        )
        (out / ("child-" + mode + ".json")).write_text(
            json.dumps(
                {"exit": result.returncode, "stdout": result.stdout, "stderr": result.stderr}
            )
            + "\n"
        )
        assert result.returncode == (5 if mode in {"import", "preview"} else 0), (
            mode,
            result.returncode,
            result.stdout,
            result.stderr,
        )
        return json.loads(result.stdout) if result.stdout.strip() else None

    child("import", imported_target)
    imported_store = HistoryStore(imported_target)
    from git_harness.history_origins import import_metadata
    from git_harness.session import read_registration

    metadata = import_metadata(read_registration(imported_target)["opencode"])
    pending = metadata["unresolved"]
    assert pending is not None and pending["candidate"] is not None
    candidate = pending["candidate"]
    before_commands = commands()
    pending_bytes = imported_target.path.read_bytes()
    child("preview", imported_target)
    assert commands() == before_commands
    assert imported_target.path.read_bytes() == pending_bytes
    recovered = child("recover", Target(imported_target.path, import_launch.parent))
    assert recovered["direction"] == "reuse" and recovered["added_count"] == 0
    assert recovered["target_session_id"] == candidate
    metadata = import_metadata(read_registration(imported_target)["opencode"])
    saved = metadata["imports"][candidate]
    assert saved["canonical"] == pending["canonical"] and saved["native"]
    assert saved["location"] == pending["location"]
    assert metadata["unresolved"] is None and source.path("A").read_bytes() == source_bytes
    assert not imported_target.runtime_directory.exists() and not imported_store.runtime.exists()
    assert json.loads((out / "import-attempt.json").read_text())["attempts"] == 1
    assert service_bytes() == absent_service and not native_processes()
    assert json.loads((out / "provider-count.json").read_text())["requests"] == before_provider
    report["cold_preview_no_initialization_or_native_command"] = True
    report["official_cold_export_no_managed_service_or_helpers_left"] = True
    report["profile_mismatch_refused_before_helper"] = True
    report["actual_cold_import_candidate_alias_recovery_once"] = True
    report["infrastructure_inference_delta"] = 0
    second, second_rows = start_view("resumed", target, True)
    replacement = json.loads(service_file.read_text())
    assert replacement["pid"] != info["pid"] and psutil.Process(replacement["pid"]).is_running()
    api = Client(Endpoint(replacement["url"], password=replacement["password"]), replacement["pid"])
    wait_for(
        lambda: (
            read_registration(target)["opencode"].get("socket")
            != old_data["opencode"].get("socket")
        )
    )
    current = read_registration(target)
    new = current_session(target, HARNESSES, 15, data=current)
    assert current["agent_id"] == old_data["agent_id"]
    assert current["opencode"]["session_id"] == sid and new.owner != old.owner
    assert new.owner.process != old.owner.process
    assert new.owner.process.pid == second["pid"] and second["pid"] != first["pid"]
    assert text.encode() in transcript, "old native context was not rendered by resumed TUI"
    appended = "COLD_SCOPE_NEW_TURN"
    os.write(master, appended.encode())
    wait_for(lambda: appended.encode() in transcript)
    os.write(master, b"\r")
    wait_for(
        lambda: (
            messages() == [text, appended]
            and len(api.export(sid, launch, 3).events) >= 4
            and not api.busy(sid, launch, 3)
        ),
    )
    after = api.export(sid, launch, 5)
    assert after.events[: len(original.events)] == original.events
    assert len(api.export(sid, launch, 5, cursor=original.cursor).events) == 2
    old_state = HARNESSES["opencode"].probe(ProbeRequest(old, 2, registration_path=target.path))
    assert (
        old_state.available is not True and not old_state.safe_queue and not old_state.safe_terminal
    )
    report["old_view_after_resume"] = {
        "available": old_state.available,
        "status": old_state.status.value,
    }
    wait_for(lambda: managed_history(target, new, after.events))
    current_sync = cli(["sync", "--target", str(target.path), "--json"], base, launch)
    assert current_sync.returncode == 0, (current_sync.stdout, current_sync.stderr)
    updated = store.snapshot()
    assert len(updated.events) == len(canonical) + 2
    assert updated.events[: len(canonical)] == canonical
    report["same_sid"] = sid
    report["fresh_label_and_activation"] = True
    report["old_prefix_preserved_and_one_new_turn"] = True
    report["second_exit"] = finish_view("resumed")
    replacement = json.loads(service_file.read_text())
    assert replacement["pid"] != info["pid"] and psutil.Process(replacement["pid"]).is_running()
    report["normal_native_foreground_started_replacement"] = True
    provider = json.loads((out / "provider-count.json").read_text())
    assert (
        provider["new_turn_has_imported_context"]
        and provider["unrelated_requests"] == before_provider
    )
    progress("reply")
    report["result"] = "passed"
except Exception as error:
    import traceback

    report["result"] = "failed"
    report["error"] = repr(error)
    report["traceback"] = traceback.format_exc()
    report.setdefault("startup_diagnostics", {})["after_failure"] = startup_diagnostic(
        base, client, transcript
    )
finally:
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
        (out / "failed-case.tui.bin").write_bytes(transcript[-FAILURE_REPORT_LIMIT * 64 :])
progress("controller-return")
print(json.dumps(report, indent=2))
raise SystemExit(
    0
    if report["result"] == "passed"
    and not report["forced_tui"]
    and report["native_service_stop_exit"] == 0
    else 1
)
