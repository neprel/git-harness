"""Ordinary Python/sh only: exec transparency, post-ready stderr, pipe vs root."""

import json
import os
import selectors
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import psutil

sys.path.insert(0, str(Path.cwd()))
from git_harness.harnesses import HARNESSES
from git_harness.harnesses.base import ConfigureRequest
from git_harness.harnesses.claude import channel_wire
from git_harness.invocation import installed_invocation

results = {}
with tempfile.TemporaryDirectory(prefix="TASK028-private-capture-") as temporary:
    root = Path(temporary).resolve()
    work = root / "work"
    work.mkdir()
    env = {
        "HOME": str(root / "home"),
        "PATH": "/usr/bin:/bin",
        "LANG": "C.UTF-8",
        "TASK028_CAPTURE_MARKER": "ordinary-controlled",
    }
    Path(env["HOME"]).mkdir()
    request = ConfigureRequest(work, work, env, installed_invocation())
    HARNESSES["claude"].configure(request)
    path = work / ".mcp.json"
    configured = json.loads(path.read_text())
    entry = configured["mcpServers"]["git-harness"]
    assert set(entry) == {"type", "command", "args"} and len(entry["args"]) == 7
    original = [entry["command"], *entry["args"]]
    before = path.read_bytes()
    HARNESSES["claude"].configure(request)
    assert path.read_bytes() == before

    capture = root / "helper.stderr"
    capture.touch(mode=0o600, exist_ok=False)
    redirect = ["/bin/sh", "-c", 'exec "$@" 2>"$0"', str(capture), *original]
    # This is a proposal-only transient fixture entry, never production config.
    entry["command"], entry["args"] = redirect[0], redirect[1:]
    path.write_text(json.dumps(configured))
    child = subprocess.Popen(
        redirect,
        cwd=work,
        env=env,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    process = psutil.Process(child.pid)
    birth = process.create_time()
    try:
        initialize = channel_wire.frame(
            dict(
                jsonrpc="2.0",
                id=1,
                method="initialize",
                params=dict(
                    protocolVersion=channel_wire.VERSION,
                    capabilities={},
                    clientInfo=dict(name="ordinary-counter", version="1"),
                ),
            )
        )
        child.stdin.write(initialize)
        child.stdin.flush()
        with selectors.DefaultSelector() as selector:
            selector.register(child.stdout, selectors.EVENT_READ)
            assert selector.select(3), "guarded ordinary MCP initialize did not answer"
        response = json.loads(child.stdout.readline())
        assert response["id"] == 1 and response["result"]["serverInfo"]["name"] == channel_wire.NAME
        assert process.pid == child.pid and process.ppid() == os.getpid()
        assert process.create_time() == birth
        assert process.cmdline() == original
        assert Path(process.cwd()) == work
        assert process.environ()["TASK028_CAPTURE_MARKER"] == env["TASK028_CAPTURE_MARKER"]
        child.stdin.write(
            channel_wire.frame(dict(jsonrpc="2.0", method="notifications/initialized"))
        )
        child.stdin.flush()
        child.wait(timeout=3)
        child.stdin.close()
        remainder = child.stdout.read()
        launcher_stderr = child.stderr.read()
        captured = capture.read_bytes()
        assert child.returncode == 1 and remainder == b"" and launcher_stderr == b""
        assert captured == b"git-harness: Claude channel parent/publication is unverified\n"
        assert capture.stat().st_mode & 0o777 == 0o600
        results["exec"] = dict(
            same_allocated_pid=True,
            same_birth=True,
            native_parent_role=False,
            same_ordinary_ppid=True,
            final_argv_exact_original_guard=True,
            cwd_environment_same=True,
            stdin_initialize_processed=True,
            stdout_only_original_MCP_response=True,
            post_ready_existing_warning_captured=True,
            stderr_private_0600=True,
            installed_configuration_verified_before_redirect=True,
            transient_wrapper_not_product_managed_shape=True,
            native_client_invocations=0,
        )
    finally:
        if child.poll() is None:
            child.kill()
        child.wait(timeout=3)
        for stream in (child.stdin, child.stdout, child.stderr):
            stream.close()

    # Root exits but its ordinary descendant retains stdout/stderr. Exact same
    # arguments/stdin/cwd/env/group; only PIPE vs private file descriptors differ.
    script = """import subprocess,sys,json,os
from pathlib import Path
p=subprocess.Popen([sys.executable,"-I","-B","-c","import time;time.sleep(8)"])
Path(sys.argv[1]).write_text(str(p.pid))
sys.stdout.write("ROOT-DONE\\r\\n");sys.stdout.flush()
sys.stderr.write("ROOT-ERR\\r\\n");sys.stderr.flush()
"""

    def cleanup(pidfile):
        process = psutil.Process(int(pidfile.read_text()))
        process.terminate()
        try:
            process.wait(timeout=3)
        except psutil.TimeoutExpired:
            process.kill()
            process.wait(timeout=3)
        return not process.is_running()

    for file_mode in (False, True):
        pidfile = root / ("file-child" if file_mode else "pipe-child")
        argv = [sys.executable, "-I", "-B", "-c", script, str(pidfile)]
        try:
            if not file_mode:
                try:
                    subprocess.run(
                        argv,
                        input="",
                        capture_output=True,
                        text=True,
                        cwd=work,
                        env=env,
                        timeout=0.3,
                        check=False,
                    )
                    raise AssertionError("inherited PIPE unexpectedly completed")
                except subprocess.TimeoutExpired as error:
                    assert error.output == b"ROOT-DONE\r\n" and error.stderr == b"ROOT-ERR\r\n"
                    results["pipe"] = dict(
                        timeout_despite_completed_root=True,
                        partial_output_preserved=True,
                        descendant_alive=True,
                    )
            else:
                with (
                    tempfile.TemporaryFile(dir=work) as out,
                    tempfile.TemporaryFile(dir=work) as err,
                ):
                    completed = subprocess.run(
                        argv,
                        input="",
                        text=True,
                        stdout=out,
                        stderr=err,
                        cwd=work,
                        env=env,
                        timeout=0.3,
                        check=False,
                    )
                    stdout = os.pread(out.fileno(), os.fstat(out.fileno()).st_size, 0)
                    stderr = os.pread(err.fileno(), os.fstat(err.fileno()).st_size, 0)
                assert completed.returncode == 0
                assert stdout == b"ROOT-DONE\r\n" and stderr == b"ROOT-ERR\r\n"
                assert psutil.Process(int(pidfile.read_text())).is_running()
                results["file"] = dict(
                    root_completed=True,
                    same_output_bytes=True,
                    descendant_not_killed=True,
                    no_new_session_or_group_cleanup=True,
                )
        finally:
            if pidfile.exists():
                assert cleanup(pidfile), "ordinary descendant cleanup unverified"

    with tempfile.TemporaryFile(dir=work) as out, tempfile.TemporaryFile(dir=work) as err:
        try:
            subprocess.run(
                [
                    sys.executable,
                    "-I",
                    "-B",
                    "-c",
                    'import sys,time;print("PARTIAL",flush=True);time.sleep(8)',
                ],
                input="",
                text=True,
                stdout=out,
                stderr=err,
                cwd=work,
                env=env,
                timeout=0.3,
                check=False,
            )
            raise AssertionError("live root was not bounded")
        except subprocess.TimeoutExpired:
            assert os.pread(out.fileno(), os.fstat(out.fileno()).st_size, 0) == b"PARTIAL\n"
            results["live_root"] = dict(
                timeout_still_enforced=True,
                partial_snapshot_available=True,
                subprocess_run_root_kill_reap_unchanged=True,
            )
    node = shutil.which("node")
    assert node is not None, "ordinary Node stream counter requires existing runtime"
    sdk = subprocess.run(
        [
            node,
            "-e",
            """
const {PassThrough}=require('node:stream');const s=new PassThrough();let seen='';
const listener=(data)=>seen+=data.toString();s.on('data',listener);s.write('before');
s.off('data',listener);s.resume();s.write('after');s.end();
setImmediate(()=>{if(seen!=='before')process.exit(1);
 console.log(JSON.stringify({temporary_listener_captures_before_only:true,
                            later_stderr_drained_not_captured:true}));});
""",
        ],
        capture_output=True,
        text=True,
        cwd=work,
        env=env,
        timeout=3,
        check=True,
    )
    results["ordinary_node_stream"] = json.loads(sdk.stdout)
print(json.dumps(results, indent=2))
