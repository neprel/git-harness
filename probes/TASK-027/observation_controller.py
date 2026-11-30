"""ONE ordinary PTY TUI observation; native execution only via reviewed launcher."""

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
from dataclasses import asdict
from pathlib import Path

import psutil

from git_harness.errors import GitHarnessError
from git_harness.harnesses.claude.channel import endpoint
from git_harness.history import HistoryStore
from git_harness.session import Target, native_session, read_registration, registered_owner

# Test-only support; product always resolves from the installed wheel.
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "works"))
sys.path.insert(0, str(Path(__file__).parent))
from observation_fixture import BUSY, FIXED, ROOT, SID, TARGET, TEXT  # noqa: E402


def plain(raw):
    text = raw.decode("utf-8", errors="replace")
    text = re.sub(r"\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)", "", text)
    return re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", text)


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
            count = self.output.count(b"\x1b[6n")
            while self.answered_dsr < count:
                x, y = self.renderer.cursor()
                os.write(self.master, f"\x1b[{y + 1};{x + 1}R".encode())
                self.answered_dsr += 1
        if self.status is None:
            waited, status = os.waitpid(self.pid, os.WNOHANG)
            if waited:
                self.status = os.waitstatus_to_exitcode(status)

    def write(self, raw):
        # No message payload, tmux paste, arbitrary native slash command or
        # permission-skip switch may enter the terminal.
        if raw not in {b"\r", b"1", b"\x1b[A", b"\x1b[A\x1b[A", b"/exit"}:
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
        descriptor = os.open(tty, os.O_RDWR | os.O_NOCTTY)
        try:
            attributes = termios.tcgetattr(descriptor)
            attributes[3] &= ~(termios.ECHO | termios.ECHONL)
            termios.tcsetattr(descriptor, termios.TCSANOW, attributes)
        finally:
            os.close(descriptor)
        until = time.monotonic() + 2
        while True:
            try:
                self.writer = os.open(self.fifo, os.O_WRONLY | os.O_NONBLOCK)
                break
            except OSError as error:
                if error.errno != errno.ENXIO or time.monotonic() >= until:
                    raise
                time.sleep(0.02)

    def tmux(self, *arguments, create=False):
        result = subprocess.run(
            ["tmux", "-u", *([] if create else ["-N"]), "-S", str(self.socket), *arguments],
            env=self.environment,
            capture_output=True,
            timeout=2,
        )
        if result.returncode:
            raise RuntimeError("private renderer operation failed: " + result.stderr.decode())
        return result.stdout.decode()

    def feed(self, raw):
        remaining, until = memoryview(raw), time.monotonic() + 2
        while remaining:
            if time.monotonic() >= until:
                raise TimeoutError("renderer output pipe blocked")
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

    def close(self):
        try:
            self.tmux("kill-server")
        finally:
            os.close(self.writer)
            self.temporary.cleanup()


class Scenario:
    def __init__(self, output, client):
        self.output, self.client = Path(output), client
        self.deadline = time.monotonic() + 180
        self.view = None
        self.target = Target(TARGET, ROOT / "work")
        self.report = {
            "kind": "observation",
            "acceptance": False,
            "native_tuis": 0,
            "workers": 0,
            "timers": 0,
            "automatic_direct_cleanup": "not implemented",
            "actions": [],
            "cli": [],
            "history": {},
        }

    def save(self):
        self.output.joinpath("controller.json").write_text(json.dumps(self.report, indent=2))

    def remaining(self, maximum=15):
        if self.output.joinpath("unexpected-request").exists():
            raise RuntimeError("fixed fixture rejected unexpected request")
        value = min(maximum, self.deadline - time.monotonic())
        if value <= 0:
            raise TimeoutError("finite observation deadline")
        return value

    def wait(self, predicate, seconds):
        until = time.monotonic() + self.remaining(seconds)
        while time.monotonic() < until:
            self.remaining()
            self.view.pump()
            result = predicate()
            if result:
                return result
            if self.view.status is not None:
                raise RuntimeError("TUI ended before observation")
        raise TimeoutError("finite observation phase expired")

    def core(self, *arguments, expected=0):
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
            capture_output=True,
            text=True,
            timeout=self.remaining(18),
        )
        self.report["cli"].append(
            {
                "argv": list(arguments),
                "exit": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "time_ns": time.time_ns(),
            }
        )
        self.save()
        if expected is not None and result.returncode != expected:
            raise AssertionError("actual Core result differs from bounded oracle")
        return result

    def selected(self):
        try:
            data = read_registration(self.target)
            owner, live = registered_owner(self.target, data)
            native = native_session(self.target, data, owner)
            if (
                live is not True
                or owner is None
                or native.session_id != SID
                or owner.process.pid != self.view.pid
                or owner.process.created_at != self.view.birth
                or not owner.runtime_id.startswith("claude-channel-v1:")
                or "tmux" in data
            ):
                return None
            endpoint(native.endpoints.get("url"))
            return native
        except (OSError, ValueError, KeyError, GitHarnessError):
            return None

    def action(self, name, raw, expected=None):
        frame = self.view.screen()
        if not frame or expected is not None and not expected(frame):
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

    def onboard(self):
        done = set()
        until = time.monotonic() + self.remaining(45)
        while time.monotonic() < until:
            self.remaining()
            self.view.pump()
            frame = self.view.screen()
            compact = "".join(frame.split())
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
                    3,
                )
                choice = ("key", b"\r")
            elif "Securitynotes:" in compact and "security" not in done:
                choice = ("security", b"\r")
            elif (
                "Accessingworkspace:" in compact
                and "Yes,Itrustthisfolder" in compact
                and "trust" not in done
            ):
                assert str(self.target.launch_directory) in frame
                if "❯No" in compact or "❯2.No" in compact:
                    self.action("select-only-generated-workspace", b"\x1b[A")
                    self.wait(
                        lambda: (
                            "❯Yes,Itrustthisfolder" in "".join(self.view.screen().split())
                            or "❯1.Yes,Itrustthisfolder" in "".join(self.view.screen().split())
                        ),
                        3,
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
                self.action("select-this-mcp-only-not-future-servers", b"\x1b[A\x1b[A")
                self.wait(lambda: "❯UsethisMCPserver" in "".join(self.view.screen().split()), 3)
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
                                    "Securitynotes:",
                                    "DoyouwanttousethisAPIkey?",
                                )
                            )
                        )

                    self.wait(transitioned, 8)
                    done.add("dev")
            elif "?forshortcuts" in compact and "dev" in done and self.selected() is not None:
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

    def history(self, native):
        home = Path(os.environ["CLAUDE_CONFIG_DIR"])
        rows, before = [], {}
        for path in (home / "projects").glob("*/" + SID + ".jsonl"):
            raw = path.read_bytes()
            before[str(path)] = hashlib.sha256(raw).hexdigest()
            if len(raw) > 4 * 1024 * 1024:
                raise ValueError("finite transcript bound exceeded")
            for line in raw.splitlines():
                value = json.loads(line)
                message = value.get("message")
                if not isinstance(message, dict):
                    continue
                content = message.get("content")
                encoded = json.dumps(content, ensure_ascii=False)
                if "TASK027" in encoded:
                    synthetic = (
                        [content]
                        if isinstance(content, str)
                        else [
                            block.get("text", "")
                            for block in content
                            if isinstance(block, dict) and "TASK027" in block.get("text", "")
                        ]
                        if isinstance(content, list)
                        else []
                    )
                    rows.append(
                        {key: value.get(key) for key in ("type", "isMeta", "uuid", "parentUuid")}
                        | {
                            "message_role": message.get("role"),
                            "synthetic_content": synthetic,
                            "content_type": type(content).__name__,
                            "line_sha256": hashlib.sha256(line).hexdigest(),
                        }
                    )
        self.output.joinpath("synthetic-transcript-rows.json").write_text(
            json.dumps(rows, ensure_ascii=False, indent=2)
        )
        self.report["history"]["native_rows"] = rows
        sync = self.core("sync", "--json", expected=None)
        self.report["history"]["sync_exit"] = sync.returncode
        try:
            snapshot = HistoryStore(self.target).snapshot()
            self.report["history"]["canonical_events"] = len(snapshot.events) if snapshot else None
            self.report["history"]["synthetic_canonical"] = (
                [
                    {"role": event.role, "text": event.content.text}
                    for event in snapshot.events
                    if hasattr(event.content, "text") and "TASK027" in event.content.text
                ]
                if snapshot
                else []
            )
            self.report["history"]["source"] = asdict(snapshot.source) if snapshot else None
        except Exception as error:
            self.report["history"]["canonical_error"] = type(error).__name__
        after = {name: hashlib.sha256(Path(name).read_bytes()).hexdigest() for name in before}
        self.report["history"]["native_hashes_before_sync"] = before
        self.report["history"]["native_unchanged_by_manual_sync"] = before == after
        self.report["history"]["manual_sync_is_not_finalization"] = True
        self.save()

    def run(self):
        from git_harness.harnesses.claude.channel_binding import DEVELOPMENT_FLAG

        assert (
            sys.platform == "linux"
            and platform.machine() == "aarch64"
            and Path("/.dockerenv").is_file()
        ), "private Linux ARM Docker required before client lookup"
        assert Path.cwd() == ROOT / "work"
        assert Path(os.environ["HOME"]).is_relative_to(ROOT)
        assert Path(os.environ["CLAUDE_CONFIG_DIR"]).is_relative_to(ROOT)
        assert hashlib.sha256(Path(self.client).read_bytes()).hexdigest() == (
            "cfb9dc1332fb6f92a683f835823e91b3179a803398ca7852cd2381a3cb1dea3b"
        )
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
            self.report["channel_endpoint"] = native.endpoints["url"]
            native_tty = os.readlink(f"/proc/{native.owner.process.pid}/fd/0")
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
            check = json.loads(self.core("check", "--json").stdout)
            assert check["available"] is True and check["status"] == "idle"
            self.core("message", TEXT, "--from", str(TARGET), expected=5)
            self.wait(lambda: self.output.joinpath("main-held").exists(), 20)
            check = json.loads(self.core("check", "--json").stdout)
            assert check["available"] is True and check["status"] == "busy"
            self.core("message", BUSY, expected=3)
            self.output.joinpath("release-main").touch()
            self.wait(lambda: FIXED in plain(self.view.output), 25)
            self.wait(
                lambda: json.loads(self.core("check", "--json").stdout).get("status") == "idle", 15
            )
            self.action("type-native-exit", b"/exit")
            self.wait(lambda: "❯/exit" in "".join(self.view.screen().split()), 5)
            self.action("submit-native-exit", b"\r")
            until = time.monotonic() + self.remaining(15)
            while self.view.status is None and time.monotonic() < until:
                self.view.pump()
            assert self.view.status == 0, "normal native exit was not observed"
            self.history(native)
            self.report.update(
                result="observation-complete", native_exit=0, parent_exit_seen_ns=time.time_ns()
            )
        except Exception as error:
            self.report.update(result="failed", error=repr(error))
            raise
        finally:
            self.output.joinpath("release-main").touch()
            if self.view is not None:
                try:
                    frame = self.view.screen()
                    self.output.joinpath("last-frame.txt").write_text(frame)
                    self.report["last_frame_stable"] = bool(frame)
                except Exception as error:
                    self.report["last_frame_error"] = repr(error)
                self.output.joinpath("terminal.bin").write_bytes(self.view.output)
                self.report["forced_fixture_cleanup"] = self.view.close()
            self.save()


if __name__ == "__main__":
    case = Scenario(sys.argv[1], sys.argv[2])
    case.run()
