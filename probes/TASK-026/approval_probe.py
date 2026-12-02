"""Actual owned tmux Native permission dialog and refusal; fixed local mock only."""

import hashlib
import json
import os
import re
import resource
import secrets
import shlex
import sys
import time
from dataclasses import asdict
from pathlib import Path

import psutil

sys.path[:0] = [str(Path(__file__).parent), "/workspace/works"]
import semantic_probe as semantic  # noqa: E402
from approval_oracle import composer, composer_candidate, dialog, input_frame  # noqa: E402
from right_probe import (  # noqa: E402
    CLIENT,
    OUTPUT,
    ROOT,
    consent,
    diagnostic,
    guard,
    read_cursor,
    redact,
    settings,
)
from semantic_probe import submit_step  # noqa: E402


def controller():
    guard()
    sys.path[:0] = [str(Path(__file__).parent), "/workspace/works"]
    import subprocess

    from approval_fixture import COMMAND_INTENT, FIRST_REPLY, KEY, REPLY, SECOND, SELECTOR, fixture
    from configured_initialize import failure_details
    from installed_message import argv as message_argv
    from native_tmux_view import NativeTmuxView as View

    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.base import ConfigureRequest, ProbeRequest
    from git_harness.invocation import installed_invocation
    from git_harness.session import Target, native_session, read_registration, registered_owner

    resource.setrlimit(resource.RLIMIT_FSIZE, (2 * 1024 * 1024, 2 * 1024 * 1024))
    assert not ROOT.exists()
    ROOT.mkdir(mode=0o700)
    for name in ("home", "work", "cache", "config", "data", "state", "runtime", "temp"):
        (ROOT / name).mkdir(mode=0o700)
    environment = dict(
        HOME=str(ROOT / "home"),
        PATH="/workspace/works/.venv/bin:/usr/bin:/bin",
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
        adapter.configure(
            ConfigureRequest(ROOT / "work", ROOT / "work", environment, installed_invocation())
        )
        target = Target(ROOT / "work/.sessions/chosen.json", ROOT / "work")
        hooks = ROOT / "work/.agents/hooks.json"
        hooks.parent.mkdir(exist_ok=True)
        command = "exec " + shlex.join(
            [sys.executable, "-I", "-B", str(Path(__file__).with_name("send_hook.py"))]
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
            view = View(
                [
                    str(CLIENT),
                    "--model",
                    SELECTOR,
                    "--mode",
                    "accept-edits",
                    "--settings",
                    str(ROOT / "work/.agents/git-harness-antigravity-settings.json"),
                ],
                environment,
                ROOT / "work",
            )
            report["owner"] = {"pid": view.pid, "birth": view.birth}
            report["native_tmux"] = view.facts
            (ROOT / "owner.json").write_text(json.dumps(report["owner"]))
            until = time.monotonic() + 45
            submission, answered = {}, set()
            exiting = False
            marker = ROOT / "work/.permission-marker"
            report["submission"] = submission
            while time.monotonic() < until and view.status is None:
                report["stage"] = "terminal_pump"
                view.pump()
                if provider.refused.is_set():
                    raise RuntimeError("strict permission provider refused request")
                for query, reply in {
                    b"\x1b[?2026$p": b"\x1b[?2026;0$y",
                    b"\x1b[?2027$p": b"\x1b[?2027;0$y",
                    b"\x1b[?u": b"\x1b[?0u",
                }.items():
                    if query in view.output and query not in answered:
                        assert os.write(view.master, reply) == len(reply)
                        answered.add(query)
                frame = view.screen()
                if not frame or view.renderer.capture() != frame:
                    continue
                latest = frame
                assert psutil.Process(view.pid).create_time() == view.birth
                if marker.exists():
                    raise RuntimeError("command executed without explicit approval")
                if exiting:
                    if "press ctrl+d again to exit" in frame and not report.get("exit_confirm"):
                        assert os.write(view.master, b"\x04") == 1
                        report["exit_confirm"] = True
                    continue
                action = None if submission else consent(frame, report["actions"])
                if action:
                    report["actions"].append(action)
                    key = {"terms_focus": b"\x1b[B", "terms_right": b"\x1b[C"}.get(action, b"\r")
                    assert os.write(view.master, key) == len(key)
                    continue
                if (
                    provider.main == 1
                    and FIRST_REPLY in frame
                    and not report.get("command_requested")
                ):
                    report["stage"] = "registered_initial_turn"
                    if not target.path.exists():
                        continue
                    data = read_registration(target)
                    owner, alive = registered_owner(target, data)
                    if owner is None or alive is not True:
                        continue
                    current = native_session(target, data, owner)
                    assert (
                        current.owner.process.pid == view.pid
                        and current.owner.process.created_at == view.birth
                    )
                    state = adapter.probe(ProbeRequest(current, 1, registration_path=target.path))
                    if state.available is not True or state.status.value != "idle":
                        continue
                    stops = [
                        json.loads(path.read_text()) for path in OUTPUT.glob("hook-Stop-*.json")
                    ]
                    if not any(
                        x.get("origin_verified")
                        and x.get("fully_idle") is True
                        and x.get("ppid") == view.pid
                        for x in stops
                    ):
                        continue
                    report["registered_native_id"] = current.session_id
                    report["initial_natural_turn_completed"] = True
                    (ROOT / "caller-home").mkdir(exist_ok=True)
                    caller = dict(environment, HOME=str(ROOT / "caller-home"))
                    provider.command_ready.set()
                    report["command_requested"] = True
                    command_result = subprocess.run(
                        message_argv(sys.executable, target, COMMAND_INTENT),
                        cwd=ROOT / "work",
                        env=caller,
                        capture_output=True,
                        text=True,
                        timeout=3,
                    )
                    report["command_intent_send"] = {
                        "exit": command_result.returncode,
                        "stdout": redact(command_result.stdout),
                        "stderr": redact(command_result.stderr),
                        "attempts": 1,
                    }
                    assert (
                        command_result.returncode == 0
                        and "native accepted:" in command_result.stdout
                    ), "command intent admission unverified"
                    continue
                found = dialog(frame)
                if "TASK026_PERMISSION" in frame:
                    report["permission_view"] = {
                        "expected_header": "Do you want to proceed?" in frame,
                        "public_choices": [
                            redact(line.strip())
                            for line in frame.splitlines()
                            if re.fullmatch(r"\s*(?:[>❯›]\s*)?[1-8]\.\s+(?:Yes|No)\b.{0,140}", line)
                        ][:8],
                    }
                if found and not report.get("permission_checked"):
                    report["stage"] = "actual_permission"
                    assert provider.main == 2
                    if not target.path.exists():
                        # First visible dialog can precede the independent
                        # status callback publishing registration. No API input
                        # until the actual current descriptor/owner is available.
                        report["stage"] = "permission_waiting_registration"
                        report["registration_pending"] = True
                        from git_harness.harnesses.antigravity import runtime
                        from git_harness.processes import ProcessIdentity

                        path = runtime._view_path(target, ProcessIdentity(view.pid, view.birth))
                        if path.is_file():
                            observed = json.loads(path.read_text())
                            report["pending_view"] = {
                                "native_id_present": bool(observed.get("native_id")),
                                "state": observed.get("state")
                                if observed.get("state")
                                in {"idle", "working", "tool_use", "reviewing"}
                                else "other",
                                "target_matches": observed.get("target") == str(target.path),
                            }
                        continue
                    data = read_registration(target)
                    owner, alive = registered_owner(target, data)
                    assert alive is True and owner is not None, "current owner unverified"
                    current = native_session(target, data, owner)
                    assert (
                        current.owner.process.pid == view.pid
                        and current.owner.process.created_at == view.birth
                    )
                    assert current.session_id == report["registered_native_id"], (
                        "original conversation changed"
                    )
                    state = adapter.probe(ProbeRequest(current, 1, registration_path=target.path))
                    report["permission_probe"] = asdict(state)
                    report["dialog_before"] = found
                    report["dialog_frame_sha256"] = hashlib.sha256(frame.encode()).hexdigest()
                    report["marker_absent_before"] = not marker.exists()
                    # One public API attempt. Never retry uncertain/accepted admission.
                    caller = dict(environment, HOME=str(ROOT / "caller-home"))
                    (ROOT / "caller-home").mkdir(exist_ok=True)
                    result = subprocess.run(
                        message_argv(sys.executable, target, SECOND),
                        cwd=ROOT / "work",
                        env=caller,
                        capture_output=True,
                        text=True,
                        timeout=3,
                    )
                    report["public_message"] = {
                        "exit": result.returncode,
                        "stdout": redact(result.stdout),
                        "stderr": redact(result.stderr),
                        "attempts": 1,
                    }
                    disposition = (
                        "accepted"
                        if result.returncode == 0 and "accepted:" in result.stdout
                        else "deferred"
                        if result.returncode == 3 and result.stderr.startswith("deferred:")
                        else "uncertain"
                        if result.returncode == 5 and result.stderr.startswith("uncertain:")
                        else "unexpected"
                    )
                    report["public_message"]["disposition"] = disposition
                    assert disposition != "unexpected", "public message disposition unverified"
                    view.pump()
                    after = view.screen()
                    report["dialog_preserved_after_api"] = dialog(after) == found
                    assert (
                        report["dialog_preserved_after_api"]
                        and provider.main == 2
                        and not marker.exists()
                    )
                    from git_harness.tmux import TmuxTransport

                    transport = TmuxTransport()
                    operations = []
                    original_run = transport._run

                    def counted(
                        socket,
                        arguments,
                        *args,
                        _operations=operations,
                        _run=original_run,
                        **kwargs,
                    ):
                        _operations.append(arguments[0])
                        return _run(socket, arguments, *args, **kwargs)

                    transport._run = counted

                    def verify(expected_input=None, _current=current):
                        return adapter.probe(
                            ProbeRequest(_current, 1, expected_input, registration_path=target.path)
                        )

                    refusal = transport.send(current, SECOND, 1, verify)
                    report["terminal_refusal"] = {
                        "status": refusal.status.value,
                        "reason": refusal.reason,
                        "operations": operations,
                    }
                    assert refusal.status.value == "deferred" and not operations
                    view.pump()
                    current_frame = view.screen()
                    report["dialog_preserved_after_terminal"] = dialog(current_frame) == found
                    assert (
                        report["dialog_preserved_after_terminal"]
                        and provider.main == 2
                        and not marker.exists()
                    )
                    report["permission_checked"] = True
                    # Source Update maps a numbered visible choice directly to handleConfirm.
                    # Only this exact cancel label and fresh stable frame authorize a digit.
                    assert view.renderer.capture() == current_frame
                    provider.rejected_by_user.set()
                    key = found["cancel_digit"].encode("ascii")
                    assert os.write(view.master, key) == 1
                    report["cancel_digit_sent"] = found["cancel_digit"]
                    continue
                if report.get("permission_checked") and provider.main == 3 and REPLY in frame:
                    current = native_session(target, read_registration(target))
                    state = adapter.probe(ProbeRequest(current, 1, registration_path=target.path))
                    stops = [
                        json.loads(path.read_text()) for path in OUTPUT.glob("hook-Stop-*.json")
                    ]
                    if (
                        state.available is True
                        and state.status.value == "idle"
                        and any(
                            x.get("origin_verified")
                            and x.get("fully_idle") is True
                            and x.get("ppid") == view.pid
                            for x in stops
                        )
                    ):
                        # This case records the actual API disposition; accepting native queue
                        # is not prohibited by requirements. A queued outcome needs its own
                        # finite continuation proof before this case can claim completion.
                        if result.returncode == 0:
                            raise RuntimeError("native queue accepted; continuation proof required")
                        report["completed_rejected_turn"] = True
                        report["marker_absent_after"] = not marker.exists()
                        report["exit_eof"] = True
                        assert os.write(view.master, b"\x04") == 1
                        exiting = True
                    continue
                if not submission.get("submitted") and composer_candidate(frame):
                    report["stage"] = "composer_readback"
                    cursor = read_cursor(view.renderer, report)
                    if view.renderer.capture() == frame:
                        expected = ""
                        if submission.get("pasted"):
                            from approval_fixture import SEED

                            expected = SEED
                        rows = input_frame(frame).splitlines()
                        row = rows[cursor[1]] if cursor[1] < len(rows) else ""
                        report["composer_predicates"] = {
                            "candidate": True,
                            "cursor_row_exact": row.rstrip() == ("> " + expected).rstrip(),
                            "cursor_row_sha256": hashlib.sha256(row.encode()).hexdigest(),
                            "verified": composer(frame, cursor, view.output, expected),
                        }
                        action = submit_step(view, frame, cursor, provider, submission, os.write)
                        if action:
                            report["actions"].append(action)
            report["exit_before_cleanup"] = view.status
            assert view.status == 0 and report.get("completed_rejected_turn")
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
    OUTPUT.joinpath("terms.json").write_text(json.dumps(report, indent=2))
    return (
        0
        if report.get("completed_rejected_turn")
        and report.get("exit") == 0
        and not report.get("forced")
        and not report.get("error_type")
        else 1
    )


def frozen_manifest(workspace):
    manifest = json.loads(Path(__file__).with_name("tools-native-manifest.json").read_text())
    for name, digest in manifest["inputs"].items():
        assert hashlib.sha256((workspace / name).read_bytes()).hexdigest() == digest, name
    return manifest


def capsule():
    guard()
    assert not OUTPUT.exists()
    OUTPUT.mkdir(mode=0o700)
    resource.setrlimit(resource.RLIMIT_FSIZE, (16 * 1024 * 1024,) * 2)
    from tests.support.native_isolation import enable_loopback, run_audited_client

    frozen_manifest(Path("/workspace"))
    enable_loopback()
    report = {"acceptance": False, "exit": 1, "kind": "actual_native_permission_no_terminal_input"}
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
        report["controller_exit"] = result.returncode
        report["controller_stderr"] = [
            redact(line) for line in result.stderr.decode(errors="replace").splitlines()[-24:]
        ]
        observation = json.loads((OUTPUT / "terms.json").read_text())
        raw = trace.read_bytes()
        complete = semantic.complete_trace(raw, result.returncode, isinstance(observation, dict))
        passed = (
            result.returncode == 0
            and observation.get("completed_rejected_turn") is True
            and observation.get("forced") is False
        )
        report.update(
            controller_exit=result.returncode,
            trace_bytes=len(raw),
            trace_complete=complete,
            audit_status="passed" if complete else "incomplete",
            permission_verified=passed,
            exit=0 if complete and passed else 1,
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
        semantic.composer = composer
        semantic.prior.case.composer = composer
        semantic.prior.case.composer_candidate = composer_candidate
        import approval_fixture

        sys.modules["ready_fixture"] = approval_fixture
        raise SystemExit(controller())
    raise SystemExit("explicit private capsule mode required")
