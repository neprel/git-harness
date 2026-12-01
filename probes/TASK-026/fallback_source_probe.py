"""SERVER-only Native NoSend candidate and actual owned tmux surface data."""

import hashlib
import json
import os
import resource
import secrets
import shlex
import sys
import time
from dataclasses import asdict, replace
from pathlib import Path

import psutil

sys.path[:0] = [str(Path(__file__).parent), "/workspace/works"]
import semantic_probe as semantic  # noqa: E402
from foreground_oracle import composer_candidate  # noqa: E402
from right_probe import CLIENT, OUTPUT, ROOT, guard, redact, settings  # noqa: E402


def capture(native, transport, label, forbidden):
    """Read only our actual, independently foreground-bound Native pane."""
    from git_harness.activation import Budget

    budget = Budget(1)
    endpoint = transport._pane(native, budget.remaining())
    if endpoint is None:
        return None
    pane, socket = endpoint
    fields = "#{pane_width} #{pane_height} #{cursor_x} #{cursor_y} #{cursor_flag} #{alternate_on}"
    arguments = ["display-message", "-p", "-t", pane, fields]
    before = transport._run(socket, arguments, budget.remaining())
    plain = transport._run(socket, ["capture-pane", "-p", "-t", pane], budget.remaining())
    styled = transport._run(socket, ["capture-pane", "-p", "-e", "-t", pane], budget.remaining())
    again = transport._run(socket, ["capture-pane", "-p", "-t", pane], budget.remaining())
    after = transport._run(socket, arguments, budget.remaining())
    if before != after or plain != again or transport._pane(native, budget.remaining()) != endpoint:
        return None
    values = before.split()
    if len(values) != 6 or not all(x.isdecimal() for x in values):
        return None
    metadata = dict(
        zip(
            ("width", "height", "x", "y", "cursor_visible", "alternate"),
            map(int, values),
            strict=True,
        )
    )
    assert metadata["width"] == 120 and metadata["height"] == 40
    assert len(plain.encode()) < 65536 and len(styled.encode()) < 131072
    assert all(secret not in plain and secret not in styled for secret in forbidden)
    OUTPUT.joinpath(label + "-pane.txt").write_text(plain)
    OUTPUT.joinpath(label + "-pane-sgr.txt").write_text(styled)
    rows = plain.splitlines()
    metadata.update(
        plain_sha256=hashlib.sha256(plain.encode()).hexdigest(),
        styled_sha256=hashlib.sha256(styled.encode()).hexdigest(),
        rows=len(rows),
    )
    return metadata, rows


def controller():
    guard()
    sys.path[:0] = [str(Path(__file__).parent), "/workspace/works"]
    import subprocess

    from configured_initialize import failure_details
    from fallback_source_fixture import DRAFT, KEY, REPLY, SECOND, SELECTOR, fixture
    from installed_message import argv as message_argv
    from native_tmux_view import NativeTmuxView as View
    from tools_probe import pump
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
            report["native_original_executable_cwd_verified"] = True
            report["native_tmux"] = view.facts
            (ROOT / "owner.json").write_text(json.dumps(report["owner"]))
            report["phase"] = phase

            def finished(frame):
                if not target.path.exists() or provider.main != 1 or REPLY not in frame:
                    return False
                data = read_registration(target)
                owner, alive = registered_owner(target, data)
                if owner is None or alive is not True:
                    return False
                current = native_session(target, data, owner)
                assert owner.process.pid == view.pid and owner.process.created_at == view.birth
                state = adapter.probe(ProbeRequest(current, 1, registration_path=target.path))
                if state.available is not True or state.status.value != "idle":
                    return False
                stops = [json.loads(path.read_text()) for path in OUTPUT.glob("hook-Stop-*.json")]
                if not any(
                    x.get("origin_verified")
                    and x.get("fully_idle") is True
                    and x.get("continuation_active") is False
                    and x.get("ppid") == view.pid
                    and x.get("conversation_id") == current.session_id
                    for x in stops
                ):
                    return False
                from git_harness.harnesses.antigravity import runtime
                from git_harness.tmux import TmuxTransport

                report["stage"] = "server_only_nosend_candidate"
                actual_env = psutil.Process(view.pid).environ()
                report["native_credentials_present"] = {
                    "server": bool(actual_env.get("ANTIGRAVITY_SERVER_CSRF_TOKEN")),
                    "client": bool(actual_env.get("ANTIGRAVITY_CSRF_TOKEN")),
                }
                assert report["native_credentials_present"] == {"server": True, "client": False}
                report["original_native_id"] = current.session_id
                report["native_probe_before"] = asdict(state)
                report["selected_model_before"] = runtime.selected_model(current, 1)
                report["core_has_tmux"] = "tmux" in data
                caller = dict(environment, HOME=str(ROOT / "caller-home"))
                (ROOT / "caller-home").mkdir()
                report["public_attempts"] = 1
                outcome = subprocess.run(
                    message_argv(sys.executable, target, SECOND),
                    cwd=ROOT / "work",
                    env=caller,
                    capture_output=True,
                    text=True,
                    timeout=3,
                )
                report["native_no_send"] = {
                    "exit": outcome.returncode,
                    "stdout": redact(outcome.stdout),
                    "stderr": redact(outcome.stderr),
                }
                assert (
                    outcome.returncode == 3
                    and outcome.stderr.startswith("unavailable:")
                    and "via native:" in outcome.stderr
                )
                assert provider.main == 1 and not provider.rejected
                assert read_registration(target) == data
                transport = TmuxTransport()
                endpoints = transport.discover_current(current, actual_env, 1)
                report["shared_discovery"] = endpoints
                assert endpoints == {
                    "tmux_pane_id": view.pane,
                    "tmux_socket": str(view.socket.resolve()),
                }
                observed = replace(current, endpoints={**current.endpoints, **endpoints})
                # Ephemeral read-only observation; never publish/fabricate endpoints.
                idle = capture(observed, transport, "idle", (token, KEY))
                assert idle is not None
                report["idle_surface"] = idle[0]
                assert idle[1][idle[0]["y"]].rstrip() == ">" and idle[0]["x"] == 2
                raw = b"\x1b[200~" + DRAFT.encode() + b"\x1b[201~"
                report["partial_draft_pasted"] = True
                assert os.write(view.master, raw) == len(raw)
                draft = None
                until = time.monotonic() + 2
                while time.monotonic() < until:
                    view.pump()
                    draft = capture(observed, transport, "draft", (token, KEY))
                    if (
                        draft
                        and draft[1][draft[0]["y"]].rstrip() == "> " + DRAFT
                        and draft[0]["x"] == 2 + len(DRAFT)
                    ):
                        break
                    time.sleep(0.01)
                assert (
                    draft
                    and draft[1][draft[0]["y"]].rstrip() == "> " + DRAFT
                    and draft[0]["x"] == 2 + len(DRAFT)
                )
                report["draft_surface"] = draft[0]
                report["draft_probe"] = asdict(
                    adapter.probe(ProbeRequest(current, 1, registration_path=target.path))
                )
                # Finite editing of our exact private ASCII draft, never Enter.
                raw = b"\x7f" * len(DRAFT)
                assert os.write(view.master, raw) == len(raw)
                cleared = None
                until = time.monotonic() + 2
                while time.monotonic() < until:
                    view.pump()
                    cleared = capture(observed, transport, "cleared", (token, KEY))
                    if (
                        cleared
                        and cleared[1][cleared[0]["y"]].rstrip() == ">"
                        and cleared[0]["x"] == 2
                    ):
                        break
                    time.sleep(0.01)
                assert (
                    cleared and cleared[1][cleared[0]["y"]].rstrip() == ">" and cleared[0]["x"] == 2
                )
                report["cleared_surface"] = cleared[0]
                assert provider.main == 1 and not provider.rejected
                report["same_original_native_id"] = (
                    native_session(target, read_registration(target)).session_id
                    == current.session_id
                )
                assert report["same_original_native_id"]
                report["source_candidate_verified"] = True
                return True

            pumped = True
            pump(view, phase, time.monotonic() + 45, provider, finished, submission={})
        except Exception as error:
            report.update(failure_details(error, environment))
        finally:
            if view is not None and not pumped:
                report["forced"] = view.close()
                report["attached_client_exit"] = view.status
            elif pumped:
                report["forced"] = phase.get("forced")
                report["attached_client_exit"] = phase.get("exit")
            if view is not None:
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
        if report.get("source_candidate_verified")
        and report.get("attached_client_exit") == 0
        and report.get("forced") is False
        and report.get("original_native_alive_after") is False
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
        "kind": "server_only_native_nosend_and_owned_pane_surfaces",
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
            and observation.get("source_candidate_verified") is True
            and observation.get("forced") is False
        )
        report.update(
            controller_exit=result.returncode,
            trace_bytes=len(raw),
            trace_complete=complete,
            audit_status="passed" if complete else "incomplete",
            source_candidate_verified=passed,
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
        import fallback_source_fixture

        sys.modules["ready_fixture"] = fallback_source_fixture
        raise SystemExit(controller())
    raise SystemExit("explicit private capsule mode required")
