"""Finite actual installed Core scenario. Never patches adapters or native facts."""

import json
import os
import shlex
import subprocess
import sys
import time
from pathlib import Path

import psutil

from git_harness.harnesses import HARNESSES
from git_harness.harnesses.base import ProbeRequest
from git_harness.history import HistoryStore
from git_harness.processes import read_workers
from git_harness.session import Target, native_session, read_registration, registered_owner

PAYLOAD = "TASK012_CORE_世界\nexact second line"
UNSENT = "TASK012_UNSENT"
FIXED = "TASK012_FIXED_REPLY"


def same_process(pid, birth):
    try:
        return psutil.Process(pid).create_time() == birth
    except psutil.NoSuchProcess:
        return False
    except psutil.AccessDenied:
        return None


class Scenario:
    def __init__(self):
        self.started = time.monotonic()
        self.deadline = self.started + 85
        self.cleanup_deadline = self.started + 90
        self.output = Path("/evidence")
        self.target = Target(Path.cwd() / "owned-recipient.json", Path.cwd())
        self.adapter = HARNESSES["claude"]
        self.home = Path(os.environ["CLAUDE_CONFIG_DIR"])
        self.socket = None
        self.known = {}
        self.state = {
            "scope": "one fresh Core turn, one cold resume/clear, original finalization",
            "actions": [],
            "cli": [],
            "views": [],
            "forced_cleanup": False,
        }

    def remaining(self, maximum):
        value = min(maximum, self.deadline - time.monotonic())
        if value <= 0:
            raise TimeoutError("finite installed Core scenario deadline")
        if (self.output / "unexpected-request").exists():
            raise RuntimeError("unknown mock request; stop case")
        return value

    def tmux(self, *args, data=None, create=False):
        result = subprocess.run(
            ["tmux", *([] if create else ["-N"]), "-S", self.socket, *args],
            input=data,
            text=True,
            capture_output=True,
            timeout=self.remaining(3),
        )
        if result.returncode:
            raise RuntimeError("private tmux operation failed: " + result.stderr)
        return result.stdout

    def track(self, pid):
        process = psutil.Process(pid)
        birth = process.create_time()
        if pid in self.known and self.known[pid] != birth:
            raise RuntimeError("known test PID reused")
        if pid not in self.known and len(self.known) >= 256:
            raise RuntimeError("owned fixture identity bound exceeded")
        self.known[pid] = birth

    def screen(self):
        fields = (
            self.tmux(
                "display-message",
                "-p",
                "-t",
                "%0",
                "#{pane_pid}\t#{pane_dead}\t#{pane_dead_status}\t#{cursor_x}\t#{cursor_y}\t#{pane_width}\t#{pane_height}\t#{pid}",
            )
            .strip()
            .split("\t")
        )
        row = {
            "phase": self.phase,
            "elapsed": time.monotonic() - self.started,
            "fields": fields,
            "text": self.tmux("capture-pane", "-p", "-t", "%0"),
        }
        for pid in (int(fields[0]), int(fields[7])):
            try:
                self.track(pid)
                if pid == int(fields[0]):
                    children = psutil.Process(pid).children(recursive=True)
                    if len(children) > 128:
                        raise RuntimeError("owned fixture child bound exceeded")
                    for child in children:
                        self.track(child.pid)
            except psutil.NoSuchProcess:
                pass
        with (self.output / "owned-screens.jsonl").open("a") as stream:
            stream.write(json.dumps(row) + "\n")
        return row

    def keys(self, label, *keys):
        self.tmux("send-keys", "-t", "%0", *keys)
        self.state["actions"].append({"phase": self.phase, "label": label, "keys": keys})

    def cli(self, *args, expected=0):
        result = subprocess.run(
            [
                sys.executable,
                "-I",
                "-B",
                "-m",
                "git_harness",
                *args,
                "--target",
                str(self.target.path),
                "--timeout",
                "5s",
            ],
            capture_output=True,
            text=True,
            input="",
            timeout=self.remaining(8),
        )
        self.state["cli"].append(
            {
                "argv": args,
                "exit": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr,
            }
        )
        if expected is not None and result.returncode != expected:
            raise RuntimeError("actual common CLI result differs: " + str(args))
        return result

    def view(self):
        data = read_registration(self.target)
        owner, alive = registered_owner(self.target, data)
        assert owner is not None and alive is True
        native = native_session(self.target, data, owner)
        before = [
            (p, p.read_bytes(), p.stat().st_mtime_ns)
            for p in (self.target.path, self.target.runtime_directory / "owners.json")
        ]
        state = self.adapter.probe(ProbeRequest(native, 5))
        assert all(
            (p.read_bytes(), p.stat().st_mtime_ns) == (raw, mtime) for p, raw, mtime in before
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
        self.track(owner.process.pid)
        self.track(json.loads(owner.runtime_id[len("claude-owned-v1:") :])["helper"]["pid"])
        return native, state

    def wait_empty(self, seconds=12):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            self.remaining(1)
            self.screen()
            try:
                native, state = self.view()
                if state.available is True and state.safe_terminal:
                    return native
            except (OSError, ValueError):
                pass
            time.sleep(0.15)
        raise TimeoutError("actual public probe did not confirm exact empty input")

    def onboard(self):
        done = set()
        end = time.monotonic() + 23
        while time.monotonic() < end:
            row = self.screen()
            compact = "".join(row["text"].split())
            if "Choosethetextstyle" in compact and "theme" not in done:
                self.keys("normal-theme", "Enter")
                done.add("theme")
            elif "DoyouwanttousethisAPIkey?" in compact and "key" not in done:
                self.keys("select-private-dummy-key", "Up")
                time.sleep(0.35)
                self.keys("confirm-private-dummy-key", "Enter")
                done.add("key")
            elif "Securitynotes:" in compact and "security" not in done:
                self.keys("normal-security-notes", "Enter")
                done.add("security")
            elif (
                "Accessingworkspace:" in compact
                and "Yes,Itrustthisfolder" in compact
                and "trust" not in done
            ):
                assert str(self.target.launch_directory) in compact
                if "❯No" in compact or "❯2.No" in compact:
                    self.keys("select-generated-workspace-trust", "Up")
                    time.sleep(0.35)
                self.keys("confirm-generated-workspace-trust", "Enter")
                done.add("trust")
            elif "?forshortcuts" in compact:
                return self.wait_empty()
            if row["fields"][1] == "1":
                raise RuntimeError("Core launch ended before ordinary startup")
            time.sleep(0.15)
        raise TimeoutError("ordinary onboarding not completed")

    def launch(self, phase, resume=False):
        self.phase = phase
        self.socket = "/tmp/task012-owned-" + phase + ".sock"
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
        return self.onboard()

    def native_command(self, text):
        self.wait_empty()
        self.keys("type-native-command", "-l", text)
        time.sleep(0.35)
        row = self.screen()
        assert ("❯\u00a0" + text) in row["text"]
        self.keys("submit-native-command", "Enter")

    def exit(self):
        self.native_command("/exit")
        end = time.monotonic() + 10
        while time.monotonic() < end:
            time.sleep(0.15)
            row = self.screen()
            if row["fields"][1] == "1":
                assert row["fields"][2] == "0", "native/helper/Core did not exit cleanly"
                self.state.setdefault("normal_core_exit", {})[self.phase] = 0
                break
        else:
            raise TimeoutError("normal Core exit not observed")
        self.tmux("kill-server")
        self.socket = None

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
        self.state["fresh_timer"] = timer
        return timer

    def verify_timer_stopped(self, timer):
        end = min(self.deadline, time.monotonic() + 0.8)
        while same_process(timer["pid"], timer["created_at"]) is True and time.monotonic() < end:
            time.sleep(0.05)
        assert same_process(timer["pid"], timer["created_at"]) is False
        assert read_workers(self.target, "timers") == []
        self.state["fresh_timer_stopped_by_normal_finalizer"] = True

    def run(self):
        first = self.launch("fresh")
        self.state["first_sid"] = first.session_id
        self.state["first_label"] = first.owner.agent_id
        self.cli("check", "--json")
        timer = self.start_timer(first)
        self.keys("type-unsent-marker", "-l", UNSENT)
        time.sleep(0.35)
        result = self.cli("message", "MUST_NOT_SUBMIT", expected=None)
        assert result.returncode != 0 and not (self.output / "main-seen").exists()
        assert UNSENT in self.screen()["text"]
        self.keys("clear-observed-unsent-marker", "C-c")
        self.wait_empty()
        result = self.cli("message", PAYLOAD)
        assert "tmux" in result.stdout
        end = time.monotonic() + 5
        while not (self.output / "main-seen").exists() and time.monotonic() < end:
            self.remaining(1)
            time.sleep(0.05)
        assert (self.output / "main-seen").exists(), "expected main request not received"
        native, busy = self.view()
        assert busy.available is True and busy.status == "busy" and not busy.safe_terminal
        assert self.cli("message", "BUSY_MUST_NOT_SUBMIT", expected=None).returncode != 0
        (self.output / "allow-response").touch()
        end = time.monotonic() + 10
        while FIXED not in self.screen()["text"] and time.monotonic() < end:
            time.sleep(0.1)
        assert FIXED in self.screen()["text"]
        self.wait_empty()
        self.cli("sync", "--json")
        prefix = HistoryStore(self.target).snapshot()
        assert prefix and any(
            e.content.text == PAYLOAD for e in prefix.events if hasattr(e.content, "text")
        )
        self.state["canonical_event_count"] = len(prefix.events)
        self.exit()
        self.verify_timer_stopped(timer)
        after = HistoryStore(self.target).snapshot()
        assert after.events[: len(prefix.events)] == prefix.events
        prefix = after
        assert not (self.target.runtime_directory / "launch.json").exists()
        # Resume must use captured native home, not this deliberately wrong ambient home.
        os.environ["CLAUDE_CONFIG_DIR"] = "/tmp/task012-unused-resume-home"
        resumed = self.launch("resume", resume=True)
        assert (
            resumed.session_id == first.session_id
            and resumed.owner.agent_id != first.owner.agent_id
        )
        assert resumed.launch_directory == first.launch_directory
        self.state["resume_label"] = resumed.owner.agent_id
        assert self.home == Path(json.loads(resumed.history_context)["home"])
        assert PAYLOAD in self.screen()["text"] and FIXED in self.screen()["text"]
        assert HistoryStore(self.target).snapshot().events == prefix.events
        self.native_command("/clear")
        end = time.monotonic() + 7
        changed = None
        while time.monotonic() < end:
            record = json.loads(
                (self.home / "sessions" / (str(resumed.owner.process.pid) + ".json")).read_text()
            )
            changed = record.get("sessionId")
            if changed != resumed.session_id:
                break
            time.sleep(0.1)
        assert changed and changed != resumed.session_id
        current, state = self.view()
        assert not state.safe_terminal and state.available is None
        assert self.cli("message", "DIFFERENT_SID_MUST_NOT_SUBMIT", expected=None).returncode != 0
        assert read_registration(self.target)["agent_id"] == resumed.owner.agent_id
        self.state["clear_sid"] = changed
        # The original SID probe correctly refuses after clear. Exit uses the actual
        # empty native composer captured here, not a forged positive product probe.
        row = self.screen()
        from git_harness.harnesses.claude.composer import match_visible

        f = row["fields"]
        assert match_visible(row["text"], int(f[5]), int(f[6]), int(f[3]), int(f[4])) is not None
        self.keys("type-native-exit-after-clear", "-l", "/exit")
        time.sleep(0.35)
        assert "❯\u00a0/exit" in self.screen()["text"]
        self.keys("submit-native-exit-after-clear", "Enter")
        end = time.monotonic() + 10
        while time.monotonic() < end:
            row = self.screen()
            if row["fields"][1] == "1":
                assert row["fields"][2] == "0"
                self.state.setdefault("normal_core_exit", {})["resume"] = 0
                break
            time.sleep(0.15)
        else:
            raise TimeoutError("resumed original-owner finalization did not finish")
        self.tmux("kill-server")
        self.socket = None
        final = HistoryStore(self.target).snapshot()
        assert final.events[: len(prefix.events)] == prefix.events
        assert final.source.session_id == first.session_id
        assert read_registration(self.target)["agent_id"] == resumed.owner.agent_id
        self.state["result"] = "passed"

    def cleanup(self):
        def identities():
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
        if self.socket:
            self.state["forced_cleanup"] = True
            left = self.cleanup_deadline - time.monotonic()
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
        remaining = settle(min(self.cleanup_deadline, time.monotonic() + 0.5))
        for operation in ("terminate", "kill"):
            for pid, birth in remaining:
                if time.monotonic() >= self.cleanup_deadline:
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
                self.cleanup_deadline
                if operation == "kill"
                else min(self.cleanup_deadline, time.monotonic() + 0.5)
            )
            remaining = settle(until)
        self.state["known_remaining"] = [pid for pid, _ in remaining]
        self.state["known_processes"] = [
            {"pid": pid, "created_at": birth} for pid, birth in self.known.items()
        ]
        self.state["cleanup_elapsed_seconds"] = time.monotonic() - began
        self.state["cleanup_budget_exhausted"] = (
            bool(remaining) and time.monotonic() >= self.cleanup_deadline
        )
        if self.state["forced_cleanup"] or remaining:
            self.state["result"] = "failed"
        (self.output / "owned-controller.json").write_text(json.dumps(self.state, indent=2) + "\n")


def main():
    scenario = Scenario()
    try:
        scenario.run()
    except Exception as error:
        scenario.state.update(result="failed", error=repr(error))
    finally:
        scenario.cleanup()
    print(json.dumps(scenario.state, indent=2))
    return 0 if scenario.state.get("result") == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
