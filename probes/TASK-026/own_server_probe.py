"""Current ordinary CLI native metadata diagnostic; no Native on import."""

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
    stop_recorded,
)
from semantic_probe import submit_step  # noqa: E402


def controller():
    guard()
    sys.path[:0] = [str(Path(__file__).parent), "/workspace/works/src", "/workspace/works"]
    from context_history import snapshot
    from ready_fixture import KEY, REPLY, SELECTOR, fixture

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
        config.write_text(json.dumps(settings()))
        hooks = ROOT / "work/.agents/hooks.json"
        hooks.parent.mkdir()
        command = "exec " + shlex.join(
            [sys.executable, "-I", "-B", str(Path(__file__).with_name("own_server_hook.py"))]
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
                [str(CLIENT), "--model", SELECTOR],
                environment,
                ROOT / "work",
            )
            report["owner"] = {"pid": view.pid, "birth": view.birth}
            (ROOT / "owner.json").write_text(json.dumps(report["owner"]))
            until, eof_sent = time.monotonic() + 45, False
            seen, latest = set(), ""
            submission = {}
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
                    if REPLY in frame and not eof_sent and stop_recorded(OUTPUT):
                        report["stage"] = "eof"
                        assert psutil.Process(view.pid).create_time() == view.birth
                        os.write(view.master, b"\x04")
                        eof_sent = True
                        report["eof_sent"] = True
                if provider.refused.is_set():
                    raise RuntimeError("strict provider refused unexpected request")
            report["last_frame"] = diagnostic(latest)
            report["exit_before_fixture_cleanup"] = view.status
        except Exception as error:
            report["error_type"] = type(error).__name__
            report["error"] = "controlled inspection failed; see redacted diagnostics"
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
                "auxiliary_negative": provider.negative,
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
    return 0 if report.get("exit_before_fixture_cleanup") == 0 and provider.main == 1 else 1


def capsule():
    guard()
    assert not OUTPUT.exists()
    OUTPUT.mkdir(mode=0o700)
    resource.setrlimit(resource.RLIMIT_FSIZE, (16 * 1024 * 1024,) * 2)
    sys.path.insert(0, "/workspace/works")
    from tests.support.native_isolation import enable_loopback, run_audited_client

    manifest = json.loads(Path(__file__).with_name("own-server-csrf-manifest.json").read_text())
    for name, digest in manifest["inputs"].items():
        assert hashlib.sha256((Path("/workspace") / name).read_bytes()).hexdigest() == digest, name
    enable_loopback()
    report = {
        "acceptance": False,
        "observation": "one_native_readonly_metadata",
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
        hooks = [json.loads(path.read_text()) for path in OUTPUT.glob("hook-*.json")]
        attempts = [row for row in hooks if "metadata" in row]
        api_ok = (
            len(attempts) == 1
            and attempts[0]["metadata"].get("exit") == 0
            and not attempts[0]["metadata"].get("timed_out")
            and not attempts[0]["metadata"].get("output_bound")
            and not any(
                (
                    attempts[0]["metadata"].get(stream, {}).get("refusal_categories")
                    or attempts[0]["metadata"].get(stream, {}).get("error_text")
                )
                for stream in ("stdout", "stderr")
            )
        )
        report.update(
            controller_exit=result.returncode,
            trace_bytes=len(raw),
            trace_complete=complete,
            audit_status="passed" if complete else "incomplete",
            metadata_attempts=len(attempts),
            native_turns_verified=semantic.native_turns(observation),
            exit=result.returncode if complete and api_ok else 1,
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
        raise SystemExit(controller())
    raise SystemExit("explicit private capsule mode required")
