"""One imported linked-tool Native continuation and zero-model saved-origin resume."""

import hashlib
import json
import os
import resource
import secrets
import shlex
import subprocess
import sys
import time
from dataclasses import asdict
from pathlib import Path

sys.path[:0] = [str(Path(__file__).parent), "/workspace/works"]
import semantic_probe as semantic  # noqa: E402
from configured_initialize import failure_details  # noqa: E402
from foreground_oracle import composer_candidate, inspect_composer  # noqa: E402
from foreground_view import ForegroundView  # noqa: E402
from initialized_candidate import exclusive  # noqa: E402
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
    read_cursor,
    settings,
)
from tools_core_candidate import checkpoint, install  # noqa: E402
from tools_fixture import KEY, SECOND, SECOND_REPLY, fixture  # noqa: E402
from tools_history import snapshot  # noqa: E402
from worker_exit_probe import bind_direct_native, canonical_events  # noqa: E402

from git_harness.harnesses import HARNESSES  # noqa: E402
from git_harness.harnesses.antigravity import runtime  # noqa: E402
from git_harness.harnesses.base import ProbeRequest  # noqa: E402
from git_harness.processes import ProcessIdentity  # noqa: E402
from git_harness.session import (  # noqa: E402
    Target,
    native_session,
    process_alive,
    read_registration,
    registered_owner,
)


def projection(events):
    return [{key: event[key] for key in ("kind", "role", "content")} for event in events]


def pump(view, phase, deadline, provider, callback, *, submission=None):
    """Normal consent, stable own terminal observations, then bounded normal EOF."""
    replies = {
        b"\x1b[?2026$p": b"\x1b[?2026;0$y",
        b"\x1b[?2027$p": b"\x1b[?2027;0$y",
        b"\x1b[?u": b"\x1b[?0u",
    }
    phase.update(actions=[], frames=[], protocol_replies=[])
    latest, answered, exiting = "", set(), False
    try:
        while time.monotonic() < deadline and view.status is None:
            view.pump()
            if view.status is not None:
                break
            if provider.refused.is_set():
                raise RuntimeError("strict tool provider refused request")
            for query, reply in replies.items():
                if query in view.output and query not in answered:
                    assert os.write(view.master, reply) == len(reply)
                    answered.add(query)
                    phase["protocol_replies"].append(query.hex())
            frame = view.screen()
            if view.status is not None:
                break
            if not frame:
                continue
            latest = frame
            signature = hashlib.sha256(frame.encode()).hexdigest()
            if signature not in {x["sha256"] for x in phase["frames"]} and len(phase["frames"]) < 8:
                phase["frames"].append({"sha256": signature, "lines": diagnostic(frame)})
            alive = process_alive(ProcessIdentity(view.pid, view.birth))
            if alive is not True:
                if exiting and alive is False:
                    continue  # Public helper may still be finishing its original child.
                raise RuntimeError("original Native process changed before normal EOF")
            if TERMS_HEADER in frame:
                phase["terms_controls"] = controls(frame)
                phase["terms_style"] = public_style(view.renderer, frame)
            if view.renderer.capture() != frame:
                continue
            if exiting and "press ctrl+d again to exit" in frame:
                if not phase.get("exit_confirm"):
                    assert os.write(view.master, b"\x04") == 1
                    phase["exit_confirm"] = True
                continue
            action = None if exiting else consent(frame, phase["actions"])
            if action:
                phase["actions"].append(action)
                if action in ("terms_focus", "terms_right"):
                    key = b"\x1b[B" if action == "terms_focus" else b"\x1b[C"
                    assert os.write(view.master, key) == len(key)
                else:
                    view.write(b"\r")
                continue
            if not composer_candidate(frame):
                continue
            cursor = read_cursor(view.renderer, phase)
            if view.renderer.capture() != frame:
                continue
            empty = inspect_composer(frame, cursor, view.output, "")
            phase["last_composer"] = empty
            if submission is not None and not exiting and not submission.get("submitted"):
                action = semantic.submit_step(view, frame, cursor, provider, submission, os.write)
                if action:
                    phase["actions"].append(action)
                    continue
            if not exiting and empty["verified"] and callback(frame):
                exiting = True
                phase["exit_eof"] = True
                assert os.write(view.master, b"\x04") == 1
        phase["exit_before_cleanup"] = view.status
        assert view.status == 0, "normal Native exit not observed before deadline"
    finally:
        phase["last_frame"] = diagnostic(latest)
        phase["forced"] = view.close()
        phase["exit"] = view.status


def current_native(target, view, sid):
    if not target.path.exists():
        return None
    data = read_registration(target)
    owner, alive = registered_owner(target, data)
    current = native_session(target, data, owner)
    if not (
        alive is True
        and owner is not None
        and owner.process == ProcessIdentity(view.pid, view.birth)
        and current.session_id == sid
    ):
        return None
    state = HARNESSES["antigravity"].probe(ProbeRequest(current, 1, registration_path=target.path))
    return current if state.available is True and state.status.value == "idle" else None


def controller():
    guard()
    from installed_message import argv as message_argv

    from tests.native.claude.channel_controller import View

    resource.setrlimit(resource.RLIMIT_FSIZE, (2 * 1024 * 1024,) * 2)
    assert not ROOT.exists()
    ROOT.mkdir(mode=0o700)
    for name in ("home", "work", "temp", "caller-home", "caller-work"):
        (ROOT / name).mkdir(mode=0o700)
    work = ROOT / "work/agents/developer/1"
    work.mkdir(parents=True)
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
    environment.update(ANTIGRAVITY_SERVER_CSRF_TOKEN=token, ANTIGRAVITY_CSRF_TOKEN=token)
    target = Target(work / ".sessions/chosen.json", work)
    report = {"acceptance": False, "stage": "setup", "normal_same_source_token": True}
    with fixture() as provider:
        provider.redaction_environment = {"ANTIGRAVITY_CSRF_TOKEN": token, "GEMINI_API_KEY": KEY}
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
        before_config = config.read_bytes()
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
        local = ROOT / "work/.agents/git-harness-antigravity-settings.json"
        assert configured.returncode == 0 and config.read_bytes() == before_config
        assert local.is_file()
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
        deadline = time.monotonic() + 45
        try:
            report["stage"] = "zero_model_initialization"
            phase = report["initialization"] = {}
            view = View([str(CLIENT), "--settings", str(local)], environment, work)
            try:
                phase["owner"] = bind_direct_native(view, CLIENT, work, 3)
            except BaseException:
                phase["forced"] = view.close()
                raise
            (ROOT / "owner.json").write_text(
                json.dumps({"pid": view.pid, "birth": view.birth, "launch_directory": str(work)})
            )
            stopped = ProcessIdentity(view.pid, view.birth)

            def initialized(frame):
                assert provider.main == 0
                locator = runtime._view_path(target, stopped)
                if not locator.exists():
                    return False
                value = runtime._json(locator)
                checks = {
                    "empty_id": value["native_id"] == "",
                    "idle": value["state"] == "idle",
                    "original_process": value["process"] == asdict(stopped),
                    "original_home": value["home"] == environment["HOME"],
                    "original_target": value["target"] == str(target.path),
                    "user_status": "TASK026_USER_STATUS" in frame,
                }
                phase["initialization_checks"] = checks
                phase["selection_file_presence"] = {
                    name: (ROOT / "home/.gemini/antigravity-cli" / name).is_file()
                    for name in ("conversation_summaries.db", "jetbox_summaries_proto.pb")
                }
                phase["empty_current_view_verified"] = all(checks.values())
                return phase["empty_current_view_verified"]

            pump(view, phase, deadline, provider, initialized)
            assert phase.get("empty_current_view_verified") and provider.main == 0
            assert process_alive(stopped) is False
            report["stage"] = "core_import"
            report["candidate"] = install(
                ROOT,
                OUTPUT,
                lambda: runtime.require_inactive_profile(target, ROOT / "home", (stopped,)),
                max(0.001, deadline - time.monotonic()),
                target,
                environment,
            )
            sid = report["candidate"]["native_id"]
            path = ROOT / "home/.gemini/antigravity-cli/conversations" / (sid + ".db")
            baseline = snapshot(path)
            report["before_native"] = baseline
            original = canonical_events(target, environment)
            assert len(original) == 4
            assert projection(baseline["codec"]["events"]) == projection(original)
            report["stage"] = "receiving_tool_context"
            phase = report["receiving"] = {}
            view = View(
                [str(CLIENT), "--conversation", sid, "--settings", str(local)], environment, work
            )
            try:
                phase["owner"] = bind_direct_native(view, CLIENT, work, 3)
            except BaseException:
                phase["forced"] = view.close()
                raise
            (ROOT / "owner.json").write_text(
                json.dumps({"pid": view.pid, "birth": view.birth, "launch_directory": str(work)})
            )
            caller = dict(environment, HOME=str(ROOT / "caller-home"))

            def receiving(frame):
                current = current_native(target, view, sid)
                if current is None:
                    return False
                if "send" not in phase:
                    phase["send"] = {"attempted": True}
                    provider.send_ready.set()
                    outcome = subprocess.run(
                        message_argv(sys.executable, target, SECOND),
                        cwd=ROOT / "caller-work",
                        env=caller,
                        capture_output=True,
                        text=True,
                        timeout=6,
                    )
                    accepted = (
                        outcome.returncode == 0
                        and not outcome.stderr
                        and outcome.stdout.startswith(str(target.path) + ": native accepted:")
                    )
                    phase["send"].update(
                        exit=outcome.returncode,
                        accepted=accepted,
                        different_caller_home_and_cwd=True,
                    )
                    assert accepted, "installed API send unconfirmed; no retry"
                    return False
                if SECOND_REPLY not in frame:
                    return False
                stops = [json.loads(p.read_text()) for p in OUTPUT.glob("hook-Stop-*.json")]
                if not any(
                    s.get("origin_verified")
                    and s.get("ppid") == view.pid
                    and s.get("conversation_id") == sid
                    and s.get("fully_idle") is True
                    and s.get("continuation_active") is False
                    for s in stops
                ):
                    return False
                final = snapshot(path, prefix=report["candidate"]["cursor"])
                if len(final.get("codec", {}).get("events", [])) != 6:
                    return False
                phase["history"] = final
                assert projection(final["codec"]["events"][:4]) == projection(original)
                assert [
                    (e["role"], e["content"]["text"]) for e in final["codec"]["events"][4:]
                ] == [("user", SECOND), ("assistant", SECOND_REPLY)]
                rows = baseline["native_rows"]
                assert rows and all(r["status"] in (3, 7) for r in rows)
                assert final["native_rows"][: len(rows)] == rows
                phase["native_prefix_byteexact"] = True
                phase["checkpoint"] = checkpoint(
                    ROOT, OUTPUT, target, environment, max(0.001, deadline - time.monotonic())
                )
                phase["completed_tool_context_turn"] = True
                return True

            pump(view, phase, deadline, provider, receiving)
            assert phase.get("completed_tool_context_turn")
            assert provider.main == 1
            final_canonical = canonical_events(target, environment)
            assert len(final_canonical) == 6 and final_canonical[:4] == original
            report["stage"] = "public_saved_origin_resume"
            phase = report["saved_origin"] = {}
            view = ForegroundView(
                [
                    sys.executable,
                    "-I",
                    "-B",
                    "-m",
                    "git_harness",
                    "run",
                    "--harness",
                    "antigravity",
                    "--target",
                    str(target.path),
                ],
                caller,
                ROOT / "caller-work",
                CLIENT,
                native_cwd=work,
            )
            phase["owner"] = view.facts
            (ROOT / "owner.json").write_text(
                json.dumps({"pid": view.pid, "birth": view.birth, "launch_directory": str(work)})
            )

            def resumed(frame):
                current = current_native(target, view, sid)
                if current is None:
                    return False
                value = runtime.context(current)
                assert value["home"] == environment["HOME"]
                assert current.launch_directory == work
                assert canonical_events(target, environment) == final_canonical
                phase["same_id_home_cwd_and_canonical"] = True
                return True

            pump(view, phase, deadline, provider, resumed)
            assert phase.get("same_id_home_cwd_and_canonical")
            assert canonical_events(target, environment) == final_canonical
            assert provider.main == 1 and not provider.rejected
            report["stage"] = "completed"
        except Exception as error:
            report.update(failure_details(error, environment))
        report["provider"] = {
            "discovery": provider.discovery,
            "main": provider.main,
            "requests": provider.requests,
            "rejected": provider.rejected,
            "fixed_auxiliary": provider.fixed_auxiliary,
        }
    exclusive(OUTPUT / "terms.json", (json.dumps(report, indent=2) + "\n").encode())
    return 0 if completed(report) else 1


def completed(report):
    return (
        report.get("stage") == "completed"
        and not report.get("error_type")
        and all(
            report.get(phase, {}).get("exit_before_cleanup") == 0
            and report[phase].get("forced") is False
            for phase in ("initialization", "receiving", "saved_origin")
        )
        and report.get("receiving", {}).get("completed_tool_context_turn") is True
        and report.get("receiving", {}).get("native_prefix_byteexact") is True
        and report.get("saved_origin", {}).get("same_id_home_cwd_and_canonical") is True
        and report.get("provider", {}).get("main") == 1
        and not report.get("provider", {}).get("rejected")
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
    sys.path.insert(0, "/workspace/works")
    from tests.support.native_isolation import enable_loopback, run_audited_client

    frozen_manifest(Path("/workspace"))
    enable_loopback()
    report = {
        "acceptance": False,
        "observation": "one_imported_tool_context_and_saved_origin_resume",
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
        delivered = completed(observation)
        report.update(
            controller_exit=result.returncode,
            trace_bytes=len(raw),
            trace_complete=complete,
            audit_status="passed" if complete else "incomplete",
            native_send_attempted=bool(
                observation.get("receiving", {}).get("send", {}).get("attempted")
            ),
            completed_send_turn=delivered,
            imported_tools_and_saved_origin_verified=delivered,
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
        raise SystemExit(controller())
    raise SystemExit("explicit private capsule mode required")
