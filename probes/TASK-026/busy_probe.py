"""One Unicode SEND while first Main is held and a verified draft is unsubmitted."""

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
)
from semantic_probe import submit_step  # noqa: E402

DRAFT = "TASK026_UNSUBMITTED_DRAFT"


def draft_composer(frame, cursor, output, expected):
    # Exact readback of our own fresh test draft, not a product safe-terminal claim.
    # The idle oracle rejects this normal busy hint. Permit only that hint here;
    # all real consent/approval/cancel modal exclusions remain in the old oracle.
    candidate = re.sub(r"\besc to interrupt\b", "", frame, flags=re.I)
    if not composer_candidate(candidate) or not paste_active(output):
        return False
    rows = frame.splitlines()
    x, y = cursor
    return (
        0 <= y < len(rows)
        and rows[y].rstrip() == ("> " + expected).rstrip()
        and x in ((0, 2 + len(expected)) if expected else (2,))
        and sum(bool(re.match(r"^>(?: |$)", row)) for row in rows) == 1
    )


def fixture_seed():
    from busy_fixture import SEED

    return SEED


def expected_turns():
    from busy_fixture import REPLY, SECOND, SECOND_REPLY, SEED

    return [
        {"role": "user", "text": SEED},
        {"role": "assistant", "text": REPLY},
        {"role": "user", "text": SECOND},
        {"role": "assistant", "text": SECOND_REPLY},
    ]


def controller():
    guard()
    sys.path[:0] = [str(Path(__file__).parent), "/workspace/works/src", "/workspace/works"]
    from busy_fixture import SECOND, SECOND_REPLY
    from busy_history import snapshot
    from ready_fixture import KEY, SELECTOR, fixture

    from git_harness.harnesses.antigravity.delivery import send
    from git_harness.harnesses.base import SendRequest
    from git_harness.processes import ProcessIdentity
    from git_harness.session import NativeSession, RuntimeOwner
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
                [str(CLIENT), "--model", SELECTOR],
                environment,
                ROOT / "work",
            )
            report["owner"] = {"pid": view.pid, "birth": view.birth}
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
                        if len(ids) == 1 and provider.first_main_blocked.is_set():
                            sid = next(iter(ids))
                            cursor = read_cursor(view.renderer, report)
                            if view.renderer.capture() != frame:
                                continue
                            if not report.get("draft_pasted"):
                                if draft_composer(frame, cursor, view.output, ""):
                                    assert psutil.Process(view.pid).create_time() == view.birth
                                    raw = b"\x1b[200~" + DRAFT.encode() + b"\x1b[201~"
                                    assert os.write(view.master, raw) == len(raw)
                                    report["draft_pasted"] = True
                                continue
                            if not draft_composer(frame, cursor, view.output, DRAFT):
                                continue
                            report["draft_readback_before_send"] = True
                            before = snapshot(
                                ROOT / "home/.gemini/antigravity-cli/conversations" / (sid + ".db")
                            )
                            assert before["codec"]["events"][0] == expected_turns()[0]
                            assert before["codec"]["record_count"] >= 1
                            report["history_before_send"] = before
                            # Leave the full native1.5s budget inside the5s held request.
                            assert time.monotonic() - provider.first_main_wait_started < 3
                            report["main_held_at_send"] = not provider.release_first_main.is_set()
                            send_state["attempted"] = True
                            send_state["native_id"] = sid
                            report["native_send"] = send_state
                            provider.send_ready.set()
                            owner = RuntimeOwner(
                                "task026", ProcessIdentity(view.pid, view.birth), "task026-busy-tui"
                            )
                            target = NativeSession("antigravity", sid, ROOT / "work", owner=owner)
                            try:
                                outcome = send(SendRequest(target, SECOND, 1.5, owner))
                                send_state["result"] = {
                                    "status": outcome.status.value,
                                    "reason": outcome.reason,
                                    "transport": outcome.transport,
                                }
                                report["main_held_through_api"] = (
                                    provider.first_main_blocked.is_set()
                                    and time.monotonic() - provider.first_main_wait_started < 5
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
                                ]
                            )
                            >= 1
                        ):
                            current = snapshot(
                                ROOT
                                / "home/.gemini/antigravity-cli/conversations"
                                / (send_state["native_id"] + ".db"),
                                prefix=report["history_before_send"]["codec"]["cursor"],
                            )
                            if current["codec"]["events"] == expected_turns():
                                report["completed_send_turn"] = True
                                report["native_prefix_same"] = current["codec"][
                                    "provided_prefix_verified"
                                ]
                                cursor = read_cursor(view.renderer, report)
                                report["draft_retained_after_turns"] = draft_composer(
                                    frame, cursor, view.output, DRAFT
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
    return (
        0
        if report.get("completed_send_turn")
        and not report.get("error_type")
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

    manifest = json.loads(Path(__file__).with_name("busy-r1-manifest.json").read_text())
    for name, digest in manifest["inputs"].items():
        assert hashlib.sha256((Path("/workspace") / name).read_bytes()).hexdigest() == digest, name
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
            and observation.get("completed_send_turn") is True
            and observation.get("main_held_at_send") is True
            and observation.get("main_held_through_api") is True
            and observation.get("draft_readback_before_send") is True
            and observation.get("draft_retained_after_turns") is True
            and observation.get("native_prefix_same") is True
            and observation.get("saw_api_reply") is True
            and observation.get("history", {}).get("codec", {}).get("events") == expected_turns()
            and len(observation.get("verified_ids", [])) == 1
        )
        report.update(
            controller_exit=result.returncode,
            trace_bytes=len(raw),
            trace_complete=complete,
            audit_status="passed" if complete else "incomplete",
            native_send_attempted=bool(observation.get("native_send", {}).get("attempted")),
            completed_send_turn=delivered,
            busy_send_observed=delivered,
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
        import busy_fixture

        sys.modules["ready_fixture"] = busy_fixture
        raise SystemExit(controller())
    raise SystemExit("explicit private capsule mode required")
