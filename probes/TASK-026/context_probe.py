"""First-use context preparation; no Native execution on import."""

import hashlib
import json
import os
import platform
import re
import resource
import shlex
import sys
import time
from pathlib import Path

import psutil

ROOT = Path("/tmp/task026-context")
OUTPUT = Path("/task026-context-evidence")
CLIENT = Path("/opt/task026/agy")
PIN = "30fad8ef4f3c725f52933c111aaea17c601b9a775873369a6c08ed472cd36b64"


def redact(line):
    if re.search(r"csrf|authorization|bearer|credential|oauth|api.?key\s*[:=]", line, re.I):
        return "[sensitive line omitted]"
    line = re.sub(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", "[email]", line, flags=re.I)
    return re.sub(r"\b[A-Za-z0-9_=-]{24,}\b", "[opaque]", line)[:256]


def diagnostic(frame):
    terms = (
        r"choose|colou?r|theme|terms|accept|agree|continue|trust|folder|sign|account|key|"
        r"gemini|model|prompt|message|press|enter|error|permission|onboard|TASK026"
    )
    return [redact(line) for line in frame.splitlines() if re.search(terms, line, re.I)][:16]


def consent(frame, actions):
    """One response per recognized current modal; never a blind timed Enter."""
    if "TASK026_NATIVE_CONTEXT_" in frame:
        return None
    if re.search(
        r"approve\s+(?:command|tool)|permission request|sign in with|log in with", frame, re.I
    ):
        return None
    if "theme" not in actions and "Choose your color scheme" in frame:
        return "theme"
    selected = r"(?mi)^[\s│┃]*[❯>●]\s*(?:I accept|Accept|Agree|Continue)\b"
    if "terms" not in actions and "Terms of Service" in frame and re.search(selected, frame):
        return "terms"
    if (
        "continue" not in actions
        and "Welcome to Antigravity" in frame
        and re.search(r"(?mi)^\s*Press Enter to continue[.!]?\s*$", frame)
    ):
        return "continue"
    if (
        "trust" not in actions
        and str(ROOT / "work") in frame
        and "trust" in frame.lower()
        and re.search(r"(?mi)^[\s│┃]*[❯>●]\s*(?:Yes|I trust)\b", frame)
    ):
        return "trust"
    return None


def settings(port):
    return {
        "modelProvider": "gemini",
        "customModelsConfig": {
            "customModels": {
                "task026-fixture": {
                    "modelName": f"gemini-api://http://127.0.0.1:{port}/models/task026-fixture",
                    "label": "TASK026 Fixture",
                    "maxTokens": 131072,
                    "modelFeatures": {"supportsThinking": False, "supportsToolCalls": False},
                }
            }
        },
    }


def guard():
    assert sys.platform == "linux" and platform.machine() == "aarch64"
    assert Path("/.dockerenv").is_file()
    assert hashlib.sha256(CLIENT.read_bytes()).hexdigest() == PIN


def stop_recorded(output):
    for path in output.glob("hook-Stop-*.json"):
        try:
            value = json.loads(path.read_text())
        except (ValueError, OSError):
            continue
        if value.get("origin_verified"):
            return True
    return False


def controller():
    guard()
    sys.path[:0] = [str(Path(__file__).parent), "/workspace/works/src", "/workspace/works"]
    from context_fixture import KEY, MODEL, REPLY, SEED, fixture
    from context_history import snapshot

    from tests.native.claude.channel_controller import View

    resource.setrlimit(resource.RLIMIT_FSIZE, (2 * 1024 * 1024, 2 * 1024 * 1024))
    assert not ROOT.exists()
    ROOT.mkdir(mode=0o700)
    for name in ("home", "work", "cache", "config", "data", "state", "runtime", "temp"):
        (ROOT / name).mkdir(mode=0o700)
    environment = dict(
        HOME=str(ROOT / "home"),
        PATH="/workspace/works/.venv/bin:/usr/bin:/bin",
        XDG_CONFIG_HOME=str(ROOT / "config"),
        XDG_CACHE_HOME=str(ROOT / "cache"),
        XDG_DATA_HOME=str(ROOT / "data"),
        XDG_STATE_HOME=str(ROOT / "state"),
        XDG_RUNTIME_DIR=str(ROOT / "runtime"),
        TMPDIR=str(ROOT / "temp"),
        TERM="xterm-256color",
        LANG="C.UTF-8",
        LC_ALL="C.UTF-8",
        AGY_CLI_DISABLE_AUTO_UPDATE="true",
        GEMINI_API_KEY=KEY,
    )
    assert not any(
        key in environment
        for key in ("TMUX", "TMUX_PANE", "ANTIGRAVITY_LS_ADDRESS", "ANTIGRAVITY_CSRF_TOKEN")
    )
    view, latest = None, ""
    report = {"acceptance": False, "actions": [], "frames": [], "terminal_protocol_replies": []}
    with fixture() as provider:
        environment["GOOGLE_GEMINI_BASE_URL"] = f"http://127.0.0.1:{provider.server_port}"
        config = ROOT / "home/.gemini/antigravity-cli/settings.json"
        config.parent.mkdir(parents=True)
        config.write_text(json.dumps(settings(provider.server_port)))
        hooks = ROOT / "work/.agents/hooks.json"
        hooks.parent.mkdir()
        command = "exec " + shlex.join(
            [sys.executable, "-I", "-B", str(Path(__file__).with_name("context_hook.py"))]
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
            view = View(
                [str(CLIENT), "--model", MODEL, "--prompt-interactive", SEED],
                environment,
                ROOT / "work",
            )
            report["owner"] = {"pid": view.pid, "birth": view.birth}
            (ROOT / "owner.json").write_text(json.dumps(report["owner"]))
            until, eof_sent = time.monotonic() + 45, False
            seen, latest = set(), ""
            replies = {
                b"\x1b[?2026$p": b"\x1b[?2026;0$y",
                b"\x1b[?2027$p": b"\x1b[?2027;0$y",
                b"\x1b[?u": b"\x1b[?0u",
            }
            while time.monotonic() < until and view.status is None:
                view.pump()
                for query, reply in replies.items():
                    if (
                        query in view.output
                        and query.hex() not in report["terminal_protocol_replies"]
                    ):
                        os.write(view.master, reply)
                        report["terminal_protocol_replies"].append(query.hex())
                frame = view.screen()
                if frame:
                    latest = frame
                    signature = hashlib.sha256(frame.encode()).hexdigest()
                    if signature not in seen and len(report["frames"]) < 8:
                        report["frames"].append({"sha256": signature, "lines": diagnostic(frame)})
                        seen.add(signature)
                    action = consent(frame, report["actions"])
                    if action:
                        # View.screen requires two stable current captures.
                        assert psutil.Process(view.pid).create_time() == view.birth
                        report["actions"].append(action)
                        view.write(b"\r")
                    if REPLY in frame and not eof_sent and stop_recorded(OUTPUT):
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
    OUTPUT.joinpath("context.json").write_text(json.dumps(report, indent=2))
    return 0 if report.get("exit_before_fixture_cleanup") == 0 and provider.main == 1 else 1


def capsule():
    guard()
    output = OUTPUT
    assert not output.exists()
    output.mkdir(mode=0o700)
    resource.setrlimit(resource.RLIMIT_FSIZE, (2 * 1024 * 1024, 2 * 1024 * 1024))
    sys.path.insert(0, "/workspace/works")
    from tests.support.native_isolation import enable_loopback, run_audited_client

    manifest = json.loads(Path(__file__).with_name("context-manifest.json").read_text())
    for name, expected in manifest["inputs"].items():
        assert hashlib.sha256((Path("/workspace") / name).read_bytes()).hexdigest() == expected, (
            name
        )
    enable_loopback()
    report = {"acceptance": False}
    try:
        result = run_audited_client(
            [sys.executable, "-I", "-B", str(Path(__file__)), "--controller"],
            environment={"HOME": "/tmp", "PATH": "/workspace/works/.venv/bin:/usr/bin:/bin"},
            cwd=Path("/tmp"),
            trace=output / "network.trace",
            strace="/usr/bin/strace",
            timeout=60,
        )
        report["exit"] = result.returncode
        report["stdout_bytes"], report["stderr_bytes"] = len(result.stdout), len(result.stderr)
    except Exception as error:
        report.update(exit=1, error_type=type(error).__name__)
    output.joinpath("capsule.json").write_text(json.dumps(report, indent=2))
    return report["exit"]


if __name__ == "__main__":
    mode = sys.argv[1:]
    if mode == ["--capsule"]:
        raise SystemExit(capsule())
    if mode == ["--controller"]:
        raise SystemExit(controller())
    raise SystemExit("explicit private capsule mode required")
