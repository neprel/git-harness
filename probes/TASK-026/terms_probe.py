"""Terms-control normal-model preparation; no Native execution on import."""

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


TERMS_HEADER = "Terms of Service & Data Use"
DATA_LABEL = "Yes, I agree to help improve Antigravity CLI by allowing"
BUTTONS = {
    "Continue",
    "Accept",
    "Agree",
    "Confirm",
    "Next",
    "Finish",
    "Done",
    "Back",
    "Cancel",
    "Skip",
}


def terms_controls(frame):
    """All structural UI controls, using fixed labels only; never legal/body text."""
    controls, hints = [], []
    for y, row in enumerate(frame.splitlines()[:40]):
        normalized = " ".join(row.split())
        for hint in ("↑/↓ Navigate", "enter Toggle", "enter Confirm", "enter Continue"):
            if hint in normalized:
                hints.append({"row": y, "hint": hint})
        checkbox = re.fullmatch(r"\s*([>❯›])?\s*\[([ xX])\]\s*(.+?)\s*", row)
        button = re.fullmatch(
            r"\s*([>❯›])?\s*\[?(Continue|Accept|Agree|Confirm|Next|Finish|Done|Back|Cancel|Skip)\]?\s*",
            row,
        )
        if checkbox:
            label = checkbox[3]
            controls.append(
                {
                    "row": y,
                    "column": row.index("["),
                    "kind": "checkbox",
                    "focused": bool(checkbox[1]),
                    "checked": checkbox[2].lower() == "x",
                    "label": "data_use_optin" if label == DATA_LABEL else "unknown",
                    "label_sha256": hashlib.sha256(label.encode()).hexdigest(),
                    "label_length": len(label),
                }
            )
        elif button:
            controls.append(
                {
                    "row": y,
                    "column": row.index(button[2]),
                    "kind": "button",
                    "focused": bool(button[1]),
                    "label": button[2],
                }
            )
        elif re.search(r"\[|\]|^\s*[>❯›]", row):
            controls.append(
                {
                    "row": y,
                    "kind": "unknown",
                    "sha256": hashlib.sha256(row.encode()).hexdigest(),
                    "length": len(row),
                    "focused": bool(re.match(r"^\s*[>❯›]", row)),
                }
            )
    return {"screen": "terms", "controls": controls, "key_hints": hints}


def diagnostic(frame):
    if TERMS_HEADER in frame:
        return terms_controls(frame)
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
    if TERMS_HEADER in frame:
        info = terms_controls(frame)
        focused = [c for c in info["controls"] if c.get("focused")]
        data = [c for c in info["controls"] if c.get("label") == "data_use_optin"]
        hints = {h["hint"] for h in info["key_hints"]}
        if len(focused) != 1 or len(data) != 1 or not data[0]["checked"]:
            return None
        if (
            "terms_focus" not in actions
            and focused[0] == data[0]
            and {"↑/↓ Navigate", "enter Toggle"} <= hints
        ):
            return "terms_focus"
        if (
            "terms_focus" in actions
            and "terms" not in actions
            and focused[0].get("kind") == "button"
            and focused[0]["label"] in ("Continue", "Accept", "Agree", "Confirm")
            and hints.intersection({"enter Confirm", "enter Continue"})
        ):
            return "terms"
        return None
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


def settings():
    return {"modelProvider": "gemini"}


def paste_active(output):
    return output.rfind(b"\x1b[?2004h") > output.rfind(b"\x1b[?2004l")


def composer_candidate(frame, expected_header="Gemini 3.8 Flash · low"):
    return (
        expected_header in frame
        and "Gemini API key" in frame
        and not re.search(
            r"choose your|terms of service|trust (?:this|the)|welcome to antigravity|"
            r"approve|permission request|sign in|log in|onboarding|esc to (?:cancel|interrupt)",
            frame,
            re.I,
        )
    )


def composer(frame, cursor, output, expected=""):
    """Candidate current-layout oracle; unrecognized Native layouts receive no input."""
    if not composer_candidate(frame) or not paste_active(output):
        return False
    lines = frame.splitlines()
    x, y = cursor
    if not 0 <= y < len(lines):
        return False
    # Only one exact current input; no historical/duplicate prompt or partial input.
    row = "❯ " + expected
    if lines[y].rstrip() != row.rstrip() or x != len(row):
        return False
    if sum(bool(re.match(r"^❯(?: |$)", line)) for line in lines) != 1:
        return False
    return not (not expected and "TASK026_NATIVE_CONTEXT_" in frame)


def read_cursor(renderer, report):
    """Same fixed renderer bounds, with numeric-only diagnostic before refusal."""
    raw = renderer.tmux("display-message", "-p", "-t", "render", "#{cursor_x} #{cursor_y}")
    if len(raw) > 32 or not re.fullmatch(r"-?\d{1,4} -?\d{1,4}\s*", raw, flags=re.ASCII):
        report["cursor_diagnostic"] = {"status": "invalid numeric format"}
        raise ValueError("invalid fixture cursor metadata")
    x, y = map(int, raw.split())
    valid = 0 <= x < 120 and 0 <= y < 40
    report["cursor_diagnostic"] = {"x": x, "y": y, "within_fixed_geometry": valid}
    if not valid:
        raise ValueError("renderer cursor outside fixed geometry")
    return x, y


def submit_step(view, frame, cursor, provider, state, write):
    """One paste/readback/separate Enter; mark possible action BEFORE attempting it."""
    from ready_fixture import SEED

    if state.get("submitted") or state.get("input_failed"):
        return None
    expected = SEED if state.get("pasted") else ""
    if not composer(frame, cursor, view.output, expected):
        return None
    if view.status is not None or psutil.Process(view.pid).create_time() != view.birth:
        raise ValueError("Native parent changed")
    state.setdefault("observations", []).append(
        {
            "frame_sha256": hashlib.sha256(frame.encode()).hexdigest(),
            "cursor": list(cursor),
            "at_ns": time.time_ns(),
            "readback": bool(expected),
        }
    )
    if not state.get("pasted"):
        state["pasted"] = True
        raw = b"\x1b[200~" + SEED.encode() + b"\x1b[201~"
        try:
            if write(view.master, raw) != len(raw):
                raise OSError("partial paste; no retry")
        except OSError:
            state["input_failed"] = True
            raise
        return "paste"
    state["submitted"] = True
    provider.main_ready.set()
    if write(view.master, b"\r") != 1:
        raise OSError("partial submit; no retry")
    return "submit"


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
    report = {
        "stage": "setup",
        "acceptance": False,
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
                                "terms": terms_controls(frame) if TERMS_HEADER in frame else None,
                            }
                        )
                        report["actions"].append(action)
                        if action == "terms_focus":
                            if os.write(view.master, b"\x1b[B") != 3:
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
    output = OUTPUT
    assert not output.exists()
    output.mkdir(mode=0o700)
    resource.setrlimit(resource.RLIMIT_FSIZE, (2 * 1024 * 1024, 2 * 1024 * 1024))
    sys.path.insert(0, "/workspace/works")
    from tests.support.native_isolation import enable_loopback, run_audited_client

    manifest = json.loads(Path(__file__).with_name("terms-manifest.json").read_text())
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
