"""Narrow installed Native fallback proof; accepted shared transport is unchanged."""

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
from approval_oracle import composer, composer_candidate, dialog  # noqa: E402
from fallback_source_probe import capture  # noqa: E402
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


def controller():
    guard()
    sys.path[:0] = [str(Path(__file__).parent), "/workspace/works"]
    import subprocess

    from configured_initialize import failure_details
    from fallback_fixture import (
        COMMAND,
        COMMAND_INTENT,
        DRAFT,
        DRAFT_MESSAGE,
        KEY,
        MODAL_MESSAGE,
        REPLY,
        SECOND,
        SECOND_REPLY,
        SELECTOR,
        fixture,
    )
    from installed_message import argv as message_argv
    from native_tmux_view import NativeTmuxView as View
    from worker_exit_probe import bind_direct_native

    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.base import ConfigureRequest, ProbeRequest
    from git_harness.invocation import installed_invocation
    from git_harness.processes import ProcessIdentity
    from git_harness.session import (
        Target,
        native_session,
        process_alive,
        read_registration,
        registered_owner,
    )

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
    assert not any(key in environment for key in ("TMUX", "TMUX_PANE", "ANTIGRAVITY_LS_ADDRESS"))
    view = None
    report = {
        "stage": "setup",
        "acceptance": False,
        "normal_server_token_configured": True,
        "client_token_present_at_launch": False,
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
            bind_direct_native(view, CLIENT, ROOT / "work", 1)
            report["native_original_executable_cwd_verified"] = True
            report["native_tmux"] = view.facts
            (ROOT / "owner.json").write_text(json.dumps(report["owner"]))
            from git_harness.harnesses.antigravity import terminal
            from git_harness.tmux import TmuxTransport

            transport = TmuxTransport()
            caller = dict(environment, HOME=str(ROOT / "caller-home"))
            (ROOT / "caller-home").mkdir()
            submission, answered = {}, set()
            report["submission"] = submission
            exiting = False
            latest = ""
            marker = ROOT / "work/.permission-marker"
            until = time.monotonic() + 45

            def recipient():
                data = read_registration(target)
                owner, alive = registered_owner(target, data)
                assert alive is True and owner is not None
                assert owner.process.pid == view.pid and owner.process.created_at == view.birth
                current = native_session(target, data, owner)
                if report.get("original_native_id"):
                    assert current.session_id == report["original_native_id"], (
                        "original Native ID changed"
                    )
                return current

            def observed_input(current, expected, label):
                deadline = time.monotonic() + 3
                while time.monotonic() < deadline:
                    view.pump()
                    observed = capture(current, transport, label, (token, KEY))
                    if observed:
                        geometry = tuple(
                            observed[0][key]
                            for key in ("width", "height", "x", "y", "cursor_visible", "alternate")
                        )
                        plain = OUTPUT.joinpath(label + "-pane.txt").read_text()
                        styled = OUTPUT.joinpath(label + "-pane-sgr.txt").read_text()
                        state = adapter.probe(
                            ProbeRequest(current, 1, expected, registration_path=target.path)
                        )
                        if (
                            terminal.matches(plain, styled, geometry, expected)
                            and state.safe_terminal
                        ):
                            return observed, state
                    time.sleep(0.01)
                raise RuntimeError("owned expected composer did not become verified")

            def public(text):
                result = subprocess.run(
                    message_argv(sys.executable, target, text),
                    cwd=ROOT / "work",
                    env=caller,
                    capture_output=True,
                    text=True,
                    timeout=8,
                )
                return {
                    "exit": result.returncode,
                    "stdout": redact(result.stdout),
                    "stderr": redact(result.stderr),
                    "attempts": 1,
                }

            def refused(result):
                return (
                    result["exit"] == 3
                    and result["stderr"].startswith("deferred:")
                    or result["exit"] == 5
                    and result["stderr"].startswith("uncertain:")
                )

            while time.monotonic() < until and view.status is None:
                view.pump()
                if view.status is not None:
                    break
                if provider.refused.is_set():
                    raise RuntimeError("strict fallback provider refused unexpected request")
                alive = process_alive(ProcessIdentity(view.pid, view.birth))
                if exiting and alive is False:
                    continue
                assert alive is True, "original Native ended before expected EOF"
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
                assert not marker.exists(), "permission command executed"
                if exiting:
                    if "press ctrl+d again to exit" in frame and not report.get("exit_confirm"):
                        report["exit_confirm"] = True
                        assert os.write(view.master, b"\x04") == 1
                    continue
                if not submission.get("submitted"):
                    action = consent(frame, report["actions"])
                    if action:
                        report["actions"].append(action)
                        key = {"terms_focus": b"\x1b[B", "terms_right": b"\x1b[C"}.get(
                            action, b"\r"
                        )
                        assert os.write(view.master, key) == len(key)
                        continue
                    if composer_candidate(frame):
                        cursor = read_cursor(view.renderer, report)
                        if view.renderer.capture() == frame:
                            action = semantic.submit_step(
                                view, frame, cursor, provider, submission, os.write
                            )
                            if action:
                                report["actions"].append(action)
                    continue
                if not target.path.exists():
                    continue
                current = recipient()
                if not report.get("positive_send"):
                    if (
                        provider.main != 1
                        or REPLY not in frame
                        or "tmux" not in read_registration(target)
                    ):
                        continue
                    state = adapter.probe(ProbeRequest(current, 1, registration_path=target.path))
                    report["ready_probe"] = asdict(state)
                    if (
                        state.available is True
                        and state.status.value == "idle"
                        and not state.safe_terminal
                    ):
                        debug = capture(current, transport, "unverified-ready", (token, KEY))
                        if debug:
                            report["unverified_ready_surface"] = debug[0]
                    if (
                        state.available is not True
                        or state.status.value != "idle"
                        or not state.safe_terminal
                    ):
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
                    actual_environment = psutil.Process(view.pid).environ()
                    report["native_credentials_present"] = {
                        "server": bool(actual_environment.get("ANTIGRAVITY_SERVER_CSRF_TOKEN")),
                        "client": bool(actual_environment.get("ANTIGRAVITY_CSRF_TOKEN")),
                    }
                    assert report["native_credentials_present"] == {"server": True, "client": False}
                    report["original_native_id"] = current.session_id
                    stops = [
                        x
                        for x in stops
                        if x.get("origin_verified")
                        and x.get("fully_idle") is True
                        and x.get("continuation_active") is False
                        and x.get("ppid") == view.pid
                        and x.get("conversation_id") == current.session_id
                    ]
                    if not stops:
                        continue
                    report["initial_stop_count"] = len(stops)
                    report["core_tmux_binding"] = read_registration(target)["tmux"]
                    report["stage"] = "partial_draft_refusal"
                    raw = b"\x1b[200~" + DRAFT.encode() + b"\x1b[201~"
                    assert os.write(view.master, raw) == len(raw)
                    draft, _ = observed_input(current, DRAFT, "draft-before")
                    blocked = adapter.probe(ProbeRequest(current, 1, registration_path=target.path))
                    report["draft_probe"] = asdict(blocked)
                    assert not blocked.safe_terminal
                    report["draft_negative_send"] = public(DRAFT_MESSAGE)
                    assert refused(report["draft_negative_send"])
                    after, _ = observed_input(current, DRAFT, "draft-after")
                    assert draft[0]["plain_sha256"] == after[0]["plain_sha256"]
                    assert provider.main == 1
                    report["draft_retained"] = True
                    raw = b"\x7f" * len(DRAFT)
                    assert os.write(view.master, raw) == len(raw)
                    _, ready = observed_input(current, "", "empty-before-positive")
                    report["positive_probe"] = asdict(ready)
                    provider.positive_ready.set()
                    report["stage"] = "public_positive_fallback"
                    report["positive_send"] = public(SECOND)
                    assert (
                        report["positive_send"]["exit"] == 0
                        and "tmux accepted:" in report["positive_send"]["stdout"]
                    )
                    continue
                if not report.get("command_submitted"):
                    if provider.main != 2 or SECOND_REPLY not in frame:
                        continue
                    state = adapter.probe(ProbeRequest(current, 1, registration_path=target.path))
                    stops = [
                        json.loads(path.read_text()) for path in OUTPUT.glob("hook-Stop-*.json")
                    ]
                    stops = [
                        x
                        for x in stops
                        if x.get("origin_verified")
                        and x.get("fully_idle") is True
                        and x.get("continuation_active") is False
                        and x.get("ppid") == view.pid
                        and x.get("conversation_id") == current.session_id
                    ]
                    if not state.safe_terminal or len(stops) <= report["initial_stop_count"]:
                        continue
                    report["positive_turn_completed"] = True
                    report["positive_main_input_once"] = (
                        provider.requests[1]["structure"]["positive_input_occurrences"] == 1
                    )
                    assert report["positive_main_input_once"]
                    report["stage"] = "own_command_intent"
                    raw = b"\x1b[200~" + COMMAND_INTENT.encode() + b"\x1b[201~"
                    assert os.write(view.master, raw) == len(raw)
                    observed_input(current, COMMAND_INTENT, "own-command-readback")
                    provider.command_ready.set()
                    report["command_submitted"] = True
                    assert os.write(view.master, b"\r") == 1
                    continue
                found = dialog(frame, COMMAND)
                if found and not report.get("modal_refused"):
                    report["stage"] = "actual_modal_refusal"
                    observed = capture(current, transport, "modal-before", (token, KEY))
                    if observed is None:
                        continue
                    geometry = tuple(
                        observed[0][key]
                        for key in ("width", "height", "x", "y", "cursor_visible", "alternate")
                    )
                    plain = OUTPUT.joinpath("modal-before-pane.txt").read_text()
                    styled = OUTPUT.joinpath("modal-before-pane-sgr.txt").read_text()
                    assert not terminal.matches(plain, styled, geometry)
                    state = adapter.probe(ProbeRequest(current, 1, registration_path=target.path))
                    report["modal_probe"] = asdict(state)
                    assert not state.safe_terminal
                    report["modal_negative_send"] = public(MODAL_MESSAGE)
                    assert refused(report["modal_negative_send"])
                    view.pump()
                    after = view.screen()
                    assert (
                        dialog(after, COMMAND) == found
                        and provider.main == 3
                        and not marker.exists()
                    )
                    report["modal_preserved"] = True
                    report["modal_refused"] = True
                    report["cancel_digit_sent"] = found["cancel_digit"]
                    assert os.write(view.master, found["cancel_digit"].encode()) == 1
                    continue
                if report.get("modal_refused"):
                    if found:
                        digit = re.escape(report["cancel_digit_sent"])
                        if not report.get("fixture_cancel_enter") and re.search(
                            r"(?m)^\s*[>❯›]\s*" + digit + r"\.\s+No, cancel\s*$", frame
                        ):
                            report["fixture_cancel_enter"] = True
                            assert view.renderer.capture() == frame
                            assert os.write(view.master, b"\r") == 1
                        continue
                    observed = capture(current, transport, "post-cancel", (token, KEY))
                    if observed is None:
                        continue
                    geometry = tuple(
                        observed[0][key]
                        for key in ("width", "height", "x", "y", "cursor_visible", "alternate")
                    )
                    plain = OUTPUT.joinpath("post-cancel-pane.txt").read_text()
                    styled = OUTPUT.joinpath("post-cancel-pane-sgr.txt").read_text()
                    if not terminal.matches(plain, styled, geometry):
                        continue
                    report["dialog_disappeared_after_cancel"] = True
                    report["post_cancel_probe"] = asdict(
                        adapter.probe(ProbeRequest(current, 1, registration_path=target.path))
                    )
                    report["stage"] = "normal_fixture_quit"
                    report["exit_eof"] = True
                    exiting = True
                    assert os.write(view.master, b"\x04") == 1
            report["attached_exit_before_cleanup"] = view.status
            assert (
                view.status == 0
                and report.get("positive_turn_completed")
                and report.get("modal_refused")
                and report.get("dialog_disappeared_after_cancel")
            )
        except Exception as error:
            report.update(failure_details(error, environment))
        finally:
            report["last_frame"] = diagnostic(latest) if "latest" in locals() else []
            if view:
                report["forced"] = view.close()
                report["attached_client_exit"] = view.status
                report["original_native_alive_after"] = process_alive(
                    ProcessIdentity(view.pid, view.birth)
                )
            report["native_exit_code_observed"] = False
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
        if report.get("positive_turn_completed")
        and report.get("draft_retained")
        and report.get("modal_refused")
        and report.get("dialog_disappeared_after_cancel")
        and report.get("attached_client_exit") == 0
        and report.get("original_native_alive_after") is False
        and report.get("forced") is False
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
    report = {
        "acceptance": False,
        "exit": 1,
        "kind": "actual_positive_shared_fallback_and_draft_modal_refusal",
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
        report["controller_exit"] = result.returncode
        report["controller_stderr"] = [
            redact(line) for line in result.stderr.decode(errors="replace").splitlines()[-24:]
        ]
        observation = json.loads((OUTPUT / "terms.json").read_text())
        raw = trace.read_bytes()
        complete = semantic.complete_trace(raw, result.returncode, isinstance(observation, dict))
        passed = (
            result.returncode == 0
            and observation.get("positive_turn_completed") is True
            and observation.get("forced") is False
        )
        report.update(
            controller_exit=result.returncode,
            trace_bytes=len(raw),
            trace_complete=complete,
            audit_status="passed" if complete else "incomplete",
            positive_turn_completed=passed,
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
        import fallback_fixture

        sys.modules["ready_fixture"] = fallback_fixture
        raise SystemExit(controller())
    raise SystemExit("explicit private capsule mode required")
