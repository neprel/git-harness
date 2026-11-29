"""Bounded portable probes; no Claude, Native SDK, model endpoint or real profile."""

import io
import json
import os
import ssl
import subprocess
import sys
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import portable_channel as probe
import pytest
import tls_bootstrap as tls

from git_harness.delivery import DeliveryResult, DeliveryStatus, deliver, message_payload
from git_harness.harnesses.base import Activity, ProbeResult
from git_harness.harnesses.claude import launch, metadata
from git_harness.session import NativeSession, RuntimeOwner, register

SID = "10000000-0000-4000-8000-000000000001"


@pytest.fixture
def workspace(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[2] / "works"))
    from tests.support.workspace import Workspace

    return Workspace(tmp_path.resolve())


def initialized(writer=None):
    stream = io.BytesIO()
    wire = probe.Wire(writer or stream.write)
    wire.receive(
        probe.frame(
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": probe.VERSION,
                    "clientInfo": {"name": "fake-client", "version": "0"},
                    "capabilities": {},
                },
            }
        )
    )
    wire.receive(probe.frame({"jsonrpc": "2.0", "method": "notifications/initialized"}))
    return wire, stream


def test_stdio_handshake_is_real_python_child_not_a_native_harness():
    command = [sys.executable, "-I", str(Path(probe.__file__).resolve()), "--mcp"]
    messages = [
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2026-07-28",
                "clientInfo": {"name": "fake", "version": "0"},
                "capabilities": {},
            },
        },
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "ping"},
    ]
    result = subprocess.run(
        command,
        input=b"".join(map(probe.frame, messages)),
        capture_output=True,
        timeout=3,
        check=True,
    )
    replies = [json.loads(line) for line in result.stdout.splitlines()]
    assert replies[0]["result"]["protocolVersion"] == probe.VERSION
    assert replies[0]["result"]["capabilities"] == {"experimental": {"claude/channel": {}}}
    assert replies[1] == {"jsonrpc": "2.0", "id": 2, "result": {}}
    assert not result.stderr


@pytest.mark.parametrize("raw", [b"{}", b"[]\n", b'{"jsonrpc":"1.0"}\n', b"{}\n{}\n"])
def test_malformed_frame_never_initializes(raw):
    wire = probe.Wire(lambda _: pytest.fail("no output"))
    with pytest.raises((ValueError, TypeError)):
        wire.receive(raw)
    assert not wire.initialized


def test_initialized_order_and_unknown_request():
    wire = probe.Wire(lambda _: None)
    with pytest.raises(ValueError):
        wire.receive(probe.frame({"jsonrpc": "2.0", "method": "notifications/initialized"}))
    wire, stream = initialized()
    with pytest.raises(ValueError):
        wire.receive(probe.frame({"jsonrpc": "2.0", "method": "notifications/initialized"}))
    wire.receive(probe.frame({"jsonrpc": "2.0", "id": 3, "method": "not_supported"}))
    assert json.loads(stream.getvalue().splitlines()[-1])["error"]["code"] == -32601


@pytest.fixture
def binding(workspace):
    parent = probe.ParentFacts(
        123,
        45.5,
        os.geteuid(),
        "12345",
        "linux::[fake-domain]",
        next(iter(metadata._EXECUTABLE_HASHES)),
        workspace.work,
    )
    observed = metadata.Observation(
        parent.pid,
        parent.proc_start,
        parent.pid_domain,
        parent.executable_sha256,
        parent.cwd,
        SID,
        "idle",
    )
    return parent, observed


@pytest.mark.parametrize("busy", [False, True])
def test_fake_parent_binding_uses_native_cwd_and_one_configured_target(workspace, binding, busy):
    parent, observed = binding
    env = {
        **workspace.environment,
        "GIT_HARNESS_DIR": "selected",
        "GIT_HARNESS_FILE": "custom.json",
    }
    original = env.copy()
    scope = probe.bind(
        parent, replace(observed, status="busy" if busy else "idle"), parent.pid, SID, env
    )
    assert scope.target.path == workspace.work / "selected/custom.json"
    assert scope.parent.cwd == workspace.work and scope.native_id == SID
    assert env == original and not scope.target.path.parent.exists()
    explicit = workspace.root / "elsewhere.json"
    scope = probe.bind(
        parent, observed, parent.pid, SID, {**env, launch.REGISTRATION: str(explicit)}
    )
    assert scope.target.path == explicit and scope.parent.cwd == parent.cwd


@pytest.mark.parametrize(
    "change", ["pid", "birth", "uid", "domain", "digest", "cwd", "sid", "ppid"]
)
def test_fake_parent_or_target_mismatch_refuses(workspace, binding, change):
    parent, observed = binding
    ppid, sid = parent.pid, SID
    if change == "pid":
        observed = replace(observed, pid=124)
    elif change == "birth":
        observed = replace(observed, proc_start="54321")
    elif change == "uid":
        parent = replace(parent, uid=parent.uid + 1)
    elif change == "domain":
        observed = replace(observed, pid_domain="different")
    elif change == "digest":
        parent = replace(parent, executable_sha256="0" * 64)
    elif change == "cwd":
        observed = replace(observed, cwd=workspace.root)
    elif change == "sid":
        sid = "20000000-0000-4000-8000-000000000002"
    else:
        ppid += 1
    with pytest.raises(ValueError):
        probe.bind(parent, observed, ppid, sid, workspace.environment)


def test_changed_child_environment_cannot_redirect_parent_home_or_target(workspace, binding):
    parent, observed = binding
    # Configured child env is intentionally not a parameter of bind: Native
    # parent facts/environment and the independent publication are selected.
    child_env = {"HOME": "/unrelated", "CLAUDE_CODE_SESSION_ID": "fake"}
    scope = probe.bind(parent, observed, parent.pid, SID, workspace.environment)
    assert scope.home != Path(child_env["HOME"])
    assert scope.native_id != child_env["CLAUDE_CODE_SESSION_ID"]
    with pytest.raises(ValueError):
        probe.bind(
            parent,
            replace(observed, session_id="new-after-clear"),
            parent.pid,
            SID,
            workspace.environment,
        )


@pytest.mark.parametrize("change", ["birth", "home", "target"])
def test_captured_fake_scope_revalidation_refuses_changes(workspace, binding, change):
    parent, observed = binding
    env = workspace.environment.copy()
    scope = probe.bind(parent, observed, parent.pid, SID, env)
    assert probe.revalidate(scope, parent, observed, parent.pid, SID, env) == scope
    if change == "birth":
        parent = replace(parent, created_at=parent.created_at + 1)
    elif change == "home":
        env["CLAUDE_CONFIG_DIR"] = str(workspace.root / "different-profile")
    else:
        env["GIT_HARNESS_FILE"] = "changed.json"
    with pytest.raises(ValueError, match="captured scope changed"):
        probe.revalidate(scope, parent, observed, parent.pid, SID, env)


def test_selective_configuration_dryrun_idempotence_and_user_conflict(workspace):
    path = workspace.work / ".mcp.json"
    path.write_text(json.dumps({"mcpServers": {"keep": {"command": "user-owned"}}}))
    before = path.read_bytes(), path.stat().st_mtime_ns
    edit = probe.configuration(path, sys.executable, Path(probe.__file__))
    edit.validate()
    assert (path.read_bytes(), path.stat().st_mtime_ns) == before
    edit.apply()
    data = json.loads(path.read_text())
    assert data["mcpServers"]["keep"] == {"command": "user-owned"}
    before = path.read_bytes(), path.stat().st_mtime_ns
    probe.configuration(path, sys.executable, Path(probe.__file__)).apply()
    assert (path.read_bytes(), path.stat().st_mtime_ns) == before
    data["mcpServers"][probe.NAME]["command"] = "somebody-else"
    path.write_text(json.dumps(data))
    original = path.read_bytes()
    from git_harness.errors import GitHarnessError

    with pytest.raises(GitHarnessError):
        probe.configuration(path, sys.executable, Path(probe.__file__)).validate()
    assert path.read_bytes() == original


@pytest.mark.parametrize("mode", ["before-initialized", "written", "partial-write", "wrong-owner"])
def test_actual_common_delivery_routes_without_native_or_retry(workspace, monkeypatch, mode):
    from git_harness.processes import ProcessIdentity
    from git_harness.session import Target
    from tests.support.fake_harness import FakeHarness

    written = []

    def write(data):
        written.append(data)
        if mode == "partial-write":
            raise BrokenPipeError("synthetic after possible bytes")

    wire, _ = initialized()
    wire.write = write
    wire.initialized = mode != "before-initialized"

    class Adapter(FakeHarness):
        def send(self, request):
            actual = request.expected_owner
            if mode == "wrong-owner":
                actual = replace(actual, runtime_id="different")
            return wire.send(request.message, request.expected_owner, actual)

        def probe(self, request):
            return ProbeResult(
                True,
                Activity.BUSY if mode == "written" else Activity.IDLE,
                "fake positive native state",
                safe_queue=True,
                safe_terminal=True,
            )

    adapter = Adapter()
    target = Target(workspace.work / "agent.json", workspace.work)
    import psutil

    process = ProcessIdentity(os.getpid(), psutil.Process().create_time())
    native = NativeSession(
        adapter.name, SID, workspace.work, owner=RuntimeOwner("", process, "fake-current")
    )
    register(target, native, adapter, 2)
    # Tmux fallback is a spy, not a pane or terminal invocation.
    fallback = []
    spy = SimpleNamespace(
        send=lambda *args: (
            fallback.append(args),
            DeliveryResult(DeliveryStatus.ACCEPTED, "fake fallback", "tmux"),
        )[1]
    )
    # Use the actual selected registration and common policy; only its transport
    # facade gains the standard tmux endpoint needed to test fallback routing.
    # Re-register through Core, never rewrite a proof/owner by hand.
    register(target, replace(native, endpoints={"tmux_pane_id": "%99"}), adapter, 2)
    payload = message_payload("/literal 世界\nline", target)
    result = deliver(target, payload, {adapter.name: adapter}, 2, fallback=spy)
    if mode in {"written", "partial-write"}:
        assert result.status is DeliveryStatus.UNCERTAIN and len(written) == 1 and not fallback
        assert json.loads(written[0])["params"]["content"] == payload
        assert json.loads(payload) == {"from": str(target.path), "message": "/literal 世界\nline"}
    else:
        assert result.status is DeliveryStatus.ACCEPTED and len(fallback) == 1 and not written


def test_tls_normal_bootstrap_and_negative_verification(workspace):
    with tls.fixture(workspace.root) as (server, ca):
        status, body = tls.request(
            server, ca, "POST", tls.EVAL, {"attributes": {"id": "synthetic"}}
        )
        assert status == 200 and body == tls.FEATURES
        status, body = tls.request(server, ca, "GET", tls.POLICY)
        assert status == 200 and body == tls.ALLOW
        assert len(server.bootstrap) == 2 and not server.requests and not server.rejections
        for options in ({"trust": False}, {"hostname": "wrong.example"}):
            with pytest.raises(ssl.SSLCertVerificationError):
                tls.request(server, ca, "GET", tls.POLICY, **options)
        status, _ = tls.request(server, ca, "GET", tls.POLICY, auth="wrong")
        assert status == 401
        status, _ = tls.request(server, ca, "GET", "/unexpected")
        assert status == 404
        assert len(server.bootstrap) == 2 and not server.requests
    # All certificate/private-key data are temporary synthetic fixture material;
    # no Native account, TLS global or product setting was touched.
