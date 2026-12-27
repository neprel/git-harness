"""Existing direct-TUI case migrated to Inbox; history and cleanup are explicit."""

import json
import os
import sys
import traceback
from contextlib import suppress
from pathlib import Path

from git_harness.errors import GitHarnessError
from git_harness.harnesses import HARNESSES
from git_harness.history import HistoryStore
from git_harness.processes import ProcessIdentity, read_workers
from git_harness.session import atomic_json, current_session, process_alive, read_registration

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from tests.native.claude import capsule  # noqa: E402
from tests.native.claude.channel_controller import Scenario, View  # noqa: E402
from tests.native.claude.channel_fixture import SID  # noqa: E402
from tests.native.claude.controller import (  # noqa: E402
    refuse_foreign_capture,
    require_channel_pair,
    retain_closed_native_history,
)
from tests.native.claude.failure_projection import frame_facts  # noqa: E402


class DirectInbox(Scenario):
    def exit_echo(self):
        frame = self.view.screen()
        self._exit_frame = frame
        with suppress(Exception):
            self.report.setdefault("failure_observation", {}).update(frame_facts(frame))
            self.report["failure_observation"]["pane_dead"] = self.view.status is not None
        return "❯/exit" in "".join(frame.split())

    def retain_primary(self, error):
        # Reuse the base fixture's selected private outputs; no extra frame query.
        with suppress(Exception):
            last = traceback.extract_tb(error.__traceback__)[-1]
            self.report.update(
                result="failed",
                error_type=type(error).__name__,
                error_file=Path(last.filename).name,
                error_line=last.lineno,
            )
            if hasattr(self, "_exit_frame"):
                frame = self._exit_frame.encode()
                output = bytes(self.view.output)
                for name, data in (("last-frame.txt", frame), ("terminal.bin", output)):
                    with open(
                        self.output / name,
                        "wb",
                        opener=lambda path, flags: os.open(path, flags, 0o600),
                    ) as stream:
                        stream.write(data[-(1024**2) :])
            if len(json.dumps(self.report).encode()) <= 2 * 1024**2:
                atomic_json(self.output / "controller.json", self.report)

    def selected(self):
        try:
            native = current_session(self.target, HARNESSES, 15)
        except (GitHarnessError, OSError, ValueError):
            return None
        if (
            native.owner is None
            or native.session_id != SID
            or native.owner.process != ProcessIdentity(self.view.pid, self.view.birth)
            or process_alive(native.owner.process) is not True
            or not native.endpoints.get("socket")
        ):
            return None
        return native

    def start_timer(self):
        self.core(
            "timer",
            "--every",
            "1h",
            "--check-interval",
            "1h",
            "--background",
            "--name",
            "inbox-never-fires",
        )
        records = read_workers(self.target, "timers")
        assert len(records) == 1 and records[0]["status"] == "running"
        record = records[0]
        assert record["agent_id"] == self.report["original_owner"]["agent_id"]
        self.report.update(workers=1, timers=1, timer=record)
        self.save()

    def run(self):
        assert all(
            os.environ.get(key) == "1"
            for key in (
                "DISABLE_TELEMETRY",
                "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC",
            )
        )
        assert not self.target.path.exists()
        self.report.update(
            scope="direct configured Inbox; explicit history/resource cleanup",
            forced_fixture_cleanup=False,
            forced_worker_cleanup=False,
        )
        timer = None
        try:
            self.view = View(
                [self.client, "--session-id", SID], dict(os.environ), self.target.launch_directory
            )
            self.report["native_tuis"] = 1
            self.onboard(ordinary=True)
            native = self.wait(self.selected)
            descriptor = read_registration(self.target)
            self.report["original_descriptor"] = descriptor
            self.report["original_owner"] = {
                "agent_id": native.owner.agent_id,
                "process": {
                    "pid": native.owner.process.pid,
                    "created_at": native.owner.process.created_at,
                },
            }
            self.wait_ready(native)
            self.start_timer()
            timer = self.report["timer"]
            sent = self.core("message", capsule.PAYLOAD)
            assert sent.stdout == "Message sent.\n" and not sent.stderr
            self.wait(lambda: (self.output / "main-seen").exists())
            self.wait_ready(native, expected_status="busy")
            refuse_foreign_capture(self.target, native, 5, pump=self.view)
            self.report["busy_probe_foreign_recipient_refused"] = True
            busy_sent = self.core("message", capsule.RESUME_PAYLOAD)
            assert busy_sent.stdout == "Message sent.\n" and not busy_sent.stderr
            self.report["busy_inbox_submission"] = 0
            before = HistoryStore(self.target).snapshot()
            assert before is None or not before.events
            (self.output / "allow-response").touch()
            self.wait(lambda: capsule.FIXED in self.view.renderer.capture())
            self.wait(lambda: (self.output / "resume-main-seen").exists())
            self.report["busy_receiving_context"] = True
            (self.output / "allow-resume-response").touch()
            self.wait(lambda: capsule.RESUME_FIXED in self.view.renderer.capture())
            self.wait_ready(native)
            # Direct callbacks neither export bulk history nor own this CLI timer.
            after = HistoryStore(self.target).snapshot()
            assert after is None or not after.events
            assert read_registration(self.target) == descriptor
            self.action("type-native-exit", b"/exit")
            self.wait(self.exit_echo)
            self.action(
                "submit-native-exit",
                b"\r",
                expected=lambda frame: "❯/exit" in "".join(frame.split()),
            )
            while self.view.status is None:
                self.view.pump()
            assert self.view.status == 0 and process_alive(native.owner.process) is False
            self.report["native_exit"] = 0
            stale = self.core("message", "MUST_NOT_SUBMIT_AFTER_EXIT", expected=None)
            assert stale.returncode != 0 and read_registration(self.target) == descriptor
            self.core("sync", "--json")
            store = HistoryStore(self.target)
            snapshot = store.snapshot()
            failed_payload = capsule.PAYLOAD
            try:
                require_channel_pair(
                    snapshot.events[:2] if snapshot else (),
                    native,
                    capsule.PAYLOAD,
                    capsule.FIXED,
                    source=snapshot.source if snapshot else None,
                    output=self.output,
                    state=self.report,
                )
                failed_payload = capsule.RESUME_PAYLOAD
                require_channel_pair(
                    snapshot.events[2:] if snapshot else (),
                    native,
                    capsule.RESUME_PAYLOAD,
                    capsule.RESUME_FIXED,
                    source=snapshot.source if snapshot else None,
                    output=self.output,
                    state=self.report,
                )
            except AssertionError:
                with suppress(Exception):
                    retain_closed_native_history(
                        native,
                        snapshot,
                        None,
                        Path(os.environ["CLAUDE_CONFIG_DIR"]),
                        self.output,
                        payload=failed_payload,
                        state=self.report,
                    )
                raise
            pin = store.pin()
            self.core("sync", "--json")
            assert store.pin() == pin
            self.report.update(
                result="passed",
                explicit_history_pair=True,
                explicit_repeat_noop=True,
                callbacks_no_bulk_history=True,
                stale_recipient_refused=True,
            )
        finally:
            primary = sys.exc_info()[1]
            if primary is not None:
                self.retain_primary(primary)
            try:
                (self.output / "allow-response").touch()
                (self.output / "allow-resume-response").touch()
                cleanup_error = None
                try:
                    if timer is not None:
                        self.core("stop", "--timer", timer["id"])
                        assert (
                            process_alive(ProcessIdentity(timer["pid"], timer["created_at"]))
                            is False
                        )
                        self.report["external_timer_explicit_cleanup"] = True
                except Exception as error:
                    cleanup_error = error
                    self.report["worker_cleanup_error"] = type(error).__name__
                finally:
                    if self.view is not None:
                        if self.view.status is None:
                            self.report["forced_fixture_cleanup"] = True
                        self.view.close()
                    self.save()
                if cleanup_error is not None and primary is None:
                    raise cleanup_error
            except BaseException as cleanup_failure:
                with suppress(Exception):
                    self.report.setdefault("cleanup_error_type", type(cleanup_failure).__name__)
                    self.save()
                if primary is not None:
                    raise primary from primary.__cause__
                raise


def main():
    case = DirectInbox(sys.argv[1], sys.argv[2])
    try:
        case.run()
    except Exception as error:
        case.report["result"] = "failed"
        case.report.setdefault("error_type", type(error).__name__)
        case.save()
        raise
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
