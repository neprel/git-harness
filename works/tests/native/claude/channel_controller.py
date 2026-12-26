"""Current-runtime ordinary Channels TUI; explicit isolated native gate only."""

import errno
import fcntl
import hashlib
import json
import os
import platform
import pty
import re
import select
import shlex
import signal
import struct
import subprocess
import sys
import tempfile
import termios
import time
import traceback
from contextlib import suppress
from dataclasses import asdict
from pathlib import Path

import psutil

from git_harness.errors import GitHarnessError
from git_harness.harnesses import HARNESSES
from git_harness.history import HistoryStore, encode_event
from git_harness.processes import read_workers
from git_harness.session import Target, current_session, read_registration
from git_harness.session import process_alive as native_alive

# Test-only support; product always resolves from the installed wheel.
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from tests.native.claude.channel_fixture import BUSY, FIXED, ROOT, SID, TARGET, TEXT  # noqa: E402
from tests.native.claude.failure_projection import (  # noqa: E402
    channel_failure_facts,
    frame_facts,
    metadata_facts,
    observe,
    observe_cli,
    observe_timeout,
    timer_failure_facts,
)
from tests.support.provisioning import verify_client  # noqa: E402


def plain(raw):
    text = raw.decode("utf-8", errors="replace")
    text = re.sub(r"\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)", "", text)
    return re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", text)


def observed_mcp_selection(frame):
    """A diagnostic enum from the existing final frame, never input authority."""
    from tests.native.claude.controller import managed_mcp_selection

    try:
        return managed_mcp_selection(frame)
    except RuntimeError:
        return None


def onboarding_observation(frame, completed):
    """Diagnostic predicates from existing data; never input/consent authority."""
    compact = "".join(frame.split())
    visible = {
        "theme": "Choosethetextstyle",
        "key": "DoyouwanttousethisAPIkey?",
        "security": "Securitynotes:",
        "trust": "Accessingworkspace:",
        "mcp": "NewMCPserverfoundinthisproject:",
        "dev_warning": "WARNING:Loadingdevelopmentchannels",
        "shortcuts": "?forshortcuts",
    }
    return {
        **{"onboard_" + key + "_visible": text in compact for key, text in visible.items()},
        "onboard_trust_visible": "Trustthisfolder?" in compact or visible["trust"] in compact,
        **{
            "controller_" + key + "_step_done": key in completed
            for key in ("theme", "key", "security", "trust", "mcp", "dev")
        },
    }


def channel_envelope():
    return (
        '<channel source="git-harness">\n'
        + json.dumps({"from": str(TARGET), "message": TEXT}, ensure_ascii=False)
        + "\n</channel>"
    )


def graph_rows(raw):
    if len(raw) > 4 * 1024 * 1024 or not raw.endswith(b"\n"):
        raise ValueError("finite complete transcript required")
    lines = raw.splitlines()
    if len(lines) > 4096:
        raise ValueError("finite graph row bound")
    rows = []
    fields = (
        "type",
        "uuid",
        "parentUuid",
        "logicalParentUuid",
        "leafUuid",
        "sessionId",
        "cwd",
        "version",
        "isMeta",
        "isSidechain",
        "isCompactSummary",
        "isVisibleInTranscriptOnly",
        "subtype",
        "timestamp",
    )
    envelope = channel_envelope()
    for index, line in enumerate(lines):
        value = json.loads(line)
        if not isinstance(value, dict):
            raise ValueError("graph envelope")
        row = {key: value[key] for key in fields if key in value}
        row.update(
            index=index,
            line_sha256=hashlib.sha256(line).hexdigest(),
            keys=sorted(value),
            omitted_fields_sha256={
                key: hashlib.sha256(json.dumps(item, sort_keys=True).encode()).hexdigest()
                for key, item in value.items()
                if key not in fields and key != "message"
            },
        )
        message = value.get("message")
        if isinstance(message, dict):
            content = message.get("content")
            row.update(
                message_role=message.get("role"),
                content_type=type(content).__name__,
                content_sha256=hashlib.sha256(
                    json.dumps(content, sort_keys=True).encode()
                ).hexdigest(),
            )
            # Exact controlled content only. Unrelated Native strings and system
            # instructions are never exported, even if they contain TASK027.
            if content in (envelope, FIXED):
                row["synthetic_content"] = content
            elif isinstance(content, list):
                row["synthetic_content"] = [
                    block
                    for block in content
                    if isinstance(block, dict) and block == {"type": "text", "text": FIXED}
                ]
        rows.append(row)
    return rows


def canonical_state(snapshot):
    if snapshot is None:
        return {"events": [], "source": None, "sessions": {}}
    return {
        "events": [json.loads(encode_event(event)) for event in snapshot.events],
        "source": asdict(snapshot.source) if snapshot.source else None,
        "sessions": {key: asdict(value) for key, value in snapshot.sessions.items()},
    }


def process_alive(pid, birth):
    try:
        process = psutil.Process(pid)
        return process.create_time() == birth and process.status() != psutil.STATUS_ZOMBIE
    except psutil.NoSuchProcess:
        return False


def validate_end(report, automatic):
    history = report["history"]
    before = history["before_reply"]
    assert history["baseline_sync_exit"] == 0, "held-user sync did not establish history"
    assert [event.get("role") for event in before["events"]] == ["user"]
    assert history["before_exit_unsynced"] == before
    assert automatic["events"][: len(before["events"])] == before["events"]
    assert any(
        event.get("role") == "user" and event.get("content", {}).get("text") == channel_envelope()
        for event in automatic["events"]
    ), "actual channel user missing"
    assert automatic["source"] == {"harness": "claude", "session_id": SID}
    assert set(before["sessions"]) <= set(automatic["sessions"]), "End lost captured history source"
    assert report["timer_alive_before_exit"] is True
    assert report["timer_after_end"]["same_process_alive"] is False
    assert not report["timer_after_end"]["records"]
    assert report["descriptor_after_end"] == report["original_descriptor"]


def validate_checkpoint(report, checkpoint):
    """Direct-native exit uses supported explicit sync, not bulk work in End."""
    validate_end(report, report["history"]["after_automatic_end"])
    before = report["history"]["before_reply"]
    assert checkpoint["events"][: len(before["events"])] == before["events"]
    suffix = checkpoint["events"][len(before["events"]) :]
    assert suffix and any(
        event.get("role") == "assistant" and event.get("content", {}).get("text") == FIXED
        for event in suffix
    ), "sync did not append actual unsynced assistant"
    assert checkpoint["source"] == {"harness": "claude", "session_id": SID}
    assert checkpoint["sessions"] != before["sessions"], "sync did not advance cursor"


class View:
    """Reuse the qualified Pi test's stdlib PTY technique, not its native API."""

    def __init__(self, argv, environment, cwd):
        self.output, self.status = bytearray(), None
        self.answered_dsr = 0
        self.renderer = Renderer(environment)
        self.pid, self.master = pty.fork()
        if self.pid == 0:
            os.chdir(cwd)
            os.execve(argv[0], argv, environment)
        self.birth = psutil.Process(self.pid).create_time()
        fcntl.ioctl(self.master, termios.TIOCSWINSZ, struct.pack("HHHH", 40, 120, 0, 0))

    def pump(self):
        if os.environ.get("GIT_HARNESS_TASK059_COMPARISON") == "1":
            self._observe_task059_publication()
        if select.select([self.master], [], [], 0.02)[0]:
            try:
                raw = os.read(self.master, 65536)
            except OSError as error:
                if error.errno != errno.EIO:
                    raise
                raw = b""
            self.output.extend(raw)
            if len(self.output) > 2 * 1024 * 1024:
                raise ValueError("finite terminal output bound exceeded")
            self.renderer.feed(raw)
        # tmux recorded each position when it consumed the original query. Its
        # FIFO may finish later than this read, so drain on every existing pump.
        for reply in self.renderer.cursor_reports():
            if self.answered_dsr >= self.output.count(b"\x1b[6n"):
                raise ValueError("renderer cursor report has no original query")
            if os.write(self.master, reply) != len(reply):
                raise ValueError("renderer cursor reply write is incomplete")
            self.answered_dsr += 1
        if self.status is None:
            waited, status = os.waitpid(self.pid, os.WNOHANG)
            if waited:
                self.status = os.waitstatus_to_exitcode(status)

    def _observe_task059_publication(self):
        """Passive fixture-only first observation; no native validation/registration calls."""
        output = os.environ.get("GIT_HARNESS_TASK059_CURRENT_EVIDENCE")
        if output is None or getattr(self, "_task059_publication_seen", False):
            return
        path = Path(os.environ["CLAUDE_CONFIG_DIR"]) / "sessions" / (str(self.pid) + ".json")
        try:
            raw = path.read_bytes()
            record = json.loads(raw)
        except (OSError, ValueError):
            return
        destination = Path(output) / "first-native-publication.json"
        descriptor = os.open(destination, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(raw)
        (Path(output) / "publication-observation.json").write_text(
            json.dumps(
                {
                    "observed_monotonic_ns": time.monotonic_ns(),
                    "observed_wall_ns": time.time_ns(),
                    "pid_matches": record.get("pid") == self.pid,
                    "sha256": hashlib.sha256(raw).hexdigest(),
                    "keys": sorted(record),
                    "scope": "first polling observation, not exact native publication timestamp",
                }
            )
        )
        self._task059_publication_seen = True

    def write(self, raw):
        # No message payload, tmux paste, arbitrary native slash command or
        # permission-skip switch may enter the terminal.
        if raw not in {b"\r", b"1", b"\x1b[A", b"\x1b[B", b"\x1b[A\x1b[A", b"/exit"}:
            raise ValueError("unexpected fixture terminal input")
        if self.status is not None:
            raise ValueError("fixture TUI ended")
        os.write(self.master, raw)

    def close(self):
        forced = self.status is None
        if forced:
            try:
                process = psutil.Process(self.pid)
                if process.create_time() == self.birth and os.getpgid(self.pid) == self.pid:
                    os.killpg(self.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            until = time.monotonic() + 3
            while self.status is None and time.monotonic() < until:
                self.pump()
        os.close(self.master)
        self.renderer.close()
        return forced

    def screen(self):
        self.pump()
        first = self.renderer.capture()
        time.sleep(0.03)
        self.pump()
        second = self.renderer.capture()
        return second if first == second else ""


class Renderer:
    """Separate cat-only tmux screen; Native owns a different PTY/session.

    No send-keys, paste or native process runs in this renderer. FIFO bytes are
    display output only. This reuses existing native test screen machinery while
    leaving the actual Native terminal outside a tmux pane/endpoint.
    """

    def __init__(self, environment):
        # Fixed short private path also works with macOS's small Unix socket
        # path limit; long pytest workspace names must not become socket names.
        self.temporary = tempfile.TemporaryDirectory(prefix="task027-render-", dir="/tmp")
        directory = Path(self.temporary.name)
        self.socket, self.fifo = directory / "sock", directory / "stream"
        self.environment = environment
        os.mkfifo(self.fifo, 0o600)
        self.tmux(
            "-f",
            "/dev/null",
            "new-session",
            "-d",
            "-s",
            "render",
            "-x",
            "120",
            "-y",
            "40",
            "exec /bin/cat " + shlex.quote(str(self.fifo)),
            create=True,
        )
        # This is the output-only cat pane, created before Native's own PTY.
        # Device-query replies otherwise echo into the rendered current frame.
        tty = self.tmux("display-message", "-p", "-t", "render", "#{pane_tty}").strip()
        descriptor = os.open(tty, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
        try:
            attributes = termios.tcgetattr(descriptor)
            # Native's PTY already processed output; relay its bytes unchanged.
            attributes[1] &= ~termios.OPOST
            attributes[3] &= ~(termios.ECHO | termios.ECHONL | termios.ICANON)
            attributes[6][termios.VMIN] = 0
            attributes[6][termios.VTIME] = 0
            termios.tcsetattr(descriptor, termios.TCSANOW, attributes)
            while True:
                try:
                    self.writer = os.open(self.fifo, os.O_WRONLY | os.O_NONBLOCK)
                    break
                except OSError as error:
                    if error.errno != errno.ENXIO:
                        raise
                    time.sleep(0.02)
        except BaseException:
            os.close(descriptor)
            raise
        self.reader, self.report_pending = descriptor, b""

    def tmux(self, *arguments, create=False):
        # A renderer child can retain inherited descriptors after the client
        # exits. Observe the exact client's exit without waiting for pipe EOF.
        with tempfile.TemporaryFile() as stdout, tempfile.TemporaryFile() as stderr:
            result = subprocess.run(
                ["tmux", "-u", *([] if create else ["-N"]), "-S", str(self.socket), *arguments],
                env=self.environment,
                stdout=stdout,
                stderr=stderr,
            )
            stdout.seek(0)
            stderr.seek(0)
            if result.returncode:
                raise RuntimeError("private renderer operation failed: " + stderr.read().decode())
            return stdout.read().decode()

    def feed(self, raw):
        remaining = memoryview(raw)
        while remaining:
            if not select.select([], [self.writer], [], 0.05)[1]:
                continue
            try:
                remaining = remaining[os.write(self.writer, remaining) :]
            except BlockingIOError:
                continue

    def capture(self):
        return self.tmux("capture-pane", "-p", "-t", "render")

    def cursor(self):
        values = self.tmux(
            "display-message", "-p", "-t", "render", "#{cursor_x} #{cursor_y}"
        ).split()
        x, y = map(int, values)
        if not (0 <= x < 120 and 0 <= y < 40):
            raise ValueError("renderer cursor outside fixed geometry")
        return x, y

    def cursor_reports(self):
        """Read only tmux's cursor replies from this otherwise unused PTY input."""
        try:
            raw = os.read(self.reader, 65536)
        except BlockingIOError:
            return ()
        data = self.report_pending + raw
        replies = []
        for match in re.finditer(rb"\x1b\[([0-9]{1,3});([0-9]{1,3})R", data):
            row, column = map(int, match.groups())
            if not (1 <= row <= 40 and 1 <= column <= 120):
                raise ValueError("renderer cursor report outside fixed geometry")
            replies.append(match.group())
        # Retain only an unfinished cursor report, never unrelated mode/device
        # reports. The fixed geometry needs at most three digits per coordinate.
        tail = re.search(rb"(?:\x1b\[[0-9]{0,3}(?:;[0-9]{0,3})?|\x1b)$", data)
        self.report_pending = tail.group() if tail else b""
        return tuple(replies)

    def close(self):
        try:
            self.tmux("kill-server")
        finally:
            try:
                os.close(self.writer)
            finally:
                try:
                    os.close(self.reader)
                finally:
                    self.temporary.cleanup()


class Scenario:
    def __init__(self, output, client, *, progress_report=None):
        self.output, self.client = Path(output), client
        self.progress_report = progress_report
        self.view = None
        self.timer_exit = None
        self.target = Target(TARGET, ROOT / "work")
        self.report = {
            "kind": "observation",
            "acceptance": False,
            "native_tuis": 0,
            "workers": 0,
            "timers": 0,
            "automatic_direct_cleanup": "corrected candidate, not yet observed",
            "actions": [],
            "cli": [],
            "history": {},
        }

    def save(self):
        self.output.joinpath("controller.json").write_text(json.dumps(self.report, indent=2))
        self.checkpoint()

    def checkpoint(self):
        if getattr(self, "progress_report", None) is not None:
            with suppress(Exception):
                from scripts.run_native import write_incomplete_report

                write_incomplete_report(
                    self.progress_report, "claude-channels", "call", controller=self.report
                )

    def remaining(self, maximum=15):
        if self.output.joinpath("unexpected-request").exists():
            raise RuntimeError("fixed fixture rejected unexpected request")
        failure = None
        if sys.platform == "darwin":
            # Observe the existing private capture at this tick, not elapsed time.
            with suppress(Exception):
                facts = channel_failure_facts(self.output / "mcp-helper.stderr")
                phase = facts.get("channel_failure_phase")
                site = facts.get("channel_failure_site")
                kind = facts.get("channel_failure_type")
                final_sites = {1: (1, 2), 2: (3, 4), 3: (5, 6), 4: (7, 8), 5: (9,), 6: (10,)}
                if (
                    facts.get("channel_capture_status") == "tag-found"
                    and phase in final_sites
                    and site in final_sites[phase]
                    and type(kind) is int
                    and 1 <= kind <= 8
                ):
                    failure = facts
        if failure is not None:
            self.report.setdefault("failure_observation", {}).update(failure)
            raise RuntimeError("Claude MCP helper reported a final failure")
        return maximum

    def wait(self, predicate):
        self.report["stage"] = "channel_wait"
        self.report.setdefault("failure_observation", {})["wait_call_line"] = sys._getframe(
            1
        ).f_lineno
        self.checkpoint()
        while True:
            self.remaining()
            self.view.pump()
            result = predicate()
            if result:
                if getattr(self, "progress_report", None) is not None:
                    self.report["failure_observation"].pop("wait_call_line", None)
                    self.checkpoint()
                return result
            if self.view.status is not None:
                raise RuntimeError("TUI ended before observation")

    def reply_rendered(self):
        # Output observation only: replay cursor movement in the existing
        # renderer. Stripping escapes from byte history cannot reconstruct it.
        # Input/consent actions still use their unchanged fresh-frame guards.
        rendered = FIXED in self.view.renderer.capture()
        observation = self.report.setdefault("failure_observation", {})
        observation["reply_raw_contiguous"] = FIXED in plain(self.view.output)
        observation["reply_rendered_current"] = rendered
        observation["reply_rendered_any"] = observation.get("reply_rendered_any", False) or rendered
        return rendered

    def core(self, *arguments, expected=0):
        from tests.native.claude.controller import _with_pty_pump

        def invoke():
            # Wait for the root CLI, independent of inherited descriptor EOF.
            # Keep the native PTY moving while that one invocation is active.
            with tempfile.TemporaryFile() as output, tempfile.TemporaryFile() as errors:
                result = subprocess.run(
                    [
                        sys.executable,
                        "-I",
                        "-B",
                        "-m",
                        "git_harness",
                        *arguments,
                        "--target",
                        str(TARGET),
                        "--timeout",
                        "15s",
                    ],
                    cwd=self.target.launch_directory,
                    env=dict(os.environ),
                    stdin=subprocess.DEVNULL,
                    stdout=output,
                    stderr=errors,
                    text=True,
                )
                result.stdout = os.pread(
                    output.fileno(), os.fstat(output.fileno()).st_size, 0
                ).decode()
                result.stderr = os.pread(
                    errors.fileno(), os.fstat(errors.fileno()).st_size, 0
                ).decode()
                return result

        result = _with_pty_pump(self.view, invoke)
        # Consecutive read-only readiness polls need only the last actual result.
        if (
            arguments == ("check", "--json")
            and self.report["cli"]
            and self.report["cli"][-1]["argv"] == list(arguments)
        ):
            self.report["cli"].pop()
        self.report["cli"].append(
            {
                "argv": list(arguments),
                "exit": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "time_ns": time.time_ns(),
            }
        )
        observe_cli(
            self.report,
            [sys.executable, "-I", "-B", "-m", "git_harness", *arguments],
            expected,
            result.returncode,
            target=TARGET,
            result=result,
        )
        if (
            sys.platform == "darwin"
            and arguments[:1] == ("timer",)
            and expected is not None
            and result.returncode != expected
        ):
            with suppress(Exception):
                self.report.setdefault("failure_observation", {}).update(
                    timer_failure_facts(self.output / "timer-worker.log")
                )
        self.save()
        if expected is not None and result.returncode != expected:
            raise AssertionError("actual Core result differs from bounded oracle")
        return result

    def wait_ready(self, native, *, expected_status="idle"):
        """Observe the required state of the captured runtime, never a successor."""
        assert expected_status in {"idle", "busy"}
        descriptor = self.report["original_descriptor"]

        def same_runtime():
            assert read_registration(self.target) == descriptor
            assert self.selected() == native
            if self.view.status is not None:
                raise RuntimeError("TUI ended before readiness")

        def ready():
            same_runtime()
            result = self.core("check", "--json", expected=None)
            same_runtime()
            check = json.loads(result.stdout)
            assert not result.stderr
            assert type(check) is dict
            assert all(
                check[key] == value
                for key, value in {
                    "target": str(self.target.path),
                    "agent_id": descriptor["agent_id"],
                    "harness": native.harness,
                    "session_id": native.session_id,
                }.items()
            )
            available, status = check["available"], check["status"]
            assert available is None or type(available) is bool
            assert type(status) is str
            if available is None:
                assert result.returncode == 5 and status == "unknown"
            elif available is False:
                assert result.returncode == 3 and status == "offline"
            else:
                assert result.returncode == 0 and status in {"idle", "busy", "waiting", "unknown"}
            return available is True and status == expected_status

        self.wait(ready)

    def selected(self):
        def observe(call=None, rejected=None, group=None, missing=None, selected=None):
            # Optional observations cannot alter the selection result/error.
            with suppress(Exception):
                self.report.setdefault("failure_observation", {}).update(
                    selection_error_at_call=call,
                    selection_reject_predicate=rejected,
                    selection_error_group=group,
                    selection_missing_file_cause=missing,
                    selection_observed=selected,
                )

        observe()
        call = 1
        try:
            data = read_registration(self.target)
            call = 2
            native = current_session(self.target, HARNESSES, 15, data=data)
            owner = native.owner
            call = None
            if owner is None:
                observe(rejected=2, selected=False)
                return None
            call = 3
            live = native_alive(owner.process)
            call = None
            if live is not True:
                observe(rejected=1, selected=False)
                return None
            if native.session_id != SID:
                observe(rejected=3, selected=False)
                return None
            if owner.process.pid != self.view.pid:
                observe(rejected=4, selected=False)
                return None
            if owner.process.created_at != self.view.birth:
                observe(rejected=5, selected=False)
                return None
            if "tmux" in data:
                observe(rejected=7, selected=False)
                return None
            call = 4
            endpoint(native.endpoints.get("url"))
            observe(selected=True)
            return native
        except (OSError, ValueError, KeyError, GitHarnessError) as error:
            group = next(
                index
                for index, kind in enumerate((OSError, ValueError, KeyError, GitHarnessError), 1)
                if isinstance(error, kind)
            )
            observe(
                call=call,
                group=group,
                selected=False,
                missing=isinstance(error, FileNotFoundError)
                or isinstance(error.__cause__, FileNotFoundError),
            )
            return None

    def action(self, name, raw, expected=None):
        frame = self.view.screen()
        if not frame:
            identity = self.view.pid, self.view.birth

            def owned():
                if (
                    (self.view.pid, self.view.birth) != identity
                    or self.view.status is not None
                    or process_alive(*identity) is not True
                ):
                    raise RuntimeError("fixture Native association changed before input")

            while not frame:
                self.remaining()
                owned()
                self.view.pump()
                frame = self.view.screen()
            owned()
        if expected is not None and not expected(frame):
            raise RuntimeError("no stable fresh screen for fixture input")
        self.output.joinpath("screen-" + name + ".txt").write_text(frame)
        self.view.write(raw)
        self.report["actions"].append(
            {
                "name": name,
                "time_ns": time.time_ns(),
                "screen_sha256": hashlib.sha256(frame.encode()).hexdigest(),
            }
        )
        self.save()

    def select_this_mcp(self):
        from tests.native.claude.controller import managed_mcp_selection

        def selected(frame, option):
            try:
                return managed_mcp_selection(frame) == option
            except RuntimeError:
                return False

        # The two selections share the original three-second budget. Each key
        # follows a fresh readback; never submit the future-server selection.
        for before, after in ((2, 1), (1, 0)):
            self.action(
                "select-this-mcp-step-" + str(after),
                b"\x1b[A",
                expected=lambda frame, before=before: selected(frame, before),
            )
            self.wait(
                lambda after=after: selected(self.view.screen(), after),
            )

    def onboard(self, *, ordinary=False):
        done = set()
        self.onboard_steps = done
        while True:
            self.remaining()
            self.view.pump()
            frame = self.view.screen()
            if getattr(self, "progress_report", None) is not None:
                self.report.setdefault("failure_observation", {}).update(
                    onboarding_observation(frame, done)
                )
                self.checkpoint()
            compact = "".join(frame.split())
            current_trust = "Trustthisfolder?" in compact
            choice = None
            if "Choosethetextstyle" in compact and "theme" not in done:
                choice = ("theme", b"\r")
            elif "DoyouwanttousethisAPIkey?" in compact and "key" not in done:
                if "❯No" not in compact and "❯2.No" not in compact:
                    continue
                self.action("select-private-dummy-api-key", b"\x1b[A")
                self.wait(
                    lambda: (
                        "❯Yes" in "".join(self.view.screen().split())
                        or "❯1.Yes" in "".join(self.view.screen().split())
                    ),
                )
                choice = ("key", b"\r")
            elif "Securitynotes:" in compact and "security" not in done:
                choice = ("security", b"\r")
            elif (
                (current_trust or "Accessingworkspace:" in compact)
                and "Yes,Itrustthisfolder" in compact
                and "trust" not in done
            ):
                assert str(self.target.launch_directory) in frame
                if "❯No" in compact or "❯2.No" in compact:
                    self.action(
                        "select-only-generated-workspace", b"\x1b[B" if current_trust else b"\x1b[A"
                    )
                    self.wait(
                        lambda: (
                            "❯Yes,Itrustthisfolder" in "".join(self.view.screen().split())
                            or "❯1.Yes,Itrustthisfolder" in "".join(self.view.screen().split())
                        ),
                    )
                elif (
                    "❯Yes,Itrustthisfolder" not in compact
                    and "❯1.Yes,Itrustthisfolder" not in compact
                ):
                    continue
                choice = ("trust", b"\r")
            elif (
                "NewMCPserverfoundinthisproject:" in compact
                and "git-harness" in compact
                and "mcp" not in done
            ):
                if (
                    not all(
                        label in compact
                        for label in (
                            "UsethisMCPserver",
                            "UsethisandallfutureMCPserversinthisproject",
                            "ContinuewithoutusingthisMCPserver",
                        )
                    )
                    or "❯ContinuewithoutusingthisMCPserver" not in compact
                ):
                    continue
                self.select_this_mcp()
                choice = ("mcp", b"\r")
            elif "WARNING:Loadingdevelopmentchannels" in compact and "dev" not in done:
                # Exact pinned ordinary indexed renderer; alternate layouts
                # remain unverified. Numeric selection invokes onConfirm once,
                # without guessing Enter/default focus or a second key attempt.
                if "1.Iamusingthisforlocaldevelopment" in compact and "2.Exit" in compact:
                    before = hashlib.sha256(frame.encode()).hexdigest()
                    self.action(
                        "normal-local-development-consent-once",
                        b"1",
                        expected=lambda current: all(
                            label in "".join(current.split())
                            for label in (
                                "WARNING:Loadingdevelopmentchannels",
                                "1.Iamusingthisforlocaldevelopment",
                                "2.Exit",
                            )
                        ),
                    )

                    def transitioned(before=before):
                        current = self.view.screen()
                        compact_current = "".join(current.split())
                        return (
                            current
                            and hashlib.sha256(current.encode()).hexdigest() != before
                            and "WARNING:Loadingdevelopmentchannels" not in compact_current
                            and any(
                                marker in compact_current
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

                    self.wait(transitioned)
                    done.add("dev")
            elif "?forshortcuts" in compact:
                if ordinary:
                    return True
                if "dev" in done and self.selected() is not None:
                    return self.selected()
            if choice is not None:
                time.sleep(0.25)
                if choice[0] == "mcp":
                    self.action(
                        "confirm-mcp",
                        choice[1],
                        expected=lambda current: (
                            "❯UsethisMCPserver" in "".join(current.split())
                            and "NewMCPserverfoundinthisproject:git-harness"
                            in "".join(current.split())
                        ),
                    )
                else:
                    self.action("confirm-" + choice[0], choice[1])
                done.add(choice[0])
            if self.view.status is not None:
                raise RuntimeError("TUI exited during normal consent")
        raise TimeoutError("normal consent/readiness was not completed")

    def transcript(self, label):
        """Retain every graph row, but no Native system/private message content."""
        home = Path(os.environ["CLAUDE_CONFIG_DIR"])
        files = list((home / "projects").glob("*/" + SID + ".jsonl"))
        assert len(files) == 1, "one selected Native transcript required"
        raw = files[0].read_bytes()
        rows = graph_rows(raw)
        self.output.joinpath(label + "-native-graph.json").write_text(
            json.dumps(rows, ensure_ascii=False, indent=2)
        )
        return {
            "path": str(files[0]),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "bytes": len(raw),
            "rows": len(rows),
        }

    def canonical(self, label):
        snapshot = HistoryStore(self.target).snapshot()
        result = canonical_state(snapshot)
        self.report["history"][label] = result
        self.save()
        return result

    def start_timer(self):
        assert not read_workers(self.target, "timers")
        assert not read_workers(self.target, "watchers")
        log = self.output / "timer-worker.log"
        log.touch(mode=0o600, exist_ok=False)
        self.core(
            "timer",
            "--every",
            "1h",
            "--check-interval",
            "1h",
            "--background",
            "--name",
            "TASK027-never-fires",
            "--log-file",
            str(log),
        )
        records = read_workers(self.target, "timers")
        assert len(records) == 1 and records[0]["status"] == "running"
        record = records[0]
        assert record["agent_id"] == self.report["original_owner"]["agent_id"]
        self.report.update(workers=1, timers=1, timer=record)
        if sys.platform == "darwin":
            from tests.native.claude.channel_darwin import OriginalTimerExit

            self.timer_exit = OriginalTimerExit(record)
        self.save()

    def sample_hooks(self, native):
        # Read-only evidence of the actual managed invocation; never wraps the
        # product hook, changes its parent or treats observer output as an ack.
        known = self.report.setdefault("managed_hook_processes", {})
        try:
            children = psutil.Process(native.owner.process.pid).children()
        except psutil.Error:
            return
        for child in children:
            try:
                args = child.cmdline()
                if len(args) == 5 and args[1:] == [
                    "-I",
                    "-B",
                    "-m",
                    "git_harness.harnesses.claude.hooks",
                ]:
                    known[str(child.pid)] = {
                        "pid": child.pid,
                        "birth": child.create_time(),
                        "ppid": child.ppid(),
                        "observed_ns": time.time_ns(),
                    }
            except psutil.Error:
                continue

    def history(self, native):
        # All automatic results are captured BEFORE any manual post-quit sync.
        after = self.transcript("after-exit")
        self.report["history"]["after_native"] = after
        automatic = self.canonical("after_automatic_end")
        timer = self.report["timer"]
        self.report["timer_after_end"] = {
            "same_process_alive": process_alive(timer["pid"], timer["created_at"]),
            "records": read_workers(self.target, "timers"),
        }
        self.report["descriptor_after_end"] = read_registration(self.target)
        raw = Path(after["path"]).read_bytes()
        baseline = self.report["history"]["baseline_native"]
        self.report["history"]["native_original_prefix_preserved"] = (
            hashlib.sha256(raw[: baseline["bytes"]]).hexdigest() == baseline["sha256"]
        )
        self.report["history"]["automatic_cursors_match_native_prefix"] = all(
            checkpoint["cursor"]["prefix_sha256"]
            == hashlib.sha256(raw[: checkpoint["cursor"]["byte_offset"]]).hexdigest()
            and checkpoint["cursor"]["session_id"] == SID
            for checkpoint in automatic["sessions"].values()
        )
        self.save()
        validate_end(self.report, automatic)
        assert self.report["history"]["native_original_prefix_preserved"]
        assert self.report["history"]["automatic_cursors_match_native_prefix"]
        sync = self.core("sync", "--json", expected=None)
        self.report["history"]["post_exit_sync_exit"] = sync.returncode
        checkpoint = self.canonical("after_explicit_sync")
        self.report["history"]["checkpoint_cursors_match_native_prefix"] = all(
            saved["cursor"]["prefix_sha256"]
            == hashlib.sha256(raw[: saved["cursor"]["byte_offset"]]).hexdigest()
            and saved["cursor"]["session_id"] == SID
            for saved in checkpoint["sessions"].values()
        )
        self.save()
        assert sync.returncode == 0
        validate_checkpoint(self.report, checkpoint)
        assert self.report["history"]["checkpoint_cursors_match_native_prefix"]
        noop = self.core("sync", "--json", expected=None)
        self.report["history"]["post_exit_noop_sync_exit"] = noop.returncode
        repeated = self.canonical("after_manual_noop")
        self.report["history"]["native_unchanged_by_manual_sync"] = (
            hashlib.sha256(Path(after["path"]).read_bytes()).hexdigest() == after["sha256"]
        )
        self.save()
        assert noop.returncode == 0 and repeated["events"] == checkpoint["events"]
        assert repeated["source"] == checkpoint["source"]
        assert self.report["history"]["native_unchanged_by_manual_sync"]

    def run(self):
        DEVELOPMENT_FLAG = "--dangerously-load-development-channels"

        mac = sys.platform == "darwin" and platform.machine() in {"arm64", "x86_64"}
        assert mac or (
            sys.platform == "linux"
            and platform.machine() == "aarch64"
            and Path("/.dockerenv").is_file()
        ), "private Linux ARM Docker or macOS required before client lookup"
        import git_harness

        package = Path(git_harness.__file__).resolve().parent
        current = {
            str(path.relative_to(package)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in package.rglob("*")
            if path.suffix in {".py", ".ts"}
        }
        expected = json.loads(self.output.joinpath("current-runtime.json").read_text())
        assert current == expected, "controller must use the current parent runtime"
        self.report["current_runtime_origin"] = str(package)
        self.report["current_runtime_hashes"] = current
        assert Path.cwd() == ROOT / "work"
        assert Path(os.environ["HOME"]).is_relative_to(ROOT)
        assert Path(os.environ["CLAUDE_CONFIG_DIR"]).is_relative_to(ROOT)
        client_record = json.loads(self.output.joinpath("current-client.json").read_text())
        assert Path(client_record["executable"]).resolve() == Path(self.client).resolve()
        verify_client(client_record)
        if any(
            name in os.environ for name in ("TMUX", "TMUX_PANE", "_GIT_HARNESS_CLAUDE_REGISTRATION")
        ):
            raise RuntimeError("ordinary PTY must have no tmux/owned-run handoff")
        argv = [
            self.client,
            DEVELOPMENT_FLAG,
            "server:git-harness",
            "--model",
            "claude-haiku-4-5-20251001",
            "--session-id",
            SID,
        ]
        try:
            self.report["native_launch_attempts"] = 1
            self.save()
            self.view = View(argv, dict(os.environ), self.target.launch_directory)
            self.report["native_tuis"] = 1
            native = self.onboard()
            self.report["original_owner"] = asdict(native.owner)
            self.report["original_descriptor"] = read_registration(self.target)
            self.report["channel_endpoint"] = native.endpoints["url"]
            native_tty = (
                psutil.Process(native.owner.process.pid).terminal()
                if mac
                else os.readlink(f"/proc/{native.owner.process.pid}/fd/0")
            )
            if mac:
                assert native_tty and psutil.Process(native.owner.process.pid).create_time() == (
                    native.owner.process.created_at
                )
            renderer_tty = self.view.renderer.tmux(
                "display-message", "-p", "-t", "render", "#{pane_tty}"
            ).strip()
            renderer_pid = int(
                self.view.renderer.tmux(
                    "display-message", "-p", "-t", "render", "#{pane_pid}"
                ).strip()
            )
            assert native_tty != renderer_tty
            assert renderer_pid not in {
                process.pid for process in psutil.Process(native.owner.process.pid).parents()
            }
            self.report["ordinary_terminal"] = {
                "native_tty": native_tty,
                "renderer_tty": renderer_tty,
                "native_outside_renderer_pane": True,
                "tmux_endpoint": False,
            }
            self.save()
            self.wait_ready(native)
            self.start_timer()
            self.core("message", TEXT, "--from", str(TARGET), expected=5)
            self.wait(lambda: self.output.joinpath("main-held").exists())
            self.wait_ready(native, expected_status="busy")
            self.core("message", BUSY, expected=3)
            self.report["history"]["baseline_native"] = self.transcript("held-user")
            baseline_sync = self.core("sync", "--json", expected=None)
            self.report["history"]["baseline_sync_exit"] = baseline_sync.returncode
            self.canonical("before_reply")
            self.output.joinpath("release-main").touch()
            self.wait(self.reply_rendered)
            self.wait_ready(native)
            self.report["history"]["reply_native"] = self.transcript("reply-unsynced")
            self.canonical("before_exit_unsynced")
            timer = self.report["timer"]
            self.report["timer_alive_before_exit"] = process_alive(
                timer["pid"], timer["created_at"]
            )
            self.report["exit_submitted_ns"] = time.time_ns()
            self.save()
            self.action("type-native-exit", b"/exit")
            self.wait(lambda: "❯/exit" in "".join(self.view.screen().split()))
            self.action("submit-native-exit", b"\r")
            while self.view.status is None:
                self.sample_hooks(native)
                self.view.pump()
            assert self.view.status == 0, "normal native exit was not observed"
            if mac:
                self.report["original_timer_exit"] = self.timer_exit.observed(
                    self.report, controlled_end=True
                )
            self.history(native)
            self.report.update(
                result="observation-complete", native_exit=0, parent_exit_seen_ns=time.time_ns()
            )
        except Exception as error:
            with suppress(Exception):
                observe_timeout(self.report, error)
            # Reuse the existing closed frame projection, retaining the caller
            # before core even when the exception crosses the pumping worker.
            owned_frames = [
                frame
                for frame in traceback.extract_tb(error.__traceback__)
                if Path(frame.filename).name in {"channel_controller.py", "controller.py"}
            ][:4]
            self.report["traceback"] = "".join(
                f'  File "{Path(frame.filename).name}", line {frame.lineno}, in {frame.name}\n'
                for frame in owned_frames
            )
            self.report.update(
                result="failed",
                error=repr(error),
                error_type=type(error).__name__,
                error_line=traceback.extract_tb(error.__traceback__)[-1].lineno,
                error_file=Path(traceback.extract_tb(error.__traceback__)[-1].filename).name,
            )
            self.save()
            raise
        finally:
            self.output.joinpath("release-main").touch()
            if self.timer_exit is not None:
                try:
                    self.timer_exit.close()
                except OSError as error:
                    self.report.update(
                        result="failed", timer_observer_close_error=type(error).__name__
                    )
            self.report["forced_worker_cleanup"] = False
            timer = self.report.get("timer")
            try:
                if timer and process_alive(timer["pid"], timer["created_at"]):
                    self.report["forced_worker_cleanup"] = True
                    process = psutil.Process(timer["pid"])
                    process.terminate()
                    process.wait(timeout=3)
            except psutil.Error as error:
                self.report["worker_fixture_cleanup_error"] = type(error).__name__
            if self.view is not None:
                try:
                    frame = self.view.screen()
                    if self.report.get("result") == "failed" and sys.platform == "darwin":
                        with suppress(Exception):
                            observe(self.report, **frame_facts(frame))
                            observe(
                                self.report,
                                **metadata_facts(
                                    Path(os.environ["CLAUDE_CONFIG_DIR"]),
                                    self.view.pid,
                                    SID,
                                    self.target.launch_directory,
                                ),
                            )
                    self.output.joinpath("last-frame.txt").write_text(frame)
                    self.report["last_frame_stable"] = bool(frame)
                    self.report.setdefault("failure_observation", {})["mcp_selected_option"] = (
                        observed_mcp_selection(frame)
                    )
                    self.report["failure_observation"].update(
                        onboarding_observation(frame, getattr(self, "onboard_steps", set()))
                    )
                except Exception as error:
                    self.report["last_frame_error"] = repr(error)
                self.output.joinpath("terminal.bin").write_bytes(self.view.output)
                self.report["forced_fixture_cleanup"] = self.view.close()
            self.save()



# Legacy Channels fixture URL predicate only; not product transport code.
def endpoint(url):
    from urllib.parse import urlsplit

    if not isinstance(url, str):
        raise ValueError("Claude channel endpoint is absent")
    parts = urlsplit(url)
    match = re.fullmatch(
        r"/claude-channel/v1/([1-9][0-9]*)/([0-9a-f.pex+-]+)/([0-9a-f]{32})", parts.path
    )
    if (
        parts.scheme != "http"
        or parts.hostname != "127.0.0.1"
        or not parts.port
        or parts.username is not None
        or parts.password is not None
        or parts.query
        or parts.fragment
        or match is None
        or parts.netloc != f"127.0.0.1:{parts.port}"
    ):
        raise ValueError("Claude channel endpoint is not a private child URL")
    created = float.fromhex(match[2])
    if created <= 0:
        raise ValueError("Claude channel child birth is invalid")
    return parts, int(match[1]), created



if __name__ == "__main__":
    case = Scenario(
        sys.argv[1],
        sys.argv[2],
        progress_report=(
            Path(sys.argv[sys.argv.index("--progress-report") + 1])
            if "--progress-report" in sys.argv[3:]
            else None
        ),
    )
    case.run()
