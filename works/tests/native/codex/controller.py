"""Current-environment Codex Core acceptance, promoted from reviewed TASK-011 oracle."""

import errno
import fcntl
import hashlib
import json
import os
import platform
import pty
import re
import runpy
import select
import signal
import socket
import struct
import subprocess
import sys
import termios
import time
from contextlib import suppress
from dataclasses import asdict
from pathlib import Path

import psutil

import git_harness
from git_harness.delivery import DeliveryStatus
from git_harness.errors import GitHarnessError
from git_harness.harnesses import HARNESSES
from git_harness.harnesses.base import (
    Activity,
    MissingHistory,
    ProbeRequest,
    ReadHistoryRequest,
    SendRequest,
)
from git_harness.harnesses.codex import (
    api,
    import_config,
    launch,
    owned,
    read_context,
    registration,
    runtime,
    storage,
)
from git_harness.history import (
    EventKind,
    HistoryConflict,
    HistoryStore,
    Role,
    SourceIdentity,
    event_record,
)
from git_harness.invocation import installed_invocation
from git_harness.processes import (
    ProcessIdentity,
    WorkerRecord,
    _worker_state,
    read_workers,
    stop_captured_workers,
)
from git_harness.runtime import Budget
from git_harness.session import (
    Target,
    atomic_json,
    current_session,
    native_session,
    process_alive,
    read_registration,
)

# Test helpers only; product modules already resolve from the installed package.
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from git_harness.defaults import DEFAULTS  # noqa: E402
from git_harness.validation import duration  # noqa: E402
from tests.support.codex_progress import (  # noqa: E402
    checkpoint,
    ordinary_startup_details,
)
from tests.support.native_isolation import closed_codex_hook_error  # noqa: E402

# This fixture requires an explicitly confined native-test environment.
assert (sys.platform == "linux" and Path("/.dockerenv").is_file()) or (
    sys.platform == "darwin" and platform.machine() in {"arm64", "x86_64"}
)
if sys.platform == "darwin":
    from tests.support.native_isolation import verify_isolation

    verify_isolation()
assert Path(os.environ["GIT_HARNESS_NATIVE_MANIFEST"]).is_file()
assert Path(os.environ["GIT_HARNESS_NATIVE_EVIDENCE"]).is_dir()


assert (
    Path(git_harness.__file__).resolve() == Path(os.environ["GIT_HARNESS_NATIVE_PACKAGE"]).resolve()
)
OUT = Path(os.environ["GIT_HARNESS_NATIVE_EVIDENCE"])
SUPPORT = Path(os.environ["GIT_HARNESS_NATIVE_SUPPORT"])
WORK = Path.cwd().resolve()
HOME = Path(os.environ["CODEX_HOME"]).resolve()
CLIENT = Path(sys.argv[1]).resolve()
CLI = [sys.executable, "-I", "-m", "git_harness"]
ADAPTER = HARNESSES["codex"]
DEFAULT_TIMEOUT = duration(DEFAULTS.timeout)

export_roots = runpy.run_path(str(SUPPORT / "exporter.py"))["export_roots"]
protocol = runpy.run_path(str(SUPPORT / "protocol.py"))
REPLIES = protocol["REPLIES"]

report = {
    "views": [],
    "commands": [],
    "forced_cleanup": [],
    "known_native": [],
    "native_turn_limit": 6,
}
active = None
CONTROLLER_STARTED = psutil.Process().create_time()


def remaining(cap=DEFAULT_TIMEOUT):
    return cap


def identity(pid):
    return ProcessIdentity(pid, psutil.Process(pid).create_time())


def capture_private_daemon(pid, started, *, updater=False):
    """Inventory this fixture's processes independently of the tested mode predicate."""
    process = psutil.Process(pid)
    facts = registration._snapshot(process)
    actual, uid, _binary, arguments, _cwd, environment = facts
    assert uid == os.getuid() and actual.created_at >= started
    assert storage.native_home(environment) == HOME
    # Cleanup of a verified private peer must survive a rejected product entry
    # or relocated native install. Mode/entry authority is checked after capture.
    if updater:
        assert arguments[1:] == ("app-server", "daemon", "pid-update-loop")
    assert registration._snapshot(process) == facts and process_alive(actual) is True
    row = asdict(actual)
    if row not in report["known_native"]:
        report["known_native"].append(row)
    return actual


def capture_private_updater(started):
    # Native-owned locator, never a PID-only cleanup authority.
    with storage._regular_file(HOME / "app-server-daemon/daemon-updater.pid") as stream:
        record = json.load(stream)
    assert type(record["pid"]) is int and record["pid"] > 0
    return capture_private_daemon(record["pid"], started, updater=True)


def stop_managed_fixture_daemons():
    """Fixture cleanup only, after every view; never a product detach action."""
    with suppress(FileNotFoundError, psutil.NoSuchProcess, json.JSONDecodeError):
        capture_private_updater(CONTROLLER_STARTED)
    captured = []
    for row in reversed(report["known_native"]):
        ident = ProcessIdentity(**row)
        if process_alive(ident) is False:
            continue
        process = psutil.Process(ident.pid)
        facts = registration._snapshot(process)
        actual, _, _, args, _, _ = facts
        updater = args[1:] == ("app-server", "daemon", "pid-update-loop")
        assert updater or registration.shared_mode(args)
        assert capture_private_daemon(ident.pid, CONTROLLER_STARTED, updater=updater) == ident
        assert actual == ident and registration._snapshot(process) == facts
        process.terminate()
        process.wait(timeout=remaining())
        assert process_alive(ident) is False
        captured.append(row)
    report["fixture_daemon_cleanup"] = {"processes": captured, "signal": "SIGTERM"}


def cli(*arguments, environment=None, expected=0):
    checkpoint(OUT, "controller", "cli")
    result = subprocess.run(
        CLI + list(arguments),
        env=environment or dict(os.environ),
        cwd=WORK,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
    )
    report["commands"].append(
        {
            "argv": list(arguments),
            "exit": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
        }
    )
    assert result.returncode == expected, report["commands"][-1]
    return result


def provider_state():
    path = OUT / "provider-state.json"
    return (
        json.loads(path.read_text()) if path.exists() else {"main": [], "title": [], "unknown": []}
    )


def request_count():
    return len(provider_state()["main"])


def provider_http_count():
    path = OUT / "provider-http.json"
    return len(json.loads(path.read_text())) if path.exists() else 0


def http_count():
    return sum(len(provider_state()[kind]) for kind in ("main", "title", "unknown"))


def hook_error_text(transcript, environment, paths, browser=(0, 0)):
    """Capture only Native feedback-shaped text; keep other markers unattributed."""
    start, end = browser
    regions = (
        ("runtime", transcript[:start]),
        ("browser", transcript[start:end]),
        ("runtime", transcript[end:]),
    )
    unattributed = []
    bare = None
    for context, raw in regions:
        raw = re.sub(rb"\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)", b"", raw)
        legacy = re.sub(rb"\x1b\[[0-?]*[ -/]*[@-~]", b"", raw).lower()
        if any(
            m in legacy
            for m in (b"hook failed", b"hook exited with code", b"codex hook registration refused")
        ):
            unattributed.append(context)

        def boundary(match):
            if match[0].endswith(b"m"):
                return b""
            forward = re.fullmatch(rb"\x1b\[([0-9]{0,3})C", match[0])
            if forward and int(forward[1] or b"1") <= 120:
                return match[0]  # Keep bounded padding for structural header/detail checks.
            return b"\n"

        plain = re.sub(
            rb"\x1b\[[0-?]*[ -/]*[@-~]",
            boundary,
            raw,
        ).decode(errors="replace")
        lines = plain.splitlines()
        for index, line in enumerate(lines):
            if not re.fullmatch(r"[ \t]*[•●](?:[ \t]|\x1b\[[0-9]{0,3}C)+Hook failed[ \t]*", line):
                continue
            block = [f"Native hook feedback ({context}):", "• Hook failed"]
            for detail in lines[index + 1 : index + 10]:
                if not detail.strip() and len(block) == 2:
                    continue
                if not re.match(r"^(?:[ \t]*[└│]|[ \t]{4,}\S)", detail):
                    break
                detail = re.sub(
                    r"\x1b\[([0-9]{0,3})C",
                    lambda match: " " * max(1, int(match[1] or "1")),
                    detail,
                )
                block.append(detail)
            secrets = [
                value
                for key, value in environment.items()
                if key.endswith(("_API_KEY", "_TOKEN", "_SECRET", "_PASSWORD"))
            ]
            candidate = closed_codex_hook_error("\n".join(block), secrets=secrets, paths=paths)
            if candidate is not None:
                if any(line.strip(" \t└│") for line in candidate.splitlines()[2:]):
                    return candidate
                if bare is None:
                    bare = candidate
    if bare is not None:
        return bare
    if unattributed:
        context = unattributed[0] if len(set(unattributed)) == 1 else "unlocated"
        return closed_codex_hook_error(
            f"Unattributed hook marker ({context}); no Native feedback header captured."
        )
    return None


def captured_launch(target, core, expected_sid=None):
    """Exact installed helper inside this captured Core process tree; no saved proof."""
    if process_alive(core) is not True:
        return None
    parent = psutil.Process(core.pid)
    if ProcessIdentity(parent.pid, parent.create_time()) != core:
        return None
    runtime_image = parent.exe()
    expected = (
        *installed_invocation(module="git_harness.harnesses.codex.launch"),
        str(target.path),
        str(target.launch_directory),
        expected_sid or "",
    )
    home = Path(parent.environ()["CODEX_HOME"]).resolve(strict=True)
    if target.path.exists():
        data = read_registration(target)
        if data.get("harness") == "codex":
            saved = native_session(target, data)
            if saved.history_context is not None:
                home = read_context.home(saved)
    matches = []
    for child in parent.children():
        try:
            captured = ProcessIdentity(child.pid, child.create_time())
            arguments = tuple(child.cmdline())
            if (
                len(arguments) != len(expected)
                or arguments[0] not in {expected[0], runtime_image}
                or arguments[1:] != expected[1:]
                or Path(child.cwd()).resolve(strict=True) != target.launch_directory
                or not Path(child.exe()).samefile(runtime_image)
                or child.uids().real != os.geteuid()
                or Path(child.environ()["CODEX_HOME"]).resolve(strict=True) != home
                or child.ppid() != core.pid
                or process_alive(captured) is not True
            ):
                continue
            matches.append(captured)
        except (OSError, ValueError, KeyError, psutil.Error):
            continue
    if len(matches) != 1 or process_alive(core) is not True:
        return None
    child = psutil.Process(matches[0].pid)
    return (
        matches[0]
        if (
            child.ppid() == core.pid
            and Path(psutil.Process(core.pid).exe()).samefile(runtime_image)
            and ProcessIdentity(child.pid, child.create_time()) == matches[0]
        )
        else None
    )


def captured_private_tui(target, helper, native, requested):
    """Associate the one private TUI with its already verified backend/root."""
    if native.owner is None or process_alive(helper) is not True:
        return None
    backend = native.owner.process
    if process_alive(backend) is not True:
        return None
    if psutil.Process(backend.pid).ppid() != helper.pid:
        return None
    if requested is not None and native.session_id != requested:
        return None
    expected = (str(CLIENT), "--remote", "unix://" + native.endpoints["socket"])
    if requested is not None:
        expected += ("resume", requested)
    matches = []
    for child in psutil.Process(helper.pid).children():
        if child.pid == backend.pid:
            continue
        try:
            facts = registration._snapshot(child)
            actual, uid, binary, arguments, cwd, environment = facts
            if (
                uid != os.getuid()
                or binary != CLIENT
                or arguments != expected
                or cwd != target.launch_directory
                or storage.native_home(environment) != HOME
                or environment.get(registration.REGISTRATION) is None
                or registration.selected_file(environment[registration.REGISTRATION])
                != target.path.resolve()
            ):
                continue
            if (
                registration._snapshot(child) != facts
                or child.ppid() != helper.pid
                or process_alive(actual) is not True
            ):
                continue
            matches.append(actual)
        except (OSError, ValueError, GitHarnessError, psutil.Error):
            continue
    return matches[0] if len(matches) == 1 and process_alive(helper) is True else None


def captured_worker_state(target, value):
    """Read the existing worker API, including the current single PID record."""
    record = WorkerRecord(
        value["id"],
        "timers",
        value["pid"],
        value["created_at"],
        value["agent_id"],
        value["cwd"],
        tuple(value["command"]),
        value.get("name"),
    )
    return _worker_state(target, record)


class View:
    def __init__(self, target, name, *, expected_sid=None, environment=None, comparison=None):
        global active
        assert active is None
        self.target, self.name = target, name
        self.cwd = target.launch_directory
        self.transcript, self.status, self.helper = bytearray(), None, None
        self.trust_seen = self.trust_selected = None
        self.trust_confirmed = False
        self.state = {"name": name, "target": str(target.path), "expected_sid": expected_sid}
        report["views"].append(self.state)
        before = http_count()
        arguments = CLI + ["run", "--target", str(target.path), "--harness", "codex"]
        self.pid, self.master = pty.fork()
        if self.pid == 0:
            os.execve(sys.executable, arguments, environment or dict(os.environ))
        self.core = identity(self.pid)
        active = self
        fcntl.ioctl(self.master, termios.TIOCSWINSZ, struct.pack("HHHH", 40, 120, 0, 0))
        self.state["core"] = asdict(self.core)
        if comparison:
            comparison(self)
        while True:
            self.pump()
            helper = captured_launch(target, self.core, expected_sid)
            if helper is not None:
                self.helper = helper
            if target.path.exists():
                data = read_registration(target)
                try:
                    selected = current_session(
                        target, HARNESSES, min(DEFAULT_TIMEOUT, remaining()), data=data
                    )
                except (OSError, ValueError, GitHarnessError):
                    selected = None
                owner = selected.owner if selected is not None else None
                alive = process_alive(owner.process) if owner is not None else None
                helper_current = self.helper is not None and process_alive(self.helper) is True
                if owner and alive is True and helper_current:
                    frontend = captured_private_tui(target, self.helper, selected, expected_sid)
                    if frontend is None or read_registration(target) != data:
                        continue
                    self.data, self.owner = data, owner
                    self.native, self.tui = selected, frontend
                    if expected_sid is None or self.native.session_id == expected_sid:
                        if comparison and not self.state.get("comparison_first_submitted"):
                            continue
                        break
            observed_exit = (
                os.waitstatus_to_exitcode(self.status) if self.status is not None else None
            )
            if self.status is not None:
                # Closed failure facts only: never copy terminal contents into
                # the public report or change the registration assertion.
                report["stage"] = "registration"
                report["failure_observation"] = {
                    "core_exit_before_registration": observed_exit,
                    "requested_resume": expected_sid is not None,
                    "helper_handoff_captured": self.helper is not None,
                    "private_launch_refused": (
                        b"git-harness: Codex owned launch refused or failed" in self.transcript
                    ),
                    "shutdown_uncertain": b"git-harness: Codex shutdown is uncertain"
                    in self.transcript,
                    "saved_origin_disagrees": (
                        b"Codex saved launch origin is missing or disagrees" in self.transcript
                    ),
                    "installation_changed": b"installation_changed:" in self.transcript,
                    "owner_uncertain": b"uncertain_owner:" in self.transcript,
                    "native_error_visible": b"Error:" in self.transcript,
                }
            assert self.status is None, (
                f"Core exited {observed_exit} before registration; see private exception capture"
            )
        assert self.helper is not None, "actual Core child handoff was not captured"
        helper = self.helper
        backend = psutil.Process(self.owner.process.pid)
        capture_private_daemon(self.owner.process.pid, CONTROLLER_STARTED)
        owned.server(
            self.owner.process,
            Path(self.native.endpoints["socket"]),
            self.cwd,
            HOME,
            Budget(remaining()),
            selected=target.path,
        )
        tui = psutil.Process(self.tui.pid)
        assert tui.ppid() == helper.pid and Path(tui.exe()) == CLIENT
        argv = [str(CLIENT), "--remote", "unix://" + self.native.endpoints["socket"]]
        if expected_sid is not None:
            argv += ["resume", self.native.session_id]
        assert tui.cmdline() == argv and identity(tui.pid) == self.tui
        for process in (self.owner.process, self.tui):
            if asdict(process) not in report["known_native"]:
                report["known_native"].append(asdict(process))
        self.endpoint = owned.endpoint_identity(Path(self.native.endpoints["socket"]))
        assert read_context.home(self.native) == HOME and self.native.launch_directory == self.cwd
        if comparison:
            assert self.state.get("comparison_first_submitted")
        else:
            assert http_count() == before, "initialization unexpectedly made a provider request"
        writer = runtime.writer_active(self.native, Budget(remaining()))
        assert type(writer) is bool
        with runtime.connection(self.native, Budget(remaining())) as peer:
            root = peer.thread(self.native.session_id, self.cwd)
            if comparison:
                loaded = peer.loaded()  # Reuse this existing query; no extra RPC.
                binding_observation = {
                    "requested_sid": self.native.session_id,
                    "loaded": loaded,
                    "thread": asdict(root),
                    "tui": asdict(self.tui),
                    "backend": asdict(self.owner.process),
                    "view": self.name,
                    "cwd": str(self.cwd),
                    "monotonic_ns": time.monotonic_ns(),
                    "wall_ns": time.time_ns(),
                    "scope": "normalized existing API returns; not raw RPC or admission authority",
                }
                report["post_first_turn_binding_observation"] = binding_observation
                (OUT / "post-first-turn-binding.json").write_text(
                    json.dumps(binding_observation, default=str, indent=2)
                )
                assert self.native.session_id in loaded
            else:
                assert self.native.session_id in peer.loaded()
            assert (
                root.loaded and root.direct_input and root.parent_id is None and not root.ephemeral
            )
            if comparison:
                assert self.state.get("comparison_first_submitted")
            else:
                assert root.status == "idle"
            self.path = root.path
        self.state.update(
            descriptor=data,
            original_owner=asdict(self.owner),
            launch_process=asdict(self.helper),
            tui=asdict(self.tui),
            native_argv=backend.cmdline(),
            tui_argv=argv,
            loaded_root_before_inference=True,
            native_writer_at_registration=writer,
        )
        if comparison:
            self.state["loaded_root_before_inference"] = False
        self.receipt = launch.Receipt(
            target,
            self.native.session_id,
            self.owner,
            native=self.native,
        )
        self.timer = None
        roots = OUT / "selected-root.json"
        temporary = OUT / "selected-root.pending"
        captured_root = {
            "sid": self.native.session_id,
            "target": str(target.path),
            "cwd": str(self.cwd),
        }
        imported_setup = report.get("import_setup", {})
        if imported_setup.get("fresh_sid") == self.native.session_id:
            assert name == "imported-c" and expected_sid == self.native.session_id
            seal = imported_setup["seal"]
            assert self.path is not None
            prefix = self.path.read_bytes()[: seal["byte_offset"]]
            assert len(prefix) == seal["byte_offset"]
            assert hashlib.sha256(prefix).hexdigest() == seal["prefix_sha256"]
            captured_root["sealed_import_sid"] = self.native.session_id
            self.state["sealed_import_prefix_verified"] = True
        temporary.write_text(json.dumps(captured_root))
        temporary.replace(roots)

    def pump(self):
        # Inventory only children of the exact captured Core helper, never all PIDs.
        if self.helper is not None:
            helper = self.helper
            if process_alive(helper) is True:
                try:
                    children = psutil.Process(helper.pid).children()
                except psutil.NoSuchProcess:
                    children = []
                    self.state["helper_disappeared_in_inventory"] = asdict(helper)
                for child in children:
                    try:
                        if Path(child.exe()) == CLIENT:
                            row = asdict(identity(child.pid))
                            if row not in report["known_native"]:
                                report["known_native"].append(row)
                    except psutil.NoSuchProcess:
                        pass
        now = time.monotonic()
        if (
            self.trust_seen is not None
            and self.trust_selected is None
            and now - self.trust_seen > 0.2
        ):
            os.write(self.master, b"2")
            self.trust_selected = now
        if (
            self.trust_selected is not None
            and not self.trust_confirmed
            and now - self.trust_selected > 0.2
        ):
            os.write(self.master, b"\r")
            self.trust_confirmed = True
            self.state["normal_native_fixture_trust"] = True
        if select.select([self.master], [], [], 0.02)[0]:
            try:
                chunk = os.read(self.master, 65536)
            except OSError as error:
                if error.errno != errno.EIO:
                    raise
                chunk = b""
            self.transcript.extend(chunk)
            if b"\x1b[6n" in chunk:
                os.write(self.master, b"\x1b[1;1R")
            plain = re.sub(rb"\x1b\[[0-?]*[ -/]*[@-~]", b"", self.transcript)
            compact = re.sub(rb"\s+", b"", plain)
            if b"Trustallandcontinue" in compact and self.trust_seen is None:
                if b"hooksareneworchanged" in compact:
                    assert b"4hooksareneworchanged" in compact, "unexpected startup hook inventory"
                    self.state["normal_fixture_startup_hook_consent"] = True
                self.trust_seen = now
        if self.status is None:
            waited, value = os.waitpid(self.pid, os.WNOHANG)
            if waited:
                self.status = value

    def wait(self, predicate):
        checkpoint(OUT, "controller", "wait", report=report)
        while True:
            self.pump()
            failure = provider_state()["unknown"]
            if failure:
                report["first_provider_failure"] = failure[0]
                raise AssertionError(
                    "provider rejected saved request " + str(failure[0]["sequence"])
                )
            if predicate():
                return
            assert self.status is None, "Core run exited while active"

    def review_fixture_hooks(self):
        """Use the normal native browser for only this fixture's four commands."""
        before = http_count()
        browser_start = len(self.transcript)
        mark = 0

        def output():
            raw = self.transcript[mark:]
            raw = re.sub(rb"\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)", b"", raw)
            return re.sub(rb"\x1b\[[0-?]*[ -/]*[@-~]", b"", raw)

        self.wait(lambda: b"?forshortcuts" in re.sub(rb"\s+", b"", output()))
        mark = len(self.transcript)
        os.write(self.master, b"/hooks")
        self.wait(lambda: b"/hooks" in output())
        os.write(self.master, b"\r")

        def hooks_browser():
            compact = re.sub(rb"\s+", b"", output()).lower()
            assert b"failedtoparsehooksconfig" not in compact, "Native rejected fixture hooks"
            return b"lifecyclehooksfromconfigandenabledplugins." in compact and (
                b"trustall" in compact or b"details" in compact
            )

        self.wait(hooks_browser)
        compact = re.sub(rb"\s+", b"", output()).lower()
        if b"trustall" in compact:
            assert b"4hooksneedreview" in compact, "unexpected fixture hook inventory"
            mark = len(self.transcript)
            os.write(self.master, b"t")
            self.wait(lambda: b"details" in output())
        else:
            assert b"sessionstart22" in compact and b"sessionend22" in compact, (
                "fixture hooks are not all active"
            )
        mark = len(self.transcript)
        os.write(self.master, b"\x1b")
        self.wait(lambda: b"?forshortcuts" in re.sub(rb"\s+", b"", output()))
        assert http_count() == before, "hook review made a model request"
        self.state["normal_fixture_hooks_reviewed"] = True
        self.hook_browser_range = (browser_start, len(self.transcript))

    def probe(self):
        return ADAPTER.probe(ProbeRequest(self.native, remaining()))

    def message(self, marker):
        checkpoint(OUT, "controller", "message")
        result = cli("message", "--target", str(self.target.path), marker)
        assert result.stdout == "Message sent.\n"

    def timer_start(self):
        checkpoint(OUT, "controller", "timer_start")
        definitions = self.data.get("triggers", {}).get("timers", {})
        if definitions:
            assert len(definitions) == 1
            name = next(iter(definitions))
            self.timer_scope = "parent-restored"
        else:
            name = self.name
            self.timer_scope = "fixture-external"
            cli(
                "timer",
                "--target",
                str(self.target.path),
                "--every",
                "1h",
                "--background",
                "--name",
                name,
                "--save",
            )
        rows = []

        def worker_ready():
            rows[:] = [
                r
                for r in read_workers(self.target, "timers")
                if r["agent_id"] == self.owner.agent_id
                and r["status"] == "running"
                and r.get("name") == name
            ]
            assert len(rows) <= 1
            return bool(rows)

        self.wait(worker_ready)
        assert len(rows) == 1
        self.timer = ProcessIdentity(rows[0]["pid"], rows[0]["created_at"])
        proof = captured_worker_state(self.target, rows[0])
        assert proof["definition"]["name"] == name
        assert proof["owner"] == asdict(self.owner)
        if self.timer_scope == "parent-restored":
            assert psutil.Process(self.timer.pid).ppid() == self.core.pid
            assert all(
                view.get("timer", {}).get("id") != rows[0]["id"]
                for view in report["views"]
                if view is not self.state
            )
        else:
            row = rows[0]
            self.fixture_worker = (
                WorkerRecord(
                    row["id"],
                    "timers",
                    row["pid"],
                    row["created_at"],
                    row["agent_id"],
                    row["cwd"],
                    tuple(row["command"]),
                    row.get("name"),
                ),
                proof,
            )
        self.state["timer"] = rows[0]
        self.state["timer_scope"] = self.timer_scope
        report.setdefault("known_workers", []).append(asdict(self.timer))

    def finish(self, expected=0):
        checkpoint(OUT, "controller", "normal_close")
        global active
        self.state["expected_close_exit"] = expected
        self.state["quit_echo_observed"] = False
        self.state["quit_enter_sent"] = False
        mark = len(self.transcript)
        os.write(self.master, b"/quit")
        while self.status is None:
            self.pump()
            fresh = re.sub(rb"\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)", b"", self.transcript[mark:])
            fresh = re.sub(rb"\x1b\[[0-?]*[ -/]*[@-~]", b"", fresh)
            if b"/quit" in fresh:
                self.state["quit_echo_observed"] = True
                break
        if self.state["quit_echo_observed"] and self.status is None:
            os.write(self.master, b"\r")
            self.state["quit_enter_sent"] = True
        while self.status is None:
            self.pump()
        self.state["exit"] = (
            os.waitstatus_to_exitcode(self.status) if self.status is not None else None
        )
        while select.select([self.master], [], [], 0)[0]:
            try:
                chunk = os.read(self.master, 65536)
            except OSError as error:
                if error.errno == errno.EIO:
                    break
                raise
            if not chunk:
                break
            self.transcript.extend(chunk)
        self.state["close_warnings"] = {
            "owner_stop_warning": b"Codex original-owner worker stop failed" in self.transcript,
            "final_sync_warning": b"Codex final history sync failed" in self.transcript,
            "shutdown_uncertain_warning": b"Codex shutdown is uncertain" in self.transcript,
        }
        assert self.state["quit_echo_observed"] and self.state["quit_enter_sent"]
        assert self.state["exit"] == expected, self.state
        hook_output = re.sub(rb"\x1b\[[0-?]*[ -/]*[@-~]", b"", self.transcript).lower()
        observation = report.setdefault("failure_observation", {})
        observation.update(
            hook_failed_marker=b"hook failed" in hook_output,
            hook_exit_marker=b"hook exited with code" in hook_output,
            hook_refused_marker=b"codex hook registration refused" in hook_output,
        )
        codes = {
            int(value)
            for value in re.findall(rb"\bhook exited with code ([0-9]{1,3})\b", hook_output)
            if int(value) <= 255
        }
        # Closed Native-system-error reasons: 1 exit code, 2 no code, 3 invalid JSON.
        reasons = {1} if codes else set()
        if any(
            text in hook_output
            for text in (
                b"hook exited without a status code",
                b"hook process terminated without an exit code",
            )
        ):
            reasons.add(2)
        if b"hook returned invalid session start json output" in hook_output:
            reasons.add(3)
        observation.update(
            hook_native_exit_code=next(iter(codes)) if len(codes) == 1 else None,
            hook_native_reason=next(iter(reasons)) if len(reasons) == 1 else None,
        )
        for label in ("start", "end"):
            observation[f"hook_{label}_seen"] = None
            observation[f"hook_{label}_code"] = None
        report["hook_error"] = hook_error_text(
            self.transcript,
            os.environ,
            (str(HOME), str(WORK), str(OUT)),
            getattr(self, "hook_browser_range", (0, 0)),
        )
        assert not any(
            marker in hook_output
            for marker in (
                b"hook failed",
                b"hook exited with code",
                b"codex hook registration refused",
            )
        ), "configured managed hook failed"
        assert process_alive(self.owner.process) is False and process_alive(self.tui) is False
        if self.timer is not None and self.timer_scope == "fixture-external":
            definitions = read_registration(self.target).get("triggers", {})
            if process_alive(self.timer) is True:
                try:
                    stop_captured_workers(self.target, [self.fixture_worker], remaining())
                except GitHarnessError:
                    # Intentional corrupt history can fail the worker's checkpoint.
                    assert expected != 0 and process_alive(self.timer) is False
                self.state["external_worker_preserved_then_fixture_cleaned"] = True
            else:
                assert process_alive(self.timer) is False
                assert captured_worker_state(self.target, self.state["timer"])["state"] == "closed"
                self.state["external_worker_closed_before_fixture_cleanup"] = True
                self.state["native_probe_after_external_worker_closed"] = asdict(self.probe())
            assert process_alive(self.timer) is False
            assert read_registration(self.target).get("triggers", {}) == definitions
        timer_alive = process_alive(self.timer) if self.timer is not None else False
        if timer_alive is not False:
            worker = {"pid": self.timer.pid, "alive": timer_alive, "birth_matches": None}
            try:
                observed = psutil.Process(self.timer.pid)
                worker.update(
                    birth_matches=observed.create_time() == self.timer.created_at,
                    status=observed.status(),
                )
            except psutil.Error:
                pass
            report["closing_worker"] = worker
            observed = {
                "core_exit": self.state["exit"],
                "helper_pid": self.helper.pid,
                "native_owner_pid": self.owner.process.pid,
                "worker_label_matches_view": self.state["timer"]["agent_id"] == self.owner.agent_id,
                "owner_stop_warning": b"Codex original-owner worker stop failed" in self.transcript,
                "final_sync_warning": b"Codex final history sync failed" in self.transcript,
                "shutdown_uncertain_warning": b"Codex shutdown is uncertain" in self.transcript,
            }
            rows = read_workers(self.target, "timers")
            selected = [row for row in rows if row.get("id") == self.state["timer"]["id"]]
            observed["worker_record_present"] = bool(selected)
            observed["worker_record_running"] = any(
                row.get("status") == "running" for row in selected
            )
            try:
                proof = captured_worker_state(self.target, self.state["timer"])
                observed.update(
                    worker_proof_present=True,
                    worker_proof_closed=proof.get("state") == "closed",
                    worker_proof_running=proof.get("state") == "running",
                    worker_owner_matches_view=proof.get("owner") == asdict(self.owner),
                )
            except (OSError, GitHarnessError):
                observed["worker_proof_present"] = False
            # A closed worker can still be finishing Python teardown. Require
            # actual death after the observed normal root exit.
            started = time.monotonic()
            try:
                process = psutil.Process(self.timer.pid)
                if process.create_time() == self.timer.created_at:
                    process.wait(timeout=remaining())
            except psutil.Error:
                pass
            observed["worker_ended_after_root_exit"] = process_alive(self.timer) is False
            observed["post_failure_wait_milliseconds"] = int((time.monotonic() - started) * 1000)
            report["failure_observation"] = observed
        assert timer_alive is False or observed["worker_ended_after_root_exit"] is True
        assert not Path(self.native.endpoints["socket"]).exists()
        assert not self.endpoint.physical.exists()
        self.state["private_backend_closed"] = True
        self.state["normal_exit_and_owned_resources_closed"] = True
        if self.timer is not None and self.timer_scope == "parent-restored":
            self.state["parent_restored_worker_closed"] = True
        (OUT / (self.name + "-terminal.bin")).write_bytes(self.transcript)
        os.close(self.master)
        active = None


def write_import(request):
    """Observe the real history-config child without replacing its result/guards."""
    checkpoint(OUT, "controller", "import_write")
    original = import_config.subprocess.Popen
    created = []
    before = provider_http_count()

    def observe(argv, **kwargs):
        child = original(argv, **kwargs)
        row = {"pid": child.pid, "argv": list(argv), "cwd": str(kwargs["cwd"])}
        try:
            captured = identity(child.pid)
            row["created_at"] = captured.created_at
            report["known_native"].append(asdict(captured))
        except psutil.Error as error:
            row["identity_unverified"] = type(error).__name__
        created.append((child, row))
        return child

    import_config.subprocess.Popen = observe
    try:
        result = ADAPTER.write_history(request)
    finally:
        import_config.subprocess.Popen = original
        for child, row in created:
            row["exit"] = child.poll()
            row["known_gone"] = (
                "created_at" in row
                and process_alive(ProcessIdentity(row["pid"], row["created_at"])) is False
            )
        report["native_import_config_children"] = [row for _, row in created]
    assert len(created) == 1
    row = created[0][1]
    assert row["argv"][:3] == [str(CLIENT), "app-server", "--listen"]
    assert len(row["argv"]) == 4 and row["argv"][3].startswith("unix://")
    imported_endpoint = Path(row["argv"][3].removeprefix("unix://"))
    assert imported_endpoint.parent.parent == Path("/tmp").resolve()
    assert imported_endpoint.parent.name.startswith("gh-codex-import-")
    assert row["exit"] in {0, -signal.SIGTERM} and row["known_gone"]
    assert provider_http_count() == before
    report["native_import_config_no_provider_HTTP"] = True
    return result


def read_with_caller(native, environment, timeout=DEFAULT_TIMEOUT):
    checkpoint(OUT, "controller", "history_read")
    previous = dict(os.environ)
    try:
        os.environ.clear()
        os.environ.update(environment)
        return ADAPTER.read_history(ReadHistoryRequest(native, remaining(timeout)))
    finally:
        os.environ.clear()
        os.environ.update(previous)


def completed(view, markers, *, users=None):
    if storage.absent_source(view.native, remaining()):
        return False  # Known zero-turn absence is pending, never fabricated history.
    try:
        result = ADAPTER.read_history(ReadHistoryRequest(view.native, remaining()))
    except HistoryConflict:
        return False  # A refused read admits nothing; the wait needs a fresh full result.
    view.path = result.session.history_path
    assert view.path is not None
    events = result.events
    counts = {}
    for marker in markers:
        user = [
            e
            for e in events
            if e.kind == EventKind.MESSAGE
            and e.role == Role.USER
            and e.content.text == (users or {}).get(marker, marker)
        ]
        replies = [
            e
            for e in events
            if e.kind == EventKind.MESSAGE
            and e.role == Role.ASSISTANT
            and e.content.text == REPLIES[marker]
        ]
        assert all(e.provenance.session_id == view.native.session_id for e in user + replies)
        counts[marker] = {"users": len(user), "replies": len(replies)}
    probe = view.probe()
    with runtime.connection(view.native, Budget(remaining())) as peer:
        root = peer.thread(view.native.session_id, view.cwd)
        pending = peer._request("thread/queue/list", {"threadId": view.native.session_id})
    report.setdefault("completion_samples", []).append(
        {
            "view": view.name,
            "counts": counts,
            "probe": asdict(probe),
            "root": asdict(root),
            "pending": pending,
        }
    )
    if (
        all(c == {"users": 1, "replies": 1} for c in counts.values())
        and probe.status == Activity.IDLE
        and root.status == "idle"
        and pending["data"] == []
        and pending["nextCursor"] is None
    ):
        (OUT / (view.name + "-selected-events.json")).write_text(
            json.dumps([event_record(e) for e in events], indent=2) + "\n"
        )
        return True
    return False


def uncertain_once(view):
    """Drop only actual queue response; separate real peer proves pending item once."""
    checkpoint(OUT, "controller", "uncertain_send")
    original = api.Client
    attempts = []

    class LostResponse(original):
        def _send(self, value, opcode=1):
            super()._send(value, opcode)
            if value.get("method") != "thread/queue/add":
                return
            attempts.append(value)
            self.socket.shutdown(socket.SHUT_RD)
            while True:
                with original(
                    Path(view.native.endpoints["socket"]), view.owner.process, HOME, remaining(1)
                ) as observer:
                    rows = observer._request(
                        "thread/queue/list", {"threadId": view.native.session_id}
                    )
                matches = [
                    row
                    for row in rows["data"]
                    if row.get("clientUserMessageId") == value["params"]["clientUserMessageId"]
                ]
                if matches:
                    assert len(matches) == 1 and matches[0]["input"] == value["params"]["input"]
                    report["lost_response_native_pending"] = matches[0]
                    queued = [
                        row
                        for row in rows["data"]
                        if row.get("input")
                        == [{"type": "text", "text": "TASK011_CORE_QUEUED", "text_elements": []}]
                    ]
                    assert len(queued) == 1 and rows["nextCursor"] is None
                    report["both_pending_during_busy"] = rows
                    return
                view.pump()
            raise AssertionError("native queue admission not independently observed")

    api.Client = LostResponse
    try:
        result = ADAPTER.send(
            SendRequest(view.native, "TASK011_CORE_UNCERTAIN", remaining(4), view.owner)
        )
    finally:
        api.Client = original
    assert (
        len(attempts) == 1
        and result.status == DeliveryStatus.UNCERTAIN
        and result.transport == "native"
    )
    assert "lost_response_native_pending" in report
    report["uncertainty"] = {
        "queue_attempts": 1,
        "status": str(result.status),
        "transport": result.transport,
        "fault": (
            "fixture read-half shutdown after actual queue frame, "
            "separate real peer pending receipt"
        ),
    }


def ordinary_gate():
    """Two actual ordinary views; existing provider/PTY/renderer and private cleanup."""
    from tests.native.claude.channel_controller import Renderer

    global active
    target = Target(WORK / "unused-configured/unused-agent.json", WORK)
    report.update(native_views_limit=2, native_turn_limit=3, ordering=[])
    endpoint = HOME / "app-server-control/app-server-control.sock"
    started = psutil.Process().create_time()
    private_daemons = []

    def stamp(event, **facts):
        report["ordering"].append(dict(event=event, monotonic_ns=time.monotonic_ns(), **facts))
        (OUT / "ordinary-order.json").write_text(json.dumps(report["ordering"], indent=2))

    def view(name, sid=None):
        nonlocal renderer
        global active
        current = object.__new__(View)
        current.target, current.cwd, current.name = target, WORK, name
        current.transcript, current.status, current.helper = bytearray(), None, None
        current.trust_seen = current.trust_selected = None
        current.trust_confirmed = False
        current.state = dict(name=name, mode="ordinary-shared-daemon")
        report["views"].append(current.state)
        argv = [str(CLIENT)] + (["resume", sid] if sid else [])
        current.pid, current.master = pty.fork()
        if current.pid == 0:
            os.execve(str(CLIENT), argv, dict(os.environ))
        current.core = current.tui = identity(current.pid)
        active = current
        report["known_native"].append(asdict(current.core))
        renderer = Renderer(dict(os.environ))
        offset = 0
        original = current.pump

        def pump():
            nonlocal offset
            original()
            data = bytes(current.transcript[offset:])
            offset = len(current.transcript)
            if data:
                renderer.feed(data)

        current.pump = pump
        fcntl.ioctl(current.master, termios.TIOCSWINSZ, struct.pack("HHHH", 40, 120, 0, 0))

        # Observe only the fixture's private endpoint, also before a failed hook
        # can publish a descriptor. This is cleanup inventory, not product authority.
        def private_backend():
            state = current.state.setdefault(
                "readiness", dict(stage="connect", attempts=0, connect_succeeded=False)
            )
            state["stage"] = "connect"
            state["attempts"] += 1
            with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as peer:
                try:
                    peer.connect(str(endpoint))
                except (FileNotFoundError, ConnectionRefusedError) as error:
                    state.update(error_class=type(error).__name__, errno=error.errno)
                    if sys.platform == "darwin":
                        snapshot = ordinary_startup_details(
                            current.name,
                            asdict(current.core),
                            endpoint,
                            sid,
                            current.status,
                            current.transcript,
                            readiness=state,
                        )
                        current.state["startup_failure"] = snapshot
                        current.state["endpoint_state"] = snapshot["endpoint_state"]
                        checkpoint(OUT, "controller", "wait", report=report)
                    return False
                state["connect_succeeded"] = True
                state.pop("error_class", None)
                state.pop("errno", None)
                state["stage"] = "peer_identity"
                pid, uid, _ = api._peer(peer)
            assert uid == os.getuid()
            state["stage"] = "endpoint_identity"
            owned.endpoint_identity(endpoint)
            state["stage"] = "daemon_capture"
            backend = capture_private_daemon(pid, started)
            current.backend = backend
            if backend not in private_daemons:
                private_daemons.append(backend)
            state["stage"] = "server_check"
            owned.server(backend, endpoint, WORK, HOME, Budget(remaining()))
            return True

        try:
            current.wait(private_backend)
        except Exception as error:
            state = current.state.get("readiness", {})
            if state.get("stage") != "connect" or "error_class" not in state:
                state.update(error_class=type(error).__name__, errno=getattr(error, "errno", None))
            # Drain only bytes already ready; retain the original failed wait.
            # No input, new wait, process query or readiness retry is introduced.
            captured = 0
            while captured < 65536 and select.select([current.master], [], [], 0)[0]:
                try:
                    chunk = os.read(current.master, min(65536 - captured, 65536))
                except OSError:
                    break
                if not chunk:
                    break
                current.transcript.extend(chunk)
                captured += len(chunk)
            current.state["exit"] = (
                os.waitstatus_to_exitcode(current.status) if current.status is not None else None
            )
            current.state["startup_failure"] = ordinary_startup_details(
                current.name,
                asdict(current.core),
                endpoint,
                sid,
                current.status,
                current.transcript,
                readiness=state,
            )
            raise
        current.state.pop("startup_failure", None)
        current.state.pop("endpoint_state", None)

        # Updater publication is cleanup inventory, never a readiness oracle.
        try:
            updater = capture_private_updater(started)
            if updater not in private_daemons:
                private_daemons.append(updater)
        except (FileNotFoundError, psutil.NoSuchProcess, json.JSONDecodeError):
            pass

        def registered():
            if not target.path.exists():
                return False
            data = read_registration(target)
            try:
                native = current_session(
                    target,
                    HARNESSES,
                    min(DEFAULT_TIMEOUT, remaining()),
                    data=data,
                )
            except (OSError, ValueError, GitHarnessError):
                return False
            owner = native.owner
            if (
                owner is None
                or process_alive(owner.process) is not True
                or data["harness"] != "codex"
            ):
                return False
            if sid is not None and native.session_id != sid:
                return False
            assert owner.process == current.backend
            assert native.launch_directory == WORK and read_context.home(native) == HOME
            assert native.endpoints["socket"] == str(endpoint)
            with runtime.connection(native, Budget(remaining())) as peer:
                selected = peer.thread(native.session_id, WORK)
                loaded = peer.loaded()
            if (
                not selected.loaded
                or not selected.direct_input
                or (sid is not None and selected.status != "idle")
            ):
                return False
            assert selected.parent_id is None and not selected.ephemeral
            assert native.session_id in loaded  # Auxiliary title sessions are not a veto.
            current.native, current.owner, current.data = native, owner, data
            current.state.update(
                sid=native.session_id,
                backend=asdict(owner.process),
                loaded=list(loaded),
                canonical_target=str(target.path),
                argv=argv,
            )
            return True

        current.registered = registered
        if sid is not None:
            current.wait(registered)
            publish_registered(current)

        def ready():
            screen = "".join(renderer.capture().split())
            return (
                "?forshortcuts" in screen
                and (sid is not None or current.trust_confirmed)
                and "Hooksneedreview" not in screen
                and "Trustinghooks" not in screen
            )

        current.wait(ready)
        assert request_count() == (0 if sid is None else 3)
        stamp("ordinary_TUI_ready", view=name)
        return current

    def publish_registered(current):
        (OUT / "selected-root.json").write_text(
            json.dumps(dict(sid=current.native.session_id, target=str(target.path), cwd=str(WORK)))
        )
        stamp(
            "canonical_registered",
            view=current.name,
            sid=current.native.session_id,
            backend=asdict(current.backend),
            tui=asdict(current.tui),
        )

    def turn(current, marker, *, queue=False):
        before = request_count()
        current.wait(lambda: "Working" not in renderer.capture())
        text = protocol["user_text"](marker, target.path)
        if queue:
            result = cli(
                "message",
                "--target",
                str(target.path),
                "--from",
                str(target.path),
                protocol["ORDINARY_TEXT"],
            )
            assert result.stdout == "Message sent.\n"
            stamp("native_queue_admission", sid=current.native.session_id, text=text)
        else:
            # Native advertises bracketed paste. An unframed fast character
            # burst can keep Enter in paste/newline mode even after echo appears.
            paste_mode = re.findall(rb"\x1b\[\?2004([hl])", current.transcript)
            assert paste_mode and paste_mode[-1] == b"h", "native bracketed paste is not enabled"
            os.write(current.master, b"\x1b[200~" + text.encode() + b"\x1b[201~")
            current.wait(lambda: text in renderer.capture())
            stamp("physical_text_visible", marker=marker, input_framing="bracketed-paste")
            os.write(current.master, b"\r")
            stamp("separate_Enter", marker=marker)
        pending = OUT / f"ordinary-{marker}-pending.json"
        release = OUT / f"ordinary-{marker}-release"
        first = OUT / f"ordinary-{marker}-first-write.json"
        current.wait(pending.exists)
        if not hasattr(current, "native"):
            # Native dispatches SessionStart in this first real turn. Its hook
            # publishes registration; verify it with the response held pending.
            current.wait(current.registered)
            publish_registered(current)
        received = json.loads(pending.read_text())
        assert received["sid"] == current.native.session_id and received["last_user_text"] == text
        assert not release.exists() and not first.exists()
        current.wait(lambda: re.search(r"\bWorking\b", renderer.capture()) is not None)
        assert not release.exists() and not first.exists()
        screen = renderer.capture()
        (OUT / f"ordinary-{marker}-pending-screen.txt").write_text(screen)
        stamp(
            "Working_while_response_pending",
            marker=marker,
            sid=received["sid"],
            screen_sha256=hashlib.sha256(screen.encode()).hexdigest(),
            provider_pending_ns=received["pending_monotonic_ns"],
        )
        stamp("mock_response_release", marker=marker)
        release.touch(exist_ok=False)
        current.wait(first.exists)
        stamp("first_mock_response_write", **json.loads(first.read_text()))
        current.wait(lambda: completed(current, [marker], users={marker: text}))
        assert request_count() == before + 1
        stamp("receiving_turn_completed", marker=marker, sid=received["sid"])

    def close(current):
        nonlocal renderer
        paste_mode = re.findall(rb"\x1b\[\?2004([hl])", current.transcript)
        assert paste_mode and paste_mode[-1] == b"h", "native bracketed paste is not enabled"
        os.write(current.master, b"\x1b[200~/quit\x1b[201~")
        stamp("ordinary_quit_text_written", view=current.name, input_framing="bracketed-paste")

        def quit_visible():
            rows = renderer.capture().splitlines()
            x, y = renderer.cursor()
            if not 0 <= y < len(rows):
                return False
            line = rows[y].rstrip()
            return line.strip() == "› /quit" and x == len(line)

        current.wait(quit_visible)
        stamp("ordinary_quit_text_visible", view=current.name)
        os.write(current.master, b"\r")
        stamp("ordinary_quit_Enter", view=current.name)
        current.wait(lambda: current.status is not None)
        current.state["exit"] = os.waitstatus_to_exitcode(current.status)
        assert current.state["exit"] == 0 and process_alive(current.backend) is True
        after_exit = {
            "tui_exited": process_alive(current.tui) is False,
            "backend_alive": True,
            "loaded": None,
            "activity": "unknown",
        }
        assert after_exit["tui_exited"] is True
        try:
            with runtime.connection(current.native, Budget(remaining())) as peer:
                loaded = peer.loaded()
                after_exit.update(
                    loaded=current.native.session_id in loaded, loaded_count=len(loaded)
                )
                row = peer.thread(current.native.session_id, WORK)
            after_exit.update(activity=row.status, direct_input=row.direct_input)
        except api.APIError:
            after_exit["read_status"] = "unverified"
        current.state["after_TUI_exit"] = after_exit
        stamp("native_state_after_TUI_exit", view=current.name, **after_exit)
        # A shared backend may retain a loaded thread after its TUI exits.
        # Record those native facts without treating them as TUI attachment.
        (OUT / (current.name + "-terminal.bin")).write_bytes(current.transcript)
        renderer.close()
        renderer = None
        stamp("ordinary_TUI_exit_shared_backend_preserved", view=current.name, exit=0)

    renderer = None
    try:
        first = view("ordinary-fresh")
        for marker in ("TASK011_CORE_IDLE", "TASK011_CORE_BUSY"):
            turn(first, marker)
        turn(first, "TASK068_ORDINARY", queue=True)
        close(first)
        history = ADAPTER.read_history(ReadHistoryRequest(first.native, remaining()))
        actual = [(e.role, e.content.text) for e in history.events if e.kind == EventKind.MESSAGE]
        expected = [
            pair
            for marker in ("TASK011_CORE_IDLE", "TASK011_CORE_BUSY", "TASK068_ORDINARY")
            for pair in (
                (Role.USER, protocol["user_text"](marker, target.path)),
                (Role.ASSISTANT, REPLIES[marker]),
            )
        ]
        assert actual == expected
        before = target.path.read_bytes()
        resumed = view("ordinary-resume", first.native.session_id)
        assert target.path.read_bytes() == before and resumed.owner == first.owner
        close(resumed)
        assert request_count() == 3
        # This is fixture-owned private-daemon cleanup, never product exit behavior.
        for captured in reversed(private_daemons):
            if process_alive(captured) is False:
                continue
            process = psutil.Process(captured.pid)
            assert process.create_time() == captured.created_at
            process.terminate()
            process.wait(timeout=remaining())
        report["fixture_daemon_cleanup"] = dict(
            processes=[asdict(value) for value in private_daemons], signal="SIGTERM"
        )
        report["ordinary_shared_daemon_gate"] = True
        report["result"] = "passed"
    finally:
        if renderer is not None:
            renderer.close()
        # Also inventory an updater published after a failed readiness predicate.
        # Global cleanup below stops only independently captured private identities.
        try:
            capture_private_updater(started)
        except (FileNotFoundError, psutil.NoSuchProcess, json.JSONDecodeError):
            pass
        except Exception as error:
            report["private_updater_inventory_error"] = repr(error)
            raise


try:
    if os.environ.get("GIT_HARNESS_NATIVE_CODEX_ORDINARY") == "1":
        ordinary_gate()
    elif os.environ.get("GIT_HARNESS_TASK059_COMPARISON") == "1":
        from tests.native.codex.startup_comparison import run

        run(globals())
    else:
        checkpoint(OUT, "controller", "setup")
        target_a = Target(WORK / "core-a.json", WORK)
        failed_cwd = WORK / "failed-sync"
        failed_cwd.mkdir(mode=0o700)
        target_b = Target(failed_cwd / "core-b.json", failed_cwd)
        target_c = Target(WORK / "core-c.json", WORK)
        assert not any(t.path.exists() for t in (target_a, target_b, target_c))
        checkpoint(OUT, "controller", "view_new_a")
        a = View(target_a, "new-a")
        a.review_fixture_hooks()
        a.timer_start()
        cli("check", "--target", str(target_a.path), "--json")
        a.message("TASK011_CORE_IDLE")
        a.wait(lambda: completed(a, ["TASK011_CORE_IDLE"]))
        report["configured_direct_hooks_first_turn_completed"] = True
        a.message("TASK011_CORE_BUSY")

        def busy_observed():
            path = OUT / "busy-provider-entered.json"
            if not path.exists():
                return False
            held = json.loads(path.read_text())
            assert held["sid"] == a.native.session_id and held["marker"] == "TASK011_CORE_BUSY"
            probe = a.probe()
            report.setdefault("busy_samples", []).append(asdict(probe))
            return probe.status == Activity.BUSY

        a.wait(busy_observed)
        a.message("TASK011_CORE_QUEUED")
        uncertain_once(a)
        assert request_count() == 2
        (OUT / "release-busy-provider").touch()
        a.wait(
            lambda: completed(
                a,
                [
                    "TASK011_CORE_IDLE",
                    "TASK011_CORE_BUSY",
                    "TASK011_CORE_QUEUED",
                    "TASK011_CORE_UNCERTAIN",
                ],
            ),
        )
        cli("sync", "--target", str(target_a.path), "--json")
        a.finish()
        assert process_alive(a.owner.process) is False
        report["original_private_backend_closed"] = True
        prefix_a = a.path.read_bytes()
        before_a = read_registration(target_a)
        cold_a = native_session(target_a, before_a)
        report["post_view_native_probe"] = asdict(
            ADAPTER.probe(ProbeRequest(cold_a, remaining()))
        )  # Cold availability remains distinct from the positively ended private child.
        wrong = dict(os.environ)
        for key in ("HOME", "CODEX_HOME"):
            path = WORK / ("unrelated-" + key.lower())
            path.mkdir(mode=0o700)
            wrong[key] = str(path)
        cold_read = read_with_caller(cold_a, wrong)
        assert cold_read.events and read_context.home(cold_read.session) == HOME
        report["cold_context_ignores_caller_home"] = True

        checkpoint(OUT, "controller", "view_new_b")
        b = View(target_b, "new-b-failed-sync")
        assert b.native.session_id != a.native.session_id
        first_b = b.native
        first_b_owner = b.owner
        first_b_tui = b.tui
        zero_turn_requests = http_count()
        b.finish()
        cold_first_b = native_session(target_b, read_registration(target_b))
        absent_b = storage.absent_source(cold_first_b, remaining())
        assert process_alive(first_b.owner.process) is False
        replace_empty = absent_b and (
            runtime.writer_active(cold_first_b, Budget(remaining())) is False
        )
        if not absent_b:
            assert not read_with_caller(cold_first_b, wrong).events
        b = View(
            target_b,
            "reopen-zero-turn-b",
            expected_sid=None if replace_empty else first_b.session_id,
        )
        assert (b.native.session_id != first_b.session_id) is replace_empty
        assert b.owner.agent_id == first_b_owner.agent_id and b.tui != first_b_tui
        warning = "codex has no saved native history; starting a new empty session"
        assert (warning in (target_b.path.parent / "diagnostics.log").read_text()) is replace_empty
        assert b.target.path == target_b.path and http_count() == zero_turn_requests
        report["zero_turn_same_target_reopen"] = {
            "source_absent": absent_b,
            "fresh_sid": b.native.session_id != first_b.session_id,
            "new_frontend": True,
            "same_registration": True,
            "no_inference": True,
            "warning_recorded": replace_empty,
        }
        b.timer_start()
        store_b = HistoryStore(target_b)
        assert store_b.index_path != HistoryStore(target_a).index_path
        shared_index_before = HistoryStore(target_a).index_path.read_bytes()
        with store_b.writer(create=True):
            pass
        store_b.index_path.write_text("{fixture final-sync failure")
        b.finish(expected=5)
        assert read_registration(target_a) == before_a
        assert HistoryStore(target_a).index_path.read_bytes() == shared_index_before
        report["failed_sync_index_isolated_from_A"] = True
        cold_b = native_session(target_b, read_registration(target_b))
        assert read_context.home(cold_b) == HOME and cold_b.launch_directory == failed_cwd
        assert cold_b.history_context == b.native.history_context
        assert b.native.history_path is None or cold_b.history_path == b.native.history_path
        if storage.absent_source(cold_b, remaining()):
            try:
                absent = read_with_caller(cold_b, wrong, timeout=5)
            except HistoryConflict as error:
                assert cold_b.history_path is None and (
                    str(error) == "Codex history has no verified path or exact-session index entry"
                )
            else:
                assert isinstance(absent, MissingHistory) and absent.reason == "not_found"
                assert absent.session.session_id == cold_b.session_id
                assert absent.session.launch_directory == cold_b.launch_directory
                assert absent.session.history_path == cold_b.history_path
                assert read_context.home(absent.session) == HOME
            report["zero_turn_B_cold_history_absent_context_retained"] = True
        else:
            assert not read_with_caller(cold_b, wrong, timeout=5).events
            report["zero_turn_B_persisted_native_history_retained"] = True

        checkpoint(OUT, "controller", "view_resume_a")
        resumed = View(target_a, "resume-a", expected_sid=a.native.session_id, environment=wrong)
        assert resumed.owner.agent_id == a.owner.agent_id and resumed.tui != a.tui
        resumed.timer_start()
        canonical_before_stale = HistoryStore(target_a).snapshot()
        late_clean = launch.finalize(a.receipt, HARNESSES, dict(os.environ))
        assert type(late_clean) is bool
        assert current_session(target_a, HARNESSES, remaining()) == resumed.native
        assert process_alive(resumed.timer) is True and read_registration(target_a) == resumed.data
        assert HistoryStore(target_a).snapshot() == canonical_before_stale
        report["late_original_checkpoint_has_no_successor_effects"] = True
        resumed.message("TASK011_CORE_RESUME")
        resumed.wait(lambda: completed(resumed, ["TASK011_CORE_RESUME"]))
        resumed.finish()
        assert a.path.read_bytes().startswith(prefix_a)

        cold_a = native_session(target_a, read_registration(target_a))
        source = read_with_caller(cold_a, wrong)
        store_c = HistoryStore(target_c)
        assert store_c.index_path == HistoryStore(target_a).index_path
        full_A_after_resume = a.path.read_bytes()
        import copy

        from git_harness.history import SyncRequest, synchronize

        snapshot = store_c.snapshot()
        assert snapshot.events and snapshot.source == SourceIdentity(
            "codex", source.session.session_id
        )
        importer = copy.copy(ADAPTER)
        importer.write_history = write_import
        result = synchronize(
            store_c,
            {**HARNESSES, "codex": importer},
            dict(os.environ),
            SyncRequest(remaining(), harness="codex"),
        )
        assert result.target_session_id != source.session.session_id
        imported_native = native_session(target_c, read_registration(target_c))
        assert imported_native.session_id == result.target_session_id
        imported_read = read_with_caller(imported_native, wrong)
        assert store_c.snapshot().events == snapshot.events
        report["import_setup"] = {
            "method": "public Core sync plus actual owning write/read; fixture setup",
            "source_sid": source.session.session_id,
            "fresh_sid": imported_native.session_id,
            "seal": {
                "byte_offset": imported_read.cursor.byte_offset,
                "prefix_sha256": imported_read.cursor.prefix_sha256,
            },
        }
        imported_path = imported_read.session.history_path
        assert imported_path is not None
        imported_prefix = imported_path.read_bytes()
        checkpoint(OUT, "controller", "view_import_c")
        c = View(target_c, "imported-c", expected_sid=imported_native.session_id)
        c.timer_start()
        c.message("TASK011_CORE_IMPORTED")
        c.wait(lambda: completed(c, ["TASK011_CORE_IMPORTED"]))
        c.finish()
        assert imported_path.read_bytes().startswith(imported_prefix)
        assert a.path.read_bytes() == full_A_after_resume
        assert read_registration(target_a) == resumed.data
        report["A_C_same_native_cwd_intentionally_shared_canonical_distinct_descriptors"] = True
        assert len(report["views"]) == 5 and request_count() == 6
        assert all(view["private_backend_closed"] for view in report["views"])
        assert resumed.state["parent_restored_worker_closed"]
        assert all(process_alive(ProcessIdentity(**row)) is False for row in report["known_native"])
        report["result"] = "passed"
except Exception as error:
    import traceback

    report.update(result="failed", error=repr(error), traceback=traceback.format_exc())
finally:
    with suppress(Exception):
        atomic_json(OUT / "controller.json", json.loads(json.dumps(report, default=str)))
    (OUT / "release-busy-provider").touch()
    try:
        checkpoint(OUT, "controller", "before_cleanup_export", report=report)
        report["before_cleanup_export"] = export_roots(
            {"core": WORK, "native": HOME}, OUT / "before-cleanup"
        )
        assert report["before_cleanup_export"]["complete_regular_files"]
    except Exception as error:
        report["before_cleanup_export_error"] = repr(error)
    if active is not None:
        (OUT / (active.name + "-terminal.bin")).write_bytes(active.transcript)
    checkpoint(OUT, "controller", "cleanup", report=report)
    candidates = report["known_native"] + report.get("known_workers", [])
    if any(view.get("mode") == "ordinary-shared-daemon" for view in report["views"]):
        candidates.reverse()  # Stop captured private updater before its backend.
    if active is not None:
        candidates.append(asdict(active.core))
        if active.helper:
            candidates.append(asdict(active.helper))
    for row in candidates:
        ident = ProcessIdentity(**row)
        if process_alive(ident) is True:
            if sys.platform == "darwin":
                # psutil checks PID reuse before signaling the captured process.
                process = psutil.Process(ident.pid)
                if process.create_time() != ident.created_at:
                    continue
                process.terminate()
                try:
                    process.wait(timeout=1)
                except psutil.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=1)
                report["forced_cleanup"].append(row)
                continue
            descriptor = os.pidfd_open(ident.pid)
            try:
                assert process_alive(ident) is True
                signal.pidfd_send_signal(descriptor, signal.SIGTERM)
                if not select.select([descriptor], [], [], 1)[0]:
                    signal.pidfd_send_signal(descriptor, signal.SIGKILL)
                    assert select.select([descriptor], [], [], 1)[0]
                report["forced_cleanup"].append(row)
            finally:
                os.close(descriptor)
    report["remaining_known_native"] = [
        row for row in report["known_native"] if process_alive(ProcessIdentity(**row)) is True
    ]
    try:
        checkpoint(OUT, "controller", "after_cleanup_export", report=report)
        report["after_cleanup_export"] = export_roots(
            {"core": WORK, "native": HOME}, OUT / "after-cleanup"
        )
        assert report["after_cleanup_export"]["complete_regular_files"]
    except Exception as error:
        report["after_cleanup_export_error"] = repr(error)
    report["private_exception_capture"] = (
        "not installed in current-environment suite; PTY and controller traceback remain available"
    )
    (OUT / "controller.json").write_text(json.dumps(report, indent=2, default=str) + "\n")
print(json.dumps(report, indent=2, default=str))
raise SystemExit(
    0
    if report["result"] == "passed"
    and not report["forced_cleanup"]
    and "before_cleanup_export_error" not in report
    and "after_cleanup_export_error" not in report
    else 1
)
