"""Two actual ordinary TUIs; current package, fixed local provider and Core only."""

import hashlib
import json
import os
import resource
import shlex
import shutil
import subprocess
import sys
import time
import traceback
from contextlib import suppress
from dataclasses import asdict
from pathlib import Path

import psutil

# Test helpers only. Product imports resolve from the installed distribution.
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from git_harness.defaults import DEFAULTS, Environment  # noqa: E402
from git_harness.errors import GitHarnessError  # noqa: E402
from git_harness.harnesses import HARNESSES  # noqa: E402
from git_harness.harnesses.antigravity import configuration, runtime  # noqa: E402
from git_harness.harnesses.base import ProbeRequest, ReadHistoryRequest  # noqa: E402
from git_harness.history import (  # noqa: E402
    CompactionContent,
    EventKind,
    HistoryConflict,
    HistoryStore,
    LossCounter,
    MessageContent,
    PortableEvent,
    Provenance,
    Role,
    SourceIdentity,
    SyncRequest,
    canonical_event_id,
    synchronize,
)
from git_harness.processes import ProcessIdentity, read_workers  # noqa: E402
from git_harness.session import (  # noqa: E402
    NativeSession,
    Target,
    atomic_json,
    current_session,
    process_alive,
    read_registration,
    same_native_recipient,
)
from git_harness.validation import duration  # noqa: E402
from scripts.run_native import write_incomplete_report  # noqa: E402
from tests.native.antigravity import protocol as wire  # noqa: E402
from tests.native.antigravity.hook import read_facts  # noqa: E402
from tests.native.antigravity.oracle import (  # noqa: E402
    consent,
    fresh_completed_stop,
    input_equals,
    rendered_trigger_reply,
    reply_evidence,
    seed_step,
    stored_step_facts,
    verify_trigger_history,
)
from tests.native.claude.channel_controller import View  # noqa: E402
from tests.support.history_harness import HistoryHarness  # noqa: E402

# Temporary diagnostic composition; final acceptance must use the generated
# command without this shell wrapper. It forwards exact stdin/command/output.
DIAGNOSTIC_MANAGED_WRAPPER = False


def callback_failure_facts(facts):
    """Summarize only callbacks already collected from the existing private log."""
    failures = [fact for fact in facts if "error" in fact]
    last = (failures or facts or [{}])[-1]
    stages = ("payload", "observe", "context", "register", "capture", "after_status")
    classes = (
        "OSError",
        "ValueError",
        "TypeError",
        "KeyError",
        "UnicodeError",
        "AccessDenied",
        "NoSuchProcess",
        "GitHarnessError",
        "HistoryConflict",
        "TimeoutError",
        "FileNotFoundError",
        "PermissionError",
        "ProcessLookupError",
    )
    site = last.get("site", [None, None])
    if isinstance(site, list) and len(site) == 2 and site[0] == "_observe":
        site = ["observe", site[1]]
    sites = (
        "observe",
        "native_parent",
        "context",
        "current",
        "remaining",
        "register",
        "capture",
        "after_status",
        "_json",
        "_same",
        "selected_model",
        "require_current",
        "file_digest",
        "read_registration",
        "publish",
        "validate",
    )
    result = {
        "callback_count": len(facts),
        "callback_failed_count": len(failures),
        "callback_stage": next(
            (i for i, name in enumerate(stages, 1) if last.get("stage") == name), 0
        ),
        "callback_error": next(
            (i for i, name in enumerate(classes, 1) if last.get("error") == name),
            99 if failures else 0,
        ),
        "callback_budget_expired": last.get("budget_expired"),
        "callback_site_line": site[1] if type(site[1]) is int else None,
        "callback_site": next((i for i, name in enumerate(sites, 1) if site[0] == name), 0),
    }
    caller = last.get("caller")
    if isinstance(caller, list) and len(caller) == 2 and caller[0] == "_observe":
        caller = ["observe", caller[1]]
    if isinstance(caller, list) and len(caller) == 2:
        callers = (
            "main",
            "observe",
            "mutation_lock",
            "native_parent",
            "parent",
            "private_runtime",
            "on_stop",
        )
        result["callback_caller"] = next(
            (i for i, name in enumerate(callers, 1) if caller[0] == name), 0
        )
        result["caller_line"] = caller[1] if type(caller[1]) is int else None
    phases = last.get("observe")
    if (
        isinstance(phases, dict)
        and set(phases) == {"phase", "parent_ms", "prepare_ms", "lock_ms", "lock_entered"}
        and type(phases["phase"]) is int
        and 0 <= phases["phase"] <= 4
        and type(phases["lock_entered"]) is bool
        and all(
            value is None or type(value) is int and value >= 0
            for key, value in phases.items()
            if key.endswith("_ms")
        )
    ):
        result.update(
            {
                "observe_phase": phases["phase"],
                **{key: value for key, value in phases.items() if key != "phase"},
            }
        )
    return result


def timer_log_facts(path):
    facts = dict(
        timer_log_seen=False, timer_due_count=None, timer_send_count=None, timer_accepted_count=None
    )
    if not path.is_file():
        return facts
    facts["timer_log_seen"] = True
    with path.open("rb") as stream:
        raw = stream.read(65537)
    if len(raw) > 65536:
        return facts
    text = raw.decode("utf-8", errors="replace")
    lines = [
        line.removesuffix("\n") for line in text.splitlines(keepends=True) if line.endswith("\n")
    ]
    facts.update(
        timer_due_count=sum(line == "tick: 1 pending notification" for line in lines),
        timer_send_count=sum(
            line.startswith("send: ")
            or line == "Message sent."
            or line.startswith("Cannot send:")
            or line == "Message status unknown."
            for line in lines
        ),
        timer_accepted_count=sum(
            line == "Message sent." or line.startswith("send: accepted via ") for line in lines
        ),
    )
    return facts


class Actor:
    def __init__(self, root, binary, environment, cwd, sid=None, *, managed=False):
        self.root, self.cwd, self.environment = root, cwd, environment
        self.target = Target(cwd / ".sessions/chosen.json", cwd)
        self.actions, self.submission, self.terminal_replies = [], {}, set()
        self.exit_requested = self.exit_confirmed = False
        self.reply_sources = {}
        self.watch_facts = {}
        self.read_error = 0
        self.read_calls, self.read_result, self.read_events = 0, 0, None
        arguments = (
            [
                sys.executable,
                "-I",
                "-B",
                "-m",
                "git_harness",
                "run",
                "--harness",
                "antigravity",
                "--target",
                str(cwd),
            ]
            if managed
            else [
                str(binary),
                "--model",
                wire.SELECTOR,
                "--settings",
                str(cwd / ".agents/git-harness-antigravity-settings.json"),
                *(["--conversation", sid] if sid else []),
            ]
        )
        if managed:
            assert (
                not {"ANTIGRAVITY_SERVER_CSRF_TOKEN", "ANTIGRAVITY_CSRF_TOKEN"} & environment.keys()
            )
        native_arguments = arguments
        if managed:
            settings = configuration.find_local_settings(cwd)
            native_arguments = [
                str(binary),
                *(["--conversation", sid] if sid else []),
                *(["--settings", str(settings)] if settings else []),
            ]
        self.view = View(arguments, environment, cwd)
        while True:
            self.view.pump()
            assert self.view.status is None, (
                "managed/native root exited before native child capture"
            )
            parent = psutil.Process(self.view.pid)
            assert parent.create_time() == self.view.birth
            candidates = parent.children(recursive=True) if managed else [parent]
            selected = []
            for process in candidates:
                qualified = False
                try:
                    if managed:
                        birth = process.create_time()
                        if process.cmdline() != native_arguments:
                            continue
                        qualified = True
                    if Path(process.exe()).resolve() != binary:
                        assert not managed, "planned Native executable changed"
                        continue
                except (psutil.NoSuchProcess, psutil.ZombieProcess):
                    if not managed or qualified:
                        raise
                    continue  # A positively ended descendant never became our Native.
                assert process.cwd() == str(cwd)
                assert process.uids().real == os.geteuid()
                if managed:
                    native_environment = process.environ()
                    assert Path(native_environment["HOME"]).resolve(strict=True) == Path(
                        environment["HOME"]
                    ).resolve(strict=True)
                    server = native_environment.get("ANTIGRAVITY_SERVER_CSRF_TOKEN")
                    assert server and server == native_environment.get("ANTIGRAVITY_CSRF_TOKEN")
                    assert native_environment.get(runtime.REGISTRATION) == str(self.target.path)
                    assert any(
                        ancestor.pid == self.view.pid and ancestor.create_time() == self.view.birth
                        for ancestor in process.parents()
                    )
                    current = psutil.Process(process.pid)
                    assert current.create_time() == birth
                    assert current.cmdline() == native_arguments
                    assert Path(current.exe()).resolve() == binary
                    assert current.status() != psutil.STATUS_ZOMBIE
                selected.append(process)
            assert len(selected) <= 1, "ambiguous native child"
            assert parent.create_time() == self.view.birth
            if selected:
                process = selected[0]
                self.native = ProcessIdentity(process.pid, process.create_time())
                break
        with binary.open("rb") as stream:
            observed_hash = hashlib.file_digest(stream, "sha256").hexdigest()
        (root / "owner.json").write_text(
            json.dumps(
                {
                    "pid": self.native.pid,
                    "birth": self.native.created_at,
                    "cwd": str(cwd),
                    "executable": str(binary),
                    "sha256": observed_hash,
                }
            )
        )
        self.sid = sid

    def frame(self, *, current=False):
        self.view.pump()
        for query, reply in (
            (b"\x1b[?2026$p", b"\x1b[?2026;0$y"),
            (b"\x1b[?2027$p", b"\x1b[?2027;0$y"),
            (b"\x1b[?u", b"\x1b[?0u"),
        ):
            if query in self.view.output and query not in self.terminal_replies:
                assert os.write(self.view.master, reply) == len(reply)
                self.terminal_replies.add(query)
        frame = self.view.renderer.capture() if current else self.view.screen()
        if frame:
            self.last_frame = frame
        if not frame or self.view.status is not None:
            return ""
        assert psutil.Process(self.view.pid).create_time() == self.view.birth
        action = consent(frame, self.actions, self.cwd)
        if action:
            label, data = action
            assert self.view.renderer.capture() == frame
            assert os.write(self.view.master, data) == len(data)
            self.actions.append(label)
            return ""
        return frame

    def current(self):
        if not self.target.path.exists():
            return None, None
        data = read_registration(self.target)
        if data["harness"] == "antigravity" and set(data["antigravity"]) == {"api_address"}:
            return None, None  # The validated parent's address is not a Native SID yet.
        try:
            session = current_session(self.target, HARNESSES, duration(DEFAULTS.timeout), data=data)
        except GitHarnessError as error:
            if error.code == "owner_changed":
                return None, None  # Retry only the positively observed publication race.
            raise
        owner = session.owner
        assert owner is not None and process_alive(owner.process) is True
        assert (owner.process.pid, owner.process.created_at) == (
            self.native.pid,
            self.native.created_at,
        )
        if self.sid:
            assert session.session_id == self.sid
        else:
            self.sid = session.session_id
        self.selected_native = session
        return session, HARNESSES["antigravity"].probe(
            ProbeRequest(session, 1, registration_path=self.target.path)
        )

    def stops(self):
        return [
            value
            for file in (self.root / "evidence").glob("hook-Stop-*.json")
            if (value := json.loads(file.read_text())).get("origin_verified") is True
            and value.get("ppid") == self.native.pid
            and value.get("conversation_id") == self.sid
            and value.get("fully_idle") is True
            and value.get("continuation_active") is False
        ]

    def replied(self, marker, session):
        self.read_calls += 1
        try:
            result = HARNESSES["antigravity"].read_history(
                ReadHistoryRequest(session, duration(DEFAULTS.timeout))
            )
        except HistoryConflict:
            self.read_error = 1  # Existing caught HistoryConflict; no error text.
            self.read_result, self.read_events = 1, None
            if marker == wire.WATCH_REPLY:
                self.watch_facts.update(watch_history_conflict=True, watch_reply_read_success=False)
            return False  # Finite wait; never a synthetic reply or message retry.
        self.read_error = 0
        self.read_result, self.read_events = 3, None
        assert result.session.session_id == self.sid
        self.last_read_events = result.events
        self.read_result, self.read_events = 2, len(result.events)
        source = reply_evidence(marker, result.events)
        if marker == wire.WATCH_REPLY:
            self.watch_facts.update(
                watch_history_conflict=False,
                watch_reply_read_success=True,
                watch_reply_event_count=len(result.events),
                watch_reply_count=sum(
                    event.content.text.count(marker)
                    for event in result.events
                    if event.kind == EventKind.MESSAGE
                    and event.role == Role.ASSISTANT
                    and isinstance(event.content, MessageContent)
                ),
            )
        if source:
            self.reply_sources[marker] = source
        return source is not None

    def trigger_replied(self, marker, frame):
        # This is read-only evidence from the current owned Native frame, not
        # consent or input. Unrelated redraws need not keep the whole screen equal.
        rendered = rendered_trigger_reply(marker, frame)
        self.watch_facts.update(
            trigger_reply_last_rendered=rendered,
            trigger_reply_any_marker=self.watch_facts.get("trigger_reply_any_marker", False)
            or marker in frame,
            trigger_reply_any_rendered=self.watch_facts.get("trigger_reply_any_rendered", False)
            or rendered,
        )
        if not rendered:
            return False
        self.reply_sources[marker] = "native_rendered_reply"
        return True

    def same_source(self, session):
        current, _ = self.current()
        return current is not None and same_native_recipient(current, session)

    def completed_idle(self, session, since):
        current, state = self.current()
        idle = (
            current is not None
            and same_native_recipient(current, session)
            and state.available is True
            and state.status.value == "idle"
        )
        if not idle:
            self.watch_facts.update(
                completion_native_idle=False,
                completion_stop_count=None,
                completion_stop_floor=since,
                completion_fresh_stop=None,
                completion_trigger_ready=False,
            )
            return False
        stops = self.stops()
        fresh = fresh_completed_stop(stops, since)
        self.watch_facts.update(
            watch_stop_count=len(stops),
            watch_stop_floor=since,
            completion_fresh_stop=len(stops) > since,
            completion_native_idle=True,
            completion_trigger_ready=fresh,
        )
        return fresh

    def close_normally(self):
        while self.view.status is None:
            # Exit checks its current composer/hint, not unrelated whole-frame stability.
            frame = self.frame(current=True)
            if not frame:
                continue
            if self.exit_requested and "press ctrl+d again to exit" in frame:
                if not self.exit_confirmed:
                    self.exit_confirmed = True
                    assert os.write(self.view.master, b"\x04") == 1
            elif not self.exit_requested and input_equals(self.view, frame, ""):
                self.exit_requested = True
                assert os.write(self.view.master, b"\x04") == 1
        with suppress(Exception):
            self.exit_observation = {
                "foreground_exit_status": self.view.status,
                "exit_requested": self.exit_requested,
                "exit_confirmed": self.exit_confirmed,
            }
        assert self.view.status == 0 and self.exit_requested and self.exit_confirmed
        # Keep observer resources for post-exit checks and original-error cleanup.


def native_send_facts(lines):
    """Last unverified send and its preceding RPC frame, never raw values."""
    result, pending_rpc = {}, {}
    for line in lines:
        prefix = "git-harness: Antigravity RPC: "
        if line.startswith(prefix):
            with suppress(ValueError, TypeError):
                fact = json.loads(line.removeprefix(prefix))
                if (
                    set(fact) == {"phase", "status", "content_type", "error"}
                    and all(type(value) is int for value in fact.values())
                    and fact["phase"] in {1, 2}
                    and (fact["status"] == 0 or 100 <= fact["status"] <= 599)
                    and 0 <= fact["content_type"] <= 3
                    and 0 <= fact["error"] <= 3
                ):
                    pending_rpc = {"rpc_" + key: value for key, value in fact.items()}
            continue
        prefix = "git-harness: Antigravity native send: "
        if not line.startswith(prefix):
            continue
        with suppress(ValueError, TypeError):
            fact = json.loads(line.removeprefix(prefix))
            if (
                set(fact) == {"stage", "error", "budget_expired", "started", "reply_kind"}
                and type(fact["stage"]) is int
                and 0 <= fact["stage"] <= 12
                and type(fact["error"]) is int
                and fact["error"] in {*range(14), 99}
                and type(fact["budget_expired"]) is bool
                and type(fact["started"]) is bool
                and type(fact["reply_kind"]) is int
                and 0 <= fact["reply_kind"] <= 3
            ):
                result = {**pending_rpc, **{"send_" + key: value for key, value in fact.items()}}
                pending_rpc = {}
    return result or pending_rpc


def watcher_log_facts(lines):
    """Fixed existing log categories; a diagnostic prefix is not a CLI error."""
    codes = (
        "delivery_uncertain",
        "owner_changed",
        "unsupported",
        "session_unavailable",
        "operation_failed",
        "uncertain_owner",
        "lock_timeout",
        "invalid_worker",
        "worker_start_failed",
        "worker_start_timeout",
        "history_conflict",
    )
    errors = [
        i for line in lines for i, code in enumerate(codes, 1) if line.startswith(code + ": ")
    ]
    names = {
        "send_stage": "w_stage",
        "send_error": "w_error",
        "send_started": "w_started",
        "send_reply_kind": "w_reply",
        "send_budget_expired": "w_budget",
        "rpc_phase": "w_rpc_phase",
        "rpc_status": "w_http",
        "rpc_content_type": "w_media",
        "rpc_error": "w_rpc_error",
    }
    result = {
        "w_diag_lines": sum(line.startswith("git-harness:") for line in lines),
        "w_cli_errors": len(errors),
        "w_cli_code": errors[-1] if errors else 0,
        "watcher_batches": sum(line.startswith("batch: ") for line in lines),
        **{names[key]: value for key, value in native_send_facts(lines).items()},
    }
    for status in ("accepted", "deferred", "uncertain", "unavailable", "unsupported"):
        result["watcher_send_" + status] = sum(
            (line == "Message sent." or line.startswith("send: accepted via "))
            if status == "accepted"
            else line == "Message status unknown."
            if status == "uncertain"
            else line.startswith("send: " + status + " via ")
            for line in lines
        )
    return result


def call(cwd, environment, arguments):
    started, result = time.monotonic(), None
    try:
        result = subprocess.run(
            [sys.executable, "-I", "-B", "-m", "git_harness", *arguments],
            cwd=cwd,
            env=environment,
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0, "public command failed: " + arguments[0]
    except (AssertionError, subprocess.TimeoutExpired) as error:
        # Export fixed categories only; stdout/stderr and target paths stay private.
        statuses = ("unavailable", "unsupported", "deferred", "uncertain")
        reasons = (
            "runtime ownership is unverified",
            "expected activation binding is missing or changed",
            "session availability is unknown",
            "session is offline",
            "session cannot safely accept input",
            "native admission is uncertain",
            "Antigravity original owner changed",
            "Antigravity current conversation is unverified",
            "Antigravity native process ended",
            "Antigravity native input is not currently verified",
            "Antigravity view changed after possible admission",
            "Antigravity current native model is unverified",
            "Antigravity native admission is unconfirmed",
        )
        stderr = result.stderr if result is not None else ""
        lines = stderr.splitlines()
        status_line = lines[-1] if lines else ""
        # Closed CLI error enum: 0 unknown, 1 lock_timeout, 2 uncertain_worker,
        # 3 history_conflict, 4 owner_changed. Details stay in the private result.
        command_error = 0
        if result is not None and len(stderr) <= 65536 and len(lines) == 1:
            for index, (code, expected_exit) in enumerate(
                (
                    ("lock_timeout", 5),
                    ("uncertain_worker", 5),
                    ("history_conflict", 6),
                    ("owner_changed", 6),
                ),
                1,
            ):
                prefix = code + ": "
                if (
                    result.returncode == expected_exit
                    and status_line.startswith(prefix)
                    and status_line[len(prefix) :].strip()
                ):
                    command_error = index
        error.observation = {
            "failed_command": arguments[0],
            "command_returncode": result.returncode if result is not None else None,
            "command_elapsed_ms": int((time.monotonic() - started) * 1000),
            "command_timeout": isinstance(error, subprocess.TimeoutExpired),
            "command_error_code": command_error,
            "command_status": next(
                (i for i, value in enumerate(statuses, 1) if status_line.startswith(value + ": ")),
                0,
            ),
            "command_reason": next(
                (i for i, value in enumerate(reasons, 1) if status_line.endswith(": " + value)),
                0,
            ),
        }
        if (
            command_error == 3
            and status_line
            == "history_conflict: event identity has conflicting content or provenance"
        ):
            error.observation["command_reason"] = len(reasons) + 1
        error.observation.update(native_send_facts(lines))
        raise
    return result


def diagnostic_command(original, root):
    """Observe exact generated command; no product function/repair call."""
    evidence = shlex.quote(str(root / "evidence"))
    private = shlex.quote(str(root))
    return (
        f"printf 1 > {evidence}/managed-$$.started\n"
        f"( {original}\n) > {private}/managed-$$.stdout 2> {private}/managed-$$.stderr\n"
        "result=$?\n"
        f'printf \'{{"exit":%s}}\\n\' "$result" > {evidence}/managed-$$.json\n'
        f"cat {private}/managed-$$.stdout\n"
        f"cat {private}/managed-$$.stderr >&2\n"
        'exit "$result"'
    )


def configure(root, cwd, environment):
    original = Path(environment["HOME"]) / ".gemini/antigravity-cli/settings.json"
    before = original.read_bytes()
    call(cwd, environment, ["config", "--harness", "antigravity", "--config-dir", str(cwd)])
    assert original.read_bytes() == before
    hooks = cwd / ".agents/hooks.json"
    value = json.loads(hooks.read_text()) if hooks.exists() else {}
    assert not any(
        configuration.checkpoint_hook(item.get("command"))
        for item in value.get("git-harness", {}).get("Stop", [])
    )
    value["current-native-test"] = {
        event: [
            {
                "type": "command",
                "timeout": 3,
                "command": "exec "
                + shlex.join(
                    [
                        sys.executable,
                        "-I",
                        "-B",
                        str(Path(__file__).with_name("hook.py")),
                        str(root),
                        event,
                    ]
                ),
            }
        ]
        for event in ("SessionStart", "Stop")
    }
    hooks.write_text(json.dumps(value))


def store_for(actor):
    return HistoryStore(actor.target, Environment.from_environ(actor.environment))


def events(actor):
    store = store_for(actor)
    try:
        value = store.snapshot()
    except HistoryConflict:
        # Concurrent publication is retried only inside the finite controller.
        return ()
    return value.events if value else ()


def assert_source_losses(source_losses, actual_losses, evidence):
    """Retain only already-computed private vectors on the original mismatch."""
    try:
        assert source_losses == actual_losses
    except AssertionError:
        with suppress(Exception):
            (evidence / "history-losses.json").write_text(
                json.dumps(
                    {
                        "source_losses": [asdict(value) for value in source_losses],
                        "actual_losses": [asdict(value) for value in actual_losses],
                    }
                )
                + "\n"
            )
        raise


def workers(actor):
    return [
        {"kind": kind, **row}
        for kind in ("watchers", "timers")
        for row in read_workers(actor.target, kind)
    ]


def stopped(actor, row, caller):
    call(
        actor.cwd,
        caller,
        [
            "stop",
            "--target",
            str(actor.target.path),
            "--" + row["kind"][:-1],
            row["id"],
            "--timeout",
            "3s",
        ],
    )
    assert not workers(actor)
    try:
        process = psutil.Process(row["pid"])
        assert (
            process.create_time() != row["created_at"] or process.status() == psutil.STATUS_ZOMBIE
        )
    except psutil.NoSuchProcess:
        pass


def stop_accepted_timer(actor, timer, caller, log):
    if timer_log_facts(log)["timer_accepted_count"] != 1:
        return False
    assert workers(actor)[0]["status"] == "running"
    stopped(actor, timer, caller)
    return True


def install_history(root, cwd, environment):
    target = Target(cwd / ".sessions/chosen.json", cwd)
    source = HistoryHarness("fixture", root / "portable-source")
    content = [
        (Role.USER, EventKind.MESSAGE, MessageContent(wire.SEED)),
        (Role.ASSISTANT, EventKind.MESSAGE, MessageContent(wire.REPLY)),
        (None, EventKind.COMPACTION, CompactionContent(wire.SUMMARY)),
    ]
    prefix = []
    for index, (role, kind, body) in enumerate(content):
        provenance = Provenance("fixture", "controlled-source", index)
        prefix.append(PortableEvent(canonical_event_id(provenance), provenance, kind, body, role))
    source.create("controlled-source", tuple(prefix))
    prior = source.read_history(
        ReadHistoryRequest(
            NativeSession("fixture", "controlled-source", cwd), duration(DEFAULTS.timeout)
        )
    )
    store = HistoryStore(target, Environment.from_environ(environment))
    with store.writer(create=True, timeout=3) as writer:
        prefix = writer.collect(SourceIdentity("fixture", "controlled-source"), prior.events).events
    registry = {"fixture": source, "antigravity": HARNESSES["antigravity"]}
    result = synchronize(store, registry, environment, SyncRequest(5, harness="antigravity"))
    before = store.index_path.read_bytes()
    reused = synchronize(store, registry, environment, SyncRequest(5, harness="antigravity"))
    assert reused.target_session_id == result.target_session_id and reused.direction == "reuse"
    assert store.index_path.read_bytes() == before and store.snapshot().events == tuple(prefix)
    return result.target_session_id, tuple(prefix)


def verify_receiving_history(before, after, previous, current, native):
    """Content is fixed; authoritative source omissions may grow independently."""
    from collections import Counter

    from git_harness.history import _losses, chronological_union

    assert len({event.event_id for event in before.events}) == len(before.events)
    assert after.events == before.events == chronological_union(before.events)
    assert {key: value for key, value in current.items() if key not in {"sessions", "losses"}} == {
        key: value for key, value in previous.items() if key not in {"sessions", "losses"}
    }
    source = SourceIdentity(native.harness, native.session_id)
    old, now = previous["sessions"], current["sessions"]
    assert old.keys() == now.keys() and source.key in old
    assert all(now[key] == row for key, row in old.items() if key != source.key)
    assert {key: value for key, value in old[source.key].items() if key != "source_losses"} == {
        key: value for key, value in now[source.key].items() if key != "source_losses"
    }
    assert now[source.key]["source"] == {"harness": native.harness, "session_id": native.session_id}

    def counts(values):
        return Counter({value.reason: value.count for value in _losses(values)})

    prior, observed = (
        counts(old[source.key]["source_losses"]),
        counts(now[source.key]["source_losses"]),
    )
    assert all(observed[reason] >= count for reason, count in prior.items())
    assert counts(current["losses"]) == counts(previous["losses"]) + (observed - prior)


def receiving_sync(actor, native, cwd, environment, report, capture_report):
    """One existing public sync, preserving its already published event identities."""
    from git_harness.history import event_record
    from git_harness.session import same_read_registration

    store = store_for(actor)
    before, before_index = store.snapshot(), store.index_path.read_bytes()
    registration = read_registration(actor.target)
    call(cwd, environment, ["sync", "--target", str(actor.target.path), "--timeout", "3s"])
    after, after_index = store.snapshot(), store.index_path.read_bytes()
    current = read_registration(actor.target)
    with suppress(Exception):
        comparison = {
            "before_index": before_index.decode(),
            "after_index": after_index.decode(),
            "before_events": [event_record(value) for value in before.events],
            "after_events": [event_record(value) for value in after.events],
            "before_registration": registration,
            "after_registration": current,
        }
        candidate = {**report, "receiving_sync_comparison": comparison}
        if len(json.dumps(candidate).encode()) <= 2 * 1024**2:
            report["receiving_sync_comparison"] = comparison
            capture_report()
    assert same_read_registration(registration, current, HARNESSES)
    verify_receiving_history(
        before, after, json.loads(before_index), json.loads(after_index), native
    )
    report.pop("receiving_sync_comparison", None)
    report["public_sync_reconciles_history"] = True
    with suppress(Exception):
        capture_report()


def write_report(root, report):
    """Replace the same bounded private report; never append a transcript."""
    if len(json.dumps(report).encode()) > 2 * 1024**2:
        raise ValueError("Antigravity private report exceeds its existing bound")
    atomic_json(root / "evidence/controller.json", report)


def main(root, binary, *, checkpoint_only=False, delivery_only=False, progress_report=None):
    assert not (checkpoint_only and delivery_only)
    progress_case = "antigravity-delivery" if delivery_only else "antigravity-checkpoint"
    root = root.resolve()
    resource.setrlimit(resource.RLIMIT_FSIZE, (2 * 1024**2,) * 2)
    assert not root.exists()
    root.mkdir(mode=0o700)
    for folder in (
        "home",
        "work",
        "cache",
        "config",
        "data",
        "state",
        "runtime",
        "temp",
        "bin",
        "evidence",
        "caller",
    ):
        (root / folder).mkdir(mode=0o700)
    (root / "bin/agy").symlink_to(binary)
    if sys.platform == "darwin":
        renderer = shutil.which("tmux", path="/usr/local/bin:/opt/homebrew/bin:/usr/bin:/bin")
        assert renderer is not None, "private renderer requires the existing tmux tool"
        (root / "bin/tmux").symlink_to(Path(renderer).resolve())
    environment = {
        "HOME": str(root / "home"),
        "PATH": f"{root / 'bin'}:{Path(sys.executable).parent}:/usr/bin:/bin",
        "TMPDIR": str(root / "temp"),
        "TERM": "xterm-256color",
        "LANG": "C.UTF-8",
        "LC_ALL": "C.UTF-8",
        "AGY_CLI_DISABLE_AUTO_UPDATE": "true",
        "GEMINI_API_KEY": wire.KEY,
        "GIT_HARNESS_DIR": ".sessions",
        "GIT_HARNESS_FILE": "chosen.json",
    }
    assert not any(key in environment for key in ("TMUX", "TMUX_PANE"))
    cwd = root / "work/agents/developer/1"
    cwd.mkdir(parents=True)
    target = Target(cwd / ".sessions/chosen.json", cwd)
    native = root / "home/.gemini/antigravity-cli/settings.json"
    native.parent.mkdir(parents=True)
    native.write_text(
        json.dumps(
            {
                "modelProvider": "gemini",
                "model": wire.MODEL_LABEL,
                "statusLine": {
                    "type": "command",
                    "command": "printf GH_NATIVE_USER_STATUS",
                    "stack_with_default": True,
                },
            }
        )
    )
    report, actor = (
        {
            "native_limit": 1 if delivery_only else 2,
            "fixed_main_limit": 4 if checkpoint_only else 5 if delivery_only else 6,
            "fixed_aux_limit": 2,
            "checkpoint_only": checkpoint_only,
            "delivery_only": delivery_only,
            "diagnostic_managed_wrapper": DIAGNOSTIC_MANAGED_WRAPPER,
        },
        None,
    )

    def capture_report():
        with suppress(Exception):
            write_report(root, report)

    setup_started = time.monotonic()
    active_started = None
    with wire.fixture(
        str(target.path), checkpoint_only=checkpoint_only, delivery_only=delivery_only
    ) as provider:
        environment["GOOGLE_GEMINI_BASE_URL"] = f"http://127.0.0.1:{provider.server_port}"
        caller = {**environment, "HOME": str(root / "caller")}
        try:
            report["stage"] = "configure-primary"
            capture_report()
            write_incomplete_report(progress_report, progress_case, report["stage"])
            configure(root, cwd, environment)
            assert "Git Harness" in call(cwd, caller, ["prime"]).stdout
            actor = Actor(root, binary, environment, cwd, managed=delivery_only)
            active_started = time.monotonic()
            report["stage"] = "seed-primary"
            capture_report()
            write_incomplete_report(progress_report, progress_case, report["stage"])
            sent, enabled = checkpoint_only, False
            watch = timer = None
            timer_stopped = False
            watch_stop_floor = timer_stop_floor = None
            while True:
                frame = actor.frame()
                assert actor.view.status is None, "Antigravity exited before the primary checkpoint"
                assert not provider.refused.is_set()
                if not actor.submission.get("submitted"):
                    if not frame:
                        continue
                    seed_step(
                        actor.view, frame, wire.IDLE if enabled else wire.SEED, actor.submission
                    )
                    continue
                # Stop recurrence after the acknowledged first delivery, before
                # waiting for its rendered reply and fresh completion checkpoint.
                # The log schedules cleanup only; it cannot satisfy those checks.
                if timer is not None and not timer_stopped:
                    timer_stopped = stop_accepted_timer(actor, timer, caller, root / "timer.log")
                session, state = actor.current()
                if state is None:
                    continue
                if not sent:
                    if not (
                        provider.first_blocked.is_set()
                        and state.available is True
                        and state.status.value == "busy"
                        and state.safe_queue
                    ):
                        continue
                    report["stage"] = "busy-from"
                    capture_report()
                    write_incomplete_report(progress_report, progress_case, report["stage"])
                    provider.allowed = 1
                    response = call(
                        cwd,
                        caller,
                        [
                            "message",
                            wire.SEND,
                            "--from",
                            ".",
                            "--target",
                            str(target.path),
                            "--timeout",
                            DEFAULTS.timeout,
                        ],
                    )
                    assert response.stdout == "Message sent.\n"
                    report["busy_from_admitted_once"] = sent = True
                    provider.release_first.set()
                    continue
                if state.available is not True or state.status.value != "idle" or not actor.stops():
                    continue
                if not enabled:
                    if provider.main != (1 if checkpoint_only else 2) or not actor.replied(
                        wire.REPLY if checkpoint_only else wire.SEND_REPLY, session
                    ):
                        continue
                    if not actor.same_source(session):
                        continue
                    if delivery_only:
                        report["default_managed_native_delivery"] = True
                    else:
                        assert not store_for(actor).index_path.exists()
                        report["disabled_history_not_created"] = True
                    call(cwd, caller, ["sync", "--target", str(target.path), "--timeout", "3s"])
                    assert len(events(actor)) == (2 if checkpoint_only else 4)
                    if checkpoint_only:
                        provider.allowed = 1
                        actor.submission = {}
                        enabled = True
                        report["stage"] = "nested-checkpoint"
                        capture_report()
                        write_incomplete_report(progress_report, progress_case, report["stage"])
                        continue
                    provider.allowed = 2
                    response = call(
                        cwd,
                        caller,
                        [
                            "message",
                            wire.IDLE,
                            "--target",
                            str(target.path),
                            "--timeout",
                            DEFAULTS.timeout,
                        ],
                    )
                    assert response.stdout == "Message sent.\n"
                    enabled = True
                    report["stage"] = "nested-checkpoint"
                    capture_report()
                    write_incomplete_report(progress_report, progress_case, report["stage"])
                    continue
                if watch is None:
                    if provider.main != (2 if checkpoint_only else 3) or not actor.replied(
                        wire.IDLE_REPLY, session
                    ):
                        continue
                    if not delivery_only:
                        # Direct Native callbacks are lightweight. Explicit sync
                        # owns this direct-session export; the receiving managed
                        # view below proves automatic parent checkpoints.
                        call(
                            cwd,
                            caller,
                            [
                                "sync",
                                "--target",
                                str(target.path),
                                "--timeout",
                                "3s",
                                "--verbose",
                            ],
                        )
                        if len(events(actor)) != (4 if checkpoint_only else 6):
                            continue
                    if delivery_only:
                        assert store_for(actor).index_path.exists()
                    else:
                        report["nested_explicit_checkpoint_before_repeat_sync"] = True
                    if checkpoint_only:
                        before = store_for(actor).index_path.read_bytes()
                        call(
                            cwd,
                            caller,
                            ["sync", "--target", str(target.path), "--timeout", "3s", "--verbose"],
                        )
                        assert store_for(actor).index_path.read_bytes() == before
                        report["nested_public_sync_repeat_noop"] = True
                        report["primary_sid"] = session.session_id
                        actor.close_normally()
                        report["primary_reply_sources"] = actor.reply_sources
                        report["primary_native_exit"] = 0
                        assert actor.view.close() is False
                        actor = None
                        break
                    report["stage"] = "watcher"
                    capture_report()
                    write_incomplete_report(progress_report, progress_case, report["stage"])
                    actor.pretrigger_events = actor.last_read_events
                    assert len(actor.pretrigger_events) == 6
                    provider.allowed = 3
                    call(
                        cwd,
                        caller,
                        [
                            "watcher",
                            "--verbose",
                            "--message",
                            wire.WATCH,
                            "--path",
                            "*.watched",
                            "--events",
                            "created",
                            "--debounce",
                            "200ms",
                            "--max-wait",
                            "1s",
                            "--log-file",
                            str(root / "watcher.log"),
                            "--background",
                            "--target",
                            str(target.path),
                            "--timeout",
                            DEFAULTS.timeout,
                        ],
                    )
                    rows = workers(actor)
                    assert len(rows) == 1 and rows[0]["status"] == "running"
                    watch = rows[0]
                    watch_stop_floor = len(actor.stops())
                    (cwd / "trigger.watched").write_text("controlled event\n")
                    continue
                if timer is None:
                    if (
                        provider.main != 4
                        or not actor.trigger_replied(
                            wire.WATCH_REPLY, actor.view.renderer.capture()
                        )
                        or not actor.completed_idle(session, watch_stop_floor)
                    ):
                        continue
                    assert workers(actor)[0]["status"] == "running"
                    stopped(actor, watch, caller)
                    timer_stop_floor = len(actor.stops())
                    report["stage"] = "timer"
                    capture_report()
                    write_incomplete_report(progress_report, progress_case, report["stage"])
                    provider.allowed, provider.timer_started = 4, time.time()
                    call(
                        cwd,
                        caller,
                        [
                            "timer",
                            "--message",
                            wire.TIMER,
                            "--every",
                            "8s",
                            "--log-file",
                            str(root / "timer.log"),
                            "--background",
                            "--target",
                            str(target.path),
                            "--timeout",
                            DEFAULTS.timeout,
                        ],
                    )
                    rows = workers(actor)
                    assert len(rows) == 1 and rows[0]["status"] == "running"
                    timer = rows[0]
                    continue
                if (
                    provider.main == 5
                    and timer_stopped
                    and actor.trigger_replied(wire.TIMER_REPLY, actor.view.renderer.capture())
                    and actor.completed_idle(session, timer_stop_floor)
                ):
                    assert not workers(actor)
                    if delivery_only:
                        assert store_for(actor).index_path.exists()
                        report["managed_history_enabled"] = True
                    report["stage"] = "primary-exit"
                    capture_report()
                    write_incomplete_report(progress_report, progress_case, report["stage"])
                    actor.close_normally()
                    if delivery_only:
                        assert store_for(actor).index_path.exists()
                    report["stage"] = "final-sync"
                    capture_report()
                    write_incomplete_report(progress_report, progress_case, report["stage"])
                    call(cwd, caller, ["sync", "--target", str(target.path), "--timeout", "3s"])
                    actual = HARNESSES["antigravity"].read_history(
                        ReadHistoryRequest(session, duration(DEFAULTS.timeout))
                    )
                    assert actual.session.session_id == actor.sid
                    absent = verify_trigger_history(
                        actor.pretrigger_events,
                        actual.events,
                        [provider.requests[i]["facts"]["notification"] for i in (3, 4)],
                        [wire.WATCH_REPLY, wire.TIMER_REPLY],
                    )
                    assert events(actor) == actual.events
                    saved_index = json.loads(store_for(actor).index_path.read_bytes())
                    saved_losses = (
                        saved_index["sessions"]
                        .get(SourceIdentity("antigravity", actor.sid).key, {})
                        .get("source_losses", [])
                    )
                    assert_source_losses(
                        tuple(LossCounter(**value) for value in saved_losses),
                        actual.losses,
                        root / "evidence",
                    )
                    report["primary_native_canonical_events"] = len(actual.events)
                    report["final_history_after_normal_exit"] = True
                    report["persisted_native_core_equal"] = True
                    report["persisted_native_loss_counts_equal"] = True
                    report["displayed_trigger_events_not_persisted"] = absent
                    report.update(
                        watcher_and_timer_completed=True,
                        workers_stopped=True,
                        primary_sid=session.session_id,
                    )
                    report["primary_reply_sources"] = actor.reply_sources
                    report["primary_native_exit"] = 0
                    assert actor.view.close() is False
                    actor = None
                    break
            assert actor is None and report.get("primary_native_exit") == 0
            call(cwd, caller, ["stop", "--gc", "--target", str(target.path), "--timeout", "3s"])
            if not delivery_only:
                report["stage"] = "prepare-receiver"
                capture_report()
                write_incomplete_report(progress_report, progress_case, report["stage"])
                receive = root / "work/receiver"
                receive.mkdir()
                configure(root, receive, environment)
                if checkpoint_only:
                    sid, prefix = None, ()
                else:
                    sid, prefix = install_history(root, receive, environment)
                    assert sid != report["primary_sid"]
                provider.allowed = 2 if checkpoint_only else 5
                managed_environment = {
                    key: value
                    for key, value in environment.items()
                    if key
                    not in {
                        "ANTIGRAVITY_SERVER_CSRF_TOKEN",
                        "ANTIGRAVITY_CSRF_TOKEN",
                    }
                }
                actor = Actor(root, binary, managed_environment, receive, sid, managed=True)
                report["stage"] = "receiving-checkpoint"
                capture_report()
                write_incomplete_report(progress_report, progress_case, report["stage"])
                regular_enabled = False
                while True:
                    frame = actor.frame()
                    assert actor.view.status is None, (
                        "Antigravity exited before the receiving checkpoint"
                    )
                    assert not provider.refused.is_set()
                    if not frame and not actor.submission.get("submitted"):
                        continue
                    if checkpoint_only and not actor.submission.get("submitted"):
                        seed_step(
                            actor.view,
                            frame,
                            wire.IDLE if regular_enabled else wire.SEED,
                            actor.submission,
                        )
                        continue
                    session, state = actor.current()
                    if state is None or state.available is not True:
                        continue
                    if checkpoint_only:
                        assert session.session_id != report["primary_sid"]
                        if not regular_enabled:
                            if (
                                provider.main != 3
                                or not actor.replied(wire.REPLY, session)
                                or not actor.stops()
                                or not actor.same_source(session)
                            ):
                                continue
                            assert store_for(actor).index_path.exists()
                            if len(events(actor)) != 2:
                                continue
                            report["regular_original_owner_before_checkpoint_turn"] = True
                            provider.allowed = 3
                            actor.submission = {}
                            regular_enabled = True
                            continue
                    if not actor.submission.get("submitted"):
                        seed_step(actor.view, frame, wire.RECEIVE, actor.submission)
                        continue
                    if (
                        provider.main == (4 if checkpoint_only else 6)
                        and actor.replied(
                            wire.IDLE_REPLY if checkpoint_only else wire.RECEIVE_REPLY, session
                        )
                        and actor.stops()
                        and state.status.value == "idle"
                        and len(events(actor)) == (4 if checkpoint_only else 5)
                    ):
                        assert events(actor)[: len(prefix)] == prefix
                        report["regular_automatic_checkpoint_before_explicit_sync"] = True
                        receiving_sync(actor, session, receive, caller, report, capture_report)
                        actor.close_normally()
                        report["receiving_reply_sources"] = actor.reply_sources
                        report["receiving_native_exit"] = 0
                        assert actor.view.close() is False
                        actor = None
                        break
                assert actor is None and report.get("receiving_native_exit") == 0
            assert (
                provider.main == (4 if checkpoint_only else 5 if delivery_only else 6)
                and not provider.rejected
            )
            report.update(result="passed", stage="complete")
        except Exception as error:
            report["command_observation"] = getattr(error, "observation", {})
            report.update(
                result="failed",
                error_type=type(error).__name__,
                error_line=traceback.extract_tb(error.__traceback__)[-1].lineno,
                error_file=Path(traceback.extract_tb(error.__traceback__)[-1].filename).name,
            )
        finally:
            capture_report()
            observed_at = time.monotonic()
            provider.release_first.set()
            report["failure_observation"] = {
                **report.get("command_observation", {}),
                "setup_ms": int(
                    ((observed_at if active_started is None else active_started) - setup_started)
                    * 1000
                ),
                "active_ms": int((observed_at - active_started) * 1000)
                if active_started is not None
                else None,
                "provider_main": provider.main,
                "provider_aux": provider.aux,
                "provider_responses_written": len(provider.written_turns),
                "provider_response_write_errors": len(provider.failed_writes),
                "provider_refused_count": len(provider.rejected),
            }
            report["failure_observation"].update(
                {"refusal_" + key: value for key, value in provider.last_refusal.items()}
            )
            if actor is not None:
                last_probe = locals().get("state")
                available = getattr(last_probe, "available", None)
                phase = getattr(getattr(last_probe, "status", None), "value", None)
                report["failure_observation"].update(
                    {
                        "registration_present": actor.target.path.exists(),
                        "probe_observed": locals().get("state") is not None,
                        "native_available": available is True,
                        "native_unknown": available is None,
                        "native_idle": phase == "idle",
                        "native_busy": phase == "busy",
                        "history_read_error": actor.read_error,
                        "history_read_calls": actor.read_calls,
                        "history_read_result": actor.read_result,
                        "history_read_events": actor.read_events,
                        "native_exited": actor.view.status is not None,
                        **getattr(actor, "exit_observation", {}),
                    }
                )
            if actor is not None and not checkpoint_only:
                observed = {
                    **report["failure_observation"],
                    "provider_watch_response_written": 3 in provider.written_turns,
                    "watcher_started": watch is not None,
                    "timer_started": timer is not None,
                }
                observed.update(timer_log_facts(root / "timer.log"))
                with suppress(Exception):
                    rows = workers(actor)
                    observed["worker_records"] = len(rows)
                    observed["worker_running"] = sum(row["status"] == "running" for row in rows)
                log = root / "watcher.log"
                if log.is_file() and log.stat().st_size <= 65536:
                    lines = log.read_text(errors="replace").splitlines()
                    observed.update(watcher_log_facts(lines))
                observed.update(actor.watch_facts)
                observed["native_step_read_failed"] = True
                with suppress(Exception):
                    database = (
                        Path(environment["HOME"])
                        / ".gemini/antigravity-cli/conversations"
                        / (actor.sid + ".db")
                    )
                    observed.update(stored_step_facts(database, wire.WATCH_REPLY))
                    observed["native_step_read_failed"] = False
                report["failure_observation"] = observed
            if actor is not None:
                (root / "evidence/last-screen.txt").write_text(getattr(actor, "last_frame", ""))
                native_logs = Path(environment["HOME"]) / ".gemini/antigravity-cli/log"
                managed_errors = {"status_unverified": 0, "checkpoint_unverified": 0}
                for log in [
                    *native_logs.glob("*.log"),
                    *root.glob("managed-*.stderr"),
                    *root.glob("status.stderr"),
                ]:
                    if log.stat().st_size <= 2 * 1024**2:
                        text = log.read_text(errors="replace")
                        managed_errors["status_unverified"] += text.count(
                            "git-harness: Antigravity native observation/registration is unverified"
                        )
                        managed_errors["checkpoint_unverified"] += text.count(
                            "git-harness: Antigravity completed-turn checkpoint is unverified"
                        )
                managed_results = []
                for path in sorted([*root.glob("managed-*.stderr"), *root.glob("status.stderr")]):
                    facts = []
                    for line in path.read_text(errors="replace").splitlines():
                        prefix = "git-harness: Antigravity checkpoint skipped: "
                        skipped = line.removeprefix(prefix)
                        if line.startswith(prefix) and skipped in {
                            "turn_not_complete",
                            "owned_run",
                            "unpaired_event",
                            "older_callback",
                            "worker_mode",
                            "history_disabled",
                            "current_not_idle",
                        }:
                            facts.append({"skipped": skipped})
                        prefix = "git-harness: Antigravity checkpoint synchronized: added="
                        if line.startswith(prefix) and line.removeprefix(prefix).isdigit():
                            facts.append({"appended": int(line.removeprefix(prefix))})
                    managed_results.append({"wrapper": path.stem, "facts": facts})
                report["managed_results"] = managed_results
                report["managed_error_counts"] = managed_errors
                status_facts = []
                status_log = root / "status.stderr"
                if status_log.exists() and status_log.stat().st_size <= 2 * 1024**2:
                    for line in status_log.read_text(errors="replace").splitlines():
                        for prefix in (
                            "git-harness: Antigravity status callback: ",
                            "git-harness: Antigravity native observation/registration "
                            "is unverified: ",
                        ):
                            if line.startswith(prefix):
                                fact = json.loads(line.removeprefix(prefix))
                                assert set(fact) in (
                                    {"pid", "stage", "result"},
                                    {"pid", "stage", "error", "site", "budget_expired"},
                                    {
                                        "pid",
                                        "stage",
                                        "error",
                                        "site",
                                        "budget_expired",
                                        "caller",
                                        "observe",
                                    },
                                )
                                status_facts.append(fact)
                report["status_callback_facts"] = status_facts
                report["failure_observation"].update(callback_failure_facts(status_facts))
                with suppress(Exception):
                    report["final_read_facts"] = read_facts(
                        psutil.Process(actor.native.pid), actor.cwd
                    )
                report["actor"] = {
                    "reply_sources": actor.reply_sources,
                    "sid": actor.sid,
                    "pid": actor.native.pid,
                    "birth": actor.native.created_at,
                    "consent_actions": actor.actions,
                    "submission": actor.submission,
                    "cursor": actor.view.renderer.cursor(),
                    "stop_count": len(actor.stops()),
                    "canonical_event_count": len(events(actor)),
                }
                report["failure_observation"].update(
                    {
                        "idle_reply": wire.IDLE_REPLY in actor.reply_sources,
                        "core_events": report["actor"]["canonical_event_count"],
                        "pending_stop": report.get("final_read_facts", {}).get(
                            "pending_stop_present"
                        ),
                        "status_errors": managed_errors["status_unverified"],
                        "checkpoint_errors": managed_errors["checkpoint_unverified"],
                    }
                )
                with suppress(Exception):
                    call(
                        actor.cwd,
                        caller,
                        ["stop", "--target", str(actor.target.path), "--timeout", "3s"],
                    )
                report["forced"] = actor.view.close()
            report["provider"] = {
                "main": provider.main,
                "aux": provider.aux,
                "requests": provider.requests,
                "rejected": provider.rejected,
            }
    write_report(root, report)
    write_incomplete_report(
        progress_report,
        progress_case,
        "controller-return",
        controller={"result": report["result"], "root_pid": os.getpid()},
    )
    return 0 if report["result"] == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(
        main(
            Path(sys.argv[1]),
            Path(sys.argv[2]).resolve(),
            checkpoint_only="--checkpoint-only" in sys.argv[3:],
            delivery_only="--delivery-only" in sys.argv[3:],
            progress_report=(
                Path(sys.argv[sys.argv.index("--progress-report") + 1])
                if "--progress-report" in sys.argv[3:]
                else None
            ),
        )
    )
