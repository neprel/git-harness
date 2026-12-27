"""Current-runtime Pi composition port of the reviewed TASK-014 native oracles."""

import base64
import errno
import fcntl
import hashlib
import json
import os
import pty
import re
import select
import signal
import struct
import subprocess
import sys
import termios
import threading
import time
from contextlib import suppress
from dataclasses import asdict, replace
from pathlib import Path
from types import SimpleNamespace

import psutil

from git_harness.defaults import DEFAULTS, Environment
from git_harness.delivery import DeliveryStatus, deliver
from git_harness.errors import GitHarnessError
from git_harness.harnesses import HARNESSES
from git_harness.harnesses.base import ReadHistoryRequest
from git_harness.harnesses.pi import managed, native, protocol, read_context, registration
from git_harness.history import EventKind, HistoryConflict, HistoryStore, SourceIdentity
from git_harness.history_origins import import_metadata
from git_harness.processes import (
    ProcessIdentity,
    WorkerRecord,
    _worker_state,
    read_workers,
    stop_captured_workers,
)
from git_harness.session import (
    current_session,
    process_alive,
    process_descends,
    read_registration,
    resolve_target,
)

# Test helpers only; product modules already resolve from the installed package.
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from git_harness.validation import duration  # noqa: E402

DEFAULT_TIMEOUT = duration(DEFAULTS.timeout)
OUT = Path(os.environ["GIT_HARNESS_PI_EVIDENCE"])
SEED = "TASK014_INSTALLED_SEED 世界\nsecond line"
FOLLOWUP = "/gh-literal TASK014_INSTALLED_FOLLOWUP"
NEW = "TASK014_RESTORED_NEW_TURN"
env = dict(os.environ)
target = resolve_target(".", Path.cwd(), Environment.from_environ(env), create=True)
store = HistoryStore(target, Environment.from_environ(env))
report = {"actions": [], "views": [], "forced_kill": False, "failure_observation": {}}
cleaning_up = False


def budget(maximum):
    return maximum


def runtime_environment(identity):
    process = psutil.Process(identity.pid)
    assert process.create_time() == identity.created_at
    environment = (
        native._darwin_environment(identity.pid) if sys.platform == "darwin" else process.environ()
    )
    assert process.create_time() == identity.created_at
    return environment


def ended_timer(identity):
    while True:
        if process_alive(identity) is False:
            return True
        time.sleep(0.01)
    return False


def verify_history(before, after, sid):
    assert after.events[: len(before.events)] == before.events
    suffix = after.events[len(before.events) :]
    assert len(suffix) == 2
    assert [(str(event.role), event.content.text) for event in suffix] == [
        ("user", NEW),
        ("assistant", "TASK014_INSTALLED_REPLY_3"),
    ]
    assert all(
        event.kind is EventKind.MESSAGE
        and event.provenance.harness == "pi"
        and event.provenance.session_id == sid
        for event in suffix
    )
    assert after.source == SourceIdentity("pi", sid)


def core(*arguments, expected=0):
    result = run_process(
        [
            sys.executable,
            "-I",
            "-m",
            "git_harness",
            *arguments,
            "--target",
            str(target.path),
            "--timeout",
            DEFAULTS.timeout,
        ],
        input="",
        capture_output=True,
        text=True,
    )
    report["actions"].append(
        {
            "core": list(arguments),
            "exit": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
        }
    )
    assert result.returncode == expected, result.stderr
    return result.stdout


def _with_pty_pump(callback, *arguments, **options):
    done = threading.Event()
    outcome = []

    def invoke():
        try:
            outcome.append((True, callback(*arguments, **options)))
        except BaseException as error:
            outcome.append((False, error))
        finally:
            done.set()

    worker = threading.Thread(target=invoke, name="pi-fixture-call")
    worker.start()
    pump_error = None
    try:
        while not done.is_set():
            pumped = False
            for view in views:
                if view.status is None and view.master >= 0:
                    view.pump()
                    pumped = True
            if not pumped:
                done.wait(0.02)  # Existing pump cadence; callback owns its deadline.
    except Exception as error:
        pump_error = error
    finally:
        worker.join()  # No work survives return or the existing cleanup path.
    succeeded, value = outcome[0]
    if not succeeded:
        raise value
    if pump_error is not None:
        raise pump_error
    return value


def run_process(argv, **options):
    try:
        return _with_pty_pump(subprocess.run, argv, **options)
    except subprocess.TimeoutExpired as error:

        def partial(value):
            return value.decode(errors="replace") if isinstance(value, bytes) else value or ""

        report["actions"].append(
            {"timed_out": argv, "stdout": partial(error.stdout), "stderr": partial(error.stderr)}
        )
        raise


class View:
    def __init__(self, name, argv):
        budget(1)
        self.name, self.output, self.status = name, bytearray(), None
        self.trust_at, self.trusted = None, False
        self.pid, self.master = pty.fork()
        if self.pid == 0:
            os.execve(argv[0], argv, env)
        fcntl.ioctl(self.master, termios.TIOCSWINSZ, struct.pack("HHHH", 40, 120, 0, 0))
        self.birth = psutil.Process(self.pid).create_time()
        self.record = {"name": name, "pid": self.pid, "argv": argv, "normal_exit": False}
        report["views"].append(self.record)

    def pump(self):
        budget(1)
        if select.select([self.master], [], [], 0.02)[0]:
            try:
                chunk = os.read(self.master, 65536)
            except OSError as error:
                if error.errno != errno.EIO:
                    raise
                chunk = b""
            self.output.extend(chunk)
            if b"\x1b[6n" in chunk:
                os.write(self.master, b"\x1b[1;1R")
        plain = re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", self.output.decode(errors="replace"))
        if not self.trusted and self.trust_at is None and "Trust project folder?" in plain:
            assert str(Path.cwd()) in plain
            os.write(self.master, b"\x1b[B\x1b[B")
            self.trust_at = time.monotonic()
        if (
            self.trust_at is not None
            and not self.trusted
            and time.monotonic() - self.trust_at > 0.4
        ):
            assert "→ Trust (this session only)" in plain
            os.write(self.master, b"\r")
            self.trusted = True
            report["actions"].append(
                {"trust": self.name, "scope": "generated-project/session-only"}
            )
        if self.status is None:
            waited, status = os.waitpid(self.pid, os.WNOHANG)
            if waited:
                self.status = status
        facts = report["failure_observation"]
        facts.update(
            trust_prompt_seen=self.trust_at is not None,
            trusted=self.trusted,
            view_exited=self.status is not None,
        )
        for code in (
            "native_context",
            "native_mode",
            "native_parent",
            "native_command",
            "native_route",
            "native_resource",
            "native_changed",
            "native_build",
            "native_operation",
            "native_publication",
            "helper_failed",
            "startup",
        ):
            facts["warn_" + code] = (
                "startup did not verify Core registration [" + code + "]" in plain
            )
        fields = (
            "helper_operation",
            "helper_kind",
            "helper_site",
            "helper_line",
            "helper_caller",
            "helper_caller_line",
        )
        facts.update(dict.fromkeys(fields))
        matches = re.findall(
            r"startup did not verify Core registration \[(?:native_context|native_mode|"
            r"native_parent|native_command|native_route|native_resource|native_changed|"
            r"native_build|native_operation|helper_failed|startup)\] "
            r"\[d:([0-3]),([0-9]{1,2}),([0-9]{1,2}),([0-9]{1,6}),"
            r"([0-9]{1,2}),([0-9]{1,6})\](?=\s|$)",
            plain,
        )
        if matches:
            values = tuple(map(int, matches[-1]))
            if values[1] <= 13 and values[2] <= 11 and values[4] <= 11:
                facts.update(
                    (key, value or None) for key, value in zip(fields, values, strict=True)
                )

    def wait(self, predicate):
        while True:
            self.pump()
            result = predicate()
            if result:
                return result
            assert self.status is None, "TUI exited before required observation"

    def current_process(self):
        identity = ProcessIdentity(self.pid, self.birth)
        assert self.status is None and process_alive(identity) is True
        process = psutil.Process(self.pid)
        assert process.uids().real == os.getuid()
        assert Path(process.cwd()).resolve() == target.launch_directory
        runtime_image = psutil.Process().exe()
        arguments, expected = process.cmdline(), self.record["argv"]
        assert expected[0] == sys.executable
        assert Path(process.exe()).samefile(runtime_image)
        assert len(arguments) == len(expected)
        assert arguments[0] in {expected[0], runtime_image} and arguments[1:] == expected[1:]
        actual = runtime_environment(identity)
        for key in ("HOME", "PI_CODING_AGENT_DIR", "GIT_HARNESS_DIR", "GIT_HARNESS_FILE"):
            assert actual.get(key) == env.get(key)
        assert process.create_time() == self.birth
        assert Path(psutil.Process().exe()).samefile(runtime_image)

    def choose_saved_history(self, data, pin):
        prompt = b"Latest Native history is unavailable. Continue from saved history? [y/N] "
        self.wait(lambda: prompt in self.output)
        self.current_process()
        assert read_registration(target) == data
        store.check_pin(pin)
        metadata = import_metadata(data["pi"])
        assert metadata["unresolved"] is None
        assert data["pi"]["session_id"] not in metadata["imports"]
        assert os.write(self.master, b"yes\r") == 4
        report["actions"].append({"saved-history-choice": self.name, "answer": "yes"})

    def wait_receiving(self, previous, pin, before, original_index):
        from collections import Counter
        from dataclasses import asdict, replace

        from git_harness.harnesses.base import ReadHistoryRequest, ReadHistoryResult
        from git_harness.harnesses.pi import history as pi_history
        from git_harness.harnesses.pi import read_context
        from git_harness.history import HistoryConflict, SourceIdentity
        from git_harness.session import HISTORY_FIELDS, action_endpoints

        canonical = [event.event_id for event in before.events]
        original = import_metadata(previous["pi"])
        candidate = None
        projection_losses = None
        source_baseline = None

        def same_source_registration(left, right, native):
            # SDK discovery may omit the explicit path while the owning callback
            # publishes it. Both spellings must resolve to this SAME SDK file.
            try:
                expected = read_context.data_only(native)
                comparable = []
                for data in (left, right):
                    record = data["pi"]
                    origin = read_context.data_only(
                        replace(
                            native,
                            launch_directory=Path(record["history_cwd"]),
                            history_context=record["history_context"],
                            history_path=Path(record["history_path"])
                            if "history_path" in record
                            else None,
                        )
                    )
                    if (origin.launch_directory, origin.history_context) != (
                        expected.launch_directory,
                        expected.history_context,
                    ):
                        return False
                    comparable.append(
                        {
                            **data,
                            "pi": {
                                key: value for key, value in record.items() if key != "history_path"
                            },
                        }
                    )
                return comparable[0] == comparable[1]
            except (HistoryConflict, KeyError, TypeError, ValueError, OSError):
                return False

        def common(sid, actual_losses=None):
            observation = store._observation()
            try:
                snapshot = store.snapshot()
            except HistoryConflict as error:
                if str(error) in {
                    "history changed while reading saved events",
                    "history changed during read-only inspection",
                }:
                    return None
                raise
            index = store._index()
            if observation != store._observation():
                return None
            assert snapshot.events == before.events and snapshot.segments == before.segments
            assert {k: v for k, v in index.items() if k not in {"sessions", "losses"}} == {
                k: v for k, v in original_index.items() if k not in {"sessions", "losses"}
            }
            source = SourceIdentity("pi", sid)
            rows = index["sessions"]
            assert source.key not in original_index["sessions"]
            assert set(rows) <= set(original_index["sessions"]) | {source.key}
            assert all(rows.get(key) == value for key, value in original_index["sessions"].items())
            expected = Counter({loss.reason: loss.count for loss in before.losses})
            added = rows.get(source.key)
            if added is not None:
                assert set(added) == {"source", "source_losses", "projection_losses"}
                assert added["source"] == asdict(source)
                assert added["projection_losses"] == [asdict(loss) for loss in projection_losses]
                recorded = {loss["reason"]: loss["count"] for loss in added["source_losses"]}
                assert all(
                    recorded.get(reason, 0) >= count for reason, count in source_baseline.items()
                )
                if actual_losses is not None:
                    observed = {loss.reason: loss.count for loss in actual_losses}
                    assert all(
                        count <= observed.get(reason, 0) for reason, count in recorded.items()
                    )
                expected.update({loss["reason"]: loss["count"] for loss in added["source_losses"]})
            else:
                assert actual_losses is None
            assert {loss.reason: loss.count for loss in snapshot.losses} == dict(expected)
            return observation

        def ready():
            nonlocal candidate, projection_losses, source_baseline
            self.current_process()
            data = read_registration(target)
            assert {k: v for k, v in data.items() if k != "pi"} == {
                k: v for k, v in previous.items() if k != "pi"
            }
            section = data["pi"]
            metadata = import_metadata(section)
            addresses = action_endpoints(section)
            sid = section["session_id"]
            if sid == previous["pi"]["session_id"]:
                store.check_pin(pin)
                assert candidate is None and addresses == action_endpoints(previous["pi"])
                assert metadata["imports"] == original["imports"]
                assert {k: v for k, v in section.items() if k != "history_import"} == {
                    k: v for k, v in previous["pi"].items() if k != "history_import"
                }
                pending = metadata["unresolved"]
                assert pending is None or (
                    pending["canonical"] == canonical
                    and pending["candidate"] is None
                    and pending["location"] is None
                )
                return None  # Never query the known ended A endpoint during import.
            copied = metadata["imports"].get(sid)
            assert copied is not None and copied["canonical"] == canonical and copied["native"]
            assert metadata["imports"] == {**original["imports"], sid: copied}
            if candidate is None:
                candidate = (sid, copied)
                projected = pi_history.serialize(before.events, sid, target.launch_directory)
                projection_losses = projected.losses
                source_baseline = {
                    loss.reason: loss.count
                    for loss in pi_history.decode(
                        projected.data,
                        sid,
                        target.launch_directory,
                        leaf_id=projected.leaf_id,
                        native_version=None,
                    ).losses
                }
            assert candidate == (sid, copied)
            observation = common(sid)
            if observation is None:
                return None
            pending = metadata["unresolved"]
            if pending is not None:
                assert (
                    pending
                    == {"canonical": canonical, "candidate": sid, "location": copied["location"]}
                    and not addresses
                )
                return None  # Core still owes its exact readback, not an SDK-ready import.
            if not addresses:
                return None  # Verified copied data is not an action association.
            assert addresses == {"socket": section.get("socket")} and section["socket"]
            result = idle()  # Actual current SDK, owner, profile and target checks remain strict.
            if result is None:
                return None
            receiving = result[0]
            sid_matches = receiving.session_id == sid
            with suppress(Exception):
                report.setdefault("failure_observation", {}).update(
                    receiving_sid_matches=sid_matches
                )
            assert sid_matches
            observed_registration = read_registration(target)
            registration_matches = observed_registration == data
            source_equivalent = same_source_registration(data, observed_registration, receiving)
            with suppress(Exception):
                observed_section = observed_registration.get("pi", {})
                source_fields = HISTORY_FIELDS - {"history_import"}
                report.setdefault("failure_observation", {}).update(
                    receiving_registration_matches=registration_matches,
                    receiving_source_equivalent=source_equivalent,
                    receiving_logical_matches=observed_registration.get("agent_id")
                    == data.get("agent_id"),
                    receiving_harness_matches=observed_registration.get("harness") == "pi",
                    receiving_selected_sid_matches=observed_section.get("session_id") == sid,
                    receiving_actions_match=action_endpoints(observed_section) == addresses,
                    receiving_import_matches=observed_section.get("history_import")
                    == section.get("history_import"),
                    receiving_source_matches={
                        key: value
                        for key, value in observed_section.items()
                        if key in source_fields
                    }
                    == {key: value for key, value in section.items() if key in source_fields},
                    receiving_top_matches={
                        key: value for key, value in observed_registration.items() if key != "pi"
                    }
                    == {key: value for key, value in data.items() if key != "pi"},
                )
            assert source_equivalent
            self.current_process()
            actual = HARNESSES["pi"].read_history(
                ReadHistoryRequest(receiving, budget(DEFAULT_TIMEOUT))
            )
            assert isinstance(actual, ReadHistoryResult)
            assert actual.session.session_id == sid and actual.session.owner == receiving.owner
            assert set(copied["native"]) == {event.event_id for event in actual.events}
            assert all(
                event.provenance.harness == "pi" and event.provenance.session_id == sid
                for event in actual.events
            )
            assert [(event.kind, event.role, event.content) for event in actual.events] == [
                (event.kind, event.role, event.content) for event in before.events
            ]
            assert common(sid, actual.losses) == observation
            after_read = read_registration(target)
            read_registration_matches = after_read == data
            read_source_equivalent = same_source_registration(data, after_read, receiving)
            with suppress(Exception):
                report.setdefault("failure_observation", {}).update(
                    receiving_read_registration_matches=read_registration_matches,
                    receiving_read_source_equivalent=read_source_equivalent,
                )
            assert read_source_equivalent
            self.current_process()
            return receiving, result[1], actual.losses

        return self.wait(ready)

    def command(self, text):
        assert self.status is None
        offset = len(self.output)
        os.write(self.master, text.encode())
        try:
            self.wait(
                lambda: (
                    text
                    in re.sub(
                        "\\x1b\\[[0-?]*[ -/]*[@-~]",
                        "",
                        self.output[offset:].decode(errors="replace"),
                    )
                )
            )
        except Exception:
            self.record["input_uncertain"] = True
            # Reuse the existing output-only renderer only on this failure;
            # Native remains in its own PTY and receives no additional input.
            sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
            from tests.native.claude.channel_controller import Renderer

            renderer = None
            try:
                renderer = Renderer(env)
                renderer.feed(bytes(self.output))
                previous_frame = renderer.capture()
                visible = renderer.capture()
                x, y = renderer.cursor()
                observation = {
                    "ui_observation_cleanup": cleaning_up,
                    "kitty_query_seen": b"\x1b[?u" in self.output,
                    "sync_output_query_seen": b"\x1b[?2026$p" in self.output,
                    "grapheme_query_seen": b"\x1b[?2027$p" in self.output,
                    "frame_stable": visible == previous_frame,
                    "quit_visible": "/quit" in visible,
                    "reload_visible": "/reload" in visible,
                    "trust_visible": "Trust project folder?" in visible,
                    "reload_notice_visible": "Reloading" in visible,
                    "cursor_column": x,
                    "cursor_row": y,
                    "visible_characters": len(visible),
                }
                facts = report.setdefault("failure_observation", {})
                for key, value in observation.items():
                    facts.setdefault(key, value)
            except Exception:
                report.setdefault("failure_observation", {}).setdefault("renderer_failed", True)
            finally:
                if renderer is not None:
                    with suppress(Exception):
                        renderer.close()
            raise
        os.write(self.master, b"\r")
        report["actions"].append({"native-command": text, "view": self.name})

    def quit(self):
        self.command("/quit")
        while self.status is None:
            self.pump()
        assert self.status is not None and os.waitstatus_to_exitcode(self.status) == 0
        self.record["normal_exit"] = True

    def wait_reload_complete(self, offset):
        # The extension publishes its new endpoint during session.reload(),
        # before the native editor regains focus. Wait for native completion.
        marker = b"Reloaded keybindings, extensions, skills, prompts, themes, and context files"
        self.wait(lambda: marker in self.output[offset:])

    def close(self):
        try:
            if (
                self.status is None
                and not self.record.get("input_uncertain")
                and "idle" in globals()
            ):
                try:
                    observed = idle()
                    if observed and observed[0].owner.process.pid == self.record.get("native_pid"):
                        self.quit()
                except Exception as error:
                    self.record["cleanup_quit_error"] = repr(error)
            if self.status is None:
                report.update(result="failed", forced_kill=True)
                # pty.fork created this unreaped child as its own session/group.
                # Include only that owned group, including the foreground launcher.
                with suppress(ProcessLookupError):
                    os.killpg(self.pid, signal.SIGKILL)
                until = time.monotonic() + 2
                while self.status is None and time.monotonic() < until:
                    waited, status = os.waitpid(self.pid, os.WNOHANG)
                    if waited:
                        self.status = status
                    else:
                        time.sleep(0.01)
                self.record["unreaped"] = self.status is None
            self.record["exit"] = (
                os.waitstatus_to_exitcode(self.status) if self.status is not None else None
            )
        finally:
            try:
                (OUT / (self.name + "-tui.bin")).write_bytes(self.output)
            finally:
                os.close(self.master)
                self.master = -1


def _probe_error_metadata(error):
    # Existing helper enums: kind1..13/site1..11; test-only additions below.
    _, kind, site, line, caller, caller_line = registration._error_diagnostic(error, ())
    if isinstance(error, protocol.ProtocolError):
        kind = 14
    if not site:
        # managed.py is outside the helper table. Supplement only an otherwise
        # unknown site, using the same bounded already-caught traceback.
        points = []
        frame = error.__traceback__
        for _ in range(32):
            if frame is None:
                break
            if (
                frame.tb_frame.f_code.co_filename.replace("\\", "/").endswith(
                    "/git_harness/harnesses/pi/managed.py"
                )
                and 0 < frame.tb_lineno <= 999999
            ):
                points.append(frame.tb_lineno)
            frame = frame.tb_next
        if frame is None and points:
            site, line = 12, points[-1]
            if len(points) > 1:
                caller, caller_line = 12, points[-2]
    values = (kind, site, line, caller, caller_line)
    limits = (14, 12, 999999, 12, 999999)
    if any(
        type(value) is not int or not 0 <= value <= limit
        for value, limit in zip(values, limits, strict=True)
    ):
        return (None,) * 5
    return tuple(value or None for value in values)


def _observe_probe_call(phase, callback):
    def observed(*arguments, **options):
        try:
            return callback(*arguments, **options)
        except Exception as error:
            try:
                if callback.__name__ == "discover_current":
                    point, frame = None, error.__traceback__
                    for _ in range(32):
                        if frame is None:
                            break
                        name = frame.tb_frame.f_code.co_filename.replace("\\", "/")
                        if "/git_harness/" in name and 0 < frame.tb_lineno <= 999999:
                            point = {
                                "file": Path(name).name,
                                "function": frame.tb_frame.f_code.co_name[:80],
                                "line": frame.tb_lineno,
                            }
                        frame = frame.tb_next
                    code = getattr(error, "code", None)
                    errno = getattr(error, "errno", None)
                    report.setdefault(
                        "discover_failure",
                        {
                            "class": type(error).__name__[:64],
                            "code": code
                            if isinstance(code, str)
                            and re.fullmatch(r"[a-zA-Z_][a-zA-Z_0-9]{0,63}", code)
                            else None,
                            "errno": errno if type(errno) is int and 0 <= errno <= 65535 else None,
                            "site": point,
                        },
                    )
                facts = report["failure_observation"]
                if facts.get("probe_error_phase") is None:
                    metadata = (None,) * 5
                    try:
                        metadata = _probe_error_metadata(error)
                    except Exception:
                        metadata = (None,) * 5
                    facts.update(
                        zip(
                            (
                                "probe_error_phase",
                                "probe_error_kind",
                                "probe_error_site",
                                "probe_error_line",
                                "probe_error_caller",
                                "probe_error_caller_line",
                            ),
                            (phase, *metadata),
                            strict=True,
                        )
                    )
            except Exception:
                pass  # Optional observation cannot replace the caught exception.
            raise

    return observed


_probe_capture = threading.local()
_protocol_json = protocol.json


def _observe_probe_json(raw, *arguments, **options):
    if getattr(_probe_capture, "selected", False):
        try:
            if not isinstance(raw, (bytes, bytearray)) or len(raw) > protocol.MAX_FRAME:
                raise ValueError("selected probe frame exceeds capture bounds")
            report["probe_reply"] = {
                "byte_count": len(raw),
                "raw_base64": base64.b64encode(raw).decode("ascii"),
            }
        except Exception as error:
            report["probe_observer_error_type"] = type(error).__name__
    return _protocol_json.loads(raw, *arguments, **options)


def _observe_probe_exchange(callback):
    def observed(endpoint, process, request, remaining):
        selected = False
        try:
            if request.get("operation") == "probe" and set(request) == {
                "version",
                "operation",
                "agent_id",
                "session_id",
            }:
                data = read_registration(target)
                selected = (
                    data["harness"] == "pi"
                    and data["agent_id"] == request["agent_id"]
                    and data["pi"]["session_id"] == request["session_id"]
                    and data["pi"].get("socket") == endpoint
                )
        except Exception as error:
            report["probe_observer_error_type"] = type(error).__name__
        previous_flag = getattr(_probe_capture, "selected", False)
        previous_json = protocol.json
        _probe_capture.selected = selected
        if selected:
            report.pop("probe_reply", None)
            protocol.json = SimpleNamespace(dumps=_protocol_json.dumps, loads=_observe_probe_json)
        try:
            return callback(endpoint, process, request, remaining)
        finally:
            if selected:
                protocol.json = previous_json
            _probe_capture.selected = previous_flag

    return observed


# Observe existing calls only. Native/probe callbacks and their order stay intact.
managed.read_registration = _observe_probe_call(1, managed.read_registration)
managed.current = _observe_probe_call(2, managed.current)
managed.discover_current = _observe_probe_call(2, managed.discover_current)
protocol._exchange = _observe_probe_exchange(protocol._exchange)
native.observe = _observe_probe_call(3, native.observe)


def state():
    facts = report["failure_observation"]
    present = target.path.exists()
    facts.update(
        target_present=present,
        owner_present=None,
        owner_alive=None,
        probe_available=None,
        probe_idle=None,
        probe_error_phase=None,
        probe_error_kind=None,
        probe_error_site=None,
        probe_error_line=None,
        probe_error_caller=None,
        probe_error_caller_line=None,
    )
    if not present:
        return None
    from git_harness.harnesses.base import ProbeRequest

    data = read_registration(target)
    try:
        session = _with_pty_pump(
            current_session, target, HARNESSES, budget(DEFAULT_TIMEOUT), data=data, environment=env
        )
        owner = session.owner
        alive = process_alive(owner.process) if owner is not None else None
        facts.update(owner_present=owner is not None, owner_alive=alive)
        roots = [ProcessIdentity(view.pid, view.birth) for view in views if view.status is None]
        if owner is None or alive is not True or len(roots) != 1:
            return None
        if not process_descends(owner.process, roots[0]):
            return None
    except GitHarnessError as error:
        # Reload can replace the descriptor between the two snapshot reads.
        # Retry only that positively observed change inside the existing poll.
        if error.code == "invalid_registration" and read_registration(target) != data:
            return None
        raise
    result = _with_pty_pump(
        HARNESSES["pi"].probe,
        ProbeRequest(session, budget(DEFAULT_TIMEOUT), registration_path=target.path),
    )
    facts.update(
        probe_available=result.available,
        probe_idle={"idle": True, "busy": False}.get(result.status),
    )
    return (session, result) if result.available is True else None


def idle():
    result = state()
    return result if result and result[1].status == "idle" else None


views = []
try:
    node, entry = sys.argv[1:]
    import git_harness

    assert Path(git_harness.__file__).resolve() == Path(env["GIT_HARNESS_PI_PACKAGE"])
    expected_files = json.loads(Path(env["GIT_HARNESS_PI_RUNTIME"]).read_text())
    package = Path(git_harness.__file__).resolve().parent
    assert {
        name: hashlib.sha256((package / name).read_bytes()).hexdigest() for name in expected_files
    } == expected_files
    native.client_files(Path(node), Path(entry))
    a = View(
        "A",
        [
            sys.executable,
            "-I",
            "-m",
            "git_harness",
            "run",
            "--harness",
            "pi",
            "--target",
            str(target.launch_directory),
            "--timeout",
            DEFAULTS.timeout,
        ],
    )
    views.append(a)
    initial, _ = a.wait(idle)
    checked = json.loads(core("check", "--json"))
    assert checked["available"] is True and checked["session_id"] == initial.session_id
    a.record["native_pid"] = initial.owner.process.pid
    report["initial"] = asdict(initial)
    actual_environment = runtime_environment(initial.owner.process)
    agent = Path(env["PI_CODING_AGENT_DIR"])
    assert actual_environment["PI_MANAGED_INSTALL_ROOT"] == str(agent / "install")
    assert actual_environment["PATH"].startswith(
        str(Path(env["XDG_DATA_HOME"]) / "pi-node/current/bin") + ":"
    )
    assert actual_environment["PI_CODING_AGENT_DIR"] == str(agent)
    report["managed_wrapper_first_run"] = True
    original_endpoint = Path(initial.endpoints["socket"])
    wrong = replace(initial.owner, agent_id="different-owner")
    assert (
        deliver(target, SEED, HARNESSES, budget(5), expected_owner=wrong).status
        is DeliveryStatus.UNAVAILABLE
    )
    assert core("message", SEED) == "Message sent.\n"
    a.wait(lambda: (OUT / "provider-held").exists())
    busy = state()
    assert busy and busy[1].status == "busy" and busy[1].safe_queue
    # Leading slash is provided on stdin, preserving its literal spelling.
    result = run_process(
        [
            sys.executable,
            "-I",
            "-m",
            "git_harness",
            "message",
            "--target",
            str(target.path),
            "--timeout",
            DEFAULTS.timeout,
        ],
        input=FOLLOWUP,
        text=True,
        capture_output=True,
    )
    report["actions"].append({"busy-send-exit": result.returncode, "stderr": result.stderr})
    assert result.returncode == 0 and result.stdout == "Message sent.\n"
    (OUT / "release-main-1").write_text("release fixed first response")
    a.wait(
        lambda: (
            (OUT / "provider-count").read_text() == "2"
            if (OUT / "provider-count").exists()
            else False
        )
    )
    a.wait(idle)

    def managed_completed_turns():
        try:
            snapshot = store.snapshot()
        except HistoryConflict as error:
            if str(error) in {
                "history changed while reading saved events",
                "history changed during read-only inspection",
            }:
                return None
            raise
        if snapshot is None:
            return None
        expected = [
            ("user", SEED),
            ("assistant", "TASK014_INSTALLED_REPLY_1"),
            ("user", FOLLOWUP),
            ("assistant", "TASK014_INSTALLED_REPLY_2"),
        ]
        actual = [(str(event.role), event.content.text) for event in snapshot.events]
        assert actual == expected[: len(actual)]
        assert all(
            event.provenance.harness == "pi" and event.provenance.session_id == initial.session_id
            for event in snapshot.events
        )
        return snapshot if len(actual) == len(expected) else None

    managed = a.wait(managed_completed_turns)
    report["managed_history_before_explicit_sync"] = len(managed.events)
    core("sync", "--json")
    core("timer", "--every", "3600s", "--background", "--name", "native-reload-preservation")
    workers = read_workers(target, "timers")
    assert len(workers) == 1 and workers[0]["status"] == "running"
    report["timer_before_reload"] = workers
    row = workers[0]
    timer_identity = ProcessIdentity(row["pid"], row["created_at"])
    timer_record = WorkerRecord(
        row["id"],
        "timers",
        row["pid"],
        row["created_at"],
        row["agent_id"],
        row["cwd"],
        tuple(row["command"]),
        row.get("name"),
    )
    timer_capture = (timer_record, _worker_state(target, timer_record))
    reload_offset = len(a.output)
    a.command("/reload")
    a.wait_reload_complete(reload_offset)
    reloaded, _ = a.wait(
        lambda: value if (value := idle()) and value[0].endpoints == initial.endpoints else None
    )
    assert reloaded.session_id == initial.session_id and reloaded.owner == initial.owner
    report["reloaded"] = asdict(reloaded)
    assert original_endpoint.exists()
    assert read_workers(target, "timers") == workers
    a.quit()
    assert not Path(reloaded.endpoints["socket"]).exists()
    post_exit = store.snapshot()
    assert [(str(e.role), e.content.text) for e in post_exit.events] == [
        ("user", SEED),
        ("assistant", "TASK014_INSTALLED_REPLY_1"),
        ("user", FOLLOWUP),
        ("assistant", "TASK014_INSTALLED_REPLY_2"),
    ]
    assert post_exit.source == SourceIdentity("pi", initial.session_id)
    assert ended_timer(timer_identity), "captured timer PID/birth has not positively ended"
    report["timer_process_ended"] = True
    report["external_timer_before_fixture_cleanup"] = {
        "record": asdict(timer_record),
        "proof": timer_capture[1],
        "rows": read_workers(target, "timers"),
    }
    assert stop_captured_workers(target, [timer_capture], budget(3))
    assert not any(row["id"] == timer_record.identifier for row in read_workers(target, "timers"))
    assert store.snapshot() == post_exit, "fixture cleanup changed durable history"
    report["external_timer_fixture_cleanup"] = True
    snapshot = store.snapshot()
    file_a = read_context.decode(initial)["session_file"]
    raw_a = file_a.read_bytes()
    assert initial.owner is not None and process_alive(initial.owner.process) is False
    sdk = Path(entry).parent / "index.js"
    produced = run_process(
        [node, str(Path(__file__).with_name("context_edit.mjs")), str(sdk), str(file_a)],
        env=env,
        cwd=Path.cwd(),
        capture_output=True,
        text=True,
        check=True,
    )
    assert json.loads(produced.stdout) == {"native_context_edit": True}
    assert file_a.read_bytes().startswith(raw_a)
    context_checkpoint = json.loads(core("sync", "--json"))
    assert any(
        loss["reason"] == "pi.empty_error_context_edit"
        for loss in context_checkpoint["source_omissions"]
    )
    assert store.snapshot().events == snapshot.events
    report["native_sdk_context_edit"] = True
    snapshot = store.snapshot()
    (OUT / "canonical-A.json").write_text(json.dumps(asdict(snapshot), default=str, indent=2))
    raw_a = file_a.read_bytes()
    (OUT / "A-native.jsonl").write_bytes(raw_a)
    file_a.rename(file_a.with_suffix(".preserved"))
    chosen = read_registration(target)
    choice_pin = store.pin()
    choice_index = store._index()
    store.check_pin(choice_pin)
    # A was ordinary fresh, never a copied/imported destination. A known import
    # missing its copied records must retain its no-recreation hold instead.
    metadata_a = import_metadata(chosen["pi"])
    assert metadata_a["unresolved"] is None and initial.session_id not in metadata_a["imports"]
    native.client_files(Path(node), Path(entry))
    b = View(
        "B",
        [
            sys.executable,
            "-I",
            "-m",
            "git_harness",
            "run",
            "--harness",
            "pi",
            "--target",
            str(target.launch_directory),
            "--timeout",
            DEFAULTS.timeout,
        ],
    )
    views.append(b)
    b.choose_saved_history(chosen, choice_pin)
    receiving, _, receiving_losses = b.wait_receiving(chosen, choice_pin, snapshot, choice_index)
    sid_b = receiving.session_id
    assert sid_b != initial.session_id
    prefix_path = read_context.decode(receiving)["session_file"]
    prefix = prefix_path.read_bytes()
    restored = json.loads(core("sync", "--harness", "pi", "--json"))
    repeated = json.loads(core("sync", "--harness", "pi", "--json"))
    assert restored["target_session_id"] == repeated["target_session_id"] == sid_b
    assert store._index()["sessions"][SourceIdentity("pi", sid_b).key]["source_losses"] == [
        asdict(loss) for loss in receiving_losses
    ]
    assert repeated["source_omissions"] == [asdict(loss) for loss in store.snapshot().losses]
    assert all(
        store._index()["sessions"].get(key) == row for key, row in choice_index["sessions"].items()
    )
    assert restored["added_count"] == repeated["added_count"] == 0
    assert repeated["changed"] is False
    checked = json.loads(core("check", "--json"))
    assert checked["available"] is True and checked["session_id"] == sid_b
    b.record["native_pid"] = receiving.owner.process.pid
    report["receiving"] = asdict(receiving)
    actual_environment = runtime_environment(receiving.owner.process)
    assert actual_environment["PI_MANAGED_INSTALL_ROOT"] == str(agent / "install")
    assert receiving.owner.agent_id == initial.owner.agent_id
    assert receiving.owner.process != initial.owner.process
    report["managed_wrapper_resume"] = True
    report["stable_id_new_native_process"] = True
    assert receiving.session_id == sid_b
    assert read_context.decode(receiving)["session_file"] == prefix_path
    assert (OUT / "provider-count").read_text() == "2"
    assert core("message", NEW) == "Message sent.\n"
    b.wait(lambda: (OUT / "provider-count").read_text() == "3")
    b.wait(idle)
    assert prefix_path.read_bytes().startswith(prefix)
    core("sync", "--json")
    settled = store.snapshot()
    core("sync", "--json")
    assert store.snapshot() == settled
    verify_history(snapshot, settled, sid_b)
    (OUT / "canonical-B-before-quit.json").write_text(
        json.dumps(asdict(settled), default=str, indent=2)
    )
    b.quit()
    final = store.snapshot()
    assert final.events == settled.events and final.source == SourceIdentity("pi", sid_b)
    assert prefix_path.read_bytes().startswith(prefix)
    assert file_a.with_suffix(".preserved").read_bytes() == raw_a
    (OUT / "canonical-B-finalized.json").write_text(
        json.dumps(asdict(final), default=str, indent=2)
    )
    assert not Path(receiving.endpoints["socket"]).exists()
    assert process_alive(receiving.owner.process) is False
    assert not (target.runtime_directory / "owners.json").exists()
    closed = HARNESSES["pi"].read_history(ReadHistoryRequest(receiving, budget(DEFAULT_TIMEOUT)))
    assert closed.session.session_id == sid_b
    assert [(event.kind, event.role, event.content) for event in closed.events] == [
        (event.kind, event.role, event.content) for event in final.events
    ]
    core("sync", "--json")
    assert store.snapshot() == final
    report["finalizer_warnings"] = [
        warning
        for warning in (
            "original native history checkpoint failed",
            "original restored worker cleanup failed",
        )
        if any(warning in view.output.decode(errors="replace") for view in views)
    ]
    assert not report["finalizer_warnings"]
    (OUT / "B-native.jsonl").write_bytes(prefix_path.read_bytes())
    report.update(
        result="passed",
        sid_a=initial.session_id,
        sid_b=sid_b,
        imported_prefix_sha256=hashlib.sha256(prefix).hexdigest(),
        imported_prefix_bytes=len(prefix),
        canonical_before=len(snapshot.events),
        canonical_after=len(settled.events),
    )
except Exception as error:
    import traceback

    report.update(result="failed", error=repr(error), traceback=traceback.format_exc())
finally:
    failure_snapshot = (
        report["failure_observation"].copy() if report.get("result") == "failed" else None
    )
    cleaning_up = True
    for view in reversed(views):
        try:
            view.close()
        except Exception as error:
            report.update(result="failed")
            view.record["cleanup_error"] = repr(error)
    if "timer_capture" in globals():
        try:
            report["timer_failure_cleanup"] = stop_captured_workers(
                target, [timer_capture], budget(3)
            )
        except Exception as error:
            report["timer_cleanup_error"] = repr(error)
    if failure_snapshot is not None:
        report["failure_observation"] = failure_snapshot
    (OUT / "controller.json").write_text(json.dumps(report, indent=2, default=str) + "\n")
raise SystemExit(0 if report.get("result") == "passed" and not report["forced_kill"] else 1)
