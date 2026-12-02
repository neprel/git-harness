"""Native-only saved conversation: ordinary first turn, normal exit and public resume."""

import hashlib
import json
import resource
import secrets
import shlex
import subprocess
import sys
import time
from pathlib import Path

sys.path[:0] = [str(Path(__file__).parent), "/workspace/works"]
import semantic_probe as semantic  # noqa: E402
from configured_initialize import failure_details  # noqa: E402
from foreground_fixture import KEY, REPLY, SEED, fixture  # noqa: E402
from foreground_oracle import composer_candidate  # noqa: E402
from foreground_view import ForegroundView  # noqa: E402
from initialized_candidate import exclusive  # noqa: E402
from right_probe import CLIENT, OUTPUT, ROOT, guard, settings  # noqa: E402
from tools_probe import current_native, frozen_manifest, pump  # noqa: E402
from worker_exit_probe import canonical_events  # noqa: E402

from git_harness.errors import ExitCode  # noqa: E402
from git_harness.harnesses.antigravity.native import _redact  # noqa: E402
from git_harness.history import HistoryStore  # noqa: E402
from git_harness.session import Target, read_registration  # noqa: E402


def call(args, cwd, environment):
    return subprocess.run(
        [sys.executable, "-I", "-B", "-m", "git_harness", *args],
        cwd=cwd,
        env=environment,
        capture_output=True,
        text=True,
        timeout=5,
    )


def plan_facts(result, environment):
    return {
        "exit": result.returncode,
        "stdout_sha256": hashlib.sha256(result.stdout.encode()).hexdigest(),
        "stdout_bytes": len(result.stdout.encode()),
        "stderr": _redact(result.stderr, environment)[:1024],
    }


def controller():
    guard()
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
    report = {"stage": "setup", "acceptance": False, "native_only_fixture": True}
    with fixture() as provider:
        environment["GOOGLE_GEMINI_BASE_URL"] = f"http://127.0.0.1:{provider.server_port}"
        config = ROOT / "home/.gemini/antigravity-cli/settings.json"
        config.parent.mkdir(parents=True)
        value = settings()
        value["statusLine"] = {
            "type": "command",
            "stack_with_default": True,
            "command": "printf TASK026_USER_STATUS",
            "padding": 1,
        }
        config.write_text(json.dumps(value))
        original = config.read_bytes()
        configured = call(
            ["config", "--harness", "antigravity", "--config-dir", str(ROOT / "work")],
            work,
            environment,
        )
        assert configured.returncode == 0 and config.read_bytes() == original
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
        run_args = ["run", "--harness", "antigravity", "--target", str(work)]
        caller = dict(environment, HOME=str(ROOT / "caller-home"))
        try:
            report["stage"] = "first_plan"
            planned = call([*run_args, "--print"], work, environment)
            report["first_plan"] = plan_facts(planned, environment)
            assert planned.returncode == 0
            report["stage"] = "ordinary_first_turn"
            phase = report["first_run"] = {}
            view = ForegroundView(
                [sys.executable, "-I", "-B", "-m", "git_harness", *run_args],
                environment,
                work,
                CLIENT,
            )
            phase["owner"] = view.facts
            (ROOT / "owner.json").write_text(
                json.dumps({"pid": view.pid, "birth": view.birth, "launch_directory": str(work)})
            )
            submission = phase["submission"] = {}
            baseline = []
            sid = None

            def created(frame):
                nonlocal sid, baseline
                if REPLY not in frame or provider.main != 1 or not target.path.exists():
                    return False
                sid = read_registration(target)["antigravity"]["session_id"]
                if current_native(target, view, sid) is None:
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
                synced = call(["sync", "--target", str(work)], ROOT / "caller-work", caller)
                phase["explicit_sync"] = {
                    "exit": synced.returncode,
                    "stderr": _redact(synced.stderr, environment)[:1024],
                }
                assert synced.returncode == 0
                baseline = canonical_events(target, environment)
                assert [(e["role"], e["content"]["text"]) for e in baseline] == [
                    ("user", SEED),
                    ("assistant", REPLY),
                ]
                saved = HistoryStore(target).snapshot()
                assert len(saved.sessions) == 1 and saved.source.harness == "antigravity"
                phase["native_id"] = sid
                phase["native_only_canonical"] = True
                phase["canonical"] = baseline
                return True

            pump(view, phase, deadline, provider, created, submission=submission)
            assert phase.get("native_only_canonical") and sid
            assert canonical_events(target, environment) == baseline
            report["stage"] = "saved_plan"
            planned = call([*run_args, "--print"], ROOT / "caller-work", caller)
            report["saved_plan"] = plan_facts(planned, environment)
            preview_unsupported = (
                planned.returncode == ExitCode.UNSUPPORTED
                and "native history reading is unsupported" in planned.stderr
            )
            report["saved_plan"]["known_strict_wal_preview_unsupported"] = preview_unsupported
            assert planned.returncode == 0 or preview_unsupported
            report["stage"] = "saved_origin_resume"
            phase = report["saved_run"] = {}
            view = ForegroundView(
                [sys.executable, "-I", "-B", "-m", "git_harness", *run_args],
                caller,
                ROOT / "caller-work",
                CLIENT,
                native_cwd=work,
            )
            phase["owner"] = view.facts
            assert (view.pid, view.birth) != (
                report["first_run"]["owner"]["native_pid"],
                report["first_run"]["owner"]["native_birth"],
            )
            (ROOT / "owner.json").write_text(
                json.dumps({"pid": view.pid, "birth": view.birth, "launch_directory": str(work)})
            )

            def resumed(frame):
                current = current_native(target, view, sid)
                if current is None:
                    return False
                from git_harness.harnesses.antigravity.runtime import context

                assert context(current)["home"] == environment["HOME"]
                assert current.launch_directory == work
                assert canonical_events(target, environment) == baseline
                phase.update(native_id=sid, same_id_original_home_cwd_canonical=True)
                return True

            pump(view, phase, deadline, provider, resumed)
            assert phase.get("same_id_original_home_cwd_canonical")
            assert canonical_events(target, environment) == baseline
            assert provider.main == 1 and not provider.rejected
            report["stage"] = "completed"
        except Exception as error:
            report.update(failure_details(error, environment))
            if hasattr(error, "public_cli_output"):
                report["pre_native_cli_error"] = {
                    "exit": error.public_cli_exit,
                    "output": _redact(
                        error.public_cli_output.decode(errors="replace"), environment
                    )[:1024],
                }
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
        and report.get("first_run", {}).get("native_only_canonical") is True
        and report.get("saved_run", {}).get("same_id_original_home_cwd_canonical") is True
        and all(
            report.get(phase, {}).get("exit_before_cleanup") == 0
            and report[phase].get("forced") is False
            for phase in ("first_run", "saved_run")
        )
        and report.get("provider", {}).get("main") == 1
        and not report.get("provider", {}).get("rejected")
    )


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
        "observation": "one_native_only_public_saved_origin_resume",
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
                observation.get("first_run", {}).get("submission", {}).get("submitted")
            ),
            completed_send_turn=delivered,
            public_saved_origin_verified=delivered,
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
