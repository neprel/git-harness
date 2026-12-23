"""Five local formats, exact agent context, selective ownership and no native approval."""

import json
import tomllib
from dataclasses import replace

import pytest

from git_harness.errors import GitHarnessError
from git_harness.harnesses import HARNESSES
from git_harness.harnesses.base import ConfigureRequest
from git_harness.harnesses.opencode.mcp_config import document
from git_harness.invocation import installed_invocation
from git_harness.mcp_configuration import NAME, command, merge_server

pytestmark = pytest.mark.unit
PATHS = {
    "codex": ".codex/config.toml",
    "claude": ".mcp.json",
    "opencode": ".opencode/opencode.jsonc",
    "pi": ".pi/mcp.json",
    "antigravity": ".agents/mcp_config.json",
}


@pytest.fixture
def configuration_request(workspace):
    directory = workspace.work / "agents/assistant/7"
    directory.mkdir(parents=True)
    return ConfigureRequest(
        directory,
        directory,
        dict(workspace.environment, GIT_HARNESS_DIR="public agents", GIT_HARNESS_FILE="state.json"),
        installed_invocation(),
    )


@pytest.mark.parametrize("name", PATHS)
def test_local_tools_preserve_native_user_settings_and_custom_agent_context(
    configuration_request, name
):
    adapter = HARNESSES[name]
    path = configuration_request.config_directory / PATHS[name]
    path.parent.mkdir(parents=True, exist_ok=True)
    if name == "codex":
        original = (
            '# user comment\nmodel = "user-model"\n[mcp_servers.other]\ncommand="user-tool"\n'
        )
    elif name == "opencode":
        original = (
            '{ // user comment\n"model":"user-model", '
            '"mcp":{"servers":{"other":{"type":"local", "command":["user-tool"]},}},}\n'
        )
    else:
        original = json.dumps({"user": True, "mcpServers": {"other": {"command": "user-tool"}}})
    path.write_text(original)
    dry = adapter.configure(replace(configuration_request, dry_run=True))
    assert path.read_text() == original
    assert any(
        "git-harness-tools" in action and "no approval" in action for action in dry.setup_actions
    )
    result = adapter.configure(configuration_request)
    if name == "codex":
        value = tomllib.loads(path.read_text())
        assert '# user comment\nmodel = "user-model"' in path.read_text()
        servers = value["mcp_servers"]
    elif name == "opencode":
        _, value = document(path.read_text())
        assert "// user comment" in path.read_text() and value["model"] == "user-model"
        servers = value["mcp"]["servers"]
    else:
        value = json.loads(path.read_text())
        assert value["user"] is True
        servers = value["mcpServers"]
    assert servers["other"]["command"] in ("user-tool", ["user-tool"])
    server = servers[NAME]
    argv = server["command"] if name == "opencode" else [server["command"], *server["args"]]
    assert argv == list(command(configuration_request))
    assert argv[-1] == str(configuration_request.launch_directory / "public agents/state.json")
    assert server["environment" if name == "opencode" else "env"] == {
        "GIT_HARNESS_DIR": "public agents",
        "GIT_HARNESS_FILE": "state.json",
    }
    if name != "claude":
        assert server["cwd"] == str(configuration_request.launch_directory)
    if name == "claude":
        assert "git-harness" in servers and servers["git-harness"]["args"][-1].endswith(
            "channel_server"
        )
    before = {
        p: (p.read_bytes(), p.stat().st_mtime_ns)
        for p in configuration_request.config_directory.rglob("*")
        if p.is_file()
    }
    again = adapter.configure(configuration_request)
    assert all(change.action == "unchanged" for change in again.changes)
    assert all((p.read_bytes(), p.stat().st_mtime_ns) == value for p, value in before.items())
    assert not any("enableAllProjectMcpServers" in p.read_text() for p in before)
    assert result.changes


@pytest.mark.parametrize(
    "current", [{}, {"command": "user-tool"}, {"command": "/bin/sh", "args": ["-c", "python"]}, []]
)
def test_foreign_same_name_is_refused(configuration_request, current):
    with pytest.raises(GitHarnessError, match="configuration|object"):
        merge_server(current, configuration_request)


def test_relocated_interpreter_and_owned_context_update_preserve_native_policy(
    configuration_request,
):
    current = merge_server(None, configuration_request)
    current["command"] = "/old/python3.11"
    current.update(disabled=True, tools={"message": {"approval": "ask"}})
    current["env"]["USER_VALUE"] = "literal"
    updated = merge_server(current, configuration_request)
    assert updated["command"] == configuration_request.executable[0]
    assert updated["disabled"] is True and updated["tools"] == current["tools"]
    assert updated["env"]["USER_VALUE"] == "literal"


def test_opencode_preserves_comments_inside_existing_owned_server(configuration_request):
    from git_harness.harnesses.opencode.mcp_config import tools_edit

    path = configuration_request.config_directory / PATHS["opencode"]
    path.parent.mkdir(parents=True)
    old = merge_server(None, configuration_request, local=True)
    old["command"][0] = "/old/python3.11"
    raw = json.dumps({"mcp": {"servers": {NAME: old}}}, indent=2)
    raw = raw.replace('"type": "local"', '/* native policy comment */ "type": "local"')
    raw = raw.replace('"GIT_HARNESS_DIR":', '// environment comment\n          "GIT_HARNESS_DIR":')
    path.write_text(raw)
    edit = tools_edit(configuration_request)
    edit.apply()
    assert "/* native policy comment */" in path.read_text()
    assert "// environment comment" in path.read_text()
    _, value = document(path.read_text())
    assert value["mcp"]["servers"][NAME]["command"][0] == configuration_request.executable[0]
    assert tools_edit(configuration_request).action == "unchanged"


@pytest.mark.parametrize(
    "text",
    [
        '{"mcp":[],}',
        '{"mcp":{"servers":[]}}',
        '{"mcp":{},"mcp":{}}',
        '{"x":NaN}',
        "/* unterminated",
    ],
)
def test_opencode_invalid_configuration_fails_before_writes(configuration_request, text):
    path = configuration_request.config_directory / PATHS["opencode"]
    path.parent.mkdir(parents=True)
    path.write_text(text)
    with pytest.raises(GitHarnessError):
        HARNESSES["opencode"].configure(configuration_request)
    assert path.read_text() == text and not (path.parent / "plugins").exists()


def test_jsonc_patch_preserves_comment_like_strings_and_trailing_comments():
    from git_harness.harnesses.opencode.mcp_config import replace_field

    original = (
        '{"keep":"https://example/ /* literal */ \\"}\\"", // retained\n'
        '"array":[1,2,], /* tail */ }'
    )
    updated = replace_field(original, ("mcp", "servers", NAME, "command"), ["literal"])
    clean, value = document(updated)
    assert value["keep"] == document(original)[1]["keep"] and value["array"] == [1, 2]
    assert "// retained" in updated and "/* tail */" in updated
    assert value["mcp"]["servers"][NAME]["command"] == ["literal"]
    assert clean


def test_codex_relocation_preserves_toml_comments_and_native_tool_policy(configuration_request):
    from git_harness.harnesses.codex.configuration import tools_edit

    edit = tools_edit(configuration_request)
    edit.apply()
    raw = edit.path.read_text().replace(configuration_request.executable[0], "/old/python3.11")
    raw = raw.replace("command = ", "# keep command comment\ncommand = ")
    raw = raw.replace('"/old/python3.11"', '"/old/python3.11" # keep inline comment')
    raw = raw.replace(
        "# git-harness-tools:end", 'default_tools_approval_mode = "prompt"\n# git-harness-tools:end'
    )
    edit.path.write_text(raw)
    updated = tools_edit(configuration_request)
    updated.apply()
    assert "# keep command comment" in edit.path.read_text()
    assert "# keep inline comment" in edit.path.read_text()
    assert (
        tomllib.loads(edit.path.read_text())["mcp_servers"][NAME]["default_tools_approval_mode"]
        == "prompt"
    )
    assert tools_edit(configuration_request).action == "unchanged"


@pytest.mark.parametrize("name", ["claude", "pi", "antigravity", "opencode"])
def test_null_owned_name_is_not_silently_replaced(configuration_request, name):
    path = configuration_request.config_directory / PATHS[name]
    path.parent.mkdir(parents=True, exist_ok=True)
    value = {"servers": {NAME: None}} if name == "opencode" else {NAME: None}
    value = {"mcp" if name == "opencode" else "mcpServers": value}
    text = json.dumps(value)
    path.write_text(text)
    with pytest.raises(GitHarnessError, match="must contain an object"):
        HARNESSES[name].configure(configuration_request)
    assert path.read_text() == text


def test_invalid_existing_native_environment_is_not_copied(configuration_request):
    current = merge_server(None, configuration_request)
    current["env"]["USER_VALUE"] = 42
    with pytest.raises(GitHarnessError, match="string values"):
        merge_server(current, configuration_request)


@pytest.mark.parametrize("reconfigure", [False, True])
@pytest.mark.parametrize("marker", ["🚀", "\x7f🚀"])
def test_codex_supplementary_unicode_roundtrips_and_preserves_user_settings(
    configuration_request, reconfigure, marker
):
    from git_harness.harnesses.codex.configuration import tools_edit

    launch = configuration_request.launch_directory / ("agent-" + marker + ' # "quoted"')
    launch.mkdir()
    request = replace(
        configuration_request,
        launch_directory=launch,
        config_directory=configuration_request.config_directory if reconfigure else launch,
        executable=(str(launch / "python-🐍/python3"), *configuration_request.executable[1:]),
        environment={
            **configuration_request.environment,
            "GIT_HARNESS_DIR": "public-📁",
            "GIT_HARNESS_FILE": "state-🎯.json",
        },
    )
    if reconfigure:
        initial = tools_edit(configuration_request)
        initial.apply()
        text = initial.path.read_text()
        text = text.replace("command = ", "# retained command comment\ncommand = ")
        text = text.replace("env = { ", 'env = { "USER_🔑" = "literal-🌱", ')
        text = text.replace(
            "# git-harness-tools:end",
            'default_tools_approval_mode = "prompt"\n# git-harness-tools:end',
        )
        text += '\n# unrelated user table\n[mcp_servers.other]\ncommand="user-tool"\n'
        initial.path.write_text(text)
    edit = tools_edit(request)
    assert edit.action == ("update" if reconfigure else "create")
    parsed = tomllib.loads(edit.after.decode())
    server = parsed["mcp_servers"][NAME]
    assert [server["command"], *server["args"]] == list(command(request))
    assert server["cwd"] == str(launch.resolve())
    assert server["env"]["GIT_HARNESS_DIR"] == "public-📁"
    assert server["env"]["GIT_HARNESS_FILE"] == "state-🎯.json"
    if reconfigure:
        assert server["env"]["USER_🔑"] == "literal-🌱"
        assert server["default_tools_approval_mode"] == "prompt"
        assert parsed["mcp_servers"]["other"]["command"] == "user-tool"
        assert "# retained command comment" in edit.after.decode()
        assert "# unrelated user table" in edit.after.decode()
    else:
        assert not edit.path.exists()  # Planning/preview does not write.
    edit.apply()
    before = (edit.path.read_bytes(), edit.path.stat().st_mtime_ns)
    assert tools_edit(request).action == "unchanged"
    assert (edit.path.read_bytes(), edit.path.stat().st_mtime_ns) == before
