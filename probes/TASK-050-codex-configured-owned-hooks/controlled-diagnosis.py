"""Synthetic hook contexts and ordinary Python PTY; no Native or owner access."""
import io
import json
import os
import pty
import subprocess
import sys
import tempfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from git_harness.diagnostics import run_with_diagnostics
from git_harness.harnesses.codex import registration as hook
from git_harness.processes import ProcessIdentity
from git_harness.session import Target

SID = "10000000-0000-4000-8000-000000000001"
result = {"owner_state_accessed": False, "native_client_invoked": False}
with tempfile.TemporaryDirectory(prefix="gh-task050-controlled-") as directory:
    root = Path(directory).resolve()
    target = Target(root / "selected.json", root)
    environment = {"HOME": str(root), "CODEX_HOME": str(root / ".codex"), hook.REGISTRATION: str(target.path)}
    payload = {"hook_event_name": "SessionStart", "session_id": SID, "cwd": str(root), "source": "startup", "transcript_path": str(root / ".codex/sessions/synthetic.jsonl")}
    process = object()
    modes = {"embedded": [sys.executable, "--no-daemon"], "app_server": [sys.executable, "app-server", "--listen", "unix:///tmp/synthetic-not-opened.sock"], "remote_tui": [sys.executable, "--remote", "unix:///tmp/synthetic-not-opened.sock"]}
    result["mode_classifier"] = {name: hook._mode(argv, SID, "startup") for name, argv in modes.items()}
    result["synthetic_hook_entries"] = {}
    for name in ("app_server", "remote_tui"):
        facts = (ProcessIdentity(os.getpid(), 1.0), os.getuid(), Path(sys.executable), tuple(modes[name]), root, environment)
        output, errors = io.StringIO(), io.StringIO()
        with patch.dict(os.environ, environment, clear=True), patch.object(hook, "_parent", return_value=process), patch.object(hook, "_snapshot", return_value=facts), patch.object(hook, "process_alive", return_value=True), patch.object(hook, "_supported_platform", return_value=True), patch.object(hook, "register", side_effect=AssertionError("unexpected mutation")), patch.object(hook.sys, "stdin", io.TextIOWrapper(io.BytesIO(json.dumps(payload).encode()))), redirect_stdout(output), redirect_stderr(errors):
            code = hook.main()
        result["synthetic_hook_entries"][name] = {"exit": code, "stdout_empty": not output.getvalue(), "fixed_refusal": errors.getvalue() == "git-harness: Codex hook registration refused\n", "target_created": target.path.exists()}
    errors = io.StringIO()
    with patch.object(hook.sys, "stdin", io.TextIOWrapper(io.BytesIO(b'{"hook_event_name":"SessionEnd"}'))), redirect_stderr(errors):
        code = hook.main()
    result["unpaired_end"] = {"exit": code, "history_sync_refused": "history sync refused" in errors.getvalue(), "trigger_stop_refused": "trigger stop refused" in errors.getvalue()}
    script = r'''
import os,subprocess,sys
from git_harness.harnesses.codex import launch,registration
from git_harness.harnesses.codex.history import _warn_fields
selected,cwd=sys.argv[1:]
os.environ[registration.REGISTRATION]=selected
def run(*args):
    assert os.isatty(2)
    _warn_fields({"synthetic_added_field":True},set(),operation="thread/read")
    os.write(2,b"HELPER_DIRECT_FD2\n")
    subprocess.run([sys.executable,"-I","-c","import os;assert os.isatty(2);os.write(2,b'CHILD_FD2\\n')"],check=True)
    return 0
launch.run=run
raise SystemExit(launch.main([selected,cwd,""]))
'''
    master, slave = pty.openpty()
    def operation():
        print("CORE_PY_WARNING", file=sys.stderr)
        child = subprocess.run([sys.executable, "-I", "-c", script, str(target.path), str(root)], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=slave)
        result["child_stdout_empty"] = not child.stdout
        return child.returncode
    try:
        code = run_with_diagnostics(target, operation)
        os.set_blocking(master, False)
        terminal = bytearray()
        while True:
            try:
                chunk = os.read(master, 65536)
            except OSError as error:
                break
            if not chunk:
                break
            terminal.extend(chunk)
        diagnostic = (target.runtime_directory / "diagnostics.log").read_text()
        result["exec_diagnostic_boundary"] = {"exit": code, "core_warning_in_sink": "CORE_PY_WARNING" in diagnostic, "helper_warning_in_sink": "synthetic_added_field" in diagnostic, "helper_warning_escaped_to_pty": b"synthetic_added_field" in terminal, "direct_fd2_in_pty": b"HELPER_DIRECT_FD2" in terminal, "child_fd2_in_pty": b"CHILD_FD2" in terminal, "native_fd2_redirected": False}
    finally:
        if slave is not None:
            os.close(slave)
        os.close(master)
print(json.dumps(result, indent=2))
