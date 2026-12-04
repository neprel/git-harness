"""Test-only fake harness, exercised through the public typed interfaces."""

import platform
import sys
from argparse import ArgumentParser, Namespace
from dataclasses import replace
from importlib import resources
from pathlib import Path

import pytest

from git_harness.cli import main
from git_harness.commands import COMMANDS
from git_harness.delivery import DeliveryStatus
from git_harness.harnesses import HARNESSES
from git_harness.harnesses.base import (
    Capabilities,
    ConfigureRequest,
    DiscoverRequest,
    Harness,
    LaunchRequest,
    ProbeRequest,
    ReadHistoryRequest,
    SendRequest,
    Unsupported,
    WriteHistoryRequest,
)
from git_harness.history import (
    CompactionContent,
    EventKind,
    Image,
    MessageContent,
    PortableEvent,
    ProjectionBoundary,
    Provenance,
    Role,
    ToolCallContent,
    ToolResultContent,
)
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner
from tests.support.fake_harness import FakeHarness

pytestmark = pytest.mark.integration


class FakeFlow:
    name = "fakeflow"
    description = "Exercise fake harness capabilities through unchanged dispatch."

    def configure(self, parser: ArgumentParser) -> None:
        parser.add_argument("--harness", required=True)

    def execute(self, args: Namespace) -> int:
        adapter = HARNESSES[args.harness]
        assert args.fake_label == "hello"
        discovered = adapter.discover(DiscoverRequest(args.launch_directory, {}))
        assert discovered.evidence == ("fake evidence",)
        native = discovered.session
        assert adapter.probe(ProbeRequest(native, 2)).available is True
        planned = adapter.launch(
            LaunchRequest(
                args.launch_directory, args.launch_directory / "target.json", {}, native.session_id
            )
        )
        assert planned.argv == ("fake-executable", "--session", "native-A")
        assert planned.cwd == args.launch_directory
        owner = RuntimeOwner("fox-a123", ProcessIdentity(123, 100.0), "runtime-token")
        payload = "Unicode 世界\n$(false); multiline message"
        sent = adapter.send(SendRequest(replace(native, owner=owner), payload, 2, owner))
        assert sent.status == DeliveryStatus.ACCEPTED and adapter.sent == [payload]
        # Repeated identical text stays separate through an import/export contract.
        events = tuple(
            PortableEvent(
                str(i),
                Provenance("fake", "native-A", i),
                EventKind.MESSAGE,
                MessageContent("same"),
                Role.USER,
            )
            for i in range(2)
        )
        projection = ProjectionBoundary(1, 2, "1")
        written = adapter.write_history(
            WriteHistoryRequest(args.launch_directory, {}, events, projection, 2)
        )
        assert written.verified and written.projection.event_count == 2
        assert written.losses == ()
        read = adapter.read_history(ReadHistoryRequest(written.session, 2))
        assert read.events == events and read.events[0].event_id != read.events[1].event_id
        assert read.cursor.record_count == 2
        assert read.cursor.session_id == written.session.session_id
        configuration = adapter.configure(
            ConfigureRequest(
                args.launch_directory, args.launch_directory, {}, ("git-harness",), True
            )
        )
        assert configuration.changes[0].action == "unchanged"
        assert not configuration.changes[0].path.exists()
        return 0


def test_new_command_and_harness_need_only_explicit_registry_entries(monkeypatch):
    fake = FakeHarness()
    assert isinstance(fake, Harness)
    monkeypatch.setitem(HARNESSES, fake.name, fake)
    monkeypatch.setitem(COMMANDS, FakeFlow.name, FakeFlow())
    assert main(["fakeflow", "--harness", "fake", "--fake-label", "hello"]) == 0
    assert main(["fakeflow", "--harness", "fake", "--fake-label", "bad"]) == 2
    assert main(["config", "--harness", "fake"]) == 0
    assert (Path.cwd() / "AGENTS.md").is_file()
    assert (Path.cwd() / ".gitignore").is_file()


@pytest.mark.parametrize("name", ["opencode", "pi"])
def test_native_capabilities_match_the_verified_platform(name, tmp_path):
    adapter = HARNESSES[name]
    assert isinstance(adapter, Harness)
    mac_intel = sys.platform == "darwin" and platform.machine() == "x86_64"
    opencode_supported = sys.platform == "linux" or mac_intel
    pi_supported = (sys.platform == "linux" and platform.machine() == "aarch64") or mac_intel
    if name == "opencode" and opencode_supported:
        from git_harness.harnesses.base import Capability

        assert adapter.capabilities.supported == frozenset(
            {
                Capability.PROBE,
                Capability.CONFIGURE,
                Capability.SEND,
                Capability.LAUNCH,
                Capability.READ_HISTORY,
                Capability.WRITE_HISTORY,
            }
        )
        assert adapter.capabilities.activation_ownership
    elif name == "pi" and pi_supported:
        from git_harness.harnesses.base import Capability

        assert adapter.capabilities == Capabilities(
            frozenset(Capability),
            tested_versions=("0.80.6",),
            identity_environment=("_GIT_HARNESS_PI_REGISTRATION",),
        )
    else:
        assert adapter.capabilities == Capabilities(
            identity_environment=("_GIT_HARNESS_OPENCODE_REGISTRATION",)
            if name == "opencode"
            else ("_GIT_HARNESS_PI_REGISTRATION",)
        )
    native = NativeSession(name, "synthetic", tmp_path)
    owner = RuntimeOwner("fox-a123", ProcessIdentity(123, 100.0), "runtime-token")
    requests = {
        "discover": DiscoverRequest(tmp_path, {}),
        "probe": ProbeRequest(native, 1),
        "launch": LaunchRequest(tmp_path, tmp_path / "target.json", {}),
        "send": SendRequest(native, "hello", 1, owner),
        "read_history": ReadHistoryRequest(native, 1),
        "write_history": WriteHistoryRequest(tmp_path, {}, (), ProjectionBoundary(0, 0, None), 1),
        "configure": ConfigureRequest(tmp_path, tmp_path, {}, ("git-harness",)),
    }
    for method, request in requests.items():
        if (
            name == "opencode"
            and method in {"launch", "read_history", "write_history"}
            and opencode_supported
        ):
            continue  # Supported launch/history paths have dedicated checks.
        if name == "opencode" and method in {"probe", "configure", "send"}:
            continue  # Implemented below the unchanged capability gate; tested separately.
        if name == "pi":
            continue  # Public composition is checked with valid pinned private fixtures.
        result = getattr(adapter, method)(request)
        assert isinstance(result, Unsupported)
        assert result.capability == method and "not implemented" in result.reason


@pytest.mark.parametrize("name,resource", [("opencode", "plugin.ts"), ("pi", "extension.ts")])
def test_resources_are_package_relative_without_claiming_functionality(name, resource):
    assert (
        f"managed-{name}:v1"
        in resources.files(f"git_harness.harnesses.{name}").joinpath(resource).read_text()
    )


def test_portable_tool_image_summary_values_have_explicit_content_types():
    image = Image("image/png", "c3ludGhldGlj")
    provenance = Provenance("fake", "native-A", 4, "event-A", 0)
    call = PortableEvent(
        "call",
        provenance,
        EventKind.TOOL_CALL,
        ToolCallContent("call-1", "read", {"path": "synthetic.txt"}),
        Role.ASSISTANT,
    )
    result = PortableEvent(
        "result",
        replace(provenance, record_index=5),
        EventKind.TOOL_RESULT,
        ToolResultContent("call-1", "synthetic result", (image,)),
        Role.TOOL,
    )
    summary = PortableEvent(
        "summary",
        replace(provenance, record_index=6),
        EventKind.COMPACTION,
        CompactionContent("compatible summary"),
    )
    assert call.content.call_id == result.content.call_id
    assert result.content.images[0] == image and summary.version == 1
    assert "thinking" not in {kind.value for kind in EventKind}


def test_source_layout_and_no_concrete_imports_in_core():
    import ast

    import git_harness

    root = Path(git_harness.__file__).parent
    assert set(COMMANDS) == {
        "config",
        "prime",
        "init",
        "check",
        "run",
        "stop",
        "sync",
        "message",
        "watcher",
        "timer",
    }
    for command in COMMANDS:
        assert (root / "commands" / f"{command}.py").is_file()
    for path in root.rglob("*.py"):
        if "harnesses" in path.parts:
            continue
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, ast.ImportFrom) and node.module:
                assert not any(f"harnesses.{name}" in node.module for name in HARNESSES)
