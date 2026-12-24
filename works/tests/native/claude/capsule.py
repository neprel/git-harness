"""Current-runtime finite ordinary Claude Core gate; installed provenance is separate."""

import hashlib
import json
import platform
import subprocess
import sys
import threading
import time
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from tests.native.claude.channel_fixture import startup
from tests.support.provisioning import verify_client, verify_node

PAYLOAD = "TASK012_CORE_世界\nexact second line"
FIXED = "TASK012_FIXED_REPLY"
RESUME_PAYLOAD = "TASK100_RESUMED_CHANNEL_世界\nexact resumed line"
RESUME_FIXED = "TASK100_RESUMED_CHANNEL_REPLY"
TITLE_TOOLS_PREFIX = (
    "<tools-used-before-summary>unreadable-tools-used-before-summary</tools-used-before-summary>"
)
TITLE_JSON_FORMAT = {
    "type": "json_schema",
    "schema": {
        "type": "object",
        "properties": {"title": {"type": "string"}},
        "required": ["title"],
        "additionalProperties": False,
    },
}


def title_reply(request, *, title="Owned fixture"):
    output = request.get("output_config")
    if output is None or isinstance(output, dict) and output.get("format") is None:
        return title
    if (
        isinstance(output, dict)
        and output.get("format") == TITLE_JSON_FORMAT
        and output["format"]["schema"]["additionalProperties"] is False
    ):
        return json.dumps({"title": title})
    raise ValueError("unrecognized fixed title response format")


def configure_owned_hooks(request):
    """Prepare only owned lifecycle hooks in this fresh private fixture."""
    from git_harness.harnesses.claude.configuration import hook_edit

    unused_mcp = request.config_directory / ".mcp.json"
    assert not unused_mcp.exists() and not unused_mcp.is_symlink()
    edit = hook_edit(request)
    edit.validate()
    edit.apply()
    assert not unused_mcp.exists() and not unused_mcp.is_symlink()


def complete_system_reminder(text):
    return (
        text.count("<system-reminder>") == 1
        and text.count("</system-reminder>") == 1
        and text.rstrip().endswith("</system-reminder>")
    )


def deferred_tools_reminder(block, fixture):
    text = block.get("text", "")
    return text.startswith(fixture["main_context_prefixes"][2]) and complete_system_reminder(text)


def without_project_instructions(blocks, fixture):
    """Allow one complete known native envelope without changing turn context."""
    remaining = []
    seen = False
    for block in blocks:
        text = block.get("text", "") if isinstance(block, dict) else ""
        if isinstance(text, str) and text.startswith(fixture["project_instruction_context_prefix"]):
            if seen or block.get("type") != "text" or not complete_system_reminder(text):
                raise ValueError("unrecognized project instruction envelope")
            seen = True
        else:
            remaining.append(block)
    return remaining


def channel_payload(text):
    return '<channel source="git-harness">\n' + text + "\n</channel>"


def without_channel_context(blocks, fixture):
    remaining, seen = [], False
    for block in blocks:
        text = block.get("text", "") if isinstance(block, dict) else ""
        if isinstance(text, str) and text.startswith(fixture["channel_tool_context_prefix"]):
            if seen or block.get("type") != "text" or not complete_system_reminder(text):
                raise ValueError("unrecognized channel context")
            seen = True
        else:
            remaining.append(block)
    return remaining


def classify(request, fixture):
    if request.get("model") != fixture["model"]:
        raise ValueError("unrecognized fixture model")
    messages = request.get("messages")
    if not isinstance(messages, list) or not messages:
        raise ValueError("unrecognized message shape")
    for payload, kind in ((PAYLOAD, "title"), (RESUME_PAYLOAD, "resume-title")):
        titles = {
            fixture["title_template"].format(payload=value)
            for value in (payload, channel_payload(payload))
        } | {
            TITLE_TOOLS_PREFIX
            + "\n"
            + fixture["title_template"].format(payload=payload.replace("\n", " "))
        }
        if len(messages) == 1 and messages[0].get("role") == "user":
            content = messages[0].get("content")
            if isinstance(content, list) and len(content) == 1 and content[0].get("text") in titles:
                title_reply(request)
                return kind
    resumed = len(messages) == 3
    if resumed:
        if (
            classify({**request, "messages": messages[:1]}, fixture) != "main"
            or messages[1].get("role") != "assistant"
            or messages[1].get("content") not in (FIXED, [{"type": "text", "text": FIXED}])
        ):
            raise ValueError("resumed prior context differs")
    elif len(messages) != 1:
        raise ValueError("unrecognized first-turn message shape")
    current = messages[-1]
    content = current.get("content")
    if (
        current.get("role") != "user"
        or not isinstance(content, list)
        or not content
        or any(not isinstance(block, dict) or block.get("type") != "text" for block in content)
    ):
        raise ValueError("unrecognized message content")
    context = without_channel_context(without_project_instructions(content[:-1], fixture), fixture)
    # A resumed turn may retain startup context in its original first user message.
    if (context or not resumed) and (
        len(context) != len(fixture["main_context_prefixes"])
        or not deferred_tools_reminder(context[2], fixture)
        or any(
            not block.get("text", "").startswith(prefix)
            for block, prefix in zip(context, fixture["main_context_prefixes"], strict=True)
        )
    ):
        raise ValueError("unrecognized fixed request context")
    if content[-1].get("text") != channel_payload(RESUME_PAYLOAD if resumed else PAYLOAD):
        raise ValueError("unrecognized fixed channel request")
    return "resume-main" if resumed else "main"


def admit(request, fixture, classes):
    kind = classify(request, fixture)
    if kind in classes:
        raise ValueError("duplicate request class")
    classes.append(kind)
    return kind


def reuse_owned_workspace(root):
    """Reopen only the exact ended preparation's owned fixture, without copying it.

    The caller must first establish the original owned process namespace ended.
    This narrower local route is not fresh-workspace CI qualification.
    """
    import os
    from types import SimpleNamespace
    from uuid import UUID

    import psutil

    assert root.is_absolute() and root.resolve() == root
    folders = {
        key: root / key.lower()
        for key in (
            "HOME",
            "XDG_CONFIG_HOME",
            "XDG_DATA_HOME",
            "XDG_STATE_HOME",
            "XDG_CACHE_HOME",
            "XDG_RUNTIME_DIR",
            "TMPDIR",
        )
    }
    profile = root / "custom-native-claude"
    for folder in (root, root / "work", root / "bin", profile, *folders.values()):
        assert folder.is_dir() and folder.resolve() == folder
        assert folder.stat().st_uid == os.geteuid()
    work = root / "work"
    for name in ("owned-recipient.json", ".mcp.json", ".claude"):
        path = work / name
        assert not path.exists() and not path.is_symlink()
    native_config = profile / ".claude.json"
    assert native_config.is_file() and not native_config.is_symlink()
    assert native_config.stat().st_uid == os.geteuid()
    assert isinstance(json.loads(native_config.read_text()), dict)
    sessions = profile / "sessions"
    assert sessions.is_dir() and sessions.resolve() == sessions
    assert sessions.stat().st_uid == os.geteuid()
    records = list(sessions.glob("*.json"))
    assert len(records) == 1
    path = records[0]
    assert path.is_file() and not path.is_symlink() and path.stat().st_uid == os.geteuid()
    record = json.loads(path.read_text())
    assert record["cwd"] == str(work) and record["version"] == "2.1.358"
    assert type(record["pid"]) is int and record["pid"] > 0
    assert path.name == str(record["pid"]) + ".json"
    assert not psutil.pid_exists(record["pid"]), "preparation PID is live or reused; refuse"
    sid = record["sessionId"]
    assert isinstance(sid, str) and str(UUID(sid)) == sid
    environment = {key: str(value) for key, value in folders.items()}
    environment.update(
        PATH=str(root / "bin"),
        TERM="dumb",
        NO_COLOR="1",
        CODEX_HOME=str(folders["HOME"] / ".codex"),
        CLAUDE_CONFIG_DIR=str(profile),
        PI_CODING_AGENT_DIR=str(folders["HOME"] / ".pi/agent"),
    )
    return SimpleNamespace(root=root, work=work, bin=root / "bin", environment=environment), sid


def startup_directory(root, output, *, prepared):
    if not prepared:
        return root
    support = output / "startup-support"
    support.mkdir(mode=0o700)
    return support


def merge_fixture_settings(path, changes):
    """Merge normal fixture settings; never write the native project-decision file."""
    assert path.name == "settings.json" and not path.is_symlink()
    current = json.loads(path.read_text()) if path.exists() else {}
    assert isinstance(current, dict)
    path.write_text(json.dumps({**current, **changes}))


def exercise(request, monkeypatch, output, root, *, prepared=False):
    mac = sys.platform == "darwin" and platform.machine() in {"arm64", "x86_64"}
    assert mac or (
        sys.platform == "linux"
        and platform.machine() == "aarch64"
        and Path("/.dockerenv").is_file()
    ), "Claude native acceptance requires private Linux ARM Docker or macOS before client lookup"
    import git_harness
    from git_harness.harnesses.base import ConfigureRequest
    from git_harness.invocation import installed_invocation
    from tests.support.native_isolation import (
        enable_loopback,
        run_audited_client,
        verify_isolation,
    )
    from tests.support.offline_provider import Handler, Step, offline_provider
    from tests.support.workspace import Workspace

    output = Path(output).resolve()
    output.mkdir()
    report = {
        "scope": (
            "actual installed public Core; fresh one user turn/title auxiliary, "
            "cold resume/clear/finalization"
        ),
        "audited_root_invocations": 0,
        "native_foreground_limit": 2,
    }
    proxy = proxy_thread = None
    proxy_requests = []
    support = Path(__file__).resolve().parent
    fixture = json.loads((support / "wire.json").read_text())
    classes = []
    all_http = []
    try:
        package = Path(git_harness.__file__).resolve().parent
        report["current_runtime_origin"] = str(package)
        report["current_runtime_hashes"] = {
            str(path.relative_to(package)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in sorted(package.rglob("*"))
            if path.suffix in {".py", ".ts"}
        }
        report["installed_provenance"] = "separate distribution gate; no frozen package loaded"
        enable_loopback()
        report["isolation"] = verify_isolation()
        manifest_path = request.config.getoption("--native-manifest")
        assert request.config.getoption("--native-client") == "claude" and manifest_path
        manifest = json.loads(manifest_path.read_text())
        assert manifest["schema_version"] == 1
        record = manifest["clients"]["claude"]
        client = Path(record["executable"])
        verify_client(record)
        assert manifest["node"]["version"] == "22.19.0"
        verify_node(manifest["node"], sys.platform, platform.machine())
        report["client"] = {
            k: record[k]
            for k in (
                ("version", "sha256", "lock_sha256")
                if mac
                else ("version", "sha256", "lock_sha256", "architecture", "elf_machine")
            )
        }
        root = Path(root).resolve() if mac else Path(root)
        if prepared:
            workspace, preparation_sid = reuse_owned_workspace(root)
        else:
            root.mkdir()
            workspace = Workspace(root)
            preparation_sid = None
        launcher = workspace.bin / "claude"
        if launcher.exists() or launcher.is_symlink():
            assert launcher.is_symlink() and launcher.resolve() == client.resolve()
        else:
            launcher.symlink_to(client)
        environment = workspace.environment
        custom_profile = workspace.root / "custom-native-claude"
        if not prepared:
            custom_profile.mkdir()
        native_decision = custom_profile / ".claude.json"
        decision_before = native_decision.read_bytes() if prepared else None
        environment["CLAUDE_CONFIG_DIR"] = str(custom_profile)
        environment.update(
            PATH=str(workspace.bin)
            + ":"
            + str(Path(sys.executable).parent)
            + ":"
            + manifest["node"]["directory"]
            + "/bin:/usr/local/bin:/usr/bin:/bin",
            ANTHROPIC_API_KEY="local-dummy",
            ANTHROPIC_MODEL=fixture["model"],
            DISABLE_TELEMETRY="1",
            DISABLE_ERROR_REPORTING="1",
            DISABLE_AUTOUPDATER="1",
            CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1",
            CLAUDE_CODE_DISABLE_OFFICIAL_MARKETPLACE_AUTOINSTALL="1",
        )

        class RejectProxy(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def reject_local(self):
                proxy_requests.append(
                    {
                        "method": self.command,
                        "destination": self.path,
                        "status": 503,
                        "action": "no_resolution_forwarding_or_tunnel",
                    }
                )
                self.send_error(503, "private offline rejecting proxy")

            do_CONNECT = do_GET = do_POST = do_HEAD = reject_local

        proxy = ThreadingHTTPServer(("127.0.0.1", 0), RejectProxy)
        proxy_thread = threading.Thread(target=proxy.serve_forever, daemon=True)
        proxy_thread.start()
        proxy_url = f"http://127.0.0.1:{proxy.server_port}"
        environment.update(
            HTTP_PROXY=proxy_url,
            HTTPS_PROXY=proxy_url,
            ALL_PROXY=proxy_url,
            http_proxy=proxy_url,
            https_proxy=proxy_url,
            all_proxy=proxy_url,
            NO_PROXY="127.0.0.1,localhost,::1",
            no_proxy="127.0.0.1,localhost,::1",
        )
        original_parse = Handler.parse_request
        original_messages = Handler._messages
        original_reject = Handler.reject

        def reject(self, status, code):
            (output / "unexpected-request").touch()
            return original_reject(self, status, code)

        def parse(self):
            valid = original_parse(self)
            if valid and type(self) is Handler:
                # Normal's canonical-host routes keep their own finite validation.
                all_http.append({"method": self.command, "path": self.path})
                (output / "all-http.json").write_text(json.dumps(all_http, indent=2) + "\n")
                if (self.command, self.path) not in {("HEAD", "/"), ("POST", fixture["path"])}:
                    (output / "unexpected-request").touch()
            return valid

        def head(self):
            if self.path != "/":
                return reject(self, 404, "unknown_head_path")
            self.body(b"", "application/json", 200)

        def messages(self, request, step, sequence):
            try:
                with self.server.lock:
                    kind = admit(request, fixture, classes)
                (output / "classified-requests.json").write_text(json.dumps(classes) + "\n")
            except (ValueError, TypeError, KeyError, AttributeError):
                return reject(self, 400, "unknown_fixed_request_shape")
            if kind in {"main", "resume-main"}:
                seen = "resume-main-seen" if kind == "resume-main" else "main-seen"
                release = "allow-resume-response" if kind == "resume-main" else "allow-response"
                (output / seen).touch()
                while not (output / release).exists():
                    time.sleep(0.05)
                if not (output / release).exists():
                    return reject(self, 504, "finite_busy_check_gate_expired")
            return original_messages(
                self,
                request,
                Step(
                    text=title_reply(request)
                    if kind in {"title", "resume-title"}
                    else RESUME_FIXED
                    if kind == "resume-main"
                    else FIXED
                ),
                sequence,
            )

        monkeypatch.setattr(Handler, "reject", reject)
        monkeypatch.setattr(Handler, "parse_request", parse)
        monkeypatch.setattr(Handler, "do_HEAD", head, raising=False)
        monkeypatch.setattr(Handler, "_messages", messages)
        with (
            offline_provider(steps=(Step(),) * 4, max_requests=4) as provider,
            startup(
                output,
                startup_directory(root, output, prepared=prepared),
                environment,
                monkeypatch,
                mac_confined=mac,
            ),
        ):
            environment["ANTHROPIC_BASE_URL"] = provider.url
            home = Path(environment["CLAUDE_CONFIG_DIR"])
            merge_fixture_settings(
                home / "settings.json",
                {"forceLoginMethod": "gateway", "forceLoginGatewayUrl": provider.url},
            )
            project = workspace.work / ".claude"
            project.mkdir()
            project.joinpath("settings.json").write_text(
                json.dumps(
                    {
                        "disabledMcpjsonServers": ["unrelated-server", "git-harness-tools"],
                        "enabledMcpjsonServers": ["git-harness"],
                        "env": {"TASK012_USER_SETTING": "preserve"},
                        "hooks": {
                            "SessionStart": [
                                {"hooks": [{"type": "command", "command": "/usr/bin/true"}]}
                            ]
                        },
                    }
                )
            )
            configure_owned_hooks(
                ConfigureRequest(
                    workspace.work,
                    workspace.work,
                    environment,
                    installed_invocation(module="git_harness"),
                )
            )
            configured = json.loads(project.joinpath("settings.json").read_text())
            assert configured["disabledMcpjsonServers"] == ["unrelated-server", "git-harness-tools"]
            assert configured["enabledMcpjsonServers"] == ["git-harness"]
            assert "enableAllProjectMcpServers" not in configured
            assert configured["env"]["TASK012_USER_SETTING"] == "preserve"
            assert configured["hooks"]["SessionStart"][0]["hooks"][0]["command"] == "/usr/bin/true"
            if prepared:
                assert native_decision.read_bytes() == decision_before
                report["preparation_scope"] = (
                    "same owned private profile/cwd; native decision untouched"
                )
            report["configuration_preserved_user_entries"] = True
            report["configuration_scope"] = (
                "ordinary Core auto-config with scoped project MCP approval; "
                "managed fresh/resume Channels notifications"
            )
            report["fixture_mcp_approval"] = {
                "file": ".claude/settings.json",
                "enabledMcpjsonServers": ["git-harness"],
                "consent_menu_coverage": False,
            }
            try:
                report["audited_root_invocations"] += 1
                try:
                    result = run_audited_client(
                        [sys.executable, "-I", "-B", str(support / "controller.py"), str(output)],
                        environment=environment,
                        cwd=workspace.work,
                    )
                except subprocess.TimeoutExpired as error:
                    report["audited_timed_out"] = True
                    for suffix, value in (("stdout", error.output), ("stderr", error.stderr)):
                        raw = value if isinstance(value, bytes) else (value or "").encode()
                        (output / ("owned." + suffix)).write_bytes(raw)
                    raise
                (output / "owned.stdout").write_bytes(result.stdout)
                (output / "owned.stderr").write_bytes(result.stderr)
                report["audited_exit"] = result.returncode
            finally:
                (output / "allow-response").touch()
                (output / "allow-resume-response").touch()
                (output / "provider-requests.json").write_text(
                    json.dumps(provider.requests, indent=2) + "\n"
                )
                report["provider_requests"] = len(provider.requests)
                report["provider_rejections"] = provider.rejections
                report["classified_requests"] = classes
                provider.assert_clean()
            state = json.loads((output / "owned-controller.json").read_text())
            report["controller"] = state
            if preparation_sid is not None:
                assert state["first_sid"] != preparation_sid
                report["managed_fresh_differs_from_preparation"] = True
            assert result.returncode == 0
            assert (
                state["result"] == "passed"
                and not state["forced_cleanup"]
                and state["known_remaining"] == []
            )
            assert all(
                state["managed_channel"][phase]["native_probe_idle"]
                for phase in ("fresh", "resume")
            )
            for line in (output / "owned-screens.jsonl").read_text().splitlines():
                text = json.loads(line)["text"].casefold()
                assert not any(
                    notice in text
                    for notice in ("failed to connect", "mcp server failed", "mcp servers failed")
                )
            report["no_mcp_failure_notice_in_sampled_frames"] = True
            assert state["normal_core_exit"] == {"fresh": 0, "resume": 0}
            assert state["fresh_timer_stopped_by_normal_finalizer"] is True
            assert 3 <= len(provider.requests) <= 4
            assert (
                classes.count("main") == classes.count("resume-main") == classes.count("title") == 1
            )
            assert not (output / "unexpected-request").exists()
        report["result"] = "passed"
    except Exception as error:
        report.update(
            result="failed",
            error=repr(error),
            error_type=type(error).__name__,
            error_line=traceback.extract_tb(error.__traceback__)[-1].lineno,
            error_file=Path(traceback.extract_tb(error.__traceback__)[-1].filename).name,
        )
    finally:
        report["all_http"] = all_http
        report["proxy_requests"] = proxy_requests
        if proxy is not None:
            proxy.shutdown()
            proxy.server_close()
            proxy_thread.join()
            report["proxy_thread_stopped"] = not proxy_thread.is_alive()
        from tests.support.native_isolation import record_failure

        report["failure_facts"] = record_failure(output, "claude-ordinary", report)
        (output / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    return report
