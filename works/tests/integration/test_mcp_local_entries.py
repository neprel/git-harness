"""Generated installed entries work from nested disposable projects; not native discovery proof."""

import asyncio
import json
import os
import tomllib

import pytest
from mcp import Client, StdioServerParameters

from git_harness.harnesses import HARNESSES
from git_harness.harnesses.base import ConfigureRequest
from git_harness.harnesses.opencode.mcp_config import document
from git_harness.invocation import installed_invocation
from git_harness.mcp_configuration import NAME

pytestmark = pytest.mark.integration


@pytest.mark.parametrize("harness", ["codex", "claude", "opencode", "pi", "antigravity"])
def test_generated_installed_entry_preserves_nested_context_and_custom_descriptor(
    workspace, harness
):
    directory = workspace.work / "agents/assistant/9"
    directory.mkdir(parents=True)
    environment = dict(
        os.environ, GIT_HARNESS_DIR="public-state", GIT_HARNESS_FILE="recipient.json"
    )
    request = ConfigureRequest(directory, directory, environment, installed_invocation())
    HARNESSES[harness].configure(request)
    if harness == "codex":
        server = tomllib.loads((directory / ".codex/config.toml").read_text())["mcp_servers"][NAME]
    elif harness == "opencode":
        server = document((directory / ".opencode/opencode.json").read_text())[1]["mcp"]["servers"][
            NAME
        ]
    else:
        location = {
            "claude": ".mcp.json",
            "pi": ".pi/mcp.json",
            "antigravity": ".agents/mcp_config.json",
        }[harness]
        server = json.loads((directory / location).read_text())["mcpServers"][NAME]
    argv = server["command"] if harness == "opencode" else [server["command"], *server["args"]]
    environment.update(server["environment" if harness == "opencode" else "env"])
    params = StdioServerParameters(
        command=argv[0], args=argv[1:], cwd=str(directory), env=environment
    )

    async def exercise():
        async with Client(params, mode="legacy") as client:
            tools = await client.list_tools()
            check = next(tool for tool in tools.tools if tool.name == "check")
            assert check.input_schema["properties"]["target"]["default"] == str(
                directory / "public-state/recipient.json"
            )
            result = await client.call_tool(
                "config", {"harness": ["pi"], "config_dir": "new local", "dry_run": True}
            )
            assert result.structured_content["exit_code"] == 0, result.structured_content
            assert str(directory / "new local") in result.structured_content["stdout"]
            assert not (directory / "new local").exists()
            assert not (workspace.work / "new local").exists()

    asyncio.run(exercise())
