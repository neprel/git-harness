"""One actual configured ordinary-terminal Native --from composition."""

import hashlib
import json
import resource
import secrets
import shlex
import sys
import time
from pathlib import Path

sys.path[:0] = [str(Path(__file__).parent), "/workspace/works"]
import semantic_probe as semantic  # noqa: E402
from foreground_oracle import composer_candidate  # noqa: E402
from right_probe import CLIENT, OUTPUT, ROOT, guard, redact, settings  # noqa: E402


def controller():
    guard()
    sys.path[:0] = [str(Path(__file__).parent), "/workspace/works"]
    import subprocess

    from configured_initialize import failure_details
    from from_fixture import KEY, REPLY, SECOND, SECOND_REPLY, SELECTOR, SENDER, fixture
    from installed_message import argv as message_argv
    from tools_probe import pump
    from worker_exit_probe import bind_direct_native

    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.base import ConfigureRequest, ProbeRequest
    from git_harness.invocation import installed_invocation
    from git_harness.session import Target, native_session, read_registration, registered_owner
    from tests.native.claude.channel_controller import View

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
    view = None
    report = {
        "stage": "setup",
        "acceptance": False,
        "normal_server_token_configured": True,
        "client_token_same_source": True,
        "actions": [],
        "frames": [],
        "terminal_protocol_replies": [],
    }
    phase = {}
    pumped = False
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
                    "--settings",
                    str(ROOT / "work/.agents/git-harness-antigravity-settings.json"),
                ],
                environment,
                ROOT / "work",
            )
            report["owner"] = {"pid": view.pid, "birth": view.birth}
            bind_direct_native(view, CLIENT, ROOT / "work", 1)
            report["direct_native_executable_cwd_verified"] = True
            (ROOT / "owner.json").write_text(json.dumps(report["owner"]))
            report["phase"] = phase

            def finished(frame):
                report["stage"] = "registered_turn_observation"
                if not target.path.exists():
                    return False
                data = read_registration(target)
                owner, alive = registered_owner(target, data)
                if owner is None or alive is not True:
                    return False
                assert owner.process.pid == view.pid and owner.process.created_at == view.birth
                current = native_session(target, data, owner)
                state = adapter.probe(ProbeRequest(current, 1, registration_path=target.path))
                if state.available is not True or state.status.value != "idle":
                    return False
                stops = [json.loads(path.read_text()) for path in OUTPUT.glob("hook-Stop-*.json")]
                completed = [
                    x
                    for x in stops
                    if x.get("origin_verified")
                    and x.get("fully_idle") is True
                    and x.get("continuation_active") is False
                    and x.get("ppid") == view.pid
                    and x.get("conversation_id") == current.session_id
                ]
                if not report.get("native_send"):
                    if provider.main != 1 or REPLY not in frame or not completed:
                        return False
                    assert str(target.path) == SENDER
                    report["initial_turn_completed"] = True
                    report["original_native_id"] = current.session_id
                    report["initial_stop_count"] = len(completed)
                    caller = dict(environment, HOME=str(ROOT / "caller-home"))
                    (ROOT / "caller-home").mkdir()
                    report["stage"] = "installed_public_from_send"
                    report["native_send"] = {
                        "attempts": 1,
                        "from_argument": ".",
                        "sender_is_actual_recipient_registration": True,
                    }
                    provider.send_ready.set()
                    outcome = subprocess.run(
                        message_argv(sys.executable, target, SECOND) + ["--from", "."],
                        cwd=ROOT / "work",
                        env=caller,
                        capture_output=True,
                        text=True,
                        timeout=3,
                    )
                    report["native_send"].update(
                        exit=outcome.returncode,
                        stdout=redact(outcome.stdout),
                        stderr=redact(outcome.stderr),
                    )
                    assert outcome.returncode == 0 and "native accepted:" in outcome.stdout, (
                        "native sender admission unverified"
                    )
                    return False
                assert current.session_id == report["original_native_id"], (
                    "recipient conversation changed"
                )
                if (
                    provider.main == 2
                    and SECOND_REPLY in frame
                    and len(completed) > report["initial_stop_count"]
                ):
                    assert (
                        provider.requests[-1]["structure"]["exact_sender_envelope_occurrences"] == 1
                    )
                    report["same_original_native_id"] = True
                    report["sender_envelope_seen_once_in_actual_main"] = True
                    report["completed_from_turn"] = True
                    return True
                return False

            pumped = True
            pump(view, phase, time.monotonic() + 45, provider, finished, submission={})
        except Exception as error:
            report.update(failure_details(error, environment))
        finally:
            if view is not None and not pumped:
                report["forced"] = view.close()
                report["exit"] = view.status
            elif pumped:
                report["forced"] = phase.get("forced")
                report["exit"] = phase.get("exit")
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
        if report.get("completed_from_turn")
        and report.get("exit") == 0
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
    report = {"acceptance": False, "exit": 1, "kind": "actual_native_public_from_composition"}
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
            and observation.get("completed_from_turn") is True
            and observation.get("forced") is False
        )
        report.update(
            controller_exit=result.returncode,
            trace_bytes=len(raw),
            trace_complete=complete,
            audit_status="passed" if complete else "incomplete",
            from_composition_verified=passed,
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
        semantic.prior.case.composer_candidate = composer_candidate
        import from_fixture

        sys.modules["ready_fixture"] = from_fixture
        raise SystemExit(controller())
    raise SystemExit("explicit private capsule mode required")
