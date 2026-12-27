"""Current-runtime finite ordinary Claude Core gate; installed provenance is separate."""

import hashlib
import json
import os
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


_INBOX_PREFIX_LENGTH = 39
_INBOX_SUFFIX_LENGTH = 543
_INBOX_PREFIX_DIGEST = "175c160f7750b0d6af1a569b23a6822b33e6d7bb6e5d27bc355c7a5edbf889bc"
_INBOX_SUFFIX_DIGEST = "cf678e57e50d5b586186df5ef480e35a155feab2915acb2e0644c5a81484b881"


def inbox_user(text, payload):
    """Exact .358 peer envelope observed in TASK102; lengths count Unicode chars.

    Digests cover the WHOLE Native prefix/suffix, without copying private peer
    instructions. This is a finite fixture oracle, never a runtime normalizer.
    """
    if not isinstance(text, str) or not payload or text.count(payload) != 1:
        return False
    prefix, suffix = text.split(payload)
    return (
        len(prefix) == _INBOX_PREFIX_LENGTH
        and len(suffix) == _INBOX_SUFFIX_LENGTH
        and hashlib.sha256(prefix.encode()).hexdigest() == _INBOX_PREFIX_DIGEST
        and hashlib.sha256(suffix.encode()).hexdigest() == _INBOX_SUFFIX_DIGEST
    )


def inbox_user_facts(text, payload):
    """Finite comparisons only; neither private envelope bytes nor their hashes."""
    once = isinstance(text, str) and bool(payload) and text.count(payload) == 1
    prefix, suffix = text.split(payload) if once else ("", "")
    return {
        "envelope_payload_once": once,
        "envelope_prefix_length_match": once and len(prefix) == _INBOX_PREFIX_LENGTH,
        "envelope_suffix_length_match": once and len(suffix) == _INBOX_SUFFIX_LENGTH,
        "envelope_prefix_digest_match": once
        and hashlib.sha256(prefix.encode()).hexdigest() == _INBOX_PREFIX_DIGEST,
        "envelope_suffix_digest_match": once
        and hashlib.sha256(suffix.encode()).hexdigest() == _INBOX_SUFFIX_DIGEST,
    }


def capture_request(output, sequence, request):
    """Private evidence BEFORE classification, through existing failure archive."""
    path = output / f"request-{sequence}.private.json"
    with open(
        path, "x", encoding="utf-8", opener=lambda name, flags: os.open(name, flags, 0o600)
    ) as f:
        json.dump(request, f, ensure_ascii=False)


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
    inventories = (fixture["main_context_prefixes"], fixture["main_context_prefixes"][6:8])
    if (context or not resumed) and not any(
        len(context) == len(prefixes)
        and all(
            block.get("text", "").startswith(prefix) and complete_system_reminder(block["text"])
            for block, prefix in zip(context, prefixes, strict=True)
        )
        for prefixes in inventories
    ):
        raise ValueError("unrecognized fixed request context")
    if not inbox_user(content[-1].get("text"), RESUME_PAYLOAD if resumed else PAYLOAD):
        raise ValueError("unrecognized fixed Inbox request")
    return "resume-main" if resumed else "main"


def admit(request, fixture, classes):
    kind = classify(request, fixture)
    if kind in classes:
        raise ValueError("duplicate request class")
    classes.append(kind)
    return kind


def require_channel_requests(classes, count):
    allowed = {"main", "resume-main", "title", "resume-title"}
    assert type(count) is int and 2 <= count <= 4 and len(classes) == count
    assert all(type(kind) is str and kind in allowed for kind in classes)
    assert len(set(classes)) == len(classes) and {"main", "resume-main"} <= set(classes)
    assert classes.index("main") < classes.index("resume-main")


def merge_fixture_settings(path, changes):
    """Merge normal fixture settings; never write the native project-decision file."""
    assert path.name == "settings.json" and not path.is_symlink()
    current = json.loads(path.read_text()) if path.exists() else {}
    assert isinstance(current, dict)
    path.write_text(json.dumps({**current, **changes}))


def native_preparation_finished(output):
    try:
        state = json.loads((output / "owned-controller.json").read_text())
        prepared = state["native_preparation"]
        return (
            type(prepared["normal_exit"]) is int
            and prepared["normal_exit"] == 0
            and prepared["forced_cleanup"] is False
            and prepared["descriptor_absent"] is True
            and prepared["managed_sid_distinct"] is True
        )
    except (OSError, ValueError, KeyError, TypeError):
        return False


def configure_managed_project(directory, environment):
    """Existing scoped project setup, only after native-owned preparation exits."""
    from git_harness.harnesses.base import ConfigureRequest
    from git_harness.invocation import installed_invocation

    project = directory / ".claude"
    project.mkdir()
    merge_fixture_settings(
        project / "settings.json",
        {
            "disabledMcpjsonServers": ["unrelated-server", "git-harness-tools"],
            "enabledMcpjsonServers": ["git-harness"],
            "env": {"TASK012_USER_SETTING": "preserve"},
            "hooks": {
                "SessionStart": [{"hooks": [{"type": "command", "command": "/usr/bin/true"}]}]
            },
        },
    )
    configure_owned_hooks(
        ConfigureRequest(
            directory, directory, environment, installed_invocation(module="git_harness")
        )
    )


def exercise(request, monkeypatch, output, root, *, direct=False):
    mac = sys.platform == "darwin" and platform.machine() in {"arm64", "x86_64"}
    assert mac or (
        sys.platform == "linux"
        and platform.machine() == "aarch64"
        and Path("/.dockerenv").is_file()
    ), "Claude native acceptance requires private Linux ARM Docker or macOS before client lookup"
    import git_harness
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
            "actual installed public Core; native-owned zero-turn preparation, "
            "fresh/resumed Inbox receiving turns and clear/finalization"
        ),
        "audited_root_invocations": 0,
        "native_foreground_limit": 1 if direct else 3,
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
        root.mkdir()
        workspace = Workspace(root)
        (workspace.bin / "claude").symlink_to(client)
        environment = workspace.environment
        custom_profile = workspace.root / "custom-native-claude"
        custom_profile.mkdir()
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
            capture_request(output, sequence, request)
            if not direct and not native_preparation_finished(output):
                return reject(self, 400, "model_request_before_prepared_managed_session")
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
            startup(output, root, environment, monkeypatch, mac_confined=mac),
        ):
            environment["DISABLE_TELEMETRY"] = "1"
            environment["CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC"] = "1"
            environment["ANTHROPIC_BASE_URL"] = provider.url
            if direct:
                from git_harness.harnesses import HARNESSES
                from git_harness.harnesses.base import ConfigureRequest
                from git_harness.invocation import installed_invocation

                environment.update(
                    GIT_HARNESS_CHANNEL_CASE_ROOT=str(root),
                    GIT_HARNESS_DIR="selected",
                    GIT_HARNESS_FILE="channel.json",
                )
                configure_managed_project(workspace.work, environment)
                HARNESSES["claude"].configure(
                    ConfigureRequest(
                        workspace.work,
                        workspace.work,
                        environment,
                        installed_invocation(module="git_harness"),
                    )
                )
            home = Path(environment["CLAUDE_CONFIG_DIR"])
            merge_fixture_settings(
                home / "settings.json",
                {"forceLoginMethod": "gateway", "forceLoginGatewayUrl": provider.url},
            )
            try:
                report["audited_root_invocations"] += 1
                try:
                    result = run_audited_client(
                        [
                            sys.executable,
                            "-I",
                            "-B",
                            str(support / ("inbox_controller.py" if direct else "controller.py")),
                            str(output),
                            *([str(client)] if direct else []),
                        ],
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
            state = json.loads(
                (output / ("controller.json" if direct else "owned-controller.json")).read_text()
            )
            report["controller"] = state
            assert result.returncode == 0
            if direct:
                assert state["result"] == "passed" and state["native_exit"] == 0
                assert not state["forced_fixture_cleanup"]
                assert state["native_tuis"] == state["workers"] == state["timers"] == 1
                assert all(
                    state[key] is True
                    for key in (
                        "explicit_history_pair",
                        "explicit_repeat_noop",
                        "callbacks_no_bulk_history",
                        "stale_recipient_refused",
                        "external_timer_explicit_cleanup",
                    )
                )
                assert state["busy_inbox_submission"] == 0
                assert state["busy_receiving_context"] is True
                require_channel_requests(classes, len(provider.requests))
                report["result"] = "passed"
                report["scope"] = "direct existing TUI Inbox; explicit sync/resource cleanup"
                return report
            assert state["native_preparation"] == {
                "normal_exit": 0,
                "forced_cleanup": False,
                "descriptor_absent": True,
                "managed_sid_distinct": True,
            }
            configured = json.loads((workspace.work / ".claude/settings.json").read_text())
            assert configured["disabledMcpjsonServers"] == ["unrelated-server", "git-harness-tools"]
            assert configured["enabledMcpjsonServers"] == ["git-harness"]
            assert "enableAllProjectMcpServers" not in configured
            assert configured["env"]["TASK012_USER_SETTING"] == "preserve"
            assert configured["hooks"]["SessionStart"][0]["hooks"][0]["command"] == "/usr/bin/true"
            report["configuration_preserved_user_entries"] = True
            report["configuration_scope"] = (
                "native-owned project trust preparation then scoped MCP approval; "
                "managed fresh/resume Inbox"
            )
            report["fixture_mcp_approval"] = {
                "file": ".claude/settings.json",
                "enabledMcpjsonServers": ["git-harness"],
                "consent_menu_coverage": False,
            }
            assert (
                state["result"] == "passed"
                and not state["forced_cleanup"]
                and state["known_remaining"] == []
            )
            assert all(
                state["managed_inbox"][phase]["native_probe_idle"] for phase in ("fresh", "resume")
            )
            for line in (output / "owned-screens.jsonl").read_text().splitlines():
                text = json.loads(line)["text"].casefold()
                assert not any(
                    notice in text
                    for notice in ("failed to connect", "mcp server failed", "mcp servers failed")
                )
            report["no_mcp_failure_notice_in_sampled_frames"] = True
            assert state["normal_core_exit"] == {"fresh": 0, "resume": 0}
            assert state["fresh_timer_exited_after_native_exit"] is True
            require_channel_requests(classes, len(provider.requests))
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
