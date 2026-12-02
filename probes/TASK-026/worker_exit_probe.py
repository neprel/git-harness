"""Direct Native normal exit; existing long-interval workers checkpoint after own close."""

import hashlib
import json
import os
import re
import resource
import secrets
import shlex
import sys
import time
from pathlib import Path

import psutil

sys.path.insert(0, str(Path(__file__).parent))
import semantic_probe as semantic  # noqa: E402
from foreground_oracle import composer_candidate, inspect_composer  # noqa: E402
from right_probe import (  # noqa: E402
    CLIENT,
    OUTPUT,
    ROOT,
    TERMS_HEADER,
    consent,
    controls,
    diagnostic,
    guard,
    paste_active,
    public_style,
    read_cursor,
    redact,
    settings,
)
from semantic_probe import submit_step  # noqa: E402


def public_call(arguments, cwd, environment):
    import subprocess

    return subprocess.run(
        [sys.executable, "-I", "-B", "-m", "git_harness", *arguments],
        cwd=cwd,
        env=environment,
        capture_output=True,
        text=True,
        timeout=5,
    )


def canonical_events(target, environment):
    from git_harness.defaults import Environment
    from git_harness.history import HistoryStore, encode_event

    value = HistoryStore(target, Environment.from_environ(environment)).snapshot()
    return [json.loads(encode_event(event)) for event in value.events] if value else []


def worker_facts(target):
    from git_harness.processes import read_workers

    return [
        {
            "kind": kind,
            **{key: record[key] for key in ["id", "pid", "created_at", "agent_id", "status"]},
        }
        for kind in ["timers", "watchers"]
        for record in read_workers(target, kind)
    ]


def same_process(pid, birth):
    try:
        process = psutil.Process(pid)
        return process.create_time() == birth and process.status() != psutil.STATUS_ZOMBIE
    except psutil.NoSuchProcess:
        return False


def bind_direct_native(view, client, cwd, timeout):
    """A forked PID exists before exec; require its actual pinned path/cwd positively."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        # psutil caches exe() per Process object; use a fresh observation each time.
        process = psutil.Process(view.pid)
        if process.create_time() != view.birth:
            raise ValueError("original Native child changed during exec wait")
        if Path(process.exe()).resolve() == Path(client).resolve() and process.cwd() == str(cwd):
            return {
                "native_pid": view.pid,
                "native_birth": view.birth,
                "native_cwd": process.cwd(),
                "native_executable_verified": True,
                "owning_foreground_helper": False,
            }
        view.pump()
        if view.status is not None:
            raise RuntimeError("direct Native child ended before verified exec")
        time.sleep(0.005)
    raise TimeoutError("direct Native executable/workspace not verified")


def wait_workers_ended(target, records, timeout):
    """Worker finish sync runs before process exit; do not snapshot its live journal."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        ended = all(not same_process(x["pid"], x["created_at"]) for x in records)
        if ended and not worker_facts(target):
            return True
        time.sleep(0.02)
    return False


def fixture_seed():
    from foreground_fixture import SEED

    return SEED


def expected_turns():
    from foreground_fixture import REPLY, SECOND, SECOND_REPLY, SEED

    return [
        {"role": "user", "text": SEED},
        {"role": "assistant", "text": REPLY},
        {"role": "user", "text": SECOND},
        {"role": "assistant", "text": SECOND_REPLY},
    ]


def controller():
    guard()
    sys.path[:0] = [str(Path(__file__).parent), "/workspace/works"]
    import subprocess

    from busy_only_history import snapshot
    from configured_initialize import failure_details
    from foreground_fixture import REPLY, SECOND, SECOND_REPLY
    from installed_message import argv as message_argv
    from ready_fixture import KEY, fixture

    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.base import ProbeRequest
    from git_harness.session import Target, native_session, read_registration
    from tests.native.claude.channel_controller import View

    resource.setrlimit(resource.RLIMIT_FSIZE, (2 * 1024 * 1024, 2 * 1024 * 1024))
    assert not ROOT.exists()
    ROOT.mkdir(mode=0o700)
    for name in ("home", "work", "cache", "config", "data", "state", "runtime", "temp"):
        (ROOT / name).mkdir(mode=0o700)
    work = ROOT / "work/agents/developer/1"
    work.mkdir(parents=True)
    environment = dict(
        HOME=str(ROOT / "home"),
        PATH="/workspace/works/.venv/bin:/opt/task026:/usr/bin:/bin",
        TMPDIR=str(ROOT / "temp"),
        TERM="xterm-256color",
        LANG="C.UTF-8",
        LC_ALL="C.UTF-8",
        AGY_CLI_DISABLE_AUTO_UPDATE="true",
        GEMINI_API_KEY=KEY,
        GIT_HARNESS_DIR=".sessions",
        GIT_HARNESS_FILE="chosen.json",
    )
    token = secrets.token_urlsafe(32)
    environment["ANTIGRAVITY_SERVER_CSRF_TOKEN"] = token
    environment["ANTIGRAVITY_CSRF_TOKEN"] = token
    assert not any(key in environment for key in ("TMUX", "TMUX_PANE", "ANTIGRAVITY_LS_ADDRESS"))
    view, latest = None, ""
    report = {
        "stage": "setup",
        "acceptance": False,
        "normal_server_token_configured": True,
        "client_token_same_source": True,
        "actions": [],
        "frames": [],
        "terminal_protocol_replies": [],
    }
    with fixture() as provider:
        environment["GOOGLE_GEMINI_BASE_URL"] = f"http://127.0.0.1:{provider.server_port}"
        config = ROOT / "home/.gemini/antigravity-cli/settings.json"
        config.parent.mkdir(parents=True)
        native_settings = settings()
        native_settings["statusLine"] = {
            "type": "command",
            "stack_with_default": True,
            "command": "printf TASK026_USER_STATUS",
            "padding": 1,
        }
        config.write_text(json.dumps(native_settings))
        adapter = HARNESSES["antigravity"]
        native_before = config.read_bytes()
        local = ROOT / "work/.agents/git-harness-antigravity-settings.json"
        configured = subprocess.run(
            [
                sys.executable,
                "-I",
                "-B",
                "-m",
                "git_harness",
                "config",
                "--harness",
                "antigravity",
                "--config-dir",
                str(ROOT / "work"),
            ],
            cwd=work,
            env=environment,
            capture_output=True,
            text=True,
            timeout=5,
        )
        assert configured.returncode == 0 and config.read_bytes() == native_before
        assert local.is_file()
        report["public_config"] = {
            "exit": 0,
            "home_byteexact": True,
            "local_path": str(local),
            "private_capability_override": False,
        }
        target = Target(work / ".sessions/chosen.json", work)
        hooks = work / ".agents/hooks.json"
        hooks.parent.mkdir()
        command = "exec " + shlex.join(
            [sys.executable, "-I", "-B", str(Path(__file__).with_name("local_settings_hook.py"))]
        )
        hooks.write_text(
            json.dumps(
                {
                    "task026-context-probe": {
                        event: [{"type": "command", "command": command + " " + event, "timeout": 3}]
                        for event in ("SessionStart", "Stop")
                    }
                }
            )
        )
        try:
            report["stage"] = "spawn"
            view = View([str(CLIENT), "--settings", str(local)], environment, work)
            report["direct_native"] = bind_direct_native(view, CLIENT, work, 3)
            report["owner"] = {"pid": view.pid, "birth": view.birth, "launch_directory": str(work)}
            (ROOT / "owner.json").write_text(json.dumps(report["owner"]))
            until = time.monotonic() + 45
            seen, latest = set(), ""
            submission = {}
            lifecycle = {}
            report["lifecycle"] = lifecycle
            send_state = {}
            report["submission"] = submission
            replies = {
                b"\x1b[?2026$p": b"\x1b[?2026;0$y",
                b"\x1b[?2027$p": b"\x1b[?2027;0$y",
                b"\x1b[?u": b"\x1b[?0u",
            }
            while time.monotonic() < until and view.status is None:
                report["stage"] = "terminal_pump"
                view.pump()
                for query, reply in replies.items():
                    if (
                        query in view.output
                        and query.hex() not in report["terminal_protocol_replies"]
                    ):
                        os.write(view.master, reply)
                        report["terminal_protocol_replies"].append(query.hex())
                report["stage"] = "stable_capture"
                frame = view.screen()
                if frame:
                    report["saw_user_status"] = (
                        report.get("saw_user_status", False) or "TASK026_USER_STATUS" in frame
                    )
                    latest = frame
                    signature = hashlib.sha256(frame.encode()).hexdigest()
                    if signature not in seen and len(report["frames"]) < 8:
                        report["frames"].append({"sha256": signature, "lines": diagnostic(frame)})
                        seen.add(signature)
                    if TERMS_HEADER in frame and len(report.setdefault("public_styles", [])) < 4:
                        if signature not in {x["frame_sha256"] for x in report["public_styles"]}:
                            report["public_styles"].append(
                                {
                                    "frame_sha256": signature,
                                    "style": public_style(view.renderer, frame),
                                }
                            )
                        if view.renderer.capture() != frame:
                            continue
                    report["stage"] = "consent"
                    action = None if submission else consent(frame, report["actions"])
                    if provider.refused.is_set():
                        raise RuntimeError("strict provider refused unexpected request")
                    if action:
                        assert psutil.Process(view.pid).create_time() == view.birth
                        report.setdefault("consent_observations", []).append(
                            {
                                "action": action,
                                "frame_sha256": signature,
                                "at_ns": time.time_ns(),
                                "terms": controls(frame) if TERMS_HEADER in frame else None,
                            }
                        )
                        report["actions"].append(action)
                        if action in ("terms_focus", "terms_right"):
                            key = b"\x1b[B" if action == "terms_focus" else b"\x1b[C"
                            if os.write(view.master, key) != 3:
                                raise OSError("partial focus navigation; no retry")
                        else:
                            view.write(b"\r")
                        continue
                    report["saw_api_user"] = report.get("saw_api_user", False) or SECOND in frame
                    report["saw_api_reply"] = (
                        report.get("saw_api_reply", False) or SECOND_REPLY in frame
                    )
                    if not send_state:
                        starts = [
                            json.loads(path.read_text())
                            for path in OUTPUT.glob("hook-SessionStart-*.json")
                        ]
                        ids = {
                            row["conversation_id"] for row in starts if row.get("origin_verified")
                        }
                        if (
                            len(ids) == 1
                            and provider.main == 1
                            and REPLY in frame
                            and target.path.exists()
                        ):
                            sid = next(iter(ids))
                            try:
                                before = snapshot(
                                    ROOT
                                    / "home/.gemini/antigravity-cli/conversations"
                                    / (sid + ".db")
                                )
                            except Exception as error:
                                # Observation failure is not a native API prerequisite.
                                before = {"snapshot_error_type": type(error).__name__}
                            report["history_before_send"] = before
                            report["first_turn_complete_before_send"] = True
                            send_state["attempted"] = True
                            send_state["native_id"] = sid
                            report["native_send"] = send_state
                            provider.send_ready.set()
                            current = native_session(target, read_registration(target))
                            state = adapter.probe(
                                ProbeRequest(current, 1, registration_path=target.path)
                            )
                            assert (
                                state.available is True
                                and state.safe_queue
                                and state.status.value == "idle"
                            )
                            assert (
                                current.owner.process.pid == view.pid
                                and current.owner.process.created_at == view.birth
                            )
                            report["current_core_idle"] = True
                            baseline = public_call(
                                ["sync", "--target", str(target.path), "--timeout", "2s"],
                                work,
                                environment,
                            )
                            assert baseline.returncode == 0
                            report["canonical_baseline"] = canonical_events(target, environment)
                            assert len(report["canonical_baseline"]) == 2
                            lifecycle["baseline_sync_exit"] = 0

                            try:
                                caller = dict(environment, HOME=str(ROOT / "caller-home"))
                                (ROOT / "caller-home").mkdir()
                                outcome = subprocess.run(
                                    message_argv(sys.executable, target, SECOND),
                                    cwd=work,
                                    env=caller,
                                    capture_output=True,
                                    text=True,
                                    timeout=3,
                                )
                                send_state["result"] = {
                                    "status": "accepted"
                                    if outcome.returncode == 0
                                    and "native accepted" in outcome.stdout
                                    else "unconfirmed",
                                    "exit": outcome.returncode,
                                    "stdout": redact(outcome.stdout),
                                    "stderr": redact(outcome.stderr),
                                    "installed_common_message": True,
                                    "different_caller_home": True,
                                }
                            finally:
                                provider.release_first_main.set()
                    if (
                        report.get("saw_api_reply")
                        and send_state.get("result", {}).get("status") == "accepted"
                    ):
                        # Only after a current Native Stop and four product-decoded messages.
                        stops = [
                            json.loads(path.read_text()) for path in OUTPUT.glob("hook-Stop-*.json")
                        ]
                        if (
                            len(
                                [
                                    row
                                    for row in stops
                                    if row.get("origin_verified")
                                    and row.get("conversation_id") == send_state["native_id"]
                                    and row.get("ppid") == view.pid
                                    and row.get("fully_idle") is True
                                    and row.get("continuation_active") is False
                                ]
                            )
                            >= 1
                        ):
                            current = snapshot(
                                ROOT
                                / "home/.gemini/antigravity-cli/conversations"
                                / (send_state["native_id"] + ".db"),
                                prefix=report["history_before_send"].get("codec", {}).get("cursor"),
                            )
                            if current.get("codec", {}).get("events") == expected_turns():
                                report["completed_send_turn"] = True
                                complete_before = []
                                for row in report["history_before_send"].get("native_rows", []):
                                    if row["status"] != 3:
                                        break
                                    complete_before.append(row)
                                report["completed_prefix_rows"] = len(complete_before)
                                report["native_prefix_same"] = (
                                    bool(complete_before)
                                    and current["native_rows"][: len(complete_before)]
                                    == complete_before
                                )
                                if "workers_before_exit" not in lifecycle:
                                    assert (
                                        canonical_events(target, environment)
                                        == report["canonical_baseline"]
                                    )
                                    report["descriptor_before_exit"] = read_registration(target)
                                    for _kind, args in [
                                        ("timers", ["timer", "--every", "1h"]),
                                        (
                                            "watchers",
                                            ["watcher", "--path", str(work / "*.watched")],
                                        ),
                                    ]:
                                        started = public_call(
                                            [
                                                *args,
                                                "--target",
                                                str(target.path),
                                                "--check-interval",
                                                "1h",
                                                "--background",
                                                "--name",
                                                "TASK026-never-fires",
                                                "--timeout",
                                                "3s",
                                            ],
                                            work,
                                            environment,
                                        )
                                        assert started.returncode == 0
                                    lifecycle["workers_before_exit"] = worker_facts(target)
                                    assert len(lifecycle["workers_before_exit"]) == 2
                                    assert all(
                                        x["status"] == "running"
                                        for x in lifecycle["workers_before_exit"]
                                    )
                                    lifecycle["canonical_unsynced_before_exit"] = canonical_events(
                                        target, environment
                                    )
                                    assert (
                                        lifecycle["canonical_unsynced_before_exit"]
                                        == report["canonical_baseline"]
                                    )
                                cursor = read_cursor(view.renderer, report)
                                if view.renderer.capture() != frame:
                                    continue
                                empty = inspect_composer(frame, cursor, view.output, "")
                                if empty["verified"] and not lifecycle.get("exit_eof"):
                                    lifecycle["exit_eof"] = True
                                    assert os.write(view.master, b"\x04") == 1
                                elif (
                                    lifecycle.get("exit_eof")
                                    and not lifecycle.get("exit_confirm")
                                    and "press ctrl+d again to exit" in frame
                                ):
                                    assert psutil.Process(view.pid).create_time() == view.birth
                                    lifecycle["exit_confirm"] = True
                                    assert os.write(view.master, b"\x04") == 1
                                continue
                    if not composer_candidate(frame):
                        report["stage"] = "waiting_composer"
                        continue
                    report["stage"] = "composer_cursor"
                    cursor = read_cursor(view.renderer, report)
                    report["stage"] = "composer_snapshot"
                    if view.renderer.capture() != frame:
                        continue
                    if provider.refused.is_set():
                        raise RuntimeError("strict provider refused unexpected request")
                    report["last_cursor"] = list(cursor)
                    rows = frame.splitlines()
                    row = rows[cursor[1]] if cursor[1] < len(rows) else ""
                    leading = row.lstrip()[:1]
                    report["cursor_row"] = {
                        "sha256": hashlib.sha256(row.encode()).hexdigest(),
                        "length": len(row),
                        "leading": leading if leading in ("❯", ">", "›", "│", "┃") else "other",
                    }
                    report["bracketed_paste_active"] = paste_active(view.output)
                    report["stage"] = "composer_input"
                    action = (
                        None
                        if lifecycle.get("exit_eof")
                        else submit_step(view, frame, cursor, provider, submission, os.write)
                    )
                    if action:
                        report["actions"].append(action)
                if provider.refused.is_set():
                    raise RuntimeError("strict provider refused unexpected request")
            report["last_frame"] = diagnostic(latest)
            report["exit_before_fixture_cleanup"] = view.status
            if view.status == 0:
                # Native has ended; allow the existing <=1s owner wakes and own final sync.
                lifecycle["worker_exit_wait_bound_seconds"] = 5
                assert wait_workers_ended(target, lifecycle["workers_before_exit"], 5)
                lifecycle["canonical_after_automatic_exit"] = canonical_events(target, environment)
                assert [
                    {"role": e["role"], "text": e["content"]["text"]}
                    for e in lifecycle["canonical_after_automatic_exit"]
                ] == expected_turns()
                assert (
                    lifecycle["canonical_after_automatic_exit"][: len(report["canonical_baseline"])]
                    == report["canonical_baseline"]
                )
                lifecycle["workers_after_exit"] = worker_facts(target)
                assert not lifecycle["workers_after_exit"]
                lifecycle["original_worker_pids_ended"] = all(
                    not same_process(x["pid"], x["created_at"])
                    for x in lifecycle["workers_before_exit"]
                )
                assert lifecycle["original_worker_pids_ended"]
                assert not same_process(view.pid, view.birth)
                lifecycle["native_original_process_ended"] = True
                assert read_registration(target) == report["descriptor_before_exit"]
                caller = dict(environment, HOME=str(ROOT / "caller-home"))
                checked = public_call(
                    ["check", "--target", str(target.path), "--json"], work, caller
                )
                check = json.loads(checked.stdout)
                assert check["available"] is False and check["status"] == "offline"
                lifecycle["public_check_after_exit"] = {
                    "exit": checked.returncode,
                    "available": False,
                    "status": "offline",
                }
                before_repeat = canonical_events(target, environment)
                repeated = public_call(["sync", "--target", str(target.path)], work, caller)
                assert (
                    repeated.returncode == 0
                    and canonical_events(target, environment) == before_repeat
                )
                gc = public_call(["stop", "--gc", "--target", str(target.path)], work, caller)
                assert gc.returncode == 0
                lifecycle["repeat_sync_noop"] = True
                lifecycle["public_gc_after_exit"] = 0
                lifecycle["automatic_finalization_verified"] = True
        except Exception as error:
            report.update(failure_details(error, environment))
        finally:
            report["last_frame"] = diagnostic(latest)
            if view:
                report["forced"] = view.close()
                report["exit"] = view.status
            report["provider"] = {
                "discovery": provider.discovery,
                "main": provider.main,
                "requests": provider.requests,
                "rejected": provider.rejected,
                "fixed_auxiliary": provider.fixed_auxiliary,
            }
    # No raw terminal/native log/profile/token/transcript/DB contents exported.
    log = ROOT / "home/.gemini/antigravity-cli/cli.log"
    if log.exists():
        text = log.read_bytes()[-65536:].decode(errors="replace")
        report["log_diagnostics"] = [
            redact(line)
            for line in text.splitlines()
            if re.search(
                "updat|provider|model|hook|agentapi|listen|error|failed|onboard", line, re.I
            )
        ][-16:]
    ids = set()
    for path in OUTPUT.glob("hook-*.json"):
        value = json.loads(path.read_text())
        if value.get("origin_verified"):
            ids.add(value["conversation_id"])
    report["verified_ids"] = sorted(ids)
    if len(ids) == 1:
        path = ROOT / "home/.gemini/antigravity-cli/conversations" / (next(iter(ids)) + ".db")
        if path.exists():
            try:
                report["history"] = snapshot(path)
            except Exception as error:
                report["history_error_type"] = type(error).__name__
    OUTPUT.joinpath("terms.json").write_text(json.dumps(report, indent=2))
    return (
        0
        if completed_lifecycle(report) and not report.get("error_type") and not provider.rejected
        else 1
    )


def completed_lifecycle(report):
    lifecycle = report.get("lifecycle", {})
    return (
        report.get("native_send", {}).get("result", {}).get("status") == "accepted"
        and report.get("completed_send_turn") is True
        and report.get("native_prefix_same") is True
        and report.get("saw_api_reply") is True
        and report.get("saw_user_status") is True
        and report.get("history", {}).get("codec", {}).get("events") == expected_turns()
        and len(report.get("verified_ids", [])) == 1
        and lifecycle.get("exit_eof") is True
        and lifecycle.get("automatic_finalization_verified") is True
        and lifecycle.get("native_original_process_ended") is True
        and lifecycle.get("original_worker_pids_ended") is True
        and report.get("forced") is False
        and report.get("exit_before_fixture_cleanup") == 0
    )


def frozen_manifest(workspace):
    manifest = json.loads(
        Path(__file__).with_name("worker-exit-bound-native-manifest.json").read_text()
    )
    for name, digest in manifest["inputs"].items():
        assert hashlib.sha256((workspace / name).read_bytes()).hexdigest() == digest, name
    return manifest


def capsule():
    guard()
    assert not OUTPUT.exists()
    OUTPUT.mkdir(mode=0o700)
    resource.setrlimit(resource.RLIMIT_FSIZE, (16 * 1024 * 1024,) * 2)
    sys.path.insert(0, "/workspace/works")
    from tests.support.native_isolation import enable_loopback, run_audited_client

    frozen_manifest(Path("/workspace"))
    enable_loopback()
    report = {
        "acceptance": False,
        "observation": "one_direct_native_original_worker_exit",
        "audit_status": "failed_or_unknown",
        "exit": 1,
    }
    trace = OUTPUT / "network.trace"
    try:
        result = run_audited_client(
            [sys.executable, "-I", "-B", str(Path(__file__)), "--controller"],
            environment={"HOME": "/tmp", "PATH": "/workspace/works/.venv/bin:/usr/bin:/bin"},
            cwd=Path("/tmp"),
            trace=trace,
            strace="/usr/bin/strace",
            timeout=60,
        )
        observation = json.loads((OUTPUT / "terms.json").read_text())
        raw = trace.read_bytes()
        complete = semantic.complete_trace(raw, result.returncode, isinstance(observation, dict))
        delivered = completed_lifecycle(observation)
        report.update(
            controller_exit=result.returncode,
            trace_bytes=len(raw),
            trace_complete=complete,
            audit_status="passed" if complete else "incomplete",
            native_send_attempted=bool(observation.get("native_send", {}).get("attempted")),
            completed_send_turn=delivered,
            direct_native_worker_checkpoint_observed=delivered,
            native_turns_verified=observation.get("history", {}).get("codec", {}).get("events")
            == expected_turns(),
            exit=result.returncode if complete and delivered else 1,
        )
    except Exception as error:
        report["error_type"] = type(error).__name__
    OUTPUT.joinpath("capsule.json").write_text(json.dumps(report, indent=2))
    return report["exit"]


if __name__ == "__main__":
    if sys.argv[1:] == ["--capsule"]:
        raise SystemExit(capsule())
    if sys.argv[1:] == ["--controller"]:
        semantic.install()
        semantic.prior.case.composer_candidate = composer_candidate
        import foreground_fixture

        sys.modules["ready_fixture"] = foreground_fixture
        raise SystemExit(controller())
    raise SystemExit("explicit private capsule mode required")
