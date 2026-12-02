"""Private Linux capsule. This module never executes native code on import."""

import hashlib
import json
import platform
import re
import shlex
import socket
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import git_harness

sys.path.insert(0, "/workspace/works")
sys.path.insert(0, str(Path(__file__).parent))
from observation_fixture import AUTH_HOST, HOST, ROOT, fixture  # noqa: E402

from tests.support.native_isolation import enable_loopback, run_audited_client  # noqa: E402
from tests.support.workspace import Workspace  # noqa: E402

OUTPUT = Path("/task027-evidence")
PIN = "cfb9dc1332fb6f92a683f835823e91b3179a803398ca7852cd2381a3cb1dea3b"


def ordering(trace, child, parent):
    """Normalize only process/EOF counts and timestamps, not memory/read buffers."""
    events = []
    for line in trace.splitlines():
        match = re.match(r"\s*(\d+)\s+(\d+\.\d+)\s+(.+)", line)
        if not match or int(match[1]) not in {child, parent}:
            continue
        call = match[3]
        kind = None
        if re.search(r"read\((?:0|0x0),.*\)\s+=\s+(?:0|0x0)\s*$", call):
            kind = "stdin-eof"
        elif "--- SIGTERM" in call:
            kind = "SIGTERM"
        elif "exit_group(" in call or "+++ exited" in call or "+++ killed" in call:
            kind = "process-exit"
        if kind:
            events.append({"pid": int(match[1]), "time": match[2], "event": kind})
    return events


def lifecycle_ordering(trace, state):
    """Actual sampled managed PID plus content-free syscall timing, never an ack."""
    hooks = state.get("managed_hook_processes", {})
    assert len(hooks) == 1, "one actual managed End invocation must be sampled"
    hook = next(iter(hooks.values()))
    parent = state["original_owner"]["process"]["pid"]
    from git_harness.harnesses.claude.channel import endpoint

    _, child, _ = endpoint(state["channel_endpoint"])
    assert hook["ppid"] == parent
    rows = []
    for line in trace.splitlines():
        match = re.match(r"\s*(\d+)\s+(\d+\.\d+)\s+(.+)", line)
        if match and int(match[1]) in {hook["pid"], parent, child}:
            call = match[3]
            if "execve(" in call:
                event = "exec-attempt"
            elif "exit_group(0)" in call or "+++ exited with 0 +++" in call:
                event = "exit-zero"
            elif "+++ killed" in call:
                event = "signal-death"
            else:
                continue
            rows.append({"pid": int(match[1]), "time": float(match[2]), "event": event})
    start = min(
        row["time"] for row in rows if row["pid"] == hook["pid"] and row["event"] == "exec-attempt"
    )
    end = min(
        row["time"] for row in rows if row["pid"] == hook["pid"] and row["event"] == "exit-zero"
    )
    child_end = min(
        row["time"]
        for row in rows
        if row["pid"] == child and row["event"] in {"exit-zero", "signal-death"}
    )
    parent_end = min(
        row["time"] for row in rows if row["pid"] == parent and row["event"] == "exit-zero"
    )
    assert child_end < start < end < parent_end
    assert start * 1e9 >= state["exit_submitted_ns"]
    assert 0 < end - start < 3, "managed End exceeded native3s deadline"
    return {
        "managed_hook": hook,
        "events": rows,
        "duration_seconds": end - start,
        "child_dead_before_managed_end": True,
        "managed_exit_zero": True,
        "normal_parent_exit_after_hook": True,
        "stdin_eof": "not inferred",
    }


def main():
    assert (
        sys.platform == "linux"
        and platform.machine() == "aarch64"
        and Path("/.dockerenv").is_file()
    )
    package = Path(git_harness.__file__).resolve().parent
    assert ".venv/lib/" in str(package), "installed wheel required"
    frozen = json.loads(Path(__file__).with_name("observation-manifest.json").read_text())
    runtime = {
        str(path.relative_to(package)): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in package.rglob("*")
        if path.suffix in {".py", ".ts"}
    }
    assert runtime == frozen["runtime"], "runtime differs from exact reviewed wheel"
    manifest = json.loads(Path("/opt/native/manifest.json").read_text())
    client = Path(manifest["clients"]["claude"]["executable"])
    assert manifest["clients"]["claude"]["version"] == "2.1.295"
    assert hashlib.sha256(client.read_bytes()).hexdigest() == PIN
    assert not ROOT.exists()
    ROOT.mkdir(mode=0o700)
    workspace = Workspace(ROOT)
    environment = workspace.environment
    environment.update(
        PATH=str(Path(sys.executable).parent) + ":/usr/local/bin:/usr/bin:/bin",
        TERM="xterm-256color",
        LANG="C.UTF-8",
        LC_ALL="C.UTF-8",
        ANTHROPIC_API_KEY="local-dummy",
        GIT_HARNESS_DIR="selected",
        GIT_HARNESS_FILE="channel.json",
        NODE_EXTRA_CA_CERTS="/fixture-tls/ca.pem",
        DISABLE_AUTOUPDATER="1",
        CLAUDE_CODE_DISABLE_OFFICIAL_MARKETPLACE_AUTOINSTALL="1",
    )
    # No traffic/privacy opt-out: it can disable the normal rollout fetch.
    assert all(
        name not in environment
        for name in (
            "DISABLE_GROWTHBOOK",
            "DISABLE_TELEMETRY",
            "DO_NOT_TRACK",
            "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC",
            "CLAUDE_INTERNAL_FC_OVERRIDES",
            "NODE_TLS_REJECT_UNAUTHORIZED",
            "ANTHROPIC_BASE_URL",
            "TMUX",
            "TMUX_PANE",
        )
    )
    report = {
        "kind": "observation",
        "acceptance": False,
        "workers_bound": 1,
        "timers_bound": 1,
        "runtime": runtime,
        "client_sha256": PIN,
        "model_bound": {"main": 1, "title": 1},
        "automatic_direct_cleanup": "corrected candidate, asserted before manual sync",
    }
    settings = workspace.work / ".claude/settings.json"
    settings.parent.mkdir()
    hook = "exec " + shlex.join(
        [sys.executable, "-I", "-B", str(Path(__file__).with_name("observation_hook.py"))]
    )
    settings.write_text(
        json.dumps(
            {
                "env": {"TASK027_USER_SETTING": "preserve"},
                "hooks": {
                    "SessionEnd": [{"hooks": [{"type": "command", "command": hook, "timeout": 3}]}]
                },
            }
        )
    )
    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.base import ConfigureRequest
    from git_harness.invocation import installed_invocation

    HARNESSES["claude"].configure(
        ConfigureRequest(workspace.work, workspace.work, environment, installed_invocation())
    )
    configured = json.loads(settings.read_text())
    assert configured["env"]["TASK027_USER_SETTING"] == "preserve"
    assert configured["hooks"]["SessionEnd"][0]["hooks"][0]["command"] == hook
    assert all(socket.gethostbyname(host) == "127.0.0.1" for host in (HOST, AUTH_HOST)), (
        "only private canonical-host mappings allowed"
    )
    enable_loopback()
    proxy_rows = []

    class RejectProxy(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def reject(self):
            proxy_rows.append({"method": self.command, "destination": self.path, "status": 503})
            if len(proxy_rows) > 4:
                OUTPUT.joinpath("unexpected-request").touch()
            self.close_connection = True
            self.send_error(503, "private fixture does not resolve or forward")

        do_CONNECT = do_GET = do_POST = reject

    proxy = ThreadingHTTPServer(("127.0.0.1", 0), RejectProxy)
    proxy_thread = threading.Thread(target=proxy.serve_forever, kwargs={"poll_interval": 0.02})
    proxy_thread.start()
    url = f"http://127.0.0.1:{proxy.server_port}"
    environment.update(
        {
            key: url
            for key in (
                "HTTP_PROXY",
                "HTTPS_PROXY",
                "ALL_PROXY",
                "http_proxy",
                "https_proxy",
                "all_proxy",
            )
        }
    )
    environment.update(
        NO_PROXY=HOST + "," + AUTH_HOST + ",127.0.0.1,localhost,::1",
        no_proxy=HOST + "," + AUTH_HOST + ",127.0.0.1,localhost,::1",
    )
    wire = json.loads(Path("/workspace/works/tests/native/claude/wire.json").read_text())
    server = None
    try:
        with fixture(
            OUTPUT, wire, Path("/fixture-tls/server.pem"), Path("/fixture-tls/server.key")
        ) as server:
            result = run_audited_client(
                [
                    sys.executable,
                    "-I",
                    "-B",
                    str(Path(__file__).with_name("observation_controller.py")),
                    str(OUTPUT),
                    str(client),
                ],
                environment=environment,
                cwd=workspace.work,
                trace=OUTPUT / "observation.trace",
                strace=str(Path(__file__).with_name("observation_strace.py")),
                timeout=200,
            )
            OUTPUT.joinpath("controller.stdout").write_bytes(result.stdout)
            OUTPUT.joinpath("controller.stderr").write_bytes(result.stderr)
            report["controller_exit"] = result.returncode
            assert result.returncode == 0, "observation controller failed"
            assert (
                server.counts["main"] == 1
                and server.counts["eval"] >= 1
                and server.counts["policy"] >= 1
                and server.counts["api_hello"] == server.counts["oauth_hello"] == 1
                and 1 <= server.counts["event_ack"] <= 16
                and server.counts["settings_absent"] == 1
            )
            assert not server.rejections and not OUTPUT.joinpath("unexpected-request").exists()
            state = json.loads(OUTPUT.joinpath("controller.json").read_text())
            from git_harness.harnesses.claude.channel import endpoint

            _, child, _ = endpoint(state["channel_endpoint"])
            report["managed_lifecycle"] = lifecycle_ordering(
                OUTPUT.joinpath("observation.trace").read_text(), state
            )
            report["ordering"] = ordering(
                OUTPUT.joinpath("observation.trace").read_text(),
                child,
                state["original_owner"]["process"]["pid"],
            )
            hooks = OUTPUT.joinpath("hook-events.jsonl")
            assert hooks.exists(), "normal SessionEnd hook observation missing"
            report["hook_events"] = [json.loads(line) for line in hooks.read_text().splitlines()]
            report["result"] = "observation-complete"
    except Exception as error:
        report.update(result="failed", error=repr(error))
    finally:
        if server is not None:
            report.update(http_counts=server.counts, rejections=server.rejections)
        proxy.shutdown()
        proxy.server_close()
        proxy_thread.join(timeout=3)
        report["proxy_rejections"] = proxy_rows
        OUTPUT.joinpath("capsule.json").write_text(json.dumps(report, indent=2))
    return 0 if report.get("result") == "observation-complete" else 1


if __name__ == "__main__":
    raise SystemExit(main())
