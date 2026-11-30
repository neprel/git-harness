"""Local session-only configured API from regular or nested Native launch directory."""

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
from busy_probe import DRAFT
from draft_oracle import inspect_composer  # noqa: E402
from right_probe import (  # noqa: E402
    CLIENT,
    OUTPUT,
    ROOT,
    TERMS_HEADER,
    composer_candidate,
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

LAYOUTS = {
    "regular": (),
    "nested1": ("agents", "developer", "1"),
    "nested2": ("agents", "developer", "2"),
}
LAYOUT = (
    sys.argv[2]
    if len(sys.argv) == 3 and sys.argv[1] in {"--capsule", "--controller"}
    else "regular"
)
if LAYOUT not in LAYOUTS:
    raise ValueError("explicit known private layout required")
WORK = ROOT.joinpath("work", *LAYOUTS[LAYOUT])


def fixture_seed():
    from configured_draft_fixture import SEED

    return SEED


def expected_turns():
    from configured_draft_fixture import REPLY, SECOND, SECOND_REPLY, SEED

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
    from configured_draft_fixture import REPLY, SECOND, SECOND_REPLY
    from configured_initialize import failure_details
    from installed_message import argv as message_argv
    from ready_fixture import KEY, SELECTOR, fixture

    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.base import ConfigureRequest, ProbeRequest
    from git_harness.invocation import installed_invocation
    from git_harness.session import Target, native_session, read_registration
    from tests.native.claude.channel_controller import View

    resource.setrlimit(resource.RLIMIT_FSIZE, (2 * 1024 * 1024, 2 * 1024 * 1024))
    assert not ROOT.exists()
    ROOT.mkdir(mode=0o700)
    for name in ("home", "work", "cache", "config", "data", "state", "runtime", "temp"):
        (ROOT / name).mkdir(mode=0o700)
    WORK.mkdir(parents=True, exist_ok=True)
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
        native_before = config.read_bytes()
        adapter = HARNESSES["antigravity"]
        adapter.configure(
            ConfigureRequest(ROOT / "work", ROOT / "work", environment, installed_invocation())
        )
        assert config.read_bytes() == native_before
        local = ROOT / "work/.agents/git-harness-antigravity-settings.json"
        assert local.is_file()
        report["local_configuration"] = {
            "layout": LAYOUT,
            "path": str(local),
            "home_preserved_after_configure": True,
        }
        target = Target(WORK / ".sessions/chosen.json", WORK)
        hooks = WORK / ".agents/hooks.json"
        hooks.parent.mkdir(exist_ok=True)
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
        hook_before = hooks.read_bytes()
        try:
            report["stage"] = "spawn"
            view = View(
                [str(CLIENT), "--model", SELECTOR, "--settings", str(local)],
                environment,
                WORK,
            )
            report["owner"] = {"pid": view.pid, "birth": view.birth, "launch_directory": str(WORK)}
            (ROOT / "owner.json").write_text(json.dumps(report["owner"]))
            until = time.monotonic() + 45
            seen, latest = set(), ""
            submission = {}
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
                            cursor = read_cursor(view.renderer, report)
                            if view.renderer.capture() != frame:
                                continue
                            expected = DRAFT if report.get("draft_pasted") else ""
                            facts = inspect_composer(frame, cursor, view.output, expected)
                            report["draft_oracle_before"] = facts
                            if not report.get("draft_pasted"):
                                if facts["verified"]:
                                    value = b"\x1b[200~" + DRAFT.encode() + b"\x1b[201~"
                                    assert os.write(view.master, value) == len(value)
                                    report["draft_pasted"] = True
                                continue
                            if not facts["verified"]:
                                continue
                            report["draft_readback_before_send"] = True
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
                            # First controlled turn completed; draft is still unsubmitted.
                            assert provider.main == 1
                            report["first_turn_completed_before_draft_send"] = True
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
                            report["current_core_idle_with_draft"] = True
                            try:
                                caller = dict(environment, HOME=str(ROOT / "caller-home"))
                                (ROOT / "caller-home").mkdir()
                                outcome = subprocess.run(
                                    message_argv(sys.executable, target, SECOND),
                                    cwd=WORK,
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
                                report["native_admission_with_draft"] = (
                                    send_state["result"]["status"] == "accepted"
                                )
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
                                cursor = read_cursor(view.renderer, report)
                                facts = inspect_composer(frame, cursor, view.output, DRAFT)
                                report["draft_oracle_after"] = facts
                                if not facts["verified"]:
                                    continue
                                report["draft_retained_after_turns"] = True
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
                                break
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
                    action = submit_step(view, frame, cursor, provider, submission, os.write)
                    if action:
                        report["actions"].append(action)
                if provider.refused.is_set():
                    raise RuntimeError("strict provider refused unexpected request")
            report["last_frame"] = diagnostic(latest)
            report["exit_before_fixture_cleanup"] = view.status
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
    from local_settings_home import compare_home

    report["local_configuration"]["home_semantics"] = compare_home(
        native_before, config.read_bytes(), local
    )
    report["local_configuration"]["native_hooks_unchanged"] = hooks.read_bytes() == hook_before
    report["local_configuration"]["home_preserved_after_native"] = (
        config.read_bytes() == native_before
    )
    report["local_configuration"]["native_home_settings_sha256"] = hashlib.sha256(
        config.read_bytes()
    ).hexdigest()
    report["local_configuration"]["baseline_home_settings_sha256"] = hashlib.sha256(
        native_before
    ).hexdigest()
    report["local_configuration"]["native_launch_directory"] = str(WORK)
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
        if report.get("completed_send_turn")
        and not report.get("error_type")
        and not provider.rejected
        else 1
    )


def frozen_manifest(workspace):
    manifest = json.loads(
        Path(__file__).with_name("local-settings-preservation-manifest.json").read_text()
    )
    for name, digest in manifest["inputs"].items():
        assert hashlib.sha256((workspace / name).read_bytes()).hexdigest() == digest, name
    return manifest


def preserved_completion(observation):
    config = observation.get("local_configuration", {})
    return (
        observation.get("native_send", {}).get("result", {}).get("status") == "accepted"
        and observation.get("completed_send_turn") is True
        and observation.get("draft_readback_before_send") is True
        and observation.get("draft_retained_after_turns") is True
        and observation.get("native_prefix_same") is True
        and observation.get("saw_api_reply") is True
        and observation.get("history", {}).get("codec", {}).get("events") == expected_turns()
        and len(observation.get("verified_ids", [])) == 1
        and config.get("home_preserved_after_configure") is True
        and config.get("home_semantics", {}).get("original_user_configuration_preserved") is True
        and config.get("native_hooks_unchanged") is True
        and observation.get("saw_user_status") is True
    )


def capsule():
    guard()
    assert not OUTPUT.exists()
    OUTPUT.mkdir(mode=0o700)
    resource.setrlimit(resource.RLIMIT_FSIZE, (16 * 1024 * 1024,) * 2)
    sys.path.insert(0, "/workspace/works")
    from tests.support.native_isolation import enable_loopback, run_audited_client

    manifest = frozen_manifest(Path("/workspace"))
    assert LAYOUT in manifest["cases"]
    enable_loopback()
    report = {
        "acceptance": False,
        "observation": "one_native_existing_tui_send",
        "audit_status": "failed_or_unknown",
        "exit": 1,
    }
    trace = OUTPUT / "network.trace"
    try:
        result = run_audited_client(
            [sys.executable, "-I", "-B", str(Path(__file__)), "--controller", LAYOUT],
            environment={"HOME": "/tmp", "PATH": "/workspace/works/.venv/bin:/usr/bin:/bin"},
            cwd=Path("/tmp"),
            trace=trace,
            strace="/usr/bin/strace",
            timeout=60,
        )
        observation = json.loads((OUTPUT / "terms.json").read_text())
        raw = trace.read_bytes()
        complete = semantic.complete_trace(raw, result.returncode, isinstance(observation, dict))
        delivered = preserved_completion(observation)
        report.update(
            controller_exit=result.returncode,
            trace_bytes=len(raw),
            trace_complete=complete,
            audit_status="passed" if complete else "incomplete",
            native_send_attempted=bool(observation.get("native_send", {}).get("attempted")),
            completed_send_turn=delivered,
            draft_preserved=delivered,
            native_turns_verified=observation.get("history", {}).get("codec", {}).get("events")
            == expected_turns(),
            exit=result.returncode if complete and delivered else 1,
        )
    except Exception as error:
        report["error_type"] = type(error).__name__
    OUTPUT.joinpath("capsule.json").write_text(json.dumps(report, indent=2))
    return report["exit"]


if __name__ == "__main__":
    if sys.argv[1:2] == ["--capsule"] and len(sys.argv) == 3:
        raise SystemExit(capsule())
    if sys.argv[1:2] == ["--controller"] and len(sys.argv) == 3:
        semantic.install()
        import configured_draft_fixture

        sys.modules["ready_fixture"] = configured_draft_fixture
        raise SystemExit(controller())
    raise SystemExit("explicit private capsule mode required")
