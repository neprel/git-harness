"""Actual Core writer/recovery/reuse plus changed receiving model and exported suffix."""

import hashlib
import json
import os
import re
import resource
import secrets
import shlex
import subprocess
import sys
import time
from pathlib import Path

import psutil

sys.path.insert(0, str(Path(__file__).parent))
import semantic_probe as semantic  # noqa: E402
from right_probe import (  # noqa: E402
    CLIENT,
    OUTPUT,
    ROOT,
    TERMS_HEADER,
    consent,
    controls,
    diagnostic,
    guard,
    public_style,
    redact,
    settings,
)


def fixture_seed():
    from resume_fixture import SEED

    return SEED


def expected_turns():
    from resume_fixture import REPLY, SECOND, SECOND_REPLY, SEED

    return [
        {"role": "user", "text": SEED},
        {"role": "assistant", "text": REPLY},
        {"role": "user", "text": SECOND},
        {"role": "assistant", "text": SECOND_REPLY},
    ]


def controller():
    guard()
    sys.path[:0] = [str(Path(__file__).parent), "/workspace/works"]
    from busy_only_history import snapshot
    from configured_initialize import executor_model, failure_details, initialize
    from core_candidate import checkpoint, install
    from installed_message import argv as message_argv
    from ready_fixture import KEY, SELECTOR, fixture
    from reference_create import retain
    from resume_fixture import SECOND, SECOND_REPLY
    from resume_selection import observe

    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.antigravity import runtime
    from git_harness.harnesses.antigravity.runtime import context
    from git_harness.harnesses.base import ConfigureRequest, ProbeRequest, ReadHistoryRequest
    from git_harness.invocation import installed_invocation
    from git_harness.processes import ProcessIdentity
    from git_harness.session import Target, native_session, read_registration, registered_owner
    from tests.native.claude.channel_controller import View

    resource.setrlimit(resource.RLIMIT_FSIZE, (2 * 1024 * 1024, 2 * 1024 * 1024))
    assert not ROOT.exists()
    ROOT.mkdir(mode=0o700)
    for name in ("home", "work", "cache", "config", "data", "state", "runtime", "temp"):
        (ROOT / name).mkdir(mode=0o700)
    environment = dict(
        HOME=str(ROOT / "home"),
        PATH="/opt/task026:/workspace/works/.venv/bin:/usr/bin:/bin",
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
        configured = adapter.configure(
            ConfigureRequest(ROOT / "work", ROOT / "work", environment, installed_invocation())
        )
        report["configuration"] = {
            "changes": [
                {"action": change.action, "path": str(change.path)} for change in configured.changes
            ],
            "native_hooks_unchanged": True,
        }
        target = Target(ROOT / "work/.sessions/chosen.json", ROOT / "work")
        hooks = ROOT / "work/.agents/hooks.json"
        hooks.parent.mkdir()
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
            deadline = time.monotonic() + 45
            stopped, initialization = initialize(environment, target, SELECTOR, deadline, provider)
            report["initialization"] = initialization
            report["initial_selection_files"] = retain(
                ROOT / "home/.gemini/antigravity-cli",
                "00000000-0000-4000-8000-000000000000",
                token,
                prefix="initialized",
            )

            def guard_inactive():
                runtime.require_inactive_profile(target, ROOT / "home", (stopped,))

            report["candidate"] = install(
                ROOT,
                OUTPUT,
                guard_inactive,
                max(0.001, deadline - time.monotonic()),
                target,
                environment,
            )
            report["candidate_before_native"] = snapshot(
                ROOT
                / "home/.gemini/antigravity-cli/conversations"
                / (report["candidate"]["native_id"] + ".db")
            )
            report["stage"] = "resume_spawn"
            view = View(
                [
                    str(CLIENT),
                    "--model",
                    initialization["next_model"]["id"],
                    "--conversation",
                    report["candidate"]["native_id"],
                ],
                environment,
                ROOT / "work",
            )
            report["owner"] = {"pid": view.pid, "birth": view.birth}
            (ROOT / "owner.json").write_text(json.dumps(report["owner"]))
            until = deadline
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
                    action = None if send_state else consent(frame, report["actions"])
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
                    report["user_status_preserved"] = (
                        report.get("user_status_preserved", False) or "TASK026_USER_STATUS" in frame
                    )
                    report["saw_api_user"] = report.get("saw_api_user", False) or SECOND in frame
                    report["saw_api_reply"] = (
                        report.get("saw_api_reply", False) or SECOND_REPLY in frame
                    )
                    if not send_state:
                        # Bounded useful callback facts even when no conversation is
                        # admitted. Empty view facts never grant Core/API authority.
                        locator = runtime._view_path(target, ProcessIdentity(view.pid, view.birth))
                        if locator.exists():
                            observation = runtime._json(locator)
                            fact = {
                                key: observation.get(key)
                                for key in (
                                    "native_id",
                                    "process",
                                    "cwd",
                                    "home",
                                    "target",
                                    "generation",
                                    "callback",
                                    "state",
                                    "model_id",
                                )
                            }
                            facts = report.setdefault("product_status_observations", [])
                            if (not facts or facts[-1] != fact) and len(facts) < 16:
                                facts.append(fact)
                        current = None
                        if target.path.exists():
                            data = read_registration(target)
                            captured_owner, alive = registered_owner(target, data)
                            current = native_session(target, data, captured_owner)
                            probe = adapter.probe(
                                ProbeRequest(current, 2.0, registration_path=target.path)
                            )
                            valid = (
                                alive is True
                                and captured_owner is not None
                                and captured_owner.process.pid == view.pid
                                and captured_owner.process.created_at == view.birth
                                and current.session_id == report["candidate"]["native_id"]
                                and probe.available is True
                                and probe.status.value == "idle"
                            )
                        else:
                            valid = False
                        if valid:
                            sid = current.session_id
                            report["resume_statusline"] = {
                                "origin_verified": True,
                                "conversation_id": sid,
                                "native_pid": captured_owner.process.pid,
                                "native_birth": captured_owner.process.created_at,
                                "generation": context(current)["generation"],
                                "target": str(target.path),
                                "activity": probe.status.value,
                                "core_registration": True,
                            }
                            try:
                                report["history_before_send"] = snapshot(
                                    ROOT
                                    / "home/.gemini/antigravity-cli/conversations"
                                    / (sid + ".db"),
                                    prefix=report["candidate"]["cursor"],
                                )
                            except Exception as error:
                                report["history_before_send"] = {
                                    "snapshot_error_type": type(error).__name__
                                }
                            selected = runtime.selected_model(current, 2)
                            assert selected in {
                                initialization["next_model"]["id"],
                                initialization["next_model_label"],
                            }
                            assert selected != initialization["initial_model"]["id"]
                            report["receiving_status_model"] = selected
                            report["receiving_selected_model"] = initialization["next_model"]["id"]
                            send_state["attempted"] = True
                            send_state["native_id"] = sid
                            report["native_send"] = send_state
                            provider.main_ready.set()
                            # Actual installed common message command, with a
                            # different caller HOME. Native origin stays captured.
                            caller_home = ROOT / "caller-home"
                            caller_home.mkdir()
                            caller_env = {
                                "HOME": str(caller_home),
                                "PATH": "/workspace/works/.venv/bin:/usr/bin:/bin",
                            }
                            outcome = subprocess.run(
                                message_argv(sys.executable, target, SECOND),
                                cwd=ROOT / "work",
                                env=caller_env,
                                stdin=subprocess.DEVNULL,
                                capture_output=True,
                                text=True,
                                timeout=6,
                            )
                            accepted = (
                                outcome.returncode == 0
                                and outcome.stdout.startswith(
                                    str(target.path) + ": native accepted:"
                                )
                                and not outcome.stderr
                            )
                            send_state["result"] = {
                                "status": "accepted" if accepted else "unconfirmed",
                                "exit": outcome.returncode,
                                "transport": "native" if accepted else None,
                                "installed_common_message": True,
                                "different_caller_home": True,
                                "stdout": redact(outcome.stdout[:2048]),
                                "stderr": redact(outcome.stderr[:2048]),
                            }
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
                                    and row.get("ppid") == view.pid
                                    and row.get("fully_idle") is True
                                    and row.get("continuation_active") is False
                                    and row.get("conversation_id") == send_state["native_id"]
                                ]
                            )
                            >= 1
                        ):
                            current = snapshot(
                                ROOT
                                / "home/.gemini/antigravity-cli/conversations"
                                / (send_state["native_id"] + ".db"),
                                prefix=report["candidate"]["cursor"],
                            )
                            if current.get("codec", {}).get("events") == expected_turns():
                                readback = adapter.read_history(
                                    ReadHistoryRequest(
                                        native_session(target, read_registration(target)), 2.0
                                    )
                                )
                                report["core_readback"] = {
                                    "events": [
                                        {"role": event.role.value, "text": event.content.text}
                                        for event in readback.events
                                    ],
                                    "losses": [
                                        {"reason": loss.reason, "count": loss.count}
                                        for loss in readback.losses
                                    ],
                                }
                                assert report["core_readback"]["events"] == expected_turns()
                                model_used = executor_model(
                                    ROOT
                                    / "home/.gemini/antigravity-cli/conversations"
                                    / (sid + ".db")
                                )
                                report["receiving_executor_model"] = model_used
                                assert model_used == initialization["next_model"]
                                report["core_checkpoint"] = checkpoint(
                                    ROOT,
                                    OUTPUT,
                                    target,
                                    environment,
                                    max(0.001, deadline - time.monotonic()),
                                )
                                report["completed_send_turn"] = True
                                complete_before = []
                                for row in report["candidate_before_native"].get("native_rows", []):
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
                if report.get("candidate"):
                    try:
                        report["final_native_files"] = retain(
                            ROOT / "home/.gemini/antigravity-cli",
                            report["candidate"]["native_id"],
                            token,
                            prefix="admission-final",
                        )
                    except Exception as error:
                        report["final_retention_error_type"] = type(error).__name__
            report["provider"] = {
                "discovery": provider.discovery,
                "main": provider.main,
                "requests": provider.requests,
                "rejected": provider.rejected,
                "fixed_auxiliary": provider.fixed_auxiliary,
            }
    # Only checked known synthetic Native conversation/index files are retained;
    # no terminal/log/config/account/token/profile dump.
    log = ROOT / "home/.gemini/antigravity-cli/cli.log"
    if log.exists():
        text = log.read_bytes()[-65536:].decode(errors="replace")
        report["log_diagnostics"] = [
            redact(line)
            for line in text.splitlines()
            if re.search(
                "updat|provider|model|hook|agentapi|listen|error|failed|onboard|resume|conversation|summary|cache",
                line,
                re.I,
            )
        ][-16:]
    ids = set()
    for path in OUTPUT.glob("hook-*.json"):
        value = json.loads(path.read_text())
        if value.get("origin_verified"):
            ids.add(value["conversation_id"])
    report["verified_ids"] = sorted(ids)
    # Read only our known synthetic candidate regardless of native ID admission.
    # These facts do not grant registration, active-ID or delivery authority.
    if report.get("candidate"):
        path = (
            ROOT
            / "home/.gemini/antigravity-cli/conversations"
            / (report["candidate"]["native_id"] + ".db")
        )
        if path.exists():
            try:
                report["history"] = snapshot(path)
            except Exception as error:
                report["history_error_type"] = type(error).__name__
    try:
        report["native_selection_state"] = observe(ROOT)
    except Exception as error:
        report["selection_state_error_type"] = type(error).__name__
    OUTPUT.joinpath("terms.json").write_text(json.dumps(report, indent=2))
    return (
        0
        if report.get("completed_send_turn")
        and not report.get("error_type")
        and not report.get("final_retention_error_type")
        and not provider.rejected
        else 1
    )


def capsule():
    guard()
    assert not OUTPUT.exists()
    OUTPUT.mkdir(mode=0o700)
    resource.setrlimit(resource.RLIMIT_FSIZE, (16 * 1024 * 1024,) * 2)
    sys.path.insert(0, "/workspace/works")
    from tests.support.native_isolation import enable_loopback, run_audited_client

    manifest = json.loads(Path(__file__).with_name("writer-case-manifest.json").read_text())
    for name, digest in manifest["inputs"].items():
        assert hashlib.sha256((Path("/workspace") / name).read_bytes()).hexdigest() == digest, name
    enable_loopback()
    report = {
        "acceptance": False,
        "observation": "one_no_model_initialized_profile_import_and_core_continuation",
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
        api_ok = observation.get("native_send", {}).get("result", {}).get("status") == "accepted"
        delivered = (
            api_ok
            and not observation.get("final_retention_error_type")
            and observation.get("completed_send_turn") is True
            and observation.get("resume_statusline", {}).get("origin_verified") is True
            and observation.get("native_prefix_same") is True
            and observation.get("saw_api_reply") is True
            and observation.get("user_status_preserved") is True
            and observation.get("core_readback", {}).get("events") == expected_turns()
            and observation.get("history", {}).get("codec", {}).get("events") == expected_turns()
            and observation.get("provider", {}).get("main") == 1
            and observation.get("receiving_selected_model")
            == observation["initialization"]["next_model"]["id"]
            and len(observation.get("verified_ids", [])) == 1
        )
        report.update(
            controller_exit=result.returncode,
            trace_bytes=len(raw),
            trace_complete=complete,
            audit_status="passed" if complete else "incomplete",
            native_send_attempted=bool(observation.get("native_send", {}).get("attempted")),
            completed_send_turn=delivered,
            native_resume_context_verified=delivered,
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
        import resume_fixture

        sys.modules["ready_fixture"] = resume_fixture
        raise SystemExit(controller())
    raise SystemExit("explicit private capsule mode required")
