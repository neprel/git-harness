"""Normal initialized-profile sidecar startup; two explicit ordinary phases."""

import hashlib
import json
import os
import re
import resource
import sys
import time
from pathlib import Path

import psutil

sys.path.insert(0, str(Path(__file__).parent))
import right_probe as prior  # noqa: E402
from prompt_probe import complete_trace  # noqa: E402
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

IDENTITY = "task026-startup-observe"


def config_snapshot():
    path = ROOT / "home/.gemini/config/config.json"
    raw = path.read_bytes()
    if len(raw) > 65536:
        raise ValueError("finite Native config required")
    value = json.loads(raw)
    if not isinstance(value, dict) or not isinstance(value.get("sidecars", {}), dict):
        raise ValueError("Native config object required")
    entry = value.get("sidecars", {}).get(IDENTITY, {})
    if not isinstance(entry, dict) or ("enabled" in entry and type(entry["enabled"]) is not bool):
        raise ValueError("Native sidecar entry required")
    return value, {
        "sha256": hashlib.sha256(raw).hexdigest(),
        "entry_present": IDENTITY in value.get("sidecars", {}),
        "enabled": entry.get("enabled"),
    }


def sidecar_configuration():
    identity = "task026-startup-observe"
    directory = ROOT / "home/.gemini/config/sidecars" / identity
    directory.mkdir(parents=True)
    (directory / "sidecar.json").write_text(
        json.dumps(
            {
                "command": sys.executable,
                "args": ["-I", "-B", str(Path(__file__).with_name("sidecar_marker.py"))],
                "restart_policy": "never",
            }
        )
    )
    value, before = config_snapshot()
    value.setdefault("sidecars", {}).setdefault(IDENTITY, {})["enabled"] = True
    config_path = directory.parent.parent / "config.json"
    # Only called after the initialization process has exited normally.
    config_path.write_text(json.dumps(value, ensure_ascii=False, indent=2))

    config = directory.parent.parent / "config.json"
    manifest = directory / "sidecar.json"
    executable = Path(sys.executable)
    marker = Path(__file__).with_name("sidecar_marker.py")
    assert executable.is_file() and os.access(executable, os.X_OK) and marker.is_file()
    return {
        "initialized_config_before": before,
        "configured_home": str(ROOT / "home"),
        "xdg_overrides": {},
        "config_path": str(config),
        "config_sha256": hashlib.sha256(config.read_bytes()).hexdigest(),
        "sidecar_path": str(manifest),
        "sidecar_sha256": hashlib.sha256(manifest.read_bytes()).hexdigest(),
        "enabled_readback": json.loads(config.read_text())["sidecars"][identity]["enabled"],
        "sidecar_readback": json.loads(manifest.read_text()),
        "command_exists": executable.is_file(),
        "command_executable": os.access(executable, os.X_OK),
        "command_resolved": str(executable.resolve()),
        "command_sha256": hashlib.sha256(executable.read_bytes()).hexdigest(),
        "marker_exists": marker.is_file(),
        "marker_sha256": hashlib.sha256(marker.read_bytes()).hexdigest(),
    }


def runtime_logs():
    result = []
    for path in sorted(ROOT.rglob("*")):
        if len(result) == 8:
            break
        if "logs" not in path.parts and path.suffix != ".log":
            continue
        if path.is_symlink() or not path.is_file() or not path.resolve().is_relative_to(ROOT):
            continue
        with path.open("rb") as stream:
            raw = stream.read(65536)
        lines = []
        for line in raw.decode(errors="replace").splitlines()[:512]:
            if re.search(
                r"token|secret|csrf|authorization|bearer|credential|password|key\s*[:=]", line, re.I
            ):
                lines.append("[sensitive line omitted]")
            else:
                lines.append(redact(line)[:512])
        result.append(
            {
                "path": str(path.relative_to(ROOT)),
                "bytes_captured": len(raw),
                "truncated": path.stat().st_size > len(raw),
                "lines": lines,
            }
        )
    return result


def open_evidence(raw, controller_pid):
    result = []
    for line in raw.splitlines():
        if len(result) == 128:
            break
        if not any(call in line for call in ("openat(", "openat2(")):
            continue
        if not any(path in line for path in (str(ROOT / "home/.gemini"), str(ROOT / "config"))):
            continue
        actor = line.split()[0]
        result.append(
            {
                "actor": actor,
                "controller_actor": actor == str(controller_pid),
                "record": line[:2048],
            }
        )
    return result


def capsule():
    guard()
    assert not OUTPUT.exists()
    OUTPUT.mkdir(mode=0o700)
    resource.setrlimit(resource.RLIMIT_FSIZE, (16 * 1024 * 1024,) * 2)
    sys.path.insert(0, "/workspace/works")
    from tests.support.native_isolation import enable_loopback, run_audited_client

    manifest = json.loads(
        Path(__file__).with_name("initialized-sidecar-r1-manifest.json").read_text()
    )
    for name, digest in manifest["inputs"].items():
        assert hashlib.sha256((Path("/workspace") / name).read_bytes()).hexdigest() == digest, name
    enable_loopback()
    tracer = Path(__file__).with_name("file_witness_strace.py")
    tracer.chmod(0o700)
    report = {
        "acceptance": False,
        "observation": "initialized_native_sidecar_startup_only",
        "phases": [],
        "api_invocations": 0,
        "exit": 1,
    }
    try:
        for phase in ("initialize", "configured"):
            trace = OUTPUT / (phase + ".trace")
            result = run_audited_client(
                [sys.executable, "-I", "-B", str(Path(__file__)), "--" + phase],
                environment={"HOME": "/tmp", "PATH": "/workspace/works/.venv/bin:/usr/bin:/bin"},
                cwd=Path("/tmp"),
                trace=trace,
                strace=str(tracer),
                timeout=25,
            )
            observation = json.loads((OUTPUT / (phase + ".json")).read_text())
            raw = trace.read_bytes()
            complete = complete_trace(raw, result.returncode, isinstance(observation, dict))
            provider = observation.get("provider", {})
            zero = (
                provider.get("main") == 0
                and not provider.get("requests")
                and not provider.get("rejected")
                and "error_type" not in observation
            )
            entry = {
                "phase": phase,
                "controller_exit": result.returncode,
                "trace_bytes": len(raw),
                "trace_complete": complete,
                "audit_status": "passed" if complete else "incomplete",
                "zero_model": zero,
                "config_file_opens": open_evidence(
                    raw.decode(errors="replace"), observation.get("controller_pid")
                ),
            }
            report["phases"].append(entry)
            if not complete or not zero:
                break
            if phase == "initialize":
                if not initialization_ready(observation) or result.returncode != 0:
                    break
            else:
                marker = OUTPUT / "sidecar-start.json"
                observed = json.loads(marker.read_text()) if marker.exists() else None
                started = isinstance(observed, dict) and observed.get("origin_verified") is True
                report.update(
                    sidecar=observed,
                    native_sidecar_start_observed=started,
                    exit=0 if started else 1,
                )
    except Exception as error:
        report["error_type"] = type(error).__name__
    OUTPUT.joinpath("capsule.json").write_text(json.dumps(report, indent=2))
    return report["exit"]


def initialization_ready(report):
    return (
        report.get("exit") == 0
        and report.get("forced") is False
        and report.get("submission", {}).get("exit_enter") is True
        and isinstance(report.get("final_config"), dict)
        and "error_type" not in report
    )


def controller(phase):
    guard()
    sys.path[:0] = [str(Path(__file__).parent), "/workspace/works/src", "/workspace/works"]
    from ready_fixture import KEY, SELECTOR, fixture

    from tests.native.claude.channel_controller import View

    resource.setrlimit(resource.RLIMIT_FSIZE, (2 * 1024 * 1024, 2 * 1024 * 1024))
    assert phase in ("initialize", "configured")
    if phase == "initialize":
        assert not ROOT.exists()
        ROOT.mkdir(mode=0o700)
        for name in ("home", "work", "cache", "config", "data", "state", "runtime", "temp"):
            (ROOT / name).mkdir(mode=0o700)
    else:
        previous = json.loads((OUTPUT / "initialize.json").read_text())
        assert initialization_ready(previous)
        try:
            owner = psutil.Process(previous["owner"]["pid"])
        except psutil.NoSuchProcess:
            pass
        else:
            assert owner.create_time() != previous["owner"]["birth"]
        (ROOT / "owner.json").unlink()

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
        if phase == "initialize":
            config.parent.mkdir(parents=True)
            config.write_text(json.dumps(settings()))
        else:
            report["configuration"] = sidecar_configuration()
        report["controller_pid"] = os.getpid()
        try:
            report["stage"] = "spawn"
            view = View(
                [str(CLIENT), "--model", SELECTOR],
                environment,
                ROOT / "work",
            )
            report["owner"] = {"pid": view.pid, "birth": view.birth}
            (ROOT / "owner.json").write_text(json.dumps(report["owner"]))
            until = time.monotonic() + 12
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
                    if "post_init_config" not in report:
                        report["post_init_config"] = config_snapshot()[1]
                    if phase == "initialize" and not submission:
                        if (
                            row.rstrip() == ">"
                            and cursor[0] == 2
                            and paste_active(view.output)
                            and sum(bool(re.match(r"^>(?: |$)", line)) for line in rows) == 1
                        ):
                            assert psutil.Process(view.pid).create_time() == view.birth
                            submission["exit_typed"] = True
                            submission["row"] = cursor[1]
                            if os.write(view.master, b"/exit") != 5:
                                raise OSError("partial exit command; no retry")
                    elif (
                        phase == "initialize"
                        and not submission.get("exit_enter")
                        and row.rstrip() == "> /exit"
                        and cursor[1] == submission["row"]
                        and cursor[0] in (0, 7)
                        and sum(bool(re.match(r"^>(?: |$)", line)) for line in rows) == 1
                    ):
                        assert psutil.Process(view.pid).create_time() == view.birth
                        submission["exit_enter"] = True
                        if os.write(view.master, b"\r") != 1:
                            raise OSError("partial exit submit; no retry")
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
    try:
        report["final_config"] = config_snapshot()[1]
    except (OSError, ValueError):
        report["error_type"] = "ConfigSnapshotFailure"
    report["ordinary_runtime_logs"] = runtime_logs()
    OUTPUT.joinpath(phase + ".json").write_text(json.dumps(report, indent=2))
    return (
        0 if report.get("exit_before_fixture_cleanup") == 0 and not report.get("error_type") else 1
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--capsule"]:
        raise SystemExit(capsule())
    if sys.argv[1:] in (["--initialize"], ["--configured"]):
        prior.install()
        raise SystemExit(controller(sys.argv[1][2:]))
    raise SystemExit("explicit private capsule mode required")
