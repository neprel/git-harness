"""Finite private-Docker inspection; importing this file never launches Native."""

import contextlib
import fcntl
import hashlib
import json
import os
import platform
import pty
import resource
import select
import shlex
import signal
import struct
import subprocess
import sys
import termios
import time
from pathlib import Path

PIN = "30fad8ef4f3c725f52933c111aaea17c601b9a775873369a6c08ed472cd36b64"
CLIENT = Path("/opt/task026/agy")
OUTPUT = Path("/task026-evidence")
ROOT = Path("/tmp/task026-private")


def private_native_guard():
    assert sys.platform == "linux" and platform.machine() == "aarch64"
    assert Path("/.dockerenv").is_file()
    assert hashlib.sha256(CLIENT.read_bytes()).hexdigest() == PIN


def verify_inputs(root):
    manifest = json.loads((root / "probes/TASK-026/inspection-manifest.json").read_text())
    for name, expected in manifest["inputs"].items():
        assert hashlib.sha256((root / name).read_bytes()).hexdigest() == expected, name


def hook():
    """Export only event/identity metadata, never native CSRF values or user input."""
    raw = sys.stdin.buffer.read(65537)
    assert len(raw) <= 65536
    payload = json.loads(raw)
    record = {
        key: payload.get(key)
        for key in ("conversationId", "workspacePaths", "transcriptPath", "artifactDirectoryPath")
    }
    record.update(event=sys.argv[2], pid=os.getpid(), ppid=os.getppid())
    record["native_env_present"] = {
        key: bool(os.environ.get(key))
        for key in ("ANTIGRAVITY_LS_ADDRESS", "ANTIGRAVITY_CSRF_TOKEN", "ANTIGRAVITY_AGENTAPI_EXE")
    }
    assert len(list(OUTPUT.glob("hook-*.json"))) < 8
    destination = OUTPUT / f"hook-{record['event']}-{record['pid']}.json"
    destination.write_text(json.dumps(record, indent=2))
    print("{}")


def reap(process):
    """Only the new session/group created by this inspection command."""
    forced = process.poll() is None
    with contextlib.suppress(ProcessLookupError):
        os.killpg(process.pid, signal.SIGTERM)
    try:
        process.wait(timeout=1)
    except subprocess.TimeoutExpired:
        os.killpg(process.pid, signal.SIGKILL)
        process.wait(timeout=2)
    # Also remove any descendants whose leader has already exited.
    with contextlib.suppress(ProcessLookupError):
        os.killpg(process.pid, signal.SIGKILL)
    return forced


def help_command(arguments, environment, index):
    (OUTPUT / f"attempt-help-{index}.json").write_text(json.dumps({"arguments": arguments}))
    prefix = ROOT / f"help-{index}"
    with prefix.with_suffix(".out").open("wb") as out, prefix.with_suffix(".err").open("wb") as err:
        process = subprocess.Popen(
            [str(CLIENT), *arguments],
            cwd=ROOT / "work",
            env=environment,
            stdin=subprocess.DEVNULL,
            stdout=out,
            stderr=err,
            start_new_session=True,
        )
        timed_out = False
        try:
            process.wait(timeout=8)
        except subprocess.TimeoutExpired:
            timed_out = True
        finally:
            forced = reap(process)
    record = dict(arguments=arguments, exit=process.returncode, timeout=timed_out, forced=forced)
    # Help is from an empty private profile, but still suppress any token-bearing
    # line before export. No raw native stderr/profile is copied to the host.
    for suffix in ("out", "err"):
        raw = prefix.with_suffix("." + suffix).read_bytes()
        record[suffix] = dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
        if len(raw) >= 2 * 1024 * 1024:
            record["output_limit_hit"] = True
        text = raw.decode("utf-8", errors="replace")
        filtered = "\n".join(
            "[token-bearing line omitted]"
            if "csrf" in line.lower() or "token=" in line.lower()
            else line
            for line in text.splitlines()
        )
        (OUTPUT / f"help-{index}.{suffix}.txt").write_text(filtered)
    return record


def terminal(environment):
    """One ordinary PTY, no prompt; one EOF control character, no retry."""
    import psutil

    (OUTPUT / "attempt-tui.json").write_text(json.dumps({"arguments": []}))
    master, slave = pty.openpty()
    fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 40, 120, 0, 0))
    process = subprocess.Popen(
        [str(CLIENT)],
        cwd=ROOT / "work",
        env=environment,
        stdin=slave,
        stdout=slave,
        stderr=slave,
        start_new_session=True,
        preexec_fn=lambda: fcntl.ioctl(slave, termios.TIOCSCTTY, 0),
    )
    os.close(slave)
    raw, listeners = bytearray(), []
    birth = None
    eof_sent = False
    started = time.monotonic()
    try:
        with contextlib.suppress(psutil.NoSuchProcess):
            birth = psutil.Process(process.pid).create_time()
        while process.poll() is None and time.monotonic() - started < 12:
            if select.select([master], [], [], 0.05)[0]:
                try:
                    chunk = os.read(master, 4096)
                except OSError:
                    break
                raw.extend(chunk)
                if len(raw) > 65536:
                    raise ValueError("terminal output bound exceeded")
            if not eof_sent and time.monotonic() - started >= 6:
                native = psutil.Process(process.pid)
                assert native.create_time() == birth
                listeners = [
                    {"family": int(row.family), "address": list(row.laddr)}
                    for row in native.net_connections(kind="inet")
                    if row.status == psutil.CONN_LISTEN
                ]
                os.write(master, b"\x04")
                eof_sent = True
    finally:
        forced = reap(process)
        os.close(master)
    return dict(
        pid=process.pid,
        birth=birth,
        exit=process.returncode,
        forced=forced,
        eof_sent=eof_sent,
        output_bytes=len(raw),
        output_sha256=hashlib.sha256(raw).hexdigest(),
        listeners=listeners,
    )


def controller():
    private_native_guard()
    resource.setrlimit(resource.RLIMIT_FSIZE, (2 * 1024 * 1024, 2 * 1024 * 1024))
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
    )
    report = {"acceptance": False, "help": [], "tui": None}
    (OUTPUT / "inspection.json").write_text(json.dumps(report))
    for index, arguments in enumerate((["--help"], ["agentapi", "--help"])):
        report["help"].append(help_command(arguments, environment, index))
        (OUTPUT / "inspection.json").write_text(json.dumps(report, indent=2))
        if (
            report["help"][-1]["timeout"]
            or report["help"][-1]["forced"]
            or report["help"][-1].get("output_limit_hit")
        ):
            return 1
    # Native nonzero help is a result, not authority to guess another command.
    # Only perform the optional normal startup after --help has completed zero.
    if report["help"][0]["exit"] == 0:
        settings = ROOT / "home/.gemini/antigravity-cli/settings.json"
        settings.parent.mkdir(parents=True, exist_ok=True)
        settings.write_text(json.dumps({"modelProvider": "gemini"}))
        environment.update(
            GEMINI_API_KEY="task026-local-dummy", GOOGLE_GEMINI_BASE_URL="http://127.0.0.1:9"
        )
        hooks = ROOT / "work/.agents/hooks.json"
        hooks.parent.mkdir()
        command = "exec " + shlex.join([sys.executable, "-I", "-B", str(Path(__file__)), "--hook"])
        hooks.write_text(
            json.dumps(
                {
                    "task026-observe": {
                        event: [{"type": "command", "command": command + " " + event, "timeout": 2}]
                        for event in ("SessionStart", "Stop")
                    }
                }
            )
        )
        report["tui"] = terminal(environment)
    # Names/sizes only; never copy profiles, tokens, transcripts or DB rows.
    report["files"] = [
        {"path": str(path.relative_to(ROOT)), "bytes": path.stat().st_size}
        for path in sorted(ROOT.rglob("*"))
        if path.is_file()
    ]
    assert len(report["files"]) <= 128, "private file metadata bound exceeded"
    (OUTPUT / "inspection.json").write_text(json.dumps(report, indent=2))
    return int(bool((report["tui"] or {}).get("forced")))


def capsule():
    private_native_guard()
    verify_inputs(Path("/workspace"))
    assert not OUTPUT.exists() and not ROOT.exists()
    OUTPUT.mkdir(mode=0o700)
    resource.setrlimit(resource.RLIMIT_FSIZE, (2 * 1024 * 1024, 2 * 1024 * 1024))
    sys.path.insert(0, "/workspace/works")
    from tests.support.native_isolation import enable_loopback, run_audited_client

    enable_loopback()
    result = run_audited_client(
        [sys.executable, "-I", "-B", str(Path(__file__)), "--controller"],
        environment={"PATH": "/workspace/works/.venv/bin:/usr/bin:/bin", "HOME": "/tmp"},
        cwd=Path("/tmp"),
        trace=OUTPUT / "network.trace",
        strace="/usr/bin/strace",
        timeout=40,
    )
    (OUTPUT / "capsule.json").write_text(
        json.dumps(
            {
                "acceptance": False,
                "controller_exit": result.returncode,
                "controller_stdout_bytes": len(result.stdout),
                "controller_stderr_bytes": len(result.stderr),
                "native_command_limit": 3,
                "prompt_inputs": 0,
                "model_responses": 0,
            },
            indent=2,
        )
    )
    return result.returncode


if __name__ == "__main__":
    if sys.argv[1:] == ["--capsule"]:
        raise SystemExit(capsule())
    if sys.argv[1:] == ["--controller"]:
        raise SystemExit(controller())
    if len(sys.argv) == 3 and sys.argv[1] == "--hook" and sys.argv[2] in {"SessionStart", "Stop"}:
        hook()
    else:
        raise SystemExit("explicit private capsule mode required")
