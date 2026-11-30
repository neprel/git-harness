"""Source-supported one-Right Terms navigation preparation; no Native execution on import."""

import hashlib
import json
import re
import resource
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import os
import shlex
import time

import psutil
import terms_probe as case  # noqa: E402
from terms_probe import (
    CLIENT,
    OUTPUT,
    ROOT,
    TERMS_HEADER,
    composer_candidate,
    diagnostic,
    guard,
    paste_active,
    read_cursor,
    redact,
    settings,
    stop_recorded,
    submit_step,
)

_original_controls = case.terms_controls
_original_consent = case.consent


def controls(frame):
    info = _original_controls(frame)
    if case.TERMS_HEADER not in frame or "TASK026_NATIVE_CONTEXT_" in frame:
        return info
    rows = frame.splitlines()[:40]
    for y, row in enumerate(rows):
        previous = re.fullmatch(r"\s*([>❯›])\s*Previous\s+\[\s*Done\s*\]\s*", row)
        done = re.fullmatch(
            r"\s*(?:Previous|\[\s*Previous\s*\])\s+([>❯›])\s*(?:Done|\[\s*Done\s*\])\s*", row
        )
        inverse = re.fullmatch(r"\s*([>❯›])\s*\[\s*Previous\s*\]\s+Done\s*", row)
        if not previous and not done and not inverse:
            continue
        item = next((c for c in info["controls"] if c["row"] == y), None)
        if item is None:
            item = {"row": y}
            info["controls"].append(item)
        selected = "Previous" if previous else "Done"
        item.update(
            kind="source_correlated_button_row" if inverse else "individual_button",
            label=selected,
            focused=True,
            marker_before="Previous" if inverse else selected,
            marker_column=(previous or done or inverse).start(1),
            column=row.index(selected),
            other_label="Done" if previous else "Previous",
            selection_evidence="source_right_new_inverse_brackets"
            if inverse
            else "individual_marker",
        )
    info["controls"].sort(key=lambda c: c["row"])
    focused = [c for c in info["controls"] if c.get("focused")]
    data = [c for c in info["controls"] if c.get("label") == "data_use_optin"]
    hints = {h["hint"] for h in info["key_hints"]}
    if len(data) == 1:
        footer = []
        for y, row in enumerate(rows):
            if re.match(r"^\s*(?:[↑↓←→]|(?:enter|tab|esc|space|pgup|pgdn)\b)", row, re.I):
                footer.append({"row": y, "text": case.redact(row)[:120]})
        info["public_footer_rows"] = footer[:6]
    if (
        len(focused) == len(data) == 1
        and data[0]["checked"]
        and focused[0] != data[0]
        and "enter Confirm" in hints
    ):
        row = rows[focused[0]["row"]]
        if len(row) <= 80:
            focused[0]["public_control_text"] = case.redact(row)
    return info


def consent(frame, actions):
    if case.TERMS_HEADER not in frame:
        return _original_consent(frame, actions)
    if (
        "TASK026_NATIVE_CONTEXT_" in frame
        or "terms" in actions
        or re.search(
            r"approve\s+(?:command|tool)|permission request|sign in with|log in with", frame, re.I
        )
    ):
        return None
    info = controls(frame)
    focused = [c for c in info["controls"] if c.get("focused")]
    data = [c for c in info["controls"] if c.get("label") == "data_use_optin"]
    hints = {h["hint"] for h in info["key_hints"]}
    if len(focused) != 1 or len(data) != 1 or not data[0]["checked"]:
        return None
    if (
        actions.count("terms_focus") == 0
        and actions.count("terms_right") == 0
        and focused[0] == data[0]
        and {"↑/↓ Navigate", "enter Toggle"} <= hints
    ):
        return "terms_focus"
    if (
        actions.count("terms_focus") == 1
        and actions.count("terms_right") == 0
        and focused[0].get("label") == "Previous"
        and focused[0].get("marker_before") == "Previous"
        and {"↑/↓ Navigate", "enter Confirm"} <= hints
    ):
        return "terms_right"
    if (
        actions.count("terms_focus") == 1
        and actions.count("terms_right") == 1
        and focused[0].get("label") == "Done"
        and focused[0].get("other_label") == "Previous"
        and focused[0].get("selection_evidence")
        in ("individual_marker", "source_right_new_inverse_brackets")
        and "enter Confirm" in hints
    ):
        return "terms"

    return None


def install():
    case.terms_controls = controls
    case.consent = consent


def public_style(renderer, frame):
    """Only short public Terms control row SGR runs, not a raw terminal stream."""
    info = controls(frame)
    candidates = [c for c in info["controls"] if c.get("kind") != "checkbox"]
    if (
        TERMS_HEADER not in frame
        or "TASK026_NATIVE_CONTEXT_" in frame
        or len(candidates) != 1
        or len([c for c in info["controls"] if c.get("label") == "data_use_optin"]) != 1
    ):
        return {"available": False}
    y = candidates[0]["row"]
    row = frame.splitlines()[y]
    if len(row) > 80:
        return {"available": False}
    raw = renderer.tmux("capture-pane", "-p", "-e", "-t", "render", "-S", str(y), "-E", str(y))
    if len(raw) > 2048:
        return {"available": False}
    pattern = re.compile(r"\x1b\[([0-9;]*)m")
    plain = pattern.sub("", raw).rstrip("\n")
    if plain != row or "\x1b" in plain:
        return {"available": False, "same_public_row": False}
    position, last, style, spans = 0, 0, [], []
    for match in pattern.finditer(raw):
        width = len(raw[last : match.start()])
        if width:
            spans.append({"start": position, "end": position + width, "sgr": style})
            position += width
        style = [int(x) for x in match[1].split(";") if x][:16]
        last = match.end()
    width = len(raw[last:].rstrip("\n"))
    if width:
        spans.append({"start": position, "end": position + width, "sgr": style})
    return {"available": True, "row": y, "public_text": redact(row), "spans": spans[:32]}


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
    case.guard()
    assert not case.OUTPUT.exists()
    case.OUTPUT.mkdir(mode=0o700)
    resource.setrlimit(resource.RLIMIT_FSIZE, (2 * 1024 * 1024, 2 * 1024 * 1024))
    sys.path.insert(0, "/workspace/works")
    from tests.support.native_isolation import enable_loopback, run_audited_client

    manifest = json.loads(Path(__file__).with_name("right-manifest.json").read_text())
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
            trace=case.OUTPUT / "network.trace",
            strace="/usr/bin/strace",
            timeout=60,
        )
        report.update(
            exit=result.returncode, stdout_bytes=len(result.stdout), stderr_bytes=len(result.stderr)
        )
    except Exception as error:
        report.update(exit=1, error_type=type(error).__name__)
    case.OUTPUT.joinpath("capsule.json").write_text(json.dumps(report, indent=2))
    return report["exit"]


if __name__ == "__main__":
    if sys.argv[1:] == ["--capsule"]:
        raise SystemExit(capsule())
    if sys.argv[1:] == ["--controller"]:
        install()
        raise SystemExit(controller())
    raise SystemExit("explicit private capsule mode required")
