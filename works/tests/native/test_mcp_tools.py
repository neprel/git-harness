"""Opt-in actual project-local MCP discovery and tool execution in each native host."""

import pytest

from tests.native.mcp_tools import exercise
from tests.support.acceptance import CLIENTS

pytestmark = pytest.mark.native


@pytest.mark.parametrize("client", CLIENTS)
def test_project_local_tools(request, monkeypatch, tmp_path, client):
    report = exercise(request, monkeypatch, tmp_path / "mcp-evidence", client)
    assert report["result"] == "passed"
