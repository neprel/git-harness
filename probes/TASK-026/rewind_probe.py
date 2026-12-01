"""One actual native rewind of the only controlled prompt; record actual identity."""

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
from foreground_oracle import composer_candidate, inspect_composer  # noqa: E402
from right_probe import (  # noqa: E402
    CLIENT,
    OUTPUT,
    ROOT,
    TERMS_HEADER,
    consent,
    controls,
    diagnostic,
    guard,
    paste_active,
    public_style,
    read_cursor,
    settings,
)
from semantic_probe import submit_step  # noqa: E402


def public_call(arguments, cwd, environment):
    import subprocess

    return subprocess.run(
        [sys.executable, "-I", "-B", "-m", "git_harness", *arguments],
        cwd=cwd,
        env=environment,
        capture_output=True,
        text=True,
        timeout=5,
    )


def canonical_events(target, environment):
    from git_harness.defaults import Environment
    from git_harness.history import HistoryStore, encode_event

    value = HistoryStore(target, Environment.from_environ(environment)).snapshot()
    return [json.loads(encode_event(event)) for event in value.events] if value else []


def worker_facts(target):
    from git_harness.processes import read_workers

    return [
        {
            "kind": kind,
            **{key: record[key] for key in ["id", "pid", "created_at", "agent_id", "status"]},
        }
        for kind in ["timers", "watchers"]
        for record in read_workers(target, kind)
    ]


def same_process(pid, birth):
    try:
        process = psutil.Process(pid)
        return process.create_time() == birth and process.status() != psutil.STATUS_ZOMBIE
    except psutil.NoSuchProcess:
        return False


def fixture_seed():
    from foreground_fixture import SEED

    return SEED


def expected_turns():
    from foreground_fixture import REPLY, SECOND, SECOND_REPLY, SEED

    return [
        {"role": "user", "text": SEED},
        {"role": "assistant", "text": REPLY},
        {"role": "user", "text": SECOND},
        {"role": "assistant", "text": SECOND_REPLY},
    ]


def controller():
    guard()
    sys.path[:0] = [str(Path(__file__).parent), "/workspace/works"]
    import subprocess

    from busy_only_history import snapshot
    from configured_initialize import failure_details
    from foreground_fixture import REPLY, SECOND, SECOND_REPLY
    from identity_fixture import KEY, fixture

    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.base import ProbeRequest
    from git_harness.session import Target, native_session, read_registration
    from tests.native.claude.channel_controller import View

    resource.setrlimit(resource.RLIMIT_FSIZE, (2 * 1024 * 1024, 2 * 1024 * 1024))
    assert not ROOT.exists()
    ROOT.mkdir(mode=0o700)
    for name in ("home", "work", "cache", "config", "data", "state", "runtime", "temp"):
        (ROOT / name).mkdir(mode=0o700)
    work = ROOT / "work/agents/developer/1"
    work.mkdir(parents=True)
    environment = dict(
        HOME=str(ROOT / "home"),
        PATH="/workspace/works/.venv/bin:/opt/task026:/usr/bin:/bin",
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
        native_before = config.read_bytes()
        local = ROOT / "work/.agents/git-harness-antigravity-settings.json"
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
        assert configured.returncode == 0 and config.read_bytes() == native_before
        assert local.is_file()
        report["public_config"] = {
            "exit": 0,
            "home_byteexact": True,
            "local_path": str(local),
            "private_capability_override": False,
        }
        target = Target(work / ".sessions/chosen.json", work)
        hooks = work / ".agents/hooks.json"
        hooks.parent.mkdir(exist_ok=True)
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
        try:
            report["stage"] = "spawn"
            view = View([str(CLIENT), "--settings", str(local)], environment, work)
            from worker_exit_probe import bind_direct_native

            bind_direct_native(view, CLIENT, work, 1)
            process = psutil.Process(view.pid)
            assert Path(process.exe()).resolve() == CLIENT.resolve() and process.cwd() == str(work)
            report["direct_native"] = {
                "pid": view.pid,
                "birth": view.birth,
                "cwd": str(work),
                "executable_verified": True,
            }
            report["owner"] = {"pid": view.pid, "birth": view.birth, "launch_directory": str(work)}
            (ROOT / "owner.json").write_text(json.dumps(report["owner"]))
            until = time.monotonic() + 45
            seen, latest = set(), ""
            submission = {}
            lifecycle = {}
            report["lifecycle"] = lifecycle
            phase = "seed"
            command_state = {}
            report["submission"] = submission
            replies = {
                b"\x1b[?2026$p": b"\x1b[?2026;0$y",
                b"\x1b[?2027$p": b"\x1b[?2027;0$y",
                b"\x1b[?u": b"\x1b[?0u",
            }
            while time.monotonic() < until and view.status is None:
                report["stage"] = "terminal_pump"
                view.pump()
                if view.status is not None:
                    break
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
                    report["saw_user_status"] = (
                        report.get("saw_user_status", False) or "TASK026_USER_STATUS" in frame
                    )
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
                    if (
                        phase == "seed"
                        and provider.main == 1
                        and REPLY in frame
                        and target.path.exists()
                    ):
                        current = native_session(target, read_registration(target))
                        state = adapter.probe(
                            ProbeRequest(current, 1, registration_path=target.path)
                        )
                        if state.available is not True or state.status.value != "idle":
                            continue
                        assert (
                            current.owner.process.pid == view.pid
                            and current.owner.process.created_at == view.birth
                        )
                        report["original_descriptor"] = read_registration(target)
                        from git_harness.harnesses.antigravity import runtime

                        report["original_view"] = json.loads(
                            Path(runtime.context(current)["view"]).read_text()
                        )
                        report["original_session_id"] = current.session_id
                        report["original_history"] = snapshot(
                            ROOT
                            / "home/.gemini/antigravity-cli/conversations"
                            / (current.session_id + ".db")
                        )
                        synced = public_call(
                            ["sync", "--target", str(target.path)], work, environment
                        )
                        assert synced.returncode == 0
                        report["canonical_baseline"] = canonical_events(target, environment)
                        assert len(report["canonical_baseline"]) == 2
                        phase = "rewind"
                    if phase == "rewind":
                        from rewind_oracle import command_step, menu, row_styles, selection_changed

                        cursor = read_cursor(view.renderer, report)
                        if view.renderer.capture() != frame:
                            continue
                        command_step(view, frame, cursor, "/rewind", command_state)
                        report.setdefault("commands", {})[phase] = dict(command_state)
                        if not command_state.get("submitted"):
                            continue
                        observed = json.loads(Path(runtime.context(current)["view"]).read_text())
                        report["latest_rewind_view"] = observed
                        if "Rewind Conversation" in frame:
                            report["observed_rewind_surface"] = {
                                "header_rows": [
                                    r.strip()
                                    for r in frame.splitlines()
                                    if "Rewind Conversation" in r
                                ],
                                "hint_rows": [
                                    r.strip()
                                    for r in frame.splitlines()
                                    if re.search(r"\b(?:enter|esc)\b", r, re.I)
                                ],
                                "controlled_prompt_rows": [
                                    r.strip() for r in frame.splitlines() if fixture_seed() in r
                                ],
                                "controlled_prompt_occurrences": frame.count(fixture_seed()),
                                "indexed_public_rows": [
                                    [i, r.strip()]
                                    for i, r in enumerate(frame.splitlines())
                                    if "Rewind Conversation" in r
                                    or fixture_seed() in r
                                    or re.search(r"\b(?:enter|esc)\b", r, re.I)
                                ],
                                "sha256": hashlib.sha256(frame.encode()).hexdigest(),
                            }
                        if not report.get("rewind_menu_enter"):
                            visible = menu(frame, fixture_seed())
                            if visible is None:
                                continue
                            report["actual_rewind_menu"] = visible
                            assert token not in frame and KEY not in frame
                            styled = row_styles(view, frame, visible)
                            if styled is None:
                                continue
                            if not report.get("rewind_up_sent"):
                                report["rewind_styles_before_up"] = styled
                                report["rewind_up_sent"] = True
                                assert os.write(view.master, b"\x1b[A") == 3
                                continue
                            if not selection_changed(report["rewind_styles_before_up"], styled):
                                continue
                            report["rewind_selected_prompt_verified"] = True
                            report["rewind_styles_after_up"] = styled
                            report["rewind_menu_frame_sha256"] = hashlib.sha256(
                                frame.encode()
                            ).hexdigest()
                            assert view.renderer.capture() == frame
                            report["rewind_menu_enter"] = True
                            assert os.write(view.master, b"\r") == 1
                            continue
                        if "Rewind Conversation" in frame:
                            continue
                        expected = next(
                            (
                                text
                                for text in (fixture_seed(), "")
                                if inspect_composer(frame, cursor, view.output, text)["verified"]
                            ),
                            None,
                        )
                        if expected is None:
                            continue
                        assert all(
                            observed[key] == report["original_view"][key]
                            for key in ("process", "cwd", "home", "target")
                        )
                        state = adapter.probe(
                            ProbeRequest(current, 1, registration_path=target.path)
                        )
                        checked = public_call(
                            ["check", "--target", str(target.path), "--json"], work, environment
                        )
                        check = json.loads(checked.stdout)
                        report["rewind_outcome"] = {
                            "view": observed,
                            "native_id_changed": observed["native_id"] != current.session_id,
                            "generation_changed": observed["generation"]
                            != report["original_view"]["generation"],
                            "callback_newer_than_before": tuple(observed["callback"])
                            > tuple(report["original_view"]["callback"]),
                            "prefilled_controlled_seed": expected == fixture_seed(),
                            "previous_reply_visible": REPLY in frame,
                            "probe_available": state.available,
                            "probe_status": state.status.value,
                            "safe_queue": state.safe_queue,
                            "safe_terminal": state.safe_terminal,
                            "check_exit": checked.returncode,
                            "check_status": check["status"],
                        }
                        changed = (
                            report["rewind_outcome"]["native_id_changed"]
                            or report["rewind_outcome"]["generation_changed"]
                        )
                        if changed:
                            assert (
                                state.available is None
                                and not state.safe_queue
                                and not state.safe_terminal
                            )
                            refused = public_call(
                                [
                                    "message",
                                    "TASK026_REWIND_MUST_NOT_SEND",
                                    "--target",
                                    str(target.path),
                                    "--timeout",
                                    "1s",
                                ],
                                work,
                                environment,
                            )
                            assert refused.returncode != 0
                            report["rewind_outcome"].update(
                                message_exit=refused.returncode, message_refused=True
                            )
                        else:
                            report["rewind_outcome"]["message_not_attempted"] = (
                                "no extra model turn required for identity observation"
                            )
                        synced = public_call(
                            ["sync", "--target", str(target.path)], work, environment
                        )
                        report["rewind_outcome"]["sync_exit"] = synced.returncode
                        assert canonical_events(target, environment) == report["canonical_baseline"]
                        assert read_registration(target) == report["original_descriptor"]
                        assert provider.main == 1
                        report["rewind_observed"] = True
                        if expected:
                            raw = b"\x7f" * len(expected)
                            assert os.write(view.master, raw) == len(raw)
                            report["own_rewind_prefill_erased"] = True
                        phase = "exit"
                        continue
                    if phase == "exit":
                        cursor = read_cursor(view.renderer, report)
                        if view.renderer.capture() != frame:
                            continue
                        if inspect_composer(frame, cursor, view.output, "")[
                            "verified"
                        ] and not lifecycle.get("exit_eof"):
                            lifecycle["exit_eof"] = True
                            assert os.write(view.master, b"\x04") == 1
                        elif (
                            lifecycle.get("exit_eof")
                            and not lifecycle.get("exit_confirm")
                            and "press ctrl+d again to exit" in frame
                        ):
                            assert psutil.Process(view.pid).create_time() == view.birth
                            lifecycle["exit_confirm"] = True
                            assert os.write(view.master, b"\x04") == 1
                        continue
                    if phase != "seed":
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
                    action = (
                        None
                        if lifecycle.get("exit_eof")
                        else submit_step(view, frame, cursor, provider, submission, os.write)
                    )
                    if action:
                        report["actions"].append(action)
                if provider.refused.is_set():
                    raise RuntimeError("strict provider refused unexpected request")
            report["last_frame"] = diagnostic(latest)
            report["exit_before_fixture_cleanup"] = view.status
            if view.status == 0:
                assert report.get("rewind_observed") is True
                assert not same_process(view.pid, view.birth)
                assert read_registration(target) == report["original_descriptor"]
                assert canonical_events(target, environment) == report["canonical_baseline"]
                lifecycle["direct_native_exit_zero"] = True
                lifecycle["old_descriptor_unchanged"] = True
                lifecycle["no_automatic_finalization_claim"] = True
        except Exception as error:
            report.update(failure_details(error, environment))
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
                "fixed_auxiliary": provider.fixed_auxiliary,
            }
    # No raw terminal/native log/profile/token/transcript/DB contents exported.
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
        if completed_lifecycle(report) and not report.get("error_type") and not provider.rejected
        else 1
    )


def completed_lifecycle(report):
    return (
        report.get("rewind_observed") is True
        and report.get("rewind_selected_prompt_verified") is True
        and report.get("provider", {}).get("main") == 1
        and not report.get("provider", {}).get("rejected")
        and report.get("lifecycle", {}).get("direct_native_exit_zero") is True
        and report.get("forced") is False
        and report.get("exit_before_fixture_cleanup") == 0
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
        "observation": "one_actual_native_rewind_identity_observation",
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
        delivered = completed_lifecycle(observation)
        report.update(
            controller_exit=result.returncode,
            trace_bytes=len(raw),
            trace_complete=complete,
            audit_status="passed" if complete else "incomplete",
            native_send_attempted=bool(observation.get("native_send", {}).get("attempted")),
            completed_send_turn=delivered,
            direct_native_identity_case_completed=delivered,
            rewind_observation_verified=delivered,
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
