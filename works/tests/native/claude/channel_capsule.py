"""Current-runtime Channels gate; no frozen package or historical report execution."""

import hashlib
import json
import platform
import shlex
import socket
import sys
import threading
import traceback
from contextlib import suppress
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from tests.native.claude import channel_fixture
from tests.native.claude.channel_tls import certificates, verify_mock
from tests.native.claude.channel_trace import lifecycle_ordering
from tests.native.claude.failure_projection import observe_timeout
from tests.support.provisioning import verify_client


def _redirect_mcp(request, output):
    """Test-only exec redirection AFTER exact installed config verification."""
    from git_harness.harnesses.claude.configuration import channel_edit

    edit = channel_edit(request)
    edit.validate()
    assert edit.action == "unchanged", "verify installed MCP configuration before test redirection"
    data = json.loads(edit.before)
    entry = data["mcpServers"]["git-harness"]
    original = [entry["command"], *entry["args"]]
    capture = output / "mcp-helper.stderr"
    capture.touch(mode=0o600, exist_ok=False)
    entry["command"] = "/bin/sh"
    entry["args"] = ["-c", 'exec "$@" 2>"$0"', str(capture), *original]
    # Intentionally transient/unmanaged; no configure call after this edit.
    edit.path.write_text(json.dumps(data, indent=2) + "\n")


def exercise(
    request, monkeypatch, output, root, *, comparison_plain=False, comparison_capture=False
):
    mac = sys.platform == "darwin" and platform.machine() in {"arm64", "x86_64"}
    assert mac or (
        sys.platform == "linux"
        and platform.machine() == "aarch64"
        and Path("/.dockerenv").is_file()
    ), "Claude Channels requires private Linux ARM Docker or macOS before client lookup"
    # The disposable runner supplies these private names; this capsule never
    # rewrites host DNS/hosts/trust. Refuse before any native client lookup.
    assert all(
        socket.gethostbyname(host) == "127.0.0.1"
        for host in (channel_fixture.HOST, channel_fixture.AUTH_HOST)
    ), "private canonical-host mappings required before client lookup"
    if mac:
        from tests.support.native_isolation import verify_isolation

        isolation = verify_isolation()
    with socket.socket() as listener:
        listener.bind(("0.0.0.0" if mac else "127.0.0.1", 443))
    import git_harness
    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.base import ConfigureRequest
    from git_harness.invocation import installed_invocation
    from tests.support.native_isolation import (
        enable_loopback,
        run_audited_client,
        verify_isolation,
    )
    from tests.support.workspace import Workspace

    output, root = Path(output).resolve(), Path(root).resolve()
    assert not root.exists() and not output.exists()
    output.mkdir()
    report = {
        "scope": "ordinary explicit-opt-in Channels; one MAIN and original timer",
        "native_foreground_limit": 1,
        "workers_limit": 1,
        "timers_limit": 1,
    }
    proxy = proxy_thread = server = None
    proxy_rows = []
    try:
        enable_loopback()
        report["isolation"] = isolation if mac else verify_isolation()
        manifest_path = request.config.getoption("--native-manifest")
        assert request.config.getoption("--native-client") == "claude" and manifest_path
        manifest = json.loads(manifest_path.read_text())
        assert manifest["schema_version"] == 1
        record = manifest["clients"]["claude"]
        verify_client(record)
        output.joinpath("current-client.json").write_text(json.dumps(record, sort_keys=True))
        client = Path(record["executable"])
        report["client_sha256"] = record["sha256"]
        package = Path(git_harness.__file__).resolve().parent
        runtime = {
            str(path.relative_to(package)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in package.rglob("*")
            if path.suffix in {".py", ".ts"}
        }
        report["current_runtime_origin"] = str(package)
        report["current_runtime_hashes"] = runtime
        output.joinpath("current-runtime.json").write_text(json.dumps(runtime, sort_keys=True))
        root.mkdir(mode=0o700)
        workspace = Workspace(root)
        channel_fixture.scope(root)
        tls = root / "tls"
        tls.mkdir(mode=0o700)
        # The portable parent fixture deliberately exposes only its private bin.
        # This private Linux capsule uses the already installed OS test tool.
        with monkeypatch.context() as tools:
            tools.setenv("PATH", "/usr/bin:/bin")
            ca, cert, key = certificates(
                tls, hostnames=(channel_fixture.HOST, channel_fixture.AUTH_HOST)
            )
        environment = workspace.environment
        if comparison_plain or comparison_capture:
            environment["GIT_HARNESS_TASK059_COMPARISON"] = "1"
        environment.update(
            PATH=str(Path(sys.executable).parent) + ":/usr/local/bin:/usr/bin:/bin",
            TERM="xterm-256color",
            LANG="C.UTF-8",
            LC_ALL="C.UTF-8",
            ANTHROPIC_API_KEY="local-dummy",
            GIT_HARNESS_DIR="selected",
            GIT_HARNESS_FILE="channel.json",
            NODE_EXTRA_CA_CERTS=str(ca),
            DISABLE_AUTOUPDATER="1",
            CLAUDE_CODE_DISABLE_OFFICIAL_MARKETPLACE_AUTOINSTALL="1",
            GIT_HARNESS_CHANNEL_CASE_ROOT=str(root),
        )
        if comparison_plain:
            # Direct Channels uses an absolute client; Core resolves this same private client.
            (workspace.bin / "claude").symlink_to(client)
            environment["PATH"] = str(workspace.bin) + ":" + environment["PATH"]
            environment["ANTHROPIC_MODEL"] = json.loads(
                Path(__file__).with_name("wire.json").read_text()
            )["model"]
        assert not any(
            name in environment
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

        settings = workspace.work / ".claude/settings.json"
        settings.parent.mkdir()
        settings.write_text(
            json.dumps(
                {
                    "enabledMcpjsonServers": ["git-harness"],
                    "disabledMcpjsonServers": ["unrelated-server", "git-harness-tools"],
                    "env": {"TASK027_USER_SETTING": "preserve"},
                    "hooks": {
                        "SessionEnd": [
                            {
                                "hooks": [
                                    {"type": "command", "command": "/usr/bin/true", "timeout": 3}
                                ]
                            }
                        ]
                    },
                }
            )
        )
        configuration = ConfigureRequest(
            workspace.work, workspace.work, environment, installed_invocation(module="git_harness")
        )
        HARNESSES["claude"].configure(configuration)
        configured = json.loads(settings.read_text())
        assert configured["enabledMcpjsonServers"] == ["git-harness"]
        assert configured["disabledMcpjsonServers"] == ["unrelated-server", "git-harness-tools"]
        assert "enableAllProjectMcpServers" not in configured
        assert configured["env"]["TASK027_USER_SETTING"] == "preserve"
        assert configured["hooks"]["SessionEnd"][0]["hooks"][0]["command"] == "/usr/bin/true"
        report["configuration_preserved"] = True
        report["fixture_mcp_approval"] = {
            "file": ".claude/settings.json",
            "enabledMcpjsonServers": ["git-harness"],
            "consent_menu_coverage": False,
        }
        if comparison_capture:
            environment["GIT_HARNESS_TASK059_CURRENT_EVIDENCE"] = str(output)
        if mac or comparison_plain or comparison_capture:
            _redirect_mcp(configuration, output)

        class RejectProxy(BaseHTTPRequestHandler):
            def log_message(self, *_):
                pass

            def reject(self):
                proxy_rows.append({"method": self.command, "destination": self.path, "status": 503})
                if len(proxy_rows) > 4:
                    output.joinpath("unexpected-request").touch()
                self.close_connection = True
                self.send_error(503, "private fixture does not resolve or forward")

            do_CONNECT = do_GET = do_POST = do_HEAD = reject

        proxy = ThreadingHTTPServer(("127.0.0.1", 0), RejectProxy)
        proxy_thread = threading.Thread(target=proxy.serve_forever, kwargs={"poll_interval": 0.02})
        proxy_thread.start()
        url = f"http://127.0.0.1:{proxy.server_port}"
        environment.update(
            {
                name: url
                for name in (
                    "HTTP_PROXY",
                    "HTTPS_PROXY",
                    "ALL_PROXY",
                    "http_proxy",
                    "https_proxy",
                    "all_proxy",
                )
            }
        )
        local = channel_fixture.HOST + "," + channel_fixture.AUTH_HOST + ",127.0.0.1,localhost,::1"
        environment.update(NO_PROXY=local, no_proxy=local)
        support = Path(__file__).resolve().parent
        wrapper = workspace.bin / "channel-strace"
        wrapper.write_text(
            "#!/bin/sh\nexec "
            + shlex.join([sys.executable, "-I", "-B", str(support / "channel_strace.py")])
            + ' "$@"\n'
        )
        wrapper.chmod(0o700)
        wire = json.loads((support / "wire.json").read_text())
        with channel_fixture.fixture(output, wire, cert, key, mac_confined=mac) as server:
            try:
                if mac:
                    report["mock_reachability"] = verify_mock(
                        ca,
                        environment,
                        workspace.work,
                        hostnames=(channel_fixture.HOST, channel_fixture.AUTH_HOST),
                    )
                result = run_audited_client(
                    [
                        sys.executable,
                        "-I",
                        "-B",
                        str(
                            support
                            / (
                                "startup_plain_controller.py"
                                if comparison_plain
                                else "channel_controller.py"
                            )
                        ),
                        str(output),
                        str(client),
                        *(
                            ["--progress-report", str(progress)]
                            if not comparison_plain
                            and (
                                progress := request.config.getoption(
                                    "--native-progress-report", default=None
                                )
                            )
                            else []
                        ),
                    ],
                    environment=environment,
                    cwd=workspace.work,
                    trace=output / "channel.trace",
                    strace=None if mac else str(wrapper),
                )
                output.joinpath("controller.stdout").write_bytes(result.stdout)
                output.joinpath("controller.stderr").write_bytes(result.stderr)
                report["controller_exit"] = result.returncode
                state = json.loads(output.joinpath("controller.json").read_text())
                state.setdefault("failure_observation", {}).update(
                    channel_main_after_controller=server.counts["main"],
                    channel_rejects_after_controller=len(server.rejections),
                )
                report["controller"] = state
                assert result.returncode == 0, "current Channels controller failed"
                if comparison_plain:
                    assert state["result"] == "observation-complete"
                    assert not state["forced_fixture_cleanup"] and state["known_native_dead"]
                    assert state["native_tuis"] == 1 and state["workers"] == state["timers"] == 0
                    assert server.counts["main"] == 0 and not server.rejections
                else:
                    assert state["result"] == "observation-complete" and state["native_exit"] == 0
                    assert (
                        not state["forced_fixture_cleanup"] and not state["forced_worker_cleanup"]
                    )
                    assert state["workers"] == state["timers"] == 1
                    assert state["current_runtime_hashes"] == runtime
                    assert server.counts["main"] == 1 and not server.rejections
                    assert not output.joinpath("unexpected-request").exists()
                    if mac:
                        from tests.native.claude.channel_darwin import functional_lifecycle

                        report["managed_lifecycle"] = functional_lifecycle(state)
                    else:
                        linux_lifecycle(output, state, report)
            finally:
                report["http_counts"] = server.counts
                report["rejections"] = server.rejections
                report.setdefault("controller", {}).setdefault("failure_observation", {}).update(
                    channel_fixture.failure_facts(server)
                )
        report["result"] = "passed"
    except Exception as error:
        with suppress(Exception):
            observe_timeout(report.setdefault("controller", {}), error)
        report.update(
            result="failed",
            error=repr(error),
            error_type=type(error).__name__,
            error_line=traceback.extract_tb(error.__traceback__)[-1].lineno,
            error_file=Path(traceback.extract_tb(error.__traceback__)[-1].filename).name,
        )
    finally:
        if proxy is not None:
            proxy.shutdown()
            proxy.server_close()
            proxy_thread.join()
        report["proxy_rejections"] = proxy_rows
        if mac and report.get("result") == "failed":
            with suppress(Exception):
                from tests.native.claude.failure_projection import channel_failure_facts

                report.setdefault("controller", {}).setdefault("failure_observation", {}).update(
                    channel_failure_facts(output / "mcp-helper.stderr")
                )
        from tests.support.native_isolation import record_failure

        report["failure_facts"] = record_failure(output, "claude-channels", report)
        output.joinpath("channel-report.json").write_text(json.dumps(report, indent=2))
    return report


def linux_lifecycle(output, state, report):
    raw_trace = output.joinpath("channel.trace").read_text()
    try:
        report["managed_lifecycle"] = lifecycle_ordering(raw_trace, state)
    except (AssertionError, StopIteration, ValueError):
        from tests.native.claude.channel_trace import trace_rows

        rows = trace_rows(raw_trace)
        parent = state["original_owner"]["process"]["pid"]
        hook = next(iter(state["managed_hook_processes"].values()))["pid"]
        calls = [call for pid, _, call in rows if pid == parent]
        worker = state["timer"]["pid"]
        hook_calls = [call for pid, _, call in rows if pid == hook]
        state["failure_observation"] = {
            "hook_exact_worker_kill": sum(
                call.startswith(f"kill({worker}, SIGTERM") for call in hook_calls
            ),
            "hook_exact_worker_kill_complete": sum(
                call == f"kill({worker}, SIGTERM) = 0" for call in hook_calls
            ),
            "hook_exact_worker_kill_unfinished": sum(
                call.startswith(f"kill({worker}, SIGTERM") and "<unfinished" in call
                for call in hook_calls
            ),
            "hook_kill_resumed_zero": sum(
                call.startswith("<... kill resumed>") and call.endswith("= 0")
                for call in hook_calls
            ),
            "worker_sigterm_from_hook": sum(
                pid == worker and "--- SIGTERM" in call and f"si_pid={hook}" in call
                for pid, _, call in rows
            ),
            "worker_zero_exit": sum(
                pid == worker and "exit_group(0)" in call for pid, _, call in rows
            ),
            "worker_zero_unfinished": sum(
                pid == worker and "exit_group(0 <unfinished ...>" in call for pid, _, call in rows
            ),
            "worker_exit_resumed": sum(
                pid == worker and call.startswith("<... exit_group resumed>")
                for pid, _, call in rows
            ),
            "worker_terminal_zero": sum(
                pid == worker and call == "+++ exited with 0 +++" for pid, _, call in rows
            ),
            "worker_killed_sigterm": sum(
                pid == worker and call == "+++ killed by SIGTERM +++" for pid, _, call in rows
            ),
            "parent_wait_explicit_hook": sum(call.startswith(f"wait4({hook},") for call in calls),
            "parent_wait_unfinished": sum(
                call.startswith("wait4(") and "<unfinished" in call for call in calls
            ),
            "parent_wait_resumed_zero": sum(
                call.startswith("<... wait4 resumed>") and "WEXITSTATUS(s) == 0" in call
                for call in calls
            ),
            "parent_wait_any_child": sum(call.startswith("wait4(-1,") for call in calls),
            "parent_waitid_calls": sum(call.startswith("waitid(") for call in calls),
        }
        raise
