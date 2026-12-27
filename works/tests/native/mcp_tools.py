"""One real local-config tool roundtrip per host, using existing finite mock transports."""

import json
import platform
import re
import subprocess
import sys
import tempfile
import traceback
from contextlib import suppress
from dataclasses import replace
from pathlib import Path

from git_harness.harnesses import HARNESSES
from git_harness.harnesses.base import ConfigureRequest
from git_harness.invocation import installed_invocation
from tests.native.antigravity import protocol as gemini
from tests.support.native_isolation import record_failure, run_audited_client, verify_isolation
from tests.support.offline_provider import Handler, Step, offline_provider
from tests.support.provisioning import verify_client, verify_node
from tests.support.workspace import Workspace

NAME = "git-harness-tools"
PROMPT = "TASK080_USE_CONFIG"
DONE = "TASK080_TOOL_DONE"
ARGUMENTS = {"harness": ["pi"], "config_dir": "tool-preview", "dry_run": True}


def result_matches(value, directory):
    """Read the actual native-returned tool result, never its claimed model answer."""
    if isinstance(value, str):
        envelope = re.match(r"Wall time: \d+(?:\.\d+)? seconds\nOutput:\n", value)
        if envelope:
            value = value[envelope.end() :]
        if not value.startswith(("{", "[")):
            return False
        try:
            return result_matches(json.loads(value), directory)
        except ValueError:
            return False
    if isinstance(value, dict):
        if (
            type(value.get("exit_code")) is int
            and value["exit_code"] == 0
            and isinstance(value.get("stdout"), str)
        ):
            prefix = "create: " + str(directory / "tool-preview") + "/"
            return any(line.startswith(prefix) for line in value["stdout"].splitlines())
        return any(result_matches(item, directory) for item in value.values())
    if isinstance(value, list):
        return any(result_matches(item, directory) for item in value)
    return False


def native_command(client, record, node, workspace, directory, environment, url):
    """Approvals/exposure here affect only the disposable named-server fixture."""
    if client == "claude":
        path = directory / ".claude/settings.json"
        value = json.loads(path.read_text())
        value.update(enabledMcpjsonServers=[NAME], disabledMcpjsonServers=["git-harness"])
        path.write_text(json.dumps(value))
        environment.update(
            ANTHROPIC_API_KEY="local-dummy",
            ANTHROPIC_BASE_URL=url,
            CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1",
            DISABLE_AUTOUPDATER="1",
            ENABLE_TOOL_SEARCH="false",
        )
        return [
            record["executable"],
            "--print",
            PROMPT,
            "--model",
            "claude-fixture",
            "--allowedTools",
            "mcp__git-harness-tools__config",
            "--output-format",
            "json",
        ]
    if client == "pi":
        profile = Path(environment["PI_CODING_AGENT_DIR"])
        (profile / "settings.json").write_text(
            json.dumps({"defaultProvider": "fixture", "defaultModel": "test"})
        )
        (profile / "models.json").write_text(
            json.dumps(
                {
                    "providers": {
                        "fixture": {
                            "baseUrl": url + "/v1",
                            "api": "openai-completions",
                            "apiKey": "local-dummy",
                            "models": [
                                {
                                    "id": "test",
                                    "name": "fixed fixture",
                                    "reasoning": False,
                                    "input": ["text"],
                                    "contextWindow": 64000,
                                    "maxTokens": 4096,
                                    "cost": {
                                        "input": 0,
                                        "output": 0,
                                        "cacheRead": 0,
                                        "cacheWrite": 0,
                                    },
                                }
                            ],
                        }
                    }
                }
            )
        )
        path = directory / ".pi/mcp.json"
        value = json.loads(path.read_text())
        value["mcpServers"][NAME]["exposure"] = "direct"
        path.write_text(json.dumps(value))
        environment.update(PI_OFFLINE="1", PI_SKIP_VERSION_CHECK="1")
        return [
            str(node),
            record["executable"],
            "--approve",
            "--print",
            "--model",
            "fixture/test",
            "--no-builtin-tools",
            PROMPT,
        ]
    if client == "codex":
        environment["FIXTURE_API_KEY"] = "local-dummy"
        (Path(environment["CODEX_HOME"]) / "config.toml").write_text(
            'model="fixture-model"\nmodel_provider="fixture"\ncheck_for_update_on_startup=false\n'
            "[features]\nremote_models=false\nplugins=false\nremote_plugin=false\nrecommended_plugins=false\n"
            "[analytics]\nenabled=false\n[feedback]\nenabled=false\n"
            '[model_providers.fixture]\nname="MCP fixed local"\nbase_url='
            + json.dumps(url + "/v1")
            + '\nenv_key="FIXTURE_API_KEY"\nwire_api="responses"\nrequires_openai_auth=false\n'
            + "[projects."
            + json.dumps(str(workspace.work))
            + ']\ntrust_level="trusted"\n'
        )
        path = directory / ".codex/config.toml"
        path.write_text(
            path.read_text()
            + '\n[mcp_servers.git-harness-tools.tools.config]\napproval_mode="approve"\n'
        )
        return [
            record["executable"],
            "--ask-for-approval",
            "never",
            "--sandbox",
            "read-only",
            "-c",
            "mcp_servers.git-harness-tools.required=true",
            "exec",
            "--json",
            PROMPT,
        ]
    if client == "opencode":
        path = directory / ".opencode/opencode.json"
        value = json.loads(path.read_text())
        value["mcp"]["servers"][NAME]["codemode"] = False
        value.update(
            model="fixture/test",
            warming=False,
            disabled_providers=["opencode"],
            providers={
                "fixture": {
                    "package": "@opencode/ai/providers/openai-compatible",
                    "settings": {"apiKey": "local-dummy", "baseURL": url + "/v1"},
                    "models": {"test": {"limit": {"context": 64000, "output": 4096}}},
                }
            },
            permissions=[
                {"action": "git-harness-tools_config", "resource": "*", "effect": "allow"}
            ],
        )
        path.write_text(json.dumps(value))
        return [
            record["executable"],
            "run",
            "--model",
            "fixture/test",
            "--format",
            "json",
            "--title",
            "TASK080_fixed_title",
            PROMPT,
        ]
    assert client == "antigravity"
    path = directory / ".agents/mcp_config.json"
    value = json.loads(path.read_text())
    value["mcpServers"][NAME]["tools"] = {"config": {"eager": True}}
    path.write_text(json.dumps(value))
    settings = Path(environment["HOME"]) / ".gemini/antigravity-cli/settings.json"
    settings.parent.mkdir(parents=True, exist_ok=True)
    settings.write_text(
        json.dumps(
            {"modelProvider": "gemini", "permissions": {"allow": ["mcp(git-harness-tools/config)"]}}
        )
    )
    environment.update(
        GEMINI_API_KEY=gemini.KEY, AGY_CLI_DISABLE_AUTO_UPDATE="true", GOOGLE_GEMINI_BASE_URL=url
    )
    return [
        record["executable"],
        "--print",
        PROMPT,
        "--model",
        gemini.SELECTOR,
        "--output-format",
        "json",
    ]


def config_tool(request, client):
    """Require the actual host catalog; never fabricate a missing tool/search."""
    tools = request.get("tools", [])
    names = [tool.get("name", tool.get("function", {}).get("name")) for tool in tools]
    selected = [name for name in names if name and "harness" in name and name.endswith("config")]
    namespace = None
    if client == "codex":
        groups = [
            tool
            for tool in tools
            if tool.get("type") == "namespace"
            and "harness" in tool.get("name", "")
            and any(function.get("name") == "config" for function in tool.get("tools", []))
        ]
        if len(groups) == 1:
            selected, namespace = ["config"], groups[0]["name"]
    if len(selected) != 1:
        raise ValueError("missing_unique_config_tool")
    return selected[0], namespace


def standard_reply(handler, original, request, step, sequence, namespace=None):
    """Preserve the observed Codex namespace on the existing fixed wire reply."""
    send = handler.sse

    def namespaced(events, **kwargs):
        for event in events:
            if event.get("item", {}).get("type") == "function_call":
                event["item"]["namespace"] = namespace
            for item in event.get("response", {}).get("output", []):
                if item.get("type") == "function_call":
                    item["namespace"] = namespace
        return send(events, **kwargs)

    if namespace:
        handler.sse = namespaced
    try:
        return original(request, step, sequence)
    finally:
        handler.sse = send


def install_standard_reply(monkeypatch, client, directory, observed):
    method = {"claude": "_messages", "codex": "_responses"}.get(client, "_chat")
    original = getattr(Handler, method)

    def reply(handler, request, step, sequence):
        namespace = None
        if sequence == 1:
            try:
                name, namespace = config_tool(request, client)
            except ValueError:
                return handler.reject(400, "missing_unique_config_tool")
            step = replace(step, tool_name=name, arguments=json.dumps(ARGUMENTS))
        elif sequence == 2 and result_matches(request, directory):
            observed.append("config-dry-run-result")
        else:
            return handler.reject(400, "missing_actual_config_result")
        return standard_reply(
            handler, lambda *args: original(handler, *args), request, step, sequence, namespace
        )

    monkeypatch.setattr(Handler, method, reply)


def install_gemini_reply(monkeypatch, directory, observed):
    def get(handler):
        if handler.path != "/v1beta/models":
            return handler.reject(404, "unknown_discovery")
        handler.json(
            {
                "models": [
                    {
                        "name": "models/" + gemini.MODEL,
                        "displayName": "Gemini 3.1 Pro (Low)",
                        "supportedGenerationMethods": ["generateContent", "streamGenerateContent"],
                    }
                ]
            }
        )

    def post(handler):
        try:
            length = int(handler.headers.get("Content-Length", "0"))
            assert 0 < length <= 1024**2
            raw = handler.rfile.read(length)
            assert len(raw) == length and handler.headers.get("x-goog-api-key") == gemini.KEY
            assert handler.path in (
                gemini.PREFIX + ":generateContent",
                gemini.PREFIX + ":streamGenerateContent?alt=sse",
            )
            body = json.loads(raw)
            with handler.server.lock:
                sequence = len(handler.server.requests)
                assert sequence < 2
                handler.server.requests.append((handler.path, body))
            response = gemini.candidate(DONE)
            if sequence == 0:
                names = [
                    declaration.get("name")
                    for tool in body.get("tools", [])
                    for declaration in tool.get(
                        "functionDeclarations", tool.get("function_declarations", [])
                    )
                ]
                selected = [
                    name for name in names if name and "harness" in name and name.endswith("config")
                ]
                assert len(selected) == 1
                response["candidates"][0]["content"]["parts"] = [
                    {
                        "functionCall": {
                            "name": selected[0],
                            "args": {
                                **ARGUMENTS,
                                "toolSummary": "Preview isolated Pi configuration",
                            },
                        }
                    }
                ]
            else:
                assert result_matches(body, directory)
                observed.append("config-dry-run-result")
            if "alt=sse" in handler.path:
                handler.body(
                    ("data: " + json.dumps(response) + "\n\n").encode(), "text/event-stream"
                )
            else:
                handler.json(response)
        except (ValueError, AssertionError, KeyError, TypeError):
            handler.reject(400, "unexpected_fixed_request")

    monkeypatch.setattr(Handler, "do_GET", get)
    monkeypatch.setattr(Handler, "do_POST", post)


def exercise(request, monkeypatch, out, client):
    """Actual latest host discovery/call, with no explicit native MCP config injection."""
    assert (sys.platform, platform.machine()) in {
        ("linux", "aarch64"),
        ("darwin", "arm64"),
        ("darwin", "x86_64"),
    }
    assert sys.platform != "linux" or Path("/.dockerenv").is_file()
    isolation = verify_isolation()  # Before client lookup or any invocation.
    manifest_path = request.config.getoption("--native-manifest")
    assert manifest_path, "an explicitly provisioned native manifest is required"
    manifest = json.loads(manifest_path.read_text())
    record = manifest["clients"][client]
    verify_client(record)
    verify_node(manifest["node"], sys.platform, platform.machine())
    node = Path(manifest["node"]["directory"]) / "bin/node"
    out.mkdir()
    report = {
        "result": "failed",
        "client": client,
        "version": record["version"],
        "isolation": isolation,
    }
    try:
        with tempfile.TemporaryDirectory(prefix="gh-mcp-tools-", dir="/tmp") as temporary:
            workspace = Workspace(Path(temporary).resolve())
            environment = dict(workspace.environment)
            environment.update(
                PATH=f"{workspace.bin}:{node.parent}:/usr/local/bin:/usr/bin:/bin",
                GIT_HARNESS_DIR="state-custom",
                GIT_HARNESS_FILE="recipient.json",
                TERM="xterm-256color",
                LANG="C.UTF-8",
            )
            subprocess.run(
                ["/usr/bin/git", "init", str(workspace.work)],
                env=environment,
                capture_output=True,
                check=True,
            )
            directory = workspace.work / "agents/assistant/1"
            directory.mkdir(parents=True)
            HARNESSES[client].configure(
                ConfigureRequest(directory, directory, environment, installed_invocation())
            )
            if client == "codex" and sys.platform == "darwin":
                from tests.native.codex.ps_compat import install

                report["process_query_fixture"] = install(workspace)
            observed = []
            if client == "antigravity":
                install_gemini_reply(monkeypatch, directory, observed)
            else:
                install_standard_reply(monkeypatch, client, directory, observed)
            with offline_provider(
                steps=(Step(kind="tool"), Step(text=DONE)), max_requests=2
            ) as provider:
                command = native_command(
                    client, record, node, workspace, directory, environment, provider.url
                )
                result = run_audited_client(command, environment=environment, cwd=directory)
                (out / "stdout").write_bytes(result.stdout)
                (out / "stderr").write_bytes(result.stderr)
                report.update(
                    native_exit=result.returncode,
                    audited_exit=result.returncode,
                    mock_requests=len(provider.requests),
                    provider_rejections=len(provider.rejections),
                    observed_tool_result=observed == ["config-dry-run-result"],
                )
                with suppress(Exception):
                    report["failure_observation"] = {
                        "host_exit_status": result.returncode,
                        "host_tool_observed": report["observed_tool_result"],
                    }
                if result.returncode != 0 or not report["observed_tool_result"]:
                    # Existing failure-only retention cannot replace the known host/tool failure.
                    with suppress(Exception):
                        (out / "provider-requests.json").write_text(json.dumps(provider.requests))
                assert result.returncode == 0, "native host did not exit normally"
                assert observed == ["config-dry-run-result"], (
                    "native host did not return the real MCP config preview"
                )
                assert not (directory / "tool-preview").exists()
                assert len(provider.requests) == 2
                provider.assert_clean()
            report.pop("failure_observation", None)
            report.update(
                result="passed",
                nested_local_discovery=True,
                fixture_approval="disposable owned project/profile",
                consent_menu_coverage=False,
                preview_wrote_files=False,
            )
    except Exception as error:
        report.update(error=type(error).__name__, traceback=traceback.format_exc())
        record_failure(
            out,
            "mcp-tools",
            {
                **report,
                "controller": {"failure_observation": report.get("failure_observation", {})},
            },
        )
        raise
    finally:
        (out / "report.json").write_text(json.dumps(report, indent=2))
    (out.parent / "native-observation.json").write_text(json.dumps(report) + "\n")
    return report
