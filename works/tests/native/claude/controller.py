"""Finite actual installed Core scenario. Never patches adapters or native facts."""

import base64
import hashlib
import importlib.util
import io
import json
import os
import re
import shlex
import shutil
import stat
import subprocess
import sys
import tempfile
import threading
import time
import traceback
from contextlib import suppress
from pathlib import Path

import psutil

import git_harness
from git_harness.errors import GitHarnessError
from git_harness.harnesses import HARNESSES
from git_harness.harnesses.base import ProbeRequest
from git_harness.harnesses.claude import read_context
from git_harness.harnesses.claude.storage import _regular_file, native_home
from git_harness.history import (
    EventKind,
    HistoryStore,
    MessageContent,
    Role,
    chronological_union,
    event_record,
)
from git_harness.invocation import installed_invocation
from git_harness.processes import (
    ProcessIdentity,
    _record,
    _worker_state,
    read_workers,
    stop_captured_workers,
)
from git_harness.session import (
    Target,
    action_endpoints,
    atomic_json,
    current_session,
    process_alive,
    process_descends,
    read_registration,
    same_native_recipient,
    same_registration,
)

# Test support only; product imports above retain their installed origin.
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from git_harness.defaults import DEFAULTS  # noqa: E402
from git_harness.validation import duration  # noqa: E402
from tests.native.claude.failure_projection import (  # noqa: E402
    _consent_region,
    closed_owned_startup_warning,
    frame_facts,
    metadata_facts,
    observe,
    observe_cli,
    observe_timeout,
    resume_history_facts,
)

DEFAULT_TIMEOUT = duration(DEFAULTS.timeout)
DIAGNOSTIC_LIMIT = 2 * 1024 * 1024

_spec = importlib.util.spec_from_file_location(
    "task012_probe_observer", Path(__file__).with_name("owned_probe_observer.py")
)
_probe_observer = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_probe_observer)

PAYLOAD = "TASK012_CORE_世界\nexact second line"
UNSENT = "TASK012_UNSENT"
FIXED = "TASK012_FIXED_REPLY"
RESUME_PAYLOAD = "TASK100_RESUMED_CHANNEL_世界\nexact resumed line"
RESUME_FIXED = "TASK100_RESUMED_CHANNEL_REPLY"
_MANAGED_MCP_OPTIONS = (
    "Use this MCP server",
    "Use this and all future MCP servers in this project",
    "Continue without using this MCP server",
)
_MANAGED_MCP_FOOTERS = (
    "Enter to confirm · Esc to cancel",
    "enter to confirm · esc to reject",
)
_CORE_STDERR_ENTRY = """import runpy, sys
from contextlib import redirect_stderr
with open(sys.argv.pop(1), 'a', encoding='utf-8', buffering=1) as errors:
    with redirect_stderr(errors):
        runpy._run_module_as_main('git_harness')
"""


def captured_launch(target, core, home, expected_sid=None):
    """One actual installed helper beneath the captured Core, for fixture input only."""
    from git_harness.harnesses.claude.history import session_id

    if process_alive(core) is not True:
        return None
    parent = psutil.Process(core.pid)
    if ProcessIdentity(parent.pid, parent.create_time()) != core:
        return None
    prefix = installed_invocation(module="git_harness.harnesses.claude.launch")
    runtime_image = parent.exe()
    client = shutil.which("claude")
    if client is None:
        return None
    client = Path(client).resolve(strict=True)
    matches = []
    for child in parent.children():
        try:
            identity = ProcessIdentity(child.pid, child.create_time())
            arguments = tuple(child.cmdline())
            if (
                len(arguments) != len(prefix) + 5
                or arguments[0] not in {prefix[0], runtime_image}
                or arguments[1 : len(prefix)] != tuple(prefix[1:])
            ):
                continue
            selected, cwd, binary, sid, mode = arguments[len(prefix) :]
            if (
                selected != str(target.path)
                or cwd != str(target.launch_directory)
                or Path(binary) != client
                or session_id(sid) != sid
                or (expected_sid is not None and sid != expected_sid)
                or mode != ("resume" if expected_sid is not None else "new")
                or Path(child.cwd()).resolve(strict=True) != target.launch_directory
                or not Path(child.exe()).samefile(runtime_image)
                or child.uids().real != os.geteuid()
                or native_home(child.environ()) != home
                or child.ppid() != core.pid
                or process_alive(identity) is not True
            ):
                continue
            matches.append(identity)
        except (OSError, ValueError, KeyError, GitHarnessError, psutil.Error):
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


def _core_launch_capture(arguments, path):
    path.touch(mode=0o600, exist_ok=False)
    # Redirect Python's object only: inherited fd2 remains the original TTY.
    return [*arguments[:3], "-c", _CORE_STDERR_ENTRY, str(path), *arguments[5:]]


def _with_pty_pump(view, callback, *arguments):
    """Use the accepted Pi fixture pattern while this single CLI root waits."""
    if view is None:
        return callback(*arguments)
    done = threading.Event()
    outcome = []

    def invoke():
        try:
            outcome.append((True, callback(*arguments)))
        except BaseException as error:
            outcome.append((False, error))
        finally:
            done.set()

    worker = threading.Thread(target=invoke, name="claude-fixture-call")
    worker.start()
    pump_error = None
    try:
        while not done.is_set():
            if view.status is None and view.master >= 0:
                view.pump()
            else:
                done.wait(0.02)
    except Exception as error:
        pump_error = error
    finally:
        worker.join()
    succeeded, value = outcome[0]
    if not succeeded:
        raise value
    if pump_error is not None:
        raise pump_error
    return value


def _message_command(arguments, directory):
    """Wait for this CLI root, not descendant pipe EOF; keep its process group."""
    failure = None
    try:
        with (
            tempfile.TemporaryFile(dir=directory) as output,
            tempfile.TemporaryFile(dir=directory) as errors,
        ):
            try:
                result = subprocess.run(
                    arguments, stdout=output, stderr=errors, text=True, input=""
                )
            except BaseException as error:
                failure = error
            stdout = stderr = None
            try:
                output_size, error_size = (
                    os.fstat(output.fileno()).st_size,
                    os.fstat(errors.fileno()).st_size,
                )
                stdout = os.pread(output.fileno(), output_size, 0)
                stderr = os.pread(errors.fileno(), error_size, 0)
                if len(stdout) != output_size or len(stderr) != error_size:
                    raise OSError("CLI capture snapshot is incomplete")
            except Exception:
                if failure is None:
                    raise
            if failure is not None:
                if isinstance(failure, subprocess.TimeoutExpired):
                    if stdout is not None:
                        failure.output = stdout
                    if stderr is not None:
                        failure.stderr = stderr
                raise failure
            result.stdout = io.TextIOWrapper(io.BytesIO(stdout)).read()
            result.stderr = io.TextIOWrapper(io.BytesIO(stderr)).read()
            return result
    except BaseException as error:
        if failure is not None and error is not failure:
            raise failure from failure.__cause__
        raise


def managed_mcp_selection(text, state=None):
    """Recognize only the observed generated-project managed-server consent."""
    lines = [line.strip() for line in text.splitlines()]
    options = _MANAGED_MCP_OPTIONS
    if state is not None:
        with suppress(Exception):
            counts = [
                sum(line.removeprefix("❯ ") == option for line in lines) for option in options
            ]
            observe(
                state,
                **{
                    key: count if 0 <= count <= 40 else None
                    for (key, count) in zip(
                        ("mcp_option_one_count", "mcp_option_two_count", "mcp_option_three_count"),
                        counts,
                        strict=True,
                    )
                },
            )
            observe(state, mcp_consent_region=_consent_region(text.splitlines()))
    if [line for line in lines if line.startswith("New MCP server found in this project:")] != [
        "New MCP server found in this project: git-harness"
    ]:
        raise RuntimeError("unexpected MCP consent server")
    rows = [line.removeprefix("❯ ") for line in lines]
    if any(rows.count(option) != 1 for option in options):
        raise RuntimeError("unexpected MCP consent options")
    selected = [i for (i, option) in enumerate(options) if "❯ " + option in lines]
    if len(selected) != 1:
        raise RuntimeError("unverified MCP consent selection")
    return selected[0]


def _incomplete_managed_mcp(text):
    lines = [line.strip() for line in text.splitlines()]
    header = "New MCP server found in this project: git-harness"
    if [line for line in lines if line.startswith("New MCP server found in this project:")] != [
        header
    ]:
        return False
    rows, other, selected = [], [], []
    for line in lines[lines.index(header) + 1 :]:
        if not line or line in _MANAGED_MCP_FOOTERS:
            continue
        option = line.removeprefix("❯ ")
        if option not in _MANAGED_MCP_OPTIONS:
            other.append(line)
            continue
        rows.append(option)
        if line.startswith("❯ "):
            selected.append(option)
    # Only the pinned generated disclaimer may accompany incomplete option rows.
    if " ".join(other) not in (
        "",
        "MCP servers may execute code or access system resources. All tool calls require approval. "
        "Learn more in the MCP documentation.",
    ):
        return False
    counts = [rows.count(option) for option in _MANAGED_MCP_OPTIONS]
    return (
        all(count <= 1 for count in counts)
        and any(count == 0 for count in counts)
        and selected in ([], [_MANAGED_MCP_OPTIONS[2]])
    )


def decline_managed_mcp(text, state, keys):
    try:
        selected = managed_mcp_selection(text, state)
    except RuntimeError as error:
        if error.args == ("unexpected MCP consent options",) and _incomplete_managed_mcp(text):
            return False  # Obtain a fresh frame with the existing process/error checks.
        raise
    if selected != 2:
        raise RuntimeError("optional managed MCP decline is not freshly selected")
    if not state.get("mcp_declined", False):
        keys("decline-optional-managed-mcp-server", "Enter")
        state["mcp_declined"] = True


def managed_mcp_consent(text, case):
    """Ordinary fixture uses scoped native settings; imported keeps its scope."""
    if getattr(case, "case", None) == "ordinary":
        raise RuntimeError("generated project MCP approval did not apply")
    return decline_managed_mcp(text, case.state, case.keys)


def composer_facts(row):
    """Only geometry and literal structural predicates, never screen text."""
    from git_harness.harnesses.claude.composer import _FOOTERS

    lines = row["text"].splitlines()
    fields = row["fields"]
    return {
        "screen_rows": len(lines),
        "screen_width": int(fields[5]),
        "screen_height": int(fields[6]),
        "screen_cursor_x": int(fields[3]),
        "screen_cursor_y": int(fields[4]),
        "composer_upper_border": len(lines) == 40 and lines[36] == "─" * 120,
        "composer_empty_prompt": len(lines) == 40 and lines[37] == "❯\u00a0",
        "composer_lower_border": len(lines) == 40 and lines[38] == "─" * 120,
        "composer_known_footer": bool(lines) and lines[-1] in _FOOTERS,
        "composer_footer_characters": len(lines[-1]) if lines else 0,
    }


def resumed_content_visible(text):
    lines = text.splitlines()
    parts = PAYLOAD.split("\n")
    rendered = ["❯ " + parts[0], *["  " + part for part in parts[1:]]]
    return any(marker + FIXED in lines for marker in ("● ", "⏺ ")) and any(
        lines[index : index + len(rendered)] == rendered for index in range(len(lines))
    )


def same_process(pid, birth):
    try:
        return psutil.Process(pid).create_time() == birth
    except psutil.NoSuchProcess:
        return False
    except psutil.AccessDenied:
        return None


def normal_exit_ready(fields):
    """PTY closure can precede waitpid; only an explicit normal zero is success."""
    assert isinstance(fields, list) and len(fields) == 9, "missing pane exit fields"
    assert all(isinstance(value, str) for value in fields), "malformed pane exit fields"
    assert fields[1] in {"0", "1"}, "malformed pane dead flag"
    status, signal = fields[2], fields[8]
    if signal:
        assert re.fullmatch(r"(?:SIG)?[A-Z][A-Z0-9]{0,15}", signal), "malformed pane signal"
        raise AssertionError("native/helper/Core terminated by signal " + signal)
    if not status:
        return False
    assert status.isascii() and status.isdigit() and len(status) <= 3, "malformed pane status"
    assert int(status) <= 255 and fields[1] == "1", "malformed final pane status"
    assert status == "0", "native/helper/Core did not exit cleanly"
    return True


def owned_startup_failed(target, state=None):
    """Observe the permanent marker and an optional closed retained refusal."""
    if state is not None:
        state.get("failure_observation", {}).pop("retained_owned_startup_warning", None)
    path = target.path.parent / "diagnostics.log"
    with suppress(OSError):
        flags = os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW
        with os.fdopen(os.open(path, flags), "rb") as stream:
            status = os.fstat(stream.fileno())
            if stat.S_ISREG(status.st_mode):
                stream.seek(max(0, status.st_size - DIAGNOSTIC_LIMIT))
                raw = stream.read(DIAGNOSTIC_LIMIT)
                marker = b"git-harness: Claude owned startup did not confirm init"
                lines = [line for line in raw.splitlines() if marker in line]
                if lines and state is not None:
                    warning = closed_owned_startup_warning(lines[-1].decode("utf-8", "replace"))
                    if warning is not None:
                        state.setdefault("failure_observation", {})[
                            "retained_owned_startup_warning"
                        ] = warning
                return marker in raw
    return False


def refuse_foreign_capture(target, native, timeout, *, pump=None):
    """Actual current lookup, then an intentionally mismatched expected recipient."""
    from dataclasses import replace

    from git_harness.delivery import DeliveryStatus, deliver

    foreign = native.session_id[:-1] + ("0" if native.session_id[-1] != "0" else "1")
    before = read_registration(target)
    result = _with_pty_pump(
        pump,
        lambda: deliver(
            target,
            "FOREIGN_RECIPIENT_MUST_NOT_SUBMIT",
            HARNESSES,
            timeout,
            expected_session=replace(native, session_id=foreign),
        ),
    )
    assert result.status is DeliveryStatus.UNAVAILABLE
    assert result.reason == "captured Native recipient changed"
    assert read_registration(target) == before


def require_channel_pair(
    events, native, payload, reply, *, source, output=None, prefix_matches=True, state=None
):
    from tests.native.claude.capsule import inbox_user, inbox_user_facts

    user = (
        events[0].content.text if events and isinstance(events[0].content, MessageContent) else ""
    )
    user_matches = inbox_user(user, payload)
    expected = tuple(
        (EventKind.MESSAGE, role, MessageContent(text), "claude", native.session_id)
        for role, text in ((Role.USER, user), (Role.ASSISTANT, reply))
    )
    actual = tuple(
        (
            event.kind,
            event.role,
            event.content,
            event.provenance.harness,
            event.provenance.session_id,
        )
        for event in events
    )
    source_matches = (
        source is not None and source.harness == "claude" and source.session_id == native.session_id
    )
    try:
        assert native.harness == "claude", "captured harness"
        assert user_matches, "Inbox USER envelope"
        assert source_matches, "saved source identity"
        assert prefix_matches is True, "saved prior prefix"
        assert actual == expected, "exact saved pair"
    except AssertionError:
        if state is not None:
            with suppress(Exception):
                state.setdefault("failure_observation", {}).update(
                    pair_event_count=min(len(events), 1_000_000),
                    pair_first_message=bool(events and events[0].kind is EventKind.MESSAGE),
                    pair_first_user=bool(events and events[0].role is Role.USER),
                    **inbox_user_facts(user, payload),
                )
        if output is not None:
            # Existing failed-case private retention only; never copy event text or IDs.
            with suppress(Exception):
                rows = []
                for observed, wanted in zip(actual, expected, strict=False):
                    text = observed[2].text if isinstance(observed[2], MessageContent) else None
                    rows.append(
                        {
                            "matches": [
                                left == right for left, right in zip(observed, wanted, strict=True)
                            ],
                            "actual_text_length": len(text) if text is not None else None,
                            "actual_text_sha256": hashlib.sha256(text.encode()).hexdigest()
                            if text is not None
                            else None,
                            "expected_text_length": len(wanted[2].text),
                            "expected_text_sha256": hashlib.sha256(
                                wanted[2].text.encode()
                            ).hexdigest(),
                        }
                    )
                atomic_json(
                    output / "canonical-comparison.private.json",
                    {
                        "expected_count": len(expected),
                        "actual_count": len(actual),
                        "source_matches": source_matches,
                        "user_matches": user_matches,
                        "prefix_matches": prefix_matches is True,
                        "rows": rows,
                    },
                )
        raise


def retained_user_facts(raw, sid, payload):
    """Closed predicates from the one retained source, independent of admission."""
    from git_harness.harnesses.claude.history import _json
    from git_harness.harnesses.claude.history import session_id as record_id
    from git_harness.history import HistoryConflict

    assert isinstance(payload, str) and payload and len(raw) <= 4 * 1024 * 1024
    assert raw.endswith(b"\n"), "incomplete selected Native record"
    candidates = []
    for line in raw.splitlines():
        record = _json(line)
        assert isinstance(record, dict)
        if record.get("sessionId") != sid:
            continue
        message = record.get("message")
        content = message.get("content") if isinstance(message, dict) else None
        texts = (
            [content]
            if isinstance(content, str)
            else [
                block["text"]
                for block in content
                if isinstance(block, dict)
                and block.get("type") == "text"
                and isinstance(block.get("text"), str)
            ]
            if isinstance(content, list)
            else []
        )
        if any(payload in text for text in texts):
            candidates.append(record)
    users, assistants, other, identities, unknown_identities = [], 0, 0, [], 0
    for record in candidates:
        message = record["message"]
        if record.get("type") == "user" and message.get("role") == "user":
            users.append(record)
        elif record.get("type") == "assistant" and message.get("role") == "assistant":
            assistants += 1
        else:
            other += 1
        try:
            identities.append(record_id(record.get("uuid")))
        except HistoryConflict:
            unknown_identities += 1
    unique_identities = set(identities)
    facts = {
        "native_candidate_count": min(len(candidates), 1_000_000),
        "native_candidate_user_count": min(len(users), 1_000_000),
        "native_candidate_assistant_count": min(assistants, 1_000_000),
        "native_candidate_other_count": min(other, 1_000_000),
        "native_candidate_uuid_count": min(len(unique_identities), 1_000_000),
        "native_candidate_unknown_uuid_count": min(unknown_identities, 1_000_000),
        "native_candidate_duplicate_uuid": len(identities) != len(unique_identities),
    }
    if len(users) != 1:
        return facts
    record = users[0]  # Exactly one structural USER; never choose among ambiguous users.
    message = record.get("message")
    origin = record.get("origin")
    origin = origin if isinstance(origin, dict) else {}
    content = message.get("content") if isinstance(message, dict) else None
    birth = origin.get("verifiedPeerProcStart")
    sender = origin.get("from")
    facts.update(
        native_candidate_message=isinstance(message, dict),
        native_candidate_user=record.get("type") == "user",
        native_candidate_meta=record.get("isMeta") is True,
        native_candidate_role_user=isinstance(message, dict) and message.get("role") == "user",
        native_candidate_content_string=isinstance(content, str),
        native_candidate_content_nonempty=isinstance(content, str) and bool(content.strip()),
        native_candidate_peer=origin.get("kind") == "peer",
        native_candidate_from_valid=isinstance(sender, str)
        and bool(sender.strip())
        and "\0" not in sender,
        native_candidate_pid_valid=type(origin.get("verifiedPeerPid")) is int
        and origin["verifiedPeerPid"] > 0,
        native_candidate_birth_present="verifiedPeerProcStart" in origin,
        native_candidate_birth_string=isinstance(birth, str),
        native_candidate_birth_nonempty=isinstance(birth, str) and bool(birth.strip()),
        native_candidate_birth_nul_free=isinstance(birth, str) and "\0" not in birth,
        native_candidate_birth_ascii=isinstance(birth, str) and birth.isascii(),
        native_candidate_birth_decimal=isinstance(birth, str) and birth.isdecimal(),
        native_candidate_turn_peer=record.get("turnOrigin") == "peer",
        native_candidate_prompt_system=record.get("promptSource") == "system",
        native_candidate_sidechain=record.get("isSidechain") is True,
        native_candidate_summary=record.get("isCompactSummary") is True,
        native_candidate_transcript_only=record.get("isVisibleInTranscriptOnly") is True,
    )
    return facts


def retain_closed_native_history(
    native, snapshot, baseline, home, output, *, payload=None, state=None
):
    """One selected failed source only, before the existing private archive/cleanup."""
    from dataclasses import asdict

    from git_harness.harnesses.claude import read_context, storage
    from git_harness.history import SourceIdentity

    source = SourceIdentity(native.harness, native.session_id)

    def basis(value):
        if value is None:
            return None
        record = value.sessions.get(source.key)
        return {
            "source": asdict(value.source) if value.source else None,
            "boundary": asdict(value.boundary),
            "checkpoint": None
            if record is None
            else {
                "cursor": asdict(record.cursor),
                "boundary": asdict(record.boundary),
                "history_context": record.history_context,
            },
        }

    details = {
        "native_source": asdict(source),
        "launch_directory": str(native.launch_directory),
        "history_context": native.history_context,
        "current": basis(snapshot),
        "baseline": basis(baseline),
    }
    raw = None
    try:
        assert native.harness == "claude" and native.owner is not None
        assert process_alive(native.owner.process) is False
        assert read_context.home(native) == home
        assert home.stat().st_uid == os.geteuid()
        relative = storage._relative({}, native.launch_directory, native.session_id)
        path = storage._locate(native, home, relative)
        details["selected_native_path"] = str(path)
        with storage._regular_file(path) as stream:
            before = os.fstat(stream.fileno())
            assert before.st_uid == os.geteuid()
            candidate = stream.read(4 * 1024 * 1024 + 1)
            after = os.fstat(stream.fileno())
        if len(candidate) > 4 * 1024 * 1024:
            raise ValueError("selected native evidence exceeds existing transcript bound")
        if len(candidate) != before.st_size:
            raise ValueError("selected native evidence read was incomplete")
        current = path.stat()

        def identity(info):
            return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns)

        if identity(before) != identity(after) or identity(after) != identity(current):
            raise ValueError("selected native evidence changed during read")
        raw = candidate
    except Exception as error:
        details["native_read_error_type"] = type(error).__name__
    destination = output / "closed-native-history.private"
    destination.mkdir(mode=0o700)

    def write(name, value):
        descriptor = os.open(destination / name, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(value)

    if raw is not None:
        write("native.jsonl", raw)
        if payload is not None and isinstance(state, dict):
            with suppress(Exception):
                state.setdefault("failure_observation", {}).update(
                    retained_user_facts(raw, native.session_id, payload)
                )
    write("basis.json", json.dumps(details).encode())


def native_project_config(home, environment):
    """Native's documented default/custom decision location, never a write target."""
    selected = native_home(environment)
    assert home.is_absolute() and home.resolve() == home and selected == home
    parent = Path(environment["HOME"])
    assert parent.is_absolute() and parent.resolve() == parent and parent.is_dir()
    assert parent.stat().st_uid == os.geteuid() and home.stat().st_uid == os.geteuid()
    if "CLAUDE_CONFIG_DIR" in environment:
        explicit = Path(environment["CLAUDE_CONFIG_DIR"])
        assert explicit == home and explicit.resolve() == explicit
        return home / ".claude.json"
    assert home == parent / ".claude"
    return parent / ".claude.json"


def prepare_native_project(target, home, output):
    """Native owns fresh project trust before product configuration or messages."""
    from git_harness.harnesses.claude import metadata
    from tests.native.claude.channel_controller import Scenario as Consent
    from tests.native.claude.channel_controller import View, process_alive

    cwd = target.launch_directory
    native_config = native_project_config(home, os.environ)
    for folder in (cwd, home, Path(os.environ["HOME"])):
        assert folder.is_dir() and folder.resolve() == folder
        assert folder.stat().st_uid == os.geteuid()
    for path in (target.path, cwd / ".mcp.json", cwd / ".claude", native_config):
        assert not path.exists() and not path.is_symlink()
    wire = json.loads(Path(__file__).with_name("wire.json").read_text())
    assert os.environ["ANTHROPIC_MODEL"] == wire["model"]
    gateway = json.loads((home / "settings.json").read_text())
    assert gateway["forceLoginMethod"] == "gateway"
    assert gateway["forceLoginGatewayUrl"] == os.environ["ANTHROPIC_BASE_URL"]
    output.mkdir(mode=0o700)
    binary = Path(shutil.which("claude")).resolve()
    case = Consent(output, str(binary))
    case.target = target

    class ExistingTrustStop(View):
        def screen(self):
            frame = super().screen()
            selected = output / "screen-select-only-generated-workspace.txt"
            if (
                "trust" in getattr(case, "onboard_steps", set())
                and selected.is_file()
                and frame
                and frame == selected.read_text()
            ):
                raise RuntimeError("same trust state after one confirmation; STOP")
            return frame

    deadline = time.monotonic() + DEFAULT_TIMEOUT
    original_remaining = case.remaining

    def remaining(*args):
        if time.monotonic() >= deadline:
            raise TimeoutError("native project preparation deadline expired")
        return original_remaining(*args)

    case.remaining = remaining
    failure = None
    try:
        case.view = ExistingTrustStop([str(binary)], dict(os.environ), cwd)
        assert case.onboard(ordinary=True) is True and "trust" in case.onboard_steps
        process = psutil.Process(case.view.pid)
        assert process.create_time() == case.view.birth
        assert Path(process.exe()).resolve() == binary
        assert process.cwd() == str(cwd) and process.uids().real == os.geteuid()
        observation = None
        while observation is None:
            remaining()
            case.view.pump()
            assert case.view.status is None
            try:
                home_fd = metadata._directory(home)
                try:
                    sessions_fd = metadata._directory("sessions", parent=home_fd)
                    try:
                        raw, _ = metadata._read_snapshot(sessions_fd, f"{case.view.pid}.json")
                    finally:
                        os.close(sessions_fd)
                finally:
                    os.close(home_fd)
                sid = json.loads(raw)["sessionId"]
                observation = metadata.observe(home, case.view.pid, sid, cwd)
            except (OSError, ValueError, KeyError, metadata.MetadataUnknown):
                continue
        assert observation.status == "idle"
        case.action("type-native-exit", b"/exit")
        case.wait(lambda: "❯/exit" in "".join(case.view.screen().split()))
        case.action(
            "submit-native-exit", b"\r", expected=lambda frame: "❯/exit" in "".join(frame.split())
        )
        while case.view.status is None:
            remaining()
            case.view.pump()
        assert case.view.status == 0 and not process_alive(case.view.pid, case.view.birth)
        assert not target.path.exists()
        assert native_config.is_file() and not native_config.is_symlink()
        decision = native_config.read_bytes()
        assert json.loads(decision)["projects"][str(cwd)]["hasTrustDialogAccepted"] is True
        case.report.update(result="passed", native_exit=0, descriptor_absent=True)
        return sid, decision
    except BaseException as error:
        failure = error
        case.report.update(result="failed", error_type=type(error).__name__)
        raise
    finally:
        try:
            if case.view is not None:
                forced = case.view.close()
                case.report["forced_cleanup"] = forced
                if failure is None:
                    assert not forced
        except Exception as error:
            if failure is None:
                raise
            failure.add_note("Native preparation cleanup also raised " + type(error).__name__)
        finally:
            case.save()


class Scenario:
    case = "ordinary"

    def __init__(self):
        self.started = time.monotonic()
        self.output = Path(sys.argv[1]).resolve()
        self.target = Target(Path.cwd() / "owned-recipient.json", Path.cwd())
        self.adapter = HARNESSES["claude"]
        self.home = native_home(os.environ)
        self.socket = None
        self.known = {}
        self.previous = None
        self.pane = None
        self.client = None
        self.launch_started = self.started
        self.state = {
            "scope": "one fresh Core turn, one cold resume/clear, original finalization",
            "actions": [],
            "cli": [],
            "views": [],
            "forced_cleanup": False,
        }

    def remaining(self, maximum):
        if (self.output / "unexpected-request").exists():
            raise RuntimeError("unknown mock request; stop case")
        return maximum

    def tmux(self, *args, data=None, create=False):
        result = subprocess.run(
            ["tmux", *([] if create else ["-N"]), "-S", self.socket, *args],
            input=data,
            text=True,
            capture_output=True,
        )
        if result.returncode:
            raise RuntimeError("private tmux operation failed: " + result.stderr)
        return result.stdout

    def track(self, pid, expected_birth=None):
        process = psutil.Process(pid)
        birth = process.create_time()
        if expected_birth is not None and birth != expected_birth:
            raise RuntimeError("owned fixture process birth changed")
        if pid in self.known and self.known[pid] != birth:
            raise RuntimeError("known test PID reused")
        if pid not in self.known and len(self.known) >= 256:
            raise RuntimeError("owned fixture identity bound exceeded")
        self.known[pid] = birth

    def capture_metadata(self, until, *, startup=False):
        """Private owned snapshot; startup counts cover tracked identities, not a census."""
        paths = [
            ("registration", self.target.path),
            ("owners", self.target.runtime_directory / "owners.json"),
        ]
        paths += [
            ("native-pid-" + str(pid), self.home / "sessions" / (str(pid) + ".json"))
            for pid in self.known
        ]
        row = {
            "phase": getattr(self, "phase", None),
            "elapsed": time.monotonic() - self.started,
            "processes": [],
            "files": [],
        }
        if startup:
            facts = {"complete": False}
            association = {"native": []}
            try:
                core = ProcessIdentity(self.pane, self.known[self.pane])
                helper = captured_launch(self.target, core, self.home, self.expected_launch_sid())
                child = {"pid": helper.pid, "created_at": helper.created_at} if helper else None
                association["child"] = child
                facts["launch_present"] = helper is not None
                expected = shutil.which("claude")
                if expected is None:
                    raise ValueError("fixture executable is unavailable")
                expected = Path(expected).resolve(strict=True)
                for pid, birth in self.known.items():
                    if time.monotonic() >= until:
                        raise TimeoutError("existing metadata capture budget exhausted")
                    try:
                        process = psutil.Process(pid)
                        if (
                            process.create_time() != birth
                            or Path(process.exe()).resolve() != expected
                        ):
                            continue
                        environment = process.environ()
                        actual_home = native_home(environment)
                        actual_cwd = Path(process.cwd())
                        item = {
                            "pid": pid,
                            "created_at": birth,
                            "parent_pid": process.ppid(),
                            "child_match": child == {"pid": pid, "created_at": birth},
                            "parent_match": bool(child)
                            and process.ppid() == child["pid"]
                            and same_process(child["pid"], child["created_at"]) is True,
                            "home": str(actual_home),
                            "cwd": str(actual_cwd),
                            "home_match": actual_home == self.home,
                            "cwd_match": actual_cwd == self.target.launch_directory,
                            "profile_publication_present": (
                                actual_home / "sessions" / f"{pid}.json"
                            ).exists(),
                            "publication_present": (
                                self.home / "sessions" / f"{pid}.json"
                            ).exists(),
                        }
                        if process.create_time() != birth:
                            raise ValueError("captured identity changed")
                        association["native"].append(item)
                    except psutil.NoSuchProcess:
                        continue
                facts["native_count"] = len(association["native"])
                for field in (
                    "child_match",
                    "parent_match",
                    "home_match",
                    "cwd_match",
                    "publication_present",
                ):
                    facts[field + "_count"] = sum(item[field] for item in association["native"])
                facts["complete"] = True
            except (
                OSError,
                ValueError,
                KeyError,
                TypeError,
                RuntimeError,
                GitHarnessError,
                psutil.Error,
            ):
                pass  # Optional observation must never replace the original refusal.
            association["facts"] = facts
            row["startup_association"] = association
            self.state.setdefault("failure_observation", {})["startup_association"] = facts
        for directory in (self.home, self.home / "sessions"):
            if time.monotonic() >= until:
                row["incomplete"] = True
                break
            entry = {"path": str(directory)}
            try:
                info = directory.lstat()
                entry.update(
                    uid=info.st_uid,
                    mode=stat.S_IMODE(info.st_mode),
                    device=info.st_dev,
                    inode=info.st_ino,
                )
            except FileNotFoundError:
                entry["absent"] = True
            except OSError as error:
                entry["error"] = type(error).__name__
                row["capture_error"] = True
            row.setdefault("directories", []).append(entry)
        for pid, birth in self.known.items():
            if time.monotonic() >= until:
                row["incomplete"] = True
                break
            row["processes"].append(
                {"pid": pid, "created_at": birth, "same_birth": same_process(pid, birth)}
            )
        for kind, path in paths:
            if time.monotonic() >= until:
                row["incomplete"] = True
                break
            item = {"kind": kind, "path": str(path)}
            try:
                if path.resolve() != path or path.is_symlink():
                    raise ValueError("snapshot path is not canonical")
                with _regular_file(path) as stream:
                    info = os.fstat(stream.fileno())
                    raw = stream.read(65537)
                item.update(
                    uid=info.st_uid,
                    mode=stat.S_IMODE(info.st_mode),
                    device=info.st_dev,
                    inode=info.st_ino,
                    mtime_ns=info.st_mtime_ns,
                )
                if len(raw) > 65536:
                    raise ValueError("snapshot exceeds finite bound")
                item.update(
                    sha256=hashlib.sha256(raw).hexdigest(),
                    raw_base64=base64.b64encode(raw).decode(),
                )
            except FileNotFoundError:
                item["absent"] = True  # Observation only; never an inactivity attestation.
            except (OSError, ValueError, GitHarnessError) as error:
                item["error"] = type(error).__name__
                row["capture_error"] = True
            row["files"].append(item)
        with (self.output / "owned-metadata.jsonl").open("a") as stream:
            stream.write(json.dumps(row) + "\n")
        if row.get("incomplete") or row.get("capture_error"):
            raise RuntimeError("bounded selected metadata capture is incomplete")

    def screen(self, *, after_exit=False):
        if self.client is not None:
            self.client.pump()
        query = self.tmux(
            "display-message",
            "-p",
            "-t",
            "%0",
            "#{pane_pid}\t#{pane_dead}\t#{pane_dead_status}\t#{cursor_x}\t#{cursor_y}\t#{pane_width}\t#{pane_height}\t#{pid}\t#{pane_dead_signal}",
        )
        assert len(query) <= 512, "malformed pane query"
        fields = query.rstrip("\n").split("\t")
        assert len(fields) == 9, "missing pane query fields"
        row = {
            "phase": self.phase,
            "elapsed": time.monotonic() - self.started,
            "fields": fields,
            "query_stdout": query,
            "text": self.tmux("capture-pane", "-p", "-t", "%0"),
        }
        with suppress(Exception):
            caller = sys._getframe(1)
            observe(
                self.state,
                pane_query={
                    "fields": fields,
                    "query_stdout": query,
                    "caller_file": Path(caller.f_code.co_filename).name,
                    "caller_line": caller.f_lineno,
                },
            )
        with (self.output / "owned-screens.jsonl").open("a") as stream:
            stream.write(json.dumps(row) + "\n")
        ended_without_pid = after_exit and fields[0] == "" and fields[1] == "1"
        if ended_without_pid:
            server = int(fields[7])
            assert server in self.known, "post-exit tmux server is unverified"
            pids = (server,)
        else:
            self.pane = int(fields[0])
            pids = (self.pane, int(fields[7]))
        for pid in pids:
            try:
                self.track(pid)
                if not ended_without_pid and pid == self.pane:
                    children = psutil.Process(pid).children(recursive=True)
                    if len(children) > 128:
                        raise RuntimeError("owned fixture child bound exceeded")
                    for child in children:
                        self.track(child.pid)
            except psutil.NoSuchProcess:
                pass
        if sys.platform == "darwin":
            with suppress(Exception):
                self._failure_frame = frame_facts(row["text"])
        self.capture_metadata(time.monotonic() + 0.5)
        return row

    def attach_client(self):
        # Same private-PTY View/attach-session recipe as TASK-026 NativeTmuxView.
        # The Native pane and all actual input remain on this existing server.
        sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
        from tests.native.claude.channel_controller import View

        assert self.client is None
        environment = {**os.environ, "TERM": "xterm-256color"}
        path = environment.get("PATH")
        tmux = shutil.which("tmux", path=path) if path else None
        if tmux is None:
            raise RuntimeError("private tmux client is unavailable in the fixture PATH")
        self.client = View(
            [tmux, "-u", "-N", "-S", self.socket, "attach-session", "-t", "only"],
            environment,
            self.target.launch_directory,
        )
        self.track(self.client.pid, self.client.birth)
        # Include the helper's output-only renderer in the existing cleanup set.
        for pid in self.client.renderer.tmux(
            "display-message", "-p", "-t", "render", "#{pid} #{pane_pid}"
        ).split():
            self.track(int(pid))
        while (
            str(self.client.pid)
            not in self.tmux("list-clients", "-t", "only", "-F", "#{client_pid}").split()
        ):
            self.remaining(1)
            self.client.pump()
            if self.client.status is not None:
                raise RuntimeError("private attached client exited before startup")
        self.state.setdefault("attached_clients", []).append(
            {"pid": self.client.pid, "birth": self.client.birth, "attached_verified": True}
        )

    def reap_client(self):
        if self.client is not None and self.client.status is None:
            waited, status = os.waitpid(self.client.pid, os.WNOHANG)
            if waited:
                self.client.status = os.waitstatus_to_exitcode(status)

    def release_client(self):
        # Processes are already reaped/verified by normal exit or owned cleanup.
        # Release only our PTY/FIFO/tempdir; do not start a second cleanup budget.
        client, self.client = self.client, None
        if client is not None:
            try:
                os.close(client.master)
            finally:
                try:
                    os.close(client.renderer.writer)
                finally:
                    client.renderer.temporary.cleanup()

    def close_attached_client(self):
        if self.client is None:
            assert self.socket is None
            return
        self.tmux("detach-client", "-s", "only")
        while self.client.status is None:
            self.client.pump()
        assert self.client.status == 0, "attached client did not exit normally"
        self.tmux("kill-server")
        self.socket = None
        client, self.client = self.client, None
        try:
            client.renderer.close()
        finally:
            os.close(client.master)

    def keys(self, label, *keys):
        self.tmux("send-keys", "-t", "%0", *keys)
        self.state["actions"].append({"phase": self.phase, "label": label, "keys": keys})

    def cli(self, *args, expected=0):
        arguments = [
            sys.executable,
            "-I",
            "-B",
            "-m",
            "git_harness",
            *args,
            "--target",
            str(self.target.path),
            "--timeout",
            "5s" if expected is None else str(int(DEFAULT_TIMEOUT)) + "s",
        ]
        if args[:1] == ("message",):
            result = _with_pty_pump(
                getattr(self, "client", None),
                _message_command,
                arguments,
                self.output,
            )
        else:
            result = subprocess.run(arguments, capture_output=True, text=True, input="")
        self.state["cli"].append(
            {
                "argv": args,
                "exit": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr,
            }
        )
        if expected is not None and result.returncode != expected:
            with suppress(Exception):
                observe_cli(
                    self.state,
                    arguments,
                    expected,
                    result.returncode,
                    target=self.target.path,
                    result=result,
                )
            raise RuntimeError("actual common CLI result differs: " + str(args))
        return result

    def owned_pane(self, native, timeout):
        """Observe the fixture pane separately from the native Inbox action endpoint."""
        from git_harness.runtime import Budget
        from git_harness.tmux import TmuxTransport

        budget = Budget(timeout)
        assert native.owner is not None and self.pane in self.known
        child = native.owner.process
        binary = Path(shutil.which("claude")).resolve(strict=True)

        def observed_environment():
            assert process_alive(child) is True
            process = psutil.Process(child.pid)
            assert process.create_time() == child.created_at
            assert Path(process.exe()).resolve(strict=True) == binary
            assert process.uids().real == os.geteuid()
            assert Path(process.cwd()).resolve(strict=True) == native.launch_directory
            environment = process.environ()
            assert native_home(environment) == self.home
            assert native.launch_directory == self.target.launch_directory
            assert process_descends(child, ProcessIdentity(self.pane, self.known[self.pane]))
            return environment

        environment = observed_environment()
        endpoints = TmuxTransport().discover_current(native, environment, budget.remaining())
        assert endpoints == {"tmux_socket": self.socket, "tmux_pane_id": "%0"}
        current = observed_environment()
        assert all(current.get(key) == environment.get(key) for key in ("TMUX", "TMUX_PANE"))
        return "%0", self.socket

    def view(self, *, negative=False, timeout=None, observed=None, pending=False):
        limit = 5 if negative else DEFAULT_TIMEOUT
        if timeout is not None:
            limit = min(limit, timeout)
        data = read_registration(self.target)
        if observed is None:
            try:
                native = current_session(self.target, HARNESSES, limit, data=data)
            except GitHarnessError as error:
                if not pending or error.code != "owner_changed":
                    raise
                return None
        else:
            captured, native = observed
            assert same_registration(data, captured), "selection changed before startup probe"
        owner = native.owner
        assert owner is not None and process_alive(owner.process) is True
        assert self.pane in self.known
        assert process_descends(owner.process, ProcessIdentity(self.pane, self.known[self.pane]))
        assert self.owned_pane(native, limit) == ("%0", self.socket)
        watched = (self.target.path, self.target.runtime_directory / "owners.json")
        before = [
            (
                p,
                p.read_bytes() if p.exists() else None,
                p.stat().st_mtime_ns if p.exists() else None,
            )
            for p in watched
        ]
        diagnostic = {}
        try:
            state = _probe_observer.observe(
                lambda: self.adapter.probe(
                    ProbeRequest(native, limit, registration_path=self.target.path)
                ),
                diagnostic,
                Path(git_harness.__file__).parent,
            )
        finally:
            try:
                with (self.output / "owned-probe-stages.jsonl").open("a") as stream:
                    stream.write(
                        json.dumps(
                            {
                                "phase": self.phase,
                                "elapsed": time.monotonic() - self.started,
                                **diagnostic,
                            }
                        )
                        + "\n"
                    )
            except (OSError, ValueError) as error:
                self.state["observer_export_error"] = type(error).__name__
        assert all(
            (p.read_bytes() if p.exists() else None, p.stat().st_mtime_ns if p.exists() else None)
            == (raw, mtime)
            for p, raw, mtime in before
        ), "probe wrote Core state"
        self.state["views"].append(
            {
                "phase": self.phase,
                "available": state.available,
                "status": state.status,
                "safe_terminal": state.safe_terminal,
                "reason": state.reason,
                "agent_id": owner.agent_id,
                "session_id": native.session_id,
            }
        )
        observed = self.state.setdefault("failure_observation", {})
        observed.update(
            probe_available=state.available is True,
            probe_unknown=state.available is None,
            probe_safe_terminal=state.safe_terminal,
        )
        for event in diagnostic.get("events", []):
            if event["stage"] == "foreground":
                observed["probe_foreground"] = event.get("returned")
            elif event["stage"] == "geometry":
                observed["probe_geometry_valid"] = event.get("returned") is not None
            elif event["stage"] == "capture":
                for key in (
                    "before_present",
                    "endpoint_present",
                    "geometry_present",
                    "visible_present",
                    "frames_equal",
                    "geometry_equal",
                    "native_observations_equal",
                ):
                    observed["probe_" + key] = event.get(key)
        if diagnostic.get("errors") or self.state.get("observer_export_error"):
            raise RuntimeError("test-only probe observer failed; original result retained")
        self.track(owner.process.pid, owner.process.created_at)
        helper = captured_launch(
            self.target,
            ProcessIdentity(self.pane, self.known[self.pane]),
            self.home,
            self.expected_launch_sid(),
        )
        assert helper is not None and process_descends(owner.process, helper)
        self.track(helper.pid, helper.created_at)
        self.selected_native = native
        return native, state

    def wait_busy(self, expected):
        while True:
            self.remaining(1)
            observed = self.view(pending=True)
            if observed is None:
                time.sleep(0.05)
                continue
            native, state = observed
            assert native.session_id == expected.session_id and native.owner == expected.owner
            if state.available is True and state.status == "busy" and not state.safe_terminal:
                return native, state
            time.sleep(0.05)

    def project_failed_metadata(self):
        if sys.platform != "darwin":
            return
        observe(self.state, **(getattr(self, "_failure_frame", None) or {}))
        captured = getattr(self, "_failure_native", None)
        if captured is not None and captured[0] == getattr(self, "phase", None):
            _, pid, sid, cwd = captured
        else:
            pid, sid, cwd = None, None, self.target.launch_directory
        observe(self.state, **metadata_facts(self.home, pid, sid, cwd))

    def expected_launch_sid(self):
        return self.previous["claude"]["session_id"] if self.previous else None

    def pending_launch(self):
        try:
            observe(
                self.state,
                owned_pending_stage=1,
                owned_pending_validated=None,
                owned_pending_error_group=None,
                owned_pending_missing_cause=None,
            )
            assert self.pane in self.known
            parent = ProcessIdentity(self.pane, self.known[self.pane])
            identity = captured_launch(self.target, parent, self.home, self.expected_launch_sid())
            if identity is None:
                observe(self.state, owned_pending_missing_cause=True)
                raise RuntimeError("fixture Core has no unique current helper")
            observe(self.state, owned_pending_stage=3, owned_pending_missing_cause=False)
            self.track(identity.pid, identity.created_at)
            observe(self.state, owned_pending_stage=4, owned_pending_validated=True)
            return True
        except (
            OSError,
            ValueError,
            KeyError,
            GitHarnessError,
            RuntimeError,
            AssertionError,
        ) as error:
            observe(
                self.state,
                owned_pending_validated=False,
                owned_pending_error_group=next(
                    index
                    for index, kind in enumerate(
                        (
                            OSError,
                            ValueError,
                            KeyError,
                            GitHarnessError,
                            RuntimeError,
                            AssertionError,
                        ),
                        1,
                    )
                    if isinstance(error, kind)
                ),
            )
            raise

    def startup_pending(self, observed=None):
        observe(
            self.state,
            owned_startup_pending=None,
            owned_registration_error_group=None,
            owned_registration_missing_cause=None,
            owned_owner_present=None,
            owned_owner_alive=None,
        )
        try:
            data = read_registration(self.target)
        except (OSError, ValueError, KeyError, GitHarnessError) as error:
            observe(
                self.state,
                owned_registration_error_group=next(
                    index
                    for index, kind in enumerate(
                        (OSError, ValueError, KeyError, GitHarnessError), 1
                    )
                    if isinstance(error, kind)
                ),
                owned_registration_missing_cause=isinstance(error, FileNotFoundError)
                or isinstance(error.__cause__, FileNotFoundError),
            )
            if not isinstance(error, GitHarnessError) or not isinstance(
                error.__cause__, FileNotFoundError
            ):
                raise
            self.state["startup_pending_error"] = {
                "code": error.code,
                "message": str(error),
                "cause": type(error.__cause__).__name__,
            }
            pending = self.pending_launch()
            observe(self.state, owned_startup_pending=pending)
            return pending
        try:
            native = current_session(self.target, HARNESSES, DEFAULT_TIMEOUT, data=data)
        except (OSError, ValueError, GitHarnessError):
            pending = self.pending_launch()
            observe(self.state, owned_startup_pending=pending)
            return pending
        assert native.owner is not None and self.pane in self.known
        core = ProcessIdentity(self.pane, self.known[self.pane])
        if not process_descends(native.owner.process, core):
            pending = self.pending_launch()
            observe(self.state, owned_startup_pending=pending)
            return pending
        observe(
            self.state,
            owned_owner_present=True,
            owned_owner_alive=True,
            owned_startup_pending=False,
        )
        if observed is not None:
            observed.append((data, native))
        return False

    def development_consent(self, row):
        if "WARNING:Loadingdevelopmentchannels" not in "".join(row["text"].split()):
            return False
        from tests.native.cycle_controller import claude_consent

        done = {"dev"} if getattr(self, "_development_done", False) else set()
        action = claude_consent(row["text"], done, self.target.launch_directory)
        if action is not None:
            assert action == ("dev", b"1")
            before = hashlib.sha256(row["text"].encode()).hexdigest()
            self.keys("normal-local-development-consent-once", "1")
            self.wait_screen(
                lambda current: (
                    hashlib.sha256(current["text"].encode()).hexdigest() != before
                    and "WARNING:Loadingdevelopmentchannels" not in "".join(current["text"].split())
                    and any(
                        marker in "".join(current["text"].split())
                        for marker in (
                            "?forshortcuts",
                            "NewMCPserverfoundinthisproject:",
                            "Accessingworkspace:",
                            "Trustthisfolder?",
                            "Securitynotes:",
                            "DoyouwanttousethisAPIkey?",
                        )
                    )
                )
            )
            self._development_done = True
            self.state.setdefault("managed_channels_consent", []).append(self.phase)
        return True

    def wait_empty(self, *, startup=False):
        while True:
            self.remaining(1)
            row = self.screen()
            self.state.setdefault("failure_observation", {}).update(composer_facts(row))
            if row["fields"][1] == "1":
                raise RuntimeError("actual Core/helper exited before verified input")
            if startup and self.development_consent(row):
                continue
            if startup and "NewMCPserverfoundinthisproject:" in "".join(row["text"].split()):
                managed_mcp_consent(row["text"], self)
                time.sleep(0.15)
                continue
            observed = []
            if startup and self.startup_pending(observed):
                if owned_startup_failed(self.target, self.state):
                    self.state["owned_startup_failure"] = "claude"
                    with suppress(Exception):
                        self.capture_metadata(time.monotonic() + 0.5, startup=True)
                    raise RuntimeError("Claude owning helper permanently refused init")
                time.sleep(0.15)
                continue
            current = (
                self.view(observed=observed[0], pending=True)
                if observed
                else self.view(pending=True)
            )
            if current is None:
                time.sleep(0.15)
                continue
            native, state = current
            if state.available is True and state.status == "idle" and "socket" in native.endpoints:
                with suppress(Exception):
                    self._failure_native = (
                        self.phase,
                        native.owner.process.pid,
                        native.session_id,
                        native.launch_directory,
                    )
                return native
            time.sleep(0.15)
        raise TimeoutError("actual current Channels did not confirm native idle")

    def onboard(self):
        done = set()
        self.state["mcp_declined"] = False
        while True:
            self.remaining(1)
            row = self.screen()
            compact = "".join(row["text"].split())
            current_trust = "Trustthisfolder?" in compact
            trust_visible = current_trust or "Accessingworkspace:" in compact
            self.state["failure_observation"] = {
                "theme_visible": "Choosethetextstyle" in compact,
                "key_confirmation_visible": "DoyouwanttousethisAPIkey?" in compact,
                "security_visible": "Securitynotes:" in compact,
                "trust_visible": trust_visible,
                "shortcuts_visible": "?forshortcuts" in compact,
                "theme_action_sent": "theme" in done,
                "key_action_sent": "key" in done,
                "trust_action_sent": "trust" in done,
                "optional_mcp_declined": self.state.get("mcp_declined", False),
                "pane_dead": row["fields"][1] == "1",
                "visible_characters": len(row["text"]),
            }
            if "Choosethetextstyle" in compact and "theme" not in done:
                self.keys("normal-theme", "Enter")
                done.add("theme")
            elif "DoyouwanttousethisAPIkey?" in compact and "key" not in done:
                self.keys("select-private-dummy-key", "Up")
                self.wait_screen(
                    lambda row: any(
                        selected in "".join(row["text"].split()) for selected in ("❯Yes", "❯1.Yes")
                    )
                )
                self.keys("confirm-private-dummy-key", "Enter")
                done.add("key")
            elif "Securitynotes:" in compact and "security" not in done:
                self.keys("normal-security-notes", "Enter")
                done.add("security")
            elif trust_visible and "Yes,Itrustthisfolder" in compact and "trust" not in done:
                assert str(self.target.launch_directory) in compact
                if "❯No" in compact or "❯2.No" in compact:
                    self.keys("select-generated-workspace-trust", "Down" if current_trust else "Up")
                    self.wait_screen(
                        lambda row: any(
                            selected in "".join(row["text"].split())
                            for selected in ("❯Yes,Itrustthisfolder", "❯1.Yes,Itrustthisfolder")
                        )
                    )
                self.keys("confirm-generated-workspace-trust", "Enter")
                done.add("trust")
            elif "NewMCPserverfoundinthisproject:" in compact:
                managed_mcp_consent(row["text"], self)
            elif self.development_consent(row):
                pass
            elif "?forshortcuts" in compact or "trust" in done:
                # After normal generated-workspace consent, readiness is the
                # existing exact-owner/actual-empty-input probe, not footer text.
                return self.wait_empty(startup=True)
            if row["fields"][1] == "1":
                raise RuntimeError("Core launch ended before ordinary startup")
            time.sleep(0.15)
        raise TimeoutError("ordinary onboarding not completed")

    def launch(self, phase, resume=False):
        self._failure_native = None
        self._failure_frame = None
        self.phase = phase
        self._development_done = False
        self.launch_started = time.monotonic()
        try:
            self.previous = read_registration(self.target)
        except GitHarnessError as error:
            if not isinstance(error.__cause__, FileNotFoundError):
                raise
            self.previous = None
        socket_root = self.target.launch_directory if sys.platform == "darwin" else self.output
        self.socket = str(socket_root / (phase + ".sock"))
        args = [
            sys.executable,
            "-I",
            "-B",
            "-m",
            "git_harness",
            "run",
            "--target",
            str(self.target.path),
            "--timeout",
            "15s",
        ]
        if not resume:
            args.extend(["--harness", "claude"])
        if sys.platform == "darwin":
            args = _core_launch_capture(args, self.output / (phase + "-core.stderr"))
        self.tmux(
            "-f",
            "/dev/null",
            "new-session",
            "-d",
            "-s",
            "only",
            "-x",
            "120",
            "-y",
            "40",
            "-c",
            str(self.target.launch_directory),
            "exec " + shlex.join(args),
            create=True,
        )
        self.tmux("set-option", "-g", "status", "off")
        self.tmux("set-window-option", "-t", "only", "remain-on-exit", "on")
        self.attach_client()
        return self.onboard()

    def wait_screen(self, predicate):
        while True:
            self.remaining(1)
            row = self.screen()
            if row["fields"][1] == "1":
                raise RuntimeError("Core/native ended before required input observation")
            if predicate(row):
                return row
            time.sleep(0.05)

    def require_recipient(self, captured, observed):
        # Keep the last computed comparison private before any strict assertion.
        with suppress(Exception):
            facts = {}
            for label, native in (("captured", captured), ("observed", observed)):
                facts[label] = {
                    "harness": native.harness,
                    "session_id": native.session_id,
                    "cwd": str(native.launch_directory),
                    "endpoints": dict(native.endpoints),
                    "home_context": native.history_context,
                    "history_path": str(native.history_path) if native.history_path else None,
                    "agent_id": native.owner.agent_id,
                    "pid": native.owner.process.pid,
                    "birth": native.owner.process.created_at,
                }
            if len(json.dumps(facts).encode()) <= DIAGNOSTIC_LIMIT:
                self.state["recipient_comparison"] = facts
                atomic_json(self.output / "owned-controller.json", self.state)
        assert getattr(observed, "harness", None) == "claude"
        assert same_native_recipient(captured, observed)
        assert observed.launch_directory == self.target.launch_directory
        assert read_context.home(captured) == read_context.home(observed) == self.home
        assert observed.runtime_context == captured.runtime_context
        # Only Core's two declared terminal presentation fields are incidental.
        presentation = {"tmux_socket", "tmux_pane_id"}
        assert {k: v for k, v in observed.endpoints.items() if k not in presentation} == {
            k: v for k, v in captured.endpoints.items() if k not in presentation
        }

    def require_selection(self, captured, current):
        def actions(data):
            assert data["harness"] == "claude"
            assert set(action_endpoints(data["claude"])) == {"socket"}
            result = {key: value for key, value in data.items() if key != "tmux"}
            result["claude"] = {
                "session_id": data["claude"]["session_id"],
                **action_endpoints(data["claude"]),
            }
            return result

        with suppress(Exception):
            facts = {"captured": captured, "observed": current}
            if len(json.dumps(facts).encode()) <= DIAGNOSTIC_LIMIT:
                self.state["selection_comparison"] = facts
                atomic_json(self.output / "owned-controller.json", self.state)
        assert actions(current) == actions(captured)

    def message_when_ready(self, native, text):
        descriptor = read_registration(self.target)
        assert native.owner is not None and descriptor["agent_id"] == native.owner.agent_id

        def same_runtime(*, pending=False):
            current = read_registration(self.target)
            self.require_selection(descriptor, current)
            try:
                observed = current_session(self.target, HARNESSES, DEFAULT_TIMEOUT, data=current)
            except GitHarnessError as error:
                if not pending or error.code != "owner_changed":
                    raise
                return False
            self.require_recipient(native, observed)
            assert process_alive(observed.owner.process) is True
            self.require_selection(current, read_registration(self.target))
            return True

        def ready(_row):
            if not same_runtime(pending=True):
                return False
            observed = self.view(pending=True)
            if observed is None:
                return False
            current, state = observed
            self.require_recipient(native, current)
            if not same_runtime(pending=True):
                return False
            return (
                state.available is True and state.status == "idle" and "socket" in current.endpoints
            )

        self.wait_screen(ready)
        # One Native submission; receiving/history gates are separate, never a retry.
        result = self.cli("message", text, expected=0)
        same_runtime()
        assert result.returncode == 0
        assert result.stdout == "Message sent.\n" and result.stderr == ""
        return result

    def native_command(self, text):
        self.wait_empty()
        self.keys("type-native-command", "-l", text)
        self.wait_screen(lambda row: ("❯\u00a0" + text) in row["text"])
        self.keys("submit-native-command", "Enter")

    def verify_managed_inbox(self, native):
        configured = json.loads((self.target.launch_directory / ".mcp.json").read_text())
        assert "git-harness" not in configured["mcpServers"]
        assert native.owner is not None and process_alive(native.owner.process) is True
        assert not any(
            argument.startswith("--dangerously-load-development-channels")
            for argument in psutil.Process(native.owner.process.pid).cmdline()
        )
        assert all(
            psutil.Process(native.owner.process.pid).environ().get(name) == "1"
            for name in ("DISABLE_TELEMETRY", "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC")
        )
        assert isinstance(native.endpoints.get("socket"), str) and native.endpoints["socket"]
        original = read_registration(self.target)
        self.require_recipient(
            native, current_session(self.target, HARNESSES, DEFAULT_TIMEOUT, data=original)
        )
        current, state = self.view()
        self.require_recipient(native, current)
        assert current.endpoints["socket"] == native.endpoints["socket"]
        assert state.available is True and state.status == "idle" and not state.safe_terminal
        current = read_registration(self.target)
        self.require_selection(original, current)
        self.require_recipient(
            native, current_session(self.target, HARNESSES, DEFAULT_TIMEOUT, data=current)
        )
        self.state.setdefault("managed_inbox", {})[self.phase] = {
            "legacy_channel_absent": True,
            "native_probe_idle": True,
            "development_channel_absent": True,
            "consent_ui_coverage": False,
        }

    def exit(self):
        self.native_command("/exit")
        while True:
            self.remaining(1)
            time.sleep(0.15)
            row = self.screen(after_exit=True)
            if normal_exit_ready(row["fields"]):
                self.state.setdefault("normal_core_exit", {})[self.phase] = 0
                break
        self.close_attached_client()

    def start_timer(self, native):
        self.cli(
            "timer",
            "--every",
            "1h",
            "--check-interval",
            "1h",
            "--background",
            "--name",
            "TASK012_FINALIZATION",
        )
        workers = read_workers(self.target, "timers")
        assert len(workers) == 1 and workers[0]["status"] == "running"
        timer = workers[0]
        assert timer["agent_id"] == native.owner.agent_id
        assert same_process(timer["pid"], timer["created_at"]) is True
        self.track(timer["pid"])
        record = _record(timer, "timers")
        proof = _worker_state(self.target, record)
        self._external_timer_handle = (record, proof)
        self.state["external_timer_original_proof"] = proof
        self.state["fresh_timer"] = timer
        return timer

    def observe_external_timer(self, timer):
        """Only this fixture UUID's facts, through the existing private controller."""
        observation = {
            "original": timer,
            "process_alive": same_process(timer["pid"], timer["created_at"]),
        }
        self.state["external_timer_observation"] = observation
        try:
            rows = read_workers(self.target, "timers")
            selected = [row for row in rows if row["id"] == timer["id"]]
            observation.update(current=selected, other_count=len(rows) - len(selected))
            observation["proof"] = (
                _worker_state(self.target, self._external_timer_handle[0]) if selected else None
            )
            error = None
        except (OSError, ValueError, KeyError, TypeError, GitHarnessError) as failure:
            rows, error = None, failure
            observation["error_type"] = type(failure).__name__
        try:
            (self.output / "owned-controller.json").write_text(json.dumps(self.state) + "\n")
        except (OSError, ValueError) as failure:
            self.state["timer_observer_error_type"] = type(failure).__name__
        return rows, error

    def verify_timer_stopped(self, timer):
        while same_process(timer["pid"], timer["created_at"]) is True:
            self.remaining(1)
            time.sleep(0.05)
        rows, error = self.observe_external_timer(timer)
        if error is not None:
            raise error
        assert same_process(timer["pid"], timer["created_at"]) is False
        assert len(rows) <= 1 and all(
            row["id"] == timer["id"] and row["status"] == "stale" for row in rows
        )
        assert all(
            {key: value for key, value in row.items() if key != "status"}
            == {key: value for key, value in timer.items() if key != "status"}
            for row in rows
        ), "captured fixture timer record changed"
        store = HistoryStore(self.target)
        pin = store.pin()
        if rows:
            assert stop_captured_workers(
                self.target, (self._external_timer_handle,), self.remaining(DEFAULT_TIMEOUT)
            ) == [timer["id"]]
        assert same_process(timer["pid"], timer["created_at"]) is False
        assert read_workers(self.target, "timers") == []
        assert store.pin() == pin, "external cleanup changed proven history"
        self.state["fresh_timer_exited_after_native_exit"] = True
        self.state["external_timer_explicit_cleanup"] = bool(rows)

    def cleared_native_idle(self, original, changed_sid, *, timeout=DEFAULT_TIMEOUT):
        """Fixture lifecycle proof only; never turn the old product scope positive."""
        from git_harness.harnesses.claude import metadata, read_context
        from git_harness.runtime import Budget

        budget = Budget(timeout)
        assert isinstance(changed_sid, str) and changed_sid != original.session_id
        assert original.owner is not None
        child = original.owner.process
        assert read_context.home(original) == self.home
        binary = Path(shutil.which("claude")).resolve()

        def association():
            assert process_alive(child) is True and self.pane in self.known
            process = psutil.Process(child.pid)
            assert process.create_time() == child.created_at
            assert Path(process.exe()).resolve() == binary
            assert process.uids().real == os.geteuid()
            assert Path(process.cwd()).resolve() == original.launch_directory
            assert native_home(process.environ()) == self.home
            assert process_descends(child, ProcessIdentity(self.pane, self.known[self.pane]))
            assert self.owned_pane(original, budget.remaining()) == ("%0", self.socket)

        association()
        observed = metadata.observe(
            self.home,
            child.pid,
            changed_sid,
            original.launch_directory,
            budget.remaining(),
        )
        assert observed.created_at == child.created_at and observed.status == "idle"
        association()
        return True

    def await_clear_publication(self, original, changed_sid):
        """Observe callback publication; a new Native SID alone is not selection."""
        from git_harness.runtime import Budget

        budget = Budget(self.remaining(DEFAULT_TIMEOUT))
        while True:
            self.cleared_native_idle(original, changed_sid, timeout=budget.remaining())
            data = read_registration(self.target)
            assert data["agent_id"] == original.owner.agent_id and data["harness"] == "claude"
            selected = data["claude"]
            assert selected.get("socket") == original.endpoints["socket"]
            assert action_endpoints(selected) == {"socket": original.endpoints["socket"]}
            self.state["clear_publication"] = {
                "old_selected": selected["session_id"] == original.session_id,
                "new_selected": selected["session_id"] == changed_sid,
            }
            if selected["session_id"] == changed_sid:
                return
            assert selected["session_id"] == original.session_id
            if self.client is not None:
                self.client.pump()
            time.sleep(min(0.05, budget.remaining()))

    def refuse_captured_recipient(self, original, changed_sid):
        """Current addressing can move; the captured former recipient cannot follow it."""
        from git_harness.delivery import DeliveryStatus, deliver
        from git_harness.harnesses.claude import read_context

        self.await_clear_publication(original, changed_sid)
        current, _ = self.view(negative=True)
        assert current.session_id == changed_sid and current.owner == original.owner
        assert current.launch_directory == original.launch_directory
        assert read_context.home(current) == self.home
        assert self.owned_pane(current, 5) == ("%0", self.socket)
        old = self.adapter.probe(ProbeRequest(original, 5, registration_path=self.target.path))
        assert old.available is None and not old.safe_terminal
        before = read_registration(self.target)
        refused = _with_pty_pump(
            getattr(self, "client", None),
            lambda: deliver(
                self.target,
                "DIFFERENT_SID_MUST_NOT_SUBMIT",
                HARNESSES,
                5,
                expected_session=original,
            ),
        )
        assert refused.status == DeliveryStatus.UNAVAILABLE
        assert refused.reason == "captured Native recipient changed"
        assert read_registration(self.target) == before
        self.state["captured_recipient_refused_after_clear"] = True

    def exit_cleared_native(self, original, changed_sid):
        from git_harness.runtime import Budget
        from tests.native.claude.channel_controller import onboarding_observation

        budget = Budget(DEFAULT_TIMEOUT)

        def ready(row, *, entered):
            self.cleared_native_idle(original, changed_sid, timeout=budget.remaining())
            facts = onboarding_observation(row["text"], set())
            if any(
                facts["onboard_" + name + "_visible"]
                for name in ("theme", "key", "security", "trust", "mcp", "dev_warning")
            ):
                raise RuntimeError("consent/modal state cannot authorize fixture quit")
            # Only this fixed lifecycle command/prompt, not arbitrary input,
            # geometry, footer recognition or product message authority.
            expected = "❯\u00a0/exit" if entered else "❯\u00a0"
            prompts = [line for line in row["text"].splitlines() if line.startswith("❯")]
            return (
                row["fields"][1] == "0"
                and (entered or "?forshortcuts" in "".join(row["text"].split()))
                and prompts == [expected]
            )

        self.wait_screen(lambda row: ready(row, entered=False))
        self.keys("type-native-exit-after-clear", "-l", "/exit")
        self.wait_screen(lambda row: ready(row, entered=True))
        self.cleared_native_idle(original, changed_sid, timeout=budget.remaining())
        self.keys("submit-native-exit-after-clear", "Enter")
        while True:
            self.remaining(1)
            row = self.screen(after_exit=True)
            if normal_exit_ready(row["fields"]):
                self.state.setdefault("normal_core_exit", {})[self.phase] = 0
                break
            time.sleep(0.15)
        self.close_attached_client()

    def closed_channel_history(self, native, payload, reply, *, baseline=None):
        code = self.state.get("normal_core_exit", {}).get(self.phase)
        assert type(code) is int and code == 0, "durable check requires actual normal Core exit"
        prefix = baseline.events if baseline else ()
        snapshot = HistoryStore(self.target).snapshot()
        events = snapshot.events if snapshot else ()
        prior = {event.event_id: event for event in prefix}
        current = {event.event_id: event for event in events}
        added = tuple(event for event in events if event.event_id not in prior)
        try:
            assert len(prior) == len(prefix), "prior identities are unique"
            assert len(current) == len(events), "saved identities are unique"
            assert all(current.get(identity) == event for identity, event in prior.items()), (
                "prior full identities"
            )
            assert len(added) == 2, "exact two new identities"
            assert events == chronological_union(prefix, added), "chronological common order"
            require_channel_pair(
                added,
                native,
                payload,
                reply,
                source=added[0].provenance,
                output=self.output,
                state=self.state,
            )
        except AssertionError:
            with suppress(Exception):
                self.state.setdefault("failure_observation", {}).update(
                    history_prior_count=min(len(prefix), 1_000_000),
                    history_current_count=min(len(events), 1_000_000),
                    history_new_count=min(len(added), 1_000_000),
                    history_prior_unique=len(prior) == len(prefix),
                    history_current_unique=len(current) == len(events),
                    history_prior_retained=all(
                        current.get(identity) == event for identity, event in prior.items()
                    ),
                    history_chronological=events == chronological_union(prefix, added),
                )
            with suppress(Exception):
                path = self.output / "canonical-comparison.private.json"
                comparison = (
                    json.loads(path.read_bytes())
                    if path.exists() and path.stat().st_size <= DIAGNOSTIC_LIMIT
                    else {}
                )
                comparison.update(
                    prior_events=[event_record(event) for event in prefix],
                    current_events=[event_record(event) for event in events],
                    new_events=[event_record(event) for event in added],
                )
                if len(json.dumps(comparison).encode()) <= DIAGNOSTIC_LIMIT:
                    atomic_json(path, comparison)
            with suppress(Exception):
                retain_closed_native_history(
                    native,
                    snapshot,
                    baseline,
                    self.home,
                    self.output,
                    payload=payload,
                    state=self.state,
                )
            raise
        return snapshot

    def run(self):
        from tests.native.claude.capsule import configure_managed_project

        preparation_sid, native_decision = prepare_native_project(
            self.target, self.home, self.output / "native-preparation"
        )
        self.state["native_preparation"] = {
            "normal_exit": 0,
            "forced_cleanup": False,
            "descriptor_absent": True,
        }
        configure_managed_project(self.target.launch_directory, dict(os.environ))
        assert native_project_config(self.home, os.environ).read_bytes() == native_decision
        first = self.launch("fresh")
        assert first.session_id != preparation_sid
        self.state["native_preparation"]["managed_sid_distinct"] = True
        (self.output / "owned-controller.json").write_text(json.dumps(self.state))
        self.state["first_sid"] = first.session_id
        self.state["first_label"] = first.owner.agent_id
        self.verify_managed_inbox(first)
        self.cli("check", "--json")
        timer = self.start_timer(first)
        result = self.message_when_ready(first, PAYLOAD)
        assert result.returncode == 0
        while not (self.output / "main-seen").exists():
            self.remaining(1)
            time.sleep(0.05)
        assert (self.output / "main-seen").exists(), "expected main request not received"
        native, busy = self.wait_busy(first)
        assert busy.available is True and busy.status == "busy" and not busy.safe_terminal
        refuse_foreign_capture(self.target, first, self.remaining(5), pump=self.client)
        self.state["busy_probe_foreign_recipient_refused"] = True
        (self.output / "allow-response").touch()
        while FIXED not in self.screen()["text"]:
            time.sleep(0.1)
        assert FIXED in self.screen()["text"]
        self.wait_empty()
        self.cli("sync", "--json")
        self.exit()
        self.observe_external_timer(timer)
        prefix = self.closed_channel_history(first, PAYLOAD, FIXED)
        self.state["canonical_event_count"] = len(prefix.events)
        self.verify_timer_stopped(timer)
        assert not (self.target.runtime_directory / "owners.json").exists()
        assert not (self.target.runtime_directory / "launch.json").exists()
        # Resume must use captured native home, not this deliberately wrong ambient home.
        os.environ["CLAUDE_CONFIG_DIR"] = str(self.output / "unused-resume-home")
        resumed = self.launch("resume", resume=True)
        assert (
            resumed.session_id == first.session_id
            and resumed.owner.agent_id == first.owner.agent_id
            and resumed.owner.process != first.owner.process
        )
        assert resumed.launch_directory == first.launch_directory
        self.state["resume_label"] = resumed.owner.agent_id
        assert self.home == Path(json.loads(resumed.history_context)["home"])
        resume_screen = self.screen()
        with suppress(Exception):
            self.state["resume_history"] = resume_history_facts(resume_screen["text"])
        # Legacy USER-row projection is diagnostic only. Actual resumed provider
        # context below must contain the exact prior Channel pair and new payload.
        assert HistoryStore(self.target).snapshot().events == prefix.events
        self.verify_managed_inbox(resumed)
        self.message_when_ready(resumed, RESUME_PAYLOAD)
        while not (self.output / "resume-main-seen").exists():
            self.remaining(1)
            time.sleep(0.05)
        self.wait_busy(resumed)
        (self.output / "allow-resume-response").touch()
        self.wait_screen(lambda row: RESUME_FIXED in row["text"])
        self.wait_empty()
        self.cli("sync", "--json")
        partial = HistoryStore(self.target).snapshot()
        assert partial and partial.events[: len(prefix.events)] == prefix.events
        self.native_command("/clear")
        changed = None
        while True:
            record = json.loads(
                (self.home / "sessions" / (str(resumed.owner.process.pid) + ".json")).read_text()
            )
            changed = record.get("sessionId")
            if changed != resumed.session_id:
                break
            time.sleep(0.1)
        assert changed and changed != resumed.session_id
        self.refuse_captured_recipient(resumed, changed)
        assert read_registration(self.target)["agent_id"] == resumed.owner.agent_id
        self.state["clear_sid"] = changed
        # Current addressing follows Native; the captured original scope remains refused.
        self.exit_cleared_native(resumed, changed)
        final = self.closed_channel_history(resumed, RESUME_PAYLOAD, RESUME_FIXED, baseline=prefix)
        self.state["managed_resume_inbox_turn"] = True
        assert final.source.session_id == first.session_id
        assert read_registration(self.target)["agent_id"] == resumed.owner.agent_id
        self.state["result"] = "passed"

    def capture_report(self):
        (self.output / "owned-controller.json").write_text(json.dumps(self.state, indent=2) + "\n")

    def cleanup(self):
        def identities():
            self.reap_client()
            return [
                (pid, birth)
                for pid, birth in self.known.items()
                if same_process(pid, birth) is not False
            ]

        def settle(until):
            remaining = identities()
            while remaining:
                left = until - time.monotonic()
                if left <= 0:
                    break
                time.sleep(min(0.05, left))
                remaining = identities()
            return remaining

        began = time.monotonic()
        until_cleanup = began + 5
        try:
            self.capture_metadata(min(until_cleanup, time.monotonic() + 0.5))
        except (OSError, RuntimeError) as error:
            self.state["cleanup_capture_error"] = str(error)
            self.state["result"] = "failed"
        if self.socket:
            self.state["forced_cleanup"] = True
            left = until_cleanup - time.monotonic()
            if left > 0:
                try:
                    for label, args in (
                        (
                            "fields",
                            [
                                "display-message",
                                "-p",
                                "-t",
                                "%0",
                                "#{pane_pid}\t#{pane_dead}\t#{pane_dead_status}\t#{pane_width}\t#{pane_height}\t#{cursor_x}\t#{cursor_y}",
                            ],
                        ),
                        ("text", ["capture-pane", "-p", "-t", "%0"]),
                    ):
                        left = until_cleanup - time.monotonic()
                        if left <= 0:
                            break
                        observed = subprocess.run(
                            ["tmux", "-N", "-S", self.socket, *args],
                            capture_output=True,
                            text=True,
                            timeout=min(0.5, left),
                        )
                        self.state.setdefault("cleanup_observation", {})[label] = {
                            "exit": observed.returncode,
                            "stdout": observed.stdout,
                            "stderr": observed.stderr,
                        }
                except (OSError, subprocess.TimeoutExpired) as error:
                    self.state["cleanup_observation_error"] = type(error).__name__
                left = until_cleanup - time.monotonic()
            if left > 0:
                try:
                    result = subprocess.run(
                        ["tmux", "-N", "-S", self.socket, "kill-server"],
                        capture_output=True,
                        text=True,
                        timeout=min(1, left),
                    )
                    self.state["cleanup_tmux_exit"] = result.returncode
                except (OSError, subprocess.TimeoutExpired) as error:
                    self.state["cleanup_tmux_error"] = type(error).__name__
        remaining = settle(min(until_cleanup, time.monotonic() + 0.5))
        for operation in ("terminate", "kill"):
            for pid, birth in remaining:
                if time.monotonic() >= until_cleanup:
                    break
                try:
                    process = psutil.Process(pid)
                    if process.create_time() == birth:
                        self.state["forced_cleanup"] = True
                        getattr(process, operation)()
                except psutil.NoSuchProcess:
                    continue
                except psutil.AccessDenied:
                    self.state.setdefault("cleanup_errors", []).append(
                        {"pid": pid, "error": "AccessDenied"}
                    )
            until = (
                until_cleanup if operation == "kill" else min(until_cleanup, time.monotonic() + 0.5)
            )
            remaining = settle(until)
        self.state["known_remaining"] = [pid for pid, _ in remaining]
        self.state["known_processes"] = [
            {"pid": pid, "created_at": birth} for pid, birth in self.known.items()
        ]
        self.state["cleanup_elapsed_seconds"] = time.monotonic() - began
        self.state["cleanup_budget_exhausted"] = (
            bool(remaining) and time.monotonic() >= until_cleanup
        )
        self.release_client()
        if self.state["forced_cleanup"] or remaining:
            self.state["result"] = "failed"
        self.capture_report()


def main():
    scenario = Scenario()
    try:
        scenario.run()
    except Exception as error:
        scenario.state.update(
            result="failed",
            error=repr(error),
            error_type=type(error).__name__,
            error_line=traceback.extract_tb(error.__traceback__)[-1].lineno,
            error_file=Path(traceback.extract_tb(error.__traceback__)[-1].filename).name,
        )
        with suppress(Exception):
            observe_timeout(scenario.state, error)
        with suppress(Exception):
            scenario.project_failed_metadata()
    finally:
        scenario.cleanup()
    print(json.dumps(scenario.state, indent=2))
    return 0 if scenario.state.get("result") == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
