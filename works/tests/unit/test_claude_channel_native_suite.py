"""Current Channels test support: Python-only protocol/renderer/oracle checks."""

import copy
import hashlib
import http.client
import json
import os
import shutil
import socket
import ssl
import subprocess
import sys
import time
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
from urllib.parse import urlencode

import pytest

from tests.native.claude import channel_controller as controller
from tests.native.claude import channel_fixture as fixture
from tests.native.claude import channel_tls as tls

pytestmark = pytest.mark.unit
WIRE = json.loads((Path(__file__).parents[1] / "native/claude/wire.json").read_text())
BOOTSTRAP_QUERY = urlencode({"model": WIRE["model"], "entrypoint": "cli"})
REGISTRY_QUERY = urlencode(
    {"version": "latest", "limit": "100", "visibility": "commercial,gsuite,enterprise,health"}
)


@pytest.mark.parametrize("change", [None, "enabled", "disabled", "all-servers"])
def test_channel_project_approval_survives_real_configure_before_native_start(
    tmp_path, monkeypatch, change
):
    from contextlib import nullcontext

    from git_harness.harnesses import HARNESSES
    from tests.native.claude import channel_capsule as capsule
    from tests.support import native_isolation

    output, root = tmp_path / "output", tmp_path / "native"
    manifest = tmp_path / "manifest.json"
    record = {"executable": "/never-executed/claude", "sha256": "controlled"}
    manifest.write_text(json.dumps({"schema_version": 1, "clients": {"claude": record}}))
    request = SimpleNamespace(
        config=SimpleNamespace(
            getoption=lambda name: manifest if name == "--native-manifest" else "claude"
        )
    )
    monkeypatch.setattr(capsule.platform, "machine", lambda: "x86_64")
    monkeypatch.setattr(capsule.sys, "platform", "darwin")
    monkeypatch.setattr(capsule.socket, "gethostbyname", lambda _: "127.0.0.1")
    listener = SimpleNamespace(bind=lambda _: None)
    monkeypatch.setattr(capsule.socket, "socket", lambda: nullcontext(listener))
    monkeypatch.setattr(native_isolation, "enable_loopback", lambda: None)
    monkeypatch.setattr(native_isolation, "verify_isolation", lambda: {"controlled": True})
    monkeypatch.setattr(capsule, "verify_client", lambda actual: actual == record)
    monkeypatch.setattr(capsule, "certificates", lambda *a, **k: (tmp_path,) * 3)
    monkeypatch.setattr(capsule, "_redirect_mcp", lambda *a: None)
    for name in ("ROOT", "TARGET", "PAYLOAD", "ENVELOPE"):
        monkeypatch.setattr(fixture, name, getattr(fixture, name))
    configured = HARNESSES["claude"].configure
    settings_before = []

    def configure(actual):
        result = configured(actual)
        settings = actual.config_directory / ".claude/settings.json"
        data = json.loads(settings.read_text())
        settings_before.append(data.copy())
        if change == "enabled":
            data["enabledMcpjsonServers"].append("unrelated-server")
        elif change == "disabled":
            data["disabledMcpjsonServers"] = ["git-harness"]
        elif change == "all-servers":
            data["enableAllProjectMcpServers"] = True
        settings.write_text(json.dumps(data))
        return result

    monkeypatch.setattr(HARNESSES["claude"], "configure", configure)
    reached = []

    def stop_before_proxy(*args):
        reached.append(True)
        raise RuntimeError("controlled stop before network and native startup")

    monkeypatch.setattr(capsule, "ThreadingHTTPServer", stop_before_proxy)
    report = capsule.exercise(request, monkeypatch, output, root)
    assert settings_before[0]["disabledMcpjsonServers"] == ["unrelated-server", "git-harness-tools"]
    if change:
        assert report["error_type"] == "AssertionError" and not reached
        assert "fixture_mcp_approval" not in report
    else:
        assert reached == [True]
        assert report["configuration_preserved"]
        assert report["fixture_mcp_approval"] == {
            "file": ".claude/settings.json",
            "enabledMcpjsonServers": ["git-harness"],
            "consent_menu_coverage": False,
        }
        assert report["error"] == repr(
            RuntimeError("controlled stop before network and native startup")
        )


def test_wait_failure_reports_predicate_call_site_without_native(tmp_path):
    case = controller.Scenario(tmp_path, "never-executed")
    case.view = SimpleNamespace(pump=lambda: None, status=0)

    def caller():
        return case.wait(lambda: False)

    with pytest.raises(RuntimeError, match="TUI ended"):
        caller()
    assert case.report["stage"] == "channel_wait"
    assert (
        case.report["failure_observation"]["wait_call_line"] == caller.__code__.co_firstlineno + 1
    )


def test_reply_observation_uses_current_rendered_frame_not_raw_history(tmp_path):
    case = controller.Scenario(tmp_path, "never-executed")
    # The fixed text can be drawn across a CR/cursor-position sequence.
    split = fixture.FIXED[:-1].encode() + b"\r\x1b[26C" + fixture.FIXED[-1:].encode()
    assert fixture.FIXED not in controller.plain(split)
    frames = iter([fixture.FIXED[:-1], fixture.FIXED, "", "unrelated private text"])
    captures = []

    def capture():
        captures.append(True)
        return next(frames)

    case.view = SimpleNamespace(output=split, renderer=SimpleNamespace(capture=capture))
    assert not case.reply_rendered()
    assert case.report["failure_observation"] == {
        "reply_raw_contiguous": False,
        "reply_rendered_current": False,
        "reply_rendered_any": False,
    }
    assert case.reply_rendered()
    case.view.output = fixture.FIXED.encode()  # Old byte history is not current authority.
    assert not case.reply_rendered()
    assert not case.reply_rendered()
    assert len(captures) == 4
    assert case.report["failure_observation"] == {
        "reply_raw_contiguous": True,
        "reply_rendered_current": False,
        "reply_rendered_any": True,
    }
    assert all(isinstance(value, bool) for value in case.report["failure_observation"].values())


@pytest.mark.parametrize("selected", [0, 1, 2, None])
def test_final_frame_selection_is_a_scalar_known_menu_observation(selected):
    options = (
        "Use this MCP server",
        "Use this and all future MCP servers in this project",
        "Continue without using this MCP server",
    )
    server = "git-harness" if selected is not None else "unknown-private-server"
    frame = "\n".join(
        [
            "New MCP server found in this project: " + server,
            *[("❯ " if index == selected else "") + text for index, text in enumerate(options)],
        ]
    )
    assert controller.observed_mcp_selection(frame) == selected


@pytest.mark.parametrize("mode", ["success", "stuck", "slow", "wrong-start"])
def test_mcp_keys_require_each_readback_with_one_shared_budget(tmp_path, monkeypatch, mode):
    clock = [0.0]
    monkeypatch.setattr(controller.time, "monotonic", lambda: clock[0])
    case = controller.Scenario(tmp_path, "never-executed")

    class Menu:
        status = None
        selected = 1 if mode == "wrong-start" else 2

        def __init__(self):
            self.keys = []
            self.pending = False
            self.pumps = 0

        def screen(self):
            options = (
                "Use this MCP server",
                "Use this and all future MCP servers in this project",
                "Continue without using this MCP server",
            )
            return "\n".join(
                ["New MCP server found in this project: git-harness"]
                + [("❯ " if i == self.selected else "") + text for i, text in enumerate(options)]
            )

        def write(self, raw):
            assert raw == b"\x1b[A" and not self.pending
            self.keys.append(raw)
            self.pending = True

        def pump(self):
            clock[0] += 0.1
            self.pumps += 1
            if mode in {"stuck", "slow"} and self.pumps == 100:
                raise RuntimeError("controlled observation ended")
            if self.pending and (
                mode == "success" or mode == "slow" and len(self.keys) == 1 and clock[0] >= 2.5
            ):
                self.selected -= 1
                self.pending = False

    case.view = Menu()
    if mode == "success":
        case.select_this_mcp()
        assert case.view.selected == 0 and len(case.view.keys) == 2
    elif mode == "wrong-start":
        with pytest.raises(RuntimeError):
            case.select_this_mcp()
        assert not case.view.keys
    else:
        with pytest.raises(RuntimeError, match="controlled observation"):
            case.select_this_mcp()
        assert len(case.view.keys) == (1 if mode == "stuck" else 2)


TOOL_PATHS = tuple(str(Path(tool).parent) for name in ("openssl",) if (tool := shutil.which(name)))


@pytest.fixture(autouse=True)
def fixture_tools(isolated_environment, monkeypatch):
    # Restore only existing OS test-tool lookup within the private test profile.
    monkeypatch.setenv("PATH", os.pathsep.join((*TOOL_PATHS, os.defpath)))


def tls_request(
    server,
    ca,
    method,
    path,
    body=None,
    *,
    hostname=tls.HOST,
    auth="local-dummy",
    trust=True,
    request_host=tls.HOST,
):
    """Connect only to loopback while retaining normal hostname and chain verification."""
    context = ssl.create_default_context(cafile=str(ca) if trust else None)
    client = http.client.HTTPSConnection(hostname, server.server_port, context=context)
    import socket

    client._create_connection = lambda address, timeout, source_address=None: (
        socket.create_connection(("127.0.0.1", server.server_port), timeout, source_address)
    )
    try:
        encoded = json.dumps(body) if body is not None else None
        client.request(
            method,
            path,
            encoded,
            headers={"Host": request_host, "x-api-key": auth, "Content-Type": "application/json"},
        )
        response = client.getresponse()
        raw = response.read()
        return response.status, raw if method == "HEAD" else json.loads(raw)
    finally:
        client.close()


def test_isolated_controller_import_does_not_depend_on_pytest_path(tmp_path):
    path = Path(controller.__file__).resolve()
    code = (
        "import pty,runpy,sys;"
        "pty.fork=lambda:sys.exit('unexpected Native PTY fork');"
        "runpy.run_path(sys.argv[1],run_name='preflight_import_only');"
        "print('ISOLATED_CONTROLLER_IMPORTED_WITHOUT_NATIVE')"
    )
    result = subprocess.run(
        [sys.executable, "-I", "-B", "-c", code, str(path)],
        cwd=tmp_path,
        env={"PATH": os.defpath},
        capture_output=True,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == b"ISOLATED_CONTROLLER_IMPORTED_WITHOUT_NATIVE"


def request():
    return {
        "model": WIRE["model"],
        "messages": [{"role": "user", "content": [{"type": "text", "text": fixture.ENVELOPE}]}],
    }


def test_only_exact_synthetic_channel_or_known_title_can_get_fixed_reply():
    body = request()
    assert fixture.classify(body, WIRE) == "main"
    body["messages"][0]["content"] = fixture.ENVELOPE
    assert fixture.classify(body, WIRE) == "main"
    body["messages"][0]["content"] = WIRE["title_template"].format(payload=fixture.ENVELOPE)
    assert fixture.classify(body, WIRE) == "title"


@pytest.mark.parametrize("change", ["model", "role", "extra-turn", "payload", "context", "block"])
def test_unknown_model_or_content_is_refused_before_fixed_response(change):
    body = request()
    if change == "model":
        body["model"] = "unknown"
    elif change == "role":
        body["messages"][0]["role"] = "assistant"
    elif change == "extra-turn":
        body["messages"].append(copy.deepcopy(body["messages"][0]))
    elif change == "payload":
        body["messages"][0]["content"][0]["text"] += " changed"
    elif change == "context":
        body["messages"][0]["content"].insert(0, {"type": "text", "text": "unknown context"})
    else:
        body["messages"][0]["content"][0]["type"] = "tool_result"
    with pytest.raises(ValueError):
        fixture.classify(body, WIRE)


def test_native_controlled_tool_context_keeps_exact_channel_envelope():
    body = request()
    body["messages"][0]["content"] = [
        {"type": "text", "text": WIRE["channel_tool_context_prefix"] + "\n</system-reminder>"},
        {"type": "text", "text": fixture.ENVELOPE},
    ]
    assert fixture.classify(body, WIRE) == "main"


@pytest.mark.parametrize("slot", [0, 1])
def test_optional_project_context_keeps_native_channel_payload_and_tool_context(slot):
    body = request()
    content = body["messages"][0]["content"]
    content.insert(
        0, {"type": "text", "text": WIRE["channel_tool_context_prefix"] + "\n</system-reminder>"}
    )
    content.insert(
        slot,
        {
            "type": "text",
            "text": WIRE["project_instruction_context_prefix"]
            + "\ncontrolled project instructions\n</system-reminder>",
        },
    )
    assert fixture.classify(body, WIRE) == "main"


@pytest.mark.parametrize("change", ["unknown", "truncated", "nested", "duplicate", "payload"])
def test_project_context_never_admits_unknown_channel_context_or_changed_payload(change):
    body = request()
    content = body["messages"][0]["content"]
    block = {
        "type": "text",
        "text": WIRE["project_instruction_context_prefix"] + "\n</system-reminder>",
    }
    if change == "unknown":
        block["text"] = "<system-reminder>\nUnknown project framing\n</system-reminder>"
    elif change == "truncated":
        block["text"] = block["text"].removesuffix("</system-reminder>")
    elif change == "nested":
        block["text"] += "<system-reminder>extra</system-reminder>"
    elif change == "duplicate":
        content.insert(0, copy.deepcopy(block))
    else:
        content[-1]["text"] += " changed"
    content.insert(0, block)
    with pytest.raises(ValueError):
        fixture.classify(body, WIRE)


@pytest.mark.parametrize("change", ["unknown_tool", "truncated", "nested"])
def test_native_tool_context_does_not_accept_unknown_or_malformed_reminder(change):
    text = WIRE["channel_tool_context_prefix"] + "\n</system-reminder>"
    if change == "unknown_tool":
        text = text.replace("mcp__git-harness__channel", "mcp__unrelated__channel")
    elif change == "truncated":
        text = text.removesuffix("</system-reminder>")
    else:
        text += "<system-reminder>extra</system-reminder>"
    body = request()
    body["messages"][0]["content"] = [
        {"type": "text", "text": text},
        {"type": "text", "text": fixture.ENVELOPE},
    ]
    with pytest.raises(ValueError):
        fixture.classify(body, WIRE)


def test_official_registry_url_list_is_empty_and_repeatable_offline(tmp_path):
    ca, cert, key = tls.certificates(tmp_path)
    with fixture.fixture(tmp_path, WIRE, cert, key, port=0) as server:
        assert tls_request(server, ca, "GET", fixture.REGISTRY_URLS_PATH) == (200, {"urls": []})
        assert tls_request(server, ca, "GET", fixture.REGISTRY_URLS_PATH) == (200, {"urls": []})
        assert server.counts["registry_urls"] == 2 and not server.requests


@pytest.mark.parametrize(
    "path", ["/api/directory/server-urls?extra=true", "/api/directory/unknown"]
)
def test_registry_urls_does_not_accept_unknown_query_or_route(tmp_path, path):
    ca, cert, key = tls.certificates(tmp_path)
    with fixture.fixture(tmp_path, WIRE, cert, key, port=0) as server:
        assert tls_request(server, ca, "GET", path)[0] == 404
        assert server.counts["registry_urls"] == 0 and not server.requests


def test_verified_tls_bootstrap_fixed_reply_and_duplicate_refusal(tmp_path):
    ca, cert, key = tls.certificates(tmp_path)
    (tmp_path / "release-main").touch()
    with fixture.fixture(tmp_path, WIRE, cert, key, port=0) as server:
        assert tls_request(server, ca, "POST", tls.EVAL, {"attributes": {"id": "synthetic"}}) == (
            200,
            tls.FEATURES,
        )
        assert tls_request(server, ca, "GET", tls.POLICY) == (200, tls.ALLOW)
        status, value = tls_request(server, ca, "POST", WIRE["path"], request())
        assert status == 200 and value["content"][0]["text"] == fixture.FIXED
        status, _ = tls_request(server, ca, "POST", WIRE["path"], request())
        assert status == 400 and (tmp_path / "unexpected-request").exists()
        assert server.counts["main"] == 1


def test_unsupported_http_protocol_cannot_bypass_channel_request_budget(tmp_path):
    ca, cert, key = tls.certificates(tmp_path)
    with fixture.fixture(tmp_path, WIRE, cert, key, port=0) as server:
        status, _ = tls_request(server, ca, "POST", "/v1/chat/completions", request())
        assert status == 404 and not server.requests and server.counts["main"] == 0


@pytest.mark.parametrize("host,path", list(fixture.HEALTH))
def test_normal_health_exact_host_path_tls_and_repeatable_read(tmp_path, host, path):
    ca, cert, key = tls.certificates(tmp_path, hostnames=(tls.HOST, fixture.AUTH_HOST))
    with fixture.fixture(tmp_path, WIRE, cert, key, port=0) as server:
        assert tls_request(server, ca, "GET", path, hostname=host, request_host=host) == (
            200,
            {"status": "ok"},
        )
        assert tls_request(server, ca, "GET", path, hostname=host, request_host=host) == (
            200,
            {"status": "ok"},
        )
        assert server.counts[fixture.HEALTH[(host, path)]] == 2
        assert not server.rejections
        assert not server.requests and server.counts["main"] == server.counts["title"] == 0


@pytest.mark.parametrize(
    "host,path",
    [
        (tls.HOST, "/v1/oauth/hello"),
        (fixture.AUTH_HOST, "/api/hello"),
        ("other.invalid", "/api/hello"),
    ],
)
def test_cross_host_health_route_is_refused(tmp_path, host, path):
    ca, cert, key = tls.certificates(tmp_path, hostnames=(tls.HOST, fixture.AUTH_HOST))
    with fixture.fixture(tmp_path, WIRE, cert, key, port=0) as server:
        assert tls_request(server, ca, "GET", path, request_host=host)[0] == 404
        assert server.counts["api_hello"] == server.counts["oauth_hello"] == 0


def test_health_tls_hostname_verification_is_not_disabled(tmp_path):
    ca, cert, key = tls.certificates(tmp_path, hostnames=(tls.HOST, fixture.AUTH_HOST))
    with fixture.fixture(tmp_path, WIRE, cert, key, port=0) as server:
        with pytest.raises(ssl.SSLCertVerificationError):
            tls_request(server, ca, "GET", "/api/hello", hostname="other.invalid")
        assert not any(server.counts.values())


@pytest.mark.parametrize("host,status", [(tls.HOST, 200), (fixture.AUTH_HOST, 404)])
def test_verified_tls_head_is_only_available_on_api_host(tmp_path, host, status):
    ca, cert, key = tls.certificates(tmp_path, hostnames=(tls.HOST, fixture.AUTH_HOST))
    with fixture.fixture(tmp_path, WIRE, cert, key, port=0) as server:
        client = http.client.HTTPSConnection(
            host, server.server_port, context=ssl.create_default_context(cafile=str(ca))
        )
        client._create_connection = lambda address, timeout, source_address=None: (
            socket.create_connection(("127.0.0.1", server.server_port), timeout, source_address)
        )
        try:
            for _ in range(4):
                client.request("HEAD", "/", headers={"Host": host})
                response = client.getresponse()
                assert response.status == status
                response.read()
        finally:
            client.close()
        assert server.counts["head"] == (4 if status == 200 else 0)
        assert (tmp_path / "unexpected-request").exists() == (status != 200)


@pytest.mark.parametrize(
    "host,path,kind,status,reply",
    [
        (tls.HOST, tls.POLICY, "policy", 200, tls.ALLOW),
        (tls.HOST, "/api/hello", "api_hello", 200, {"status": "ok"}),
        (fixture.AUTH_HOST, "/v1/oauth/hello", "oauth_hello", 200, {"status": "ok"}),
        (tls.HOST, fixture.REGISTRY_URLS_PATH, "registry_urls", 200, {"urls": []}),
        (
            tls.HOST,
            fixture.BOOTSTRAP_PATH + "?" + BOOTSTRAP_QUERY,
            "bootstrap",
            200,
            {"additional_model_options": []},
        ),
        (
            tls.HOST,
            fixture.PENGUIN_PATH,
            "penguin",
            200,
            {"enabled": False, "disabled_reason": "preference"},
        ),
        (
            tls.HOST,
            fixture.REGISTRY_PATH + "?" + REGISTRY_QUERY,
            "registry",
            200,
            {"servers": [], "metadata": {}},
        ),
        (tls.HOST, fixture.SETTINGS_PATH, "settings_absent", 404, {}),
        (
            tls.HOST,
            fixture.METRICS_ENABLED_PATH,
            "metrics_enabled",
            200,
            {"metrics_logging_enabled": True},
        ),
    ],
)
def test_supported_idempotent_reads_repeat_without_consuming_model_allowances(
    tmp_path, host, path, kind, status, reply
):
    ca, cert, key = tls.certificates(tmp_path, hostnames=(tls.HOST, fixture.AUTH_HOST))
    with fixture.fixture(tmp_path, WIRE, cert, key, port=0) as server:
        for _ in range(9):
            assert tls_request(server, ca, "GET", path, hostname=host, request_host=host) == (
                status,
                reply,
            )
        assert server.counts[kind] == 9
        assert server.counts["main"] == server.counts["title"] == 0
        assert not server.requests and not server.rejections
        assert not (tmp_path / "unexpected-request").exists()


def test_rejection_method_path_capture_is_bounded_and_omits_secrets(tmp_path):
    ca, cert, key = tls.certificates(tmp_path)
    with fixture.fixture(tmp_path, WIRE, cert, key, port=0) as server:
        for _ in range(6):
            assert (
                tls_request(
                    server,
                    ca,
                    "GET",
                    "/unknown?secret=QUERY_SECRET#FRAGMENT_SECRET",
                    {"secret": "BODY_SECRET"},
                    auth="AUTH_SECRET",
                )[0]
                == 404
            )
        raw = (tmp_path / "rejected-http.json").read_text()
        rows = json.loads(raw)
        assert len(rows) == 4
        assert all(row["method"] == "GET" and row["path"] == "/unknown" for row in rows)
        assert "SECRET" not in raw and not any(server.counts.values())


def test_closed_http_failure_facts_survive_existing_json_and_stdout_without_request_data(
    tmp_path, monkeypatch
):
    from tests.support.native_isolation import record_failure
    from tests.unit.test_claude_failure_stdout import emit

    ca, cert, key = tls.certificates(tmp_path)
    with fixture.fixture(tmp_path, WIRE, cert, key, port=0) as server:
        assert tls_request(server, ca, "GET", fixture.SETTINGS_PATH) == (404, {})
        for _ in range(2):
            assert tls_request(server, ca, "GET", "/unknown?secret=QUERY_SECRET")[0] == 404
        observation = fixture.failure_facts(server)
        assert observation["channel_http_settings_absent"] == 1
        assert observation["channel_http_main"] == observation["channel_http_title"] == 0
        expected = fixture.REJECTION_CODES.index("unexpected_get") + 1
        assert (
            observation["channel_http_reject_first"]
            == observation["channel_http_reject_second"]
            == expected
        )
        report = {"result": "failed", "controller": {"failure_observation": observation}}
        raw = record_failure(tmp_path / "private", "claude-channels", report)
        assert raw["observation"] == observation
        public = json.loads(emit(monkeypatch, [raw]))["native_failure_facts"][0]["observation"]
        assert public == observation
        assert "SECRET" not in json.dumps(public) and "/unknown" not in json.dumps(public)


def test_closed_http_failure_facts_bound_unknown_codes_and_large_or_invalid_counts():
    from types import SimpleNamespace

    server = SimpleNamespace(
        counts=dict.fromkeys(fixture.LIMITS, 0),
        rejections=["PRIVATE_UNKNOWN", "invalid_request", "body_limit", "request_limit", "extra"],
    )
    server.counts.update(policy=1_000_001, main=True, title=-1, head="PRIVATE_COUNTER")
    facts = fixture.failure_facts(server)
    assert all(
        facts["channel_http_" + kind] is None for kind in ("policy", "main", "title", "head")
    )
    assert facts["channel_http_reject_first"] == 0
    assert "channel_http_reject_fifth" not in facts
    assert "PRIVATE" not in json.dumps(facts)


@pytest.mark.parametrize(
    "path,kind,body,reply,repeats",
    [
        (tls.EVAL, "eval", {"attributes": {"id": "synthetic"}}, tls.FEATURES, 5),
        (fixture.EVENT_PATH, "event_ack", {"opaque": "EVENT_SECRET"}, {}, 17),
        (fixture.METRICS_PATH, "metrics_ack", {"opaque": "METRICS_SECRET"}, {}, 3),
    ],
)
def test_supported_service_post_repeats_without_consuming_model_turns(
    tmp_path, path, kind, body, reply, repeats
):
    ca, cert, key = tls.certificates(tmp_path)
    with fixture.fixture(tmp_path, WIRE, cert, key, port=0) as server:
        assert fixture.LIMITS[kind] is None
        for _ in range(repeats):
            assert tls_request(server, ca, "POST", path, body) == (200, reply)
        assert server.counts[kind] == repeats
        assert server.counts["main"] == server.counts["title"] == 0
        assert fixture.LIMITS["main"] == fixture.LIMITS["title"] == 1
        assert not server.requests and not server.rejections
        assert not (tmp_path / "unexpected-request").exists()
        for record in tmp_path.glob("*.json"):
            assert "SECRET" not in record.read_text()


@pytest.mark.parametrize("body", [None, [], {}, {"attributes": "BODY_SECRET"}])
def test_repeated_eval_support_does_not_accept_missing_or_malformed_attributes(tmp_path, body):
    ca, cert, key = tls.certificates(tmp_path)
    with fixture.fixture(tmp_path, WIRE, cert, key, port=0) as server:
        assert tls_request(server, ca, "POST", tls.EVAL, body)[0] == 400
        assert server.rejections == ["unexpected_eval"]
        assert not any(server.counts.values()) and not server.requests
        assert "BODY_SECRET" not in (tmp_path / "rejected-http.json").read_text()


def test_known_event_ack_is_repeatable_body_bounded_and_does_not_retain_body(tmp_path):
    ca, cert, key = tls.certificates(tmp_path)
    with fixture.fixture(tmp_path, WIRE, cert, key, port=0) as server:
        for _ in range(16):
            assert tls_request(
                server,
                ca,
                "POST",
                fixture.EVENT_PATH,
                {"opaque": "EVENT_BODY_SECRET"},
                auth="EVENT_AUTH_SECRET",
            ) == (200, {})
        assert tls_request(server, ca, "POST", fixture.EVENT_PATH, {"last": True}) == (200, {})
        assert server.counts["event_ack"] == 17
        assert not server.rejections and not (tmp_path / "unexpected-request").exists()
        assert not server.requests and server.counts["main"] == server.counts["title"] == 0
        for path in tmp_path.glob("*.json"):
            assert "SECRET" not in path.read_text()


@pytest.mark.parametrize(
    "host,method,path,status",
    [
        (fixture.AUTH_HOST, "POST", fixture.EVENT_PATH, 400),
        (tls.HOST, "POST", fixture.EVENT_PATH + "?secret=QUERY_SECRET", 404),
        (tls.HOST, "GET", fixture.EVENT_PATH, 404),
    ],
)
def test_event_ack_rejects_wrong_host_query_or_method(tmp_path, host, method, path, status):
    ca, cert, key = tls.certificates(tmp_path, hostnames=(tls.HOST, fixture.AUTH_HOST))
    with fixture.fixture(tmp_path, WIRE, cert, key, port=0) as server:
        assert (
            tls_request(
                server,
                ca,
                method,
                path,
                {"opaque": True},
                hostname=host,
                request_host=host,
            )[0]
            == status
        )
        assert not any(server.counts.values())
        assert "QUERY_SECRET" not in (tmp_path / "rejected-http.json").read_text()


@pytest.mark.parametrize("length", ["0", "-1", "invalid", str(fixture.BODY_LIMIT + 1)])
@pytest.mark.parametrize("path", [fixture.EVENT_PATH, fixture.METRICS_PATH])
def test_opaque_ack_requires_a_bounded_content_length(tmp_path, length, path):
    ca, cert, key = tls.certificates(tmp_path)
    with fixture.fixture(tmp_path, WIRE, cert, key, port=0) as server:
        client = http.client.HTTPSConnection(
            tls.HOST, server.server_port, context=ssl.create_default_context(cafile=str(ca))
        )
        client._create_connection = lambda address, timeout, source_address=None: (
            socket.create_connection(("127.0.0.1", server.server_port), timeout, source_address)
        )
        try:
            client.request(
                "POST",
                path,
                body=b"",
                headers={
                    "Host": tls.HOST,
                    "Content-Length": length,
                },
            )
            response = client.getresponse()
            assert response.status == 400
            response.read()
        finally:
            client.close()
        assert not any(server.counts.values())


def test_normal_settings_absence_remains_expected_404_on_repeated_read(tmp_path):
    ca, cert, key = tls.certificates(tmp_path)
    with fixture.fixture(tmp_path, WIRE, cert, key, port=0) as server:
        assert tls_request(server, ca, "GET", fixture.SETTINGS_PATH) == (404, {})
        assert not server.rejections and not (tmp_path / "unexpected-request").exists()
        assert server.counts["settings_absent"] == 1 and not server.requests
        assert tls_request(server, ca, "GET", fixture.SETTINGS_PATH) == (404, {})
        assert not (tmp_path / "unexpected-request").exists()
        assert not server.rejections and server.counts["settings_absent"] == 2


@pytest.mark.parametrize(
    "host,method,path",
    [
        (fixture.AUTH_HOST, "GET", fixture.SETTINGS_PATH),
        (tls.HOST, "GET", fixture.SETTINGS_PATH + "?secret=QUERY_SECRET"),
        (tls.HOST, "GET", fixture.SETTINGS_PATH + "/unknown"),
        (tls.HOST, "POST", fixture.SETTINGS_PATH),
    ],
)
def test_settings_absence_does_not_allow_wrong_host_query_path_or_method(
    tmp_path, host, method, path
):
    ca, cert, key = tls.certificates(tmp_path, hostnames=(tls.HOST, fixture.AUTH_HOST))
    with fixture.fixture(tmp_path, WIRE, cert, key, port=0) as server:
        assert (
            tls_request(
                server,
                ca,
                method,
                path,
                hostname=host,
                request_host=host,
            )[0]
            == 404
        )
        assert server.rejections and (tmp_path / "unexpected-request").exists()
        assert not any(server.counts.values())
        assert "QUERY_SECRET" not in (tmp_path / "rejected-http.json").read_text()


def test_metrics_pair_is_optional_repeatable_and_body_bounded_without_suppressing_exports(tmp_path):
    ca, cert, key = tls.certificates(tmp_path)
    with fixture.fixture(tmp_path, WIRE, cert, key, port=0) as server:
        assert server.counts["metrics_enabled"] == server.counts["metrics_ack"] == 0
        assert tls_request(server, ca, "GET", fixture.METRICS_ENABLED_PATH) == (
            200,
            {"metrics_logging_enabled": True},
        )
        for _ in range(2):
            assert tls_request(
                server, ca, "POST", fixture.METRICS_PATH, {"opaque": "METRICS_SECRET"}
            ) == (200, {})
        assert not server.rejections and not server.requests
        assert server.counts["main"] == server.counts["title"] == 0
        assert "METRICS_SECRET" not in (tmp_path / "http-events.json").read_text()
        assert tls_request(server, ca, "GET", fixture.METRICS_ENABLED_PATH) == (
            200,
            {"metrics_logging_enabled": True},
        )
        assert tls_request(server, ca, "POST", fixture.METRICS_PATH, {"opaque": True}) == (200, {})
        assert server.counts["metrics_enabled"] == 2 and server.counts["metrics_ack"] == 3
        assert not server.rejections and not (tmp_path / "unexpected-request").exists()


@pytest.mark.parametrize(
    "host,method,path,status",
    [
        (fixture.AUTH_HOST, "GET", fixture.METRICS_ENABLED_PATH, 404),
        (tls.HOST, "GET", fixture.METRICS_ENABLED_PATH + "?secret=QUERY_SECRET", 404),
        (tls.HOST, "POST", fixture.METRICS_ENABLED_PATH, 404),
        (fixture.AUTH_HOST, "POST", fixture.METRICS_PATH, 400),
        (tls.HOST, "POST", fixture.METRICS_PATH + "?secret=QUERY_SECRET", 404),
        (tls.HOST, "GET", fixture.METRICS_PATH, 404),
        (tls.HOST, "POST", fixture.METRICS_PATH + "/unknown", 404),
    ],
)
def test_metrics_pair_does_not_allow_other_hosts_routes_queries_or_methods(
    tmp_path, host, method, path, status
):
    ca, cert, key = tls.certificates(tmp_path, hostnames=(tls.HOST, fixture.AUTH_HOST))
    with fixture.fixture(tmp_path, WIRE, cert, key, port=0) as server:
        assert (
            tls_request(
                server, ca, method, path, {"opaque": True}, hostname=host, request_host=host
            )[0]
            == status
        )
        assert server.rejections and not any(server.counts.values())
        assert "QUERY_SECRET" not in (tmp_path / "rejected-http.json").read_text()


@pytest.mark.parametrize(
    "path,kind,limit,reply",
    [
        (
            fixture.BOOTSTRAP_PATH + "?" + BOOTSTRAP_QUERY,
            "bootstrap",
            2,
            {"additional_model_options": []},
        ),
        (fixture.PENGUIN_PATH, "penguin", 7, {"enabled": False, "disabled_reason": "preference"}),
        (
            fixture.REGISTRY_PATH + "?" + REGISTRY_QUERY,
            "registry",
            1,
            {"servers": [], "metadata": {}},
        ),
    ],
)
def test_three_startup_gets_are_fixed_repeatable_and_do_not_retain_queries(
    tmp_path, path, kind, limit, reply
):
    ca, cert, key = tls.certificates(tmp_path)
    with fixture.fixture(tmp_path, WIRE, cert, key, port=0) as server:
        for _ in range(limit):
            assert tls_request(server, ca, "GET", path) == (200, reply)
        assert not server.rejections and not server.requests
        assert server.counts["main"] == server.counts["title"] == 0
        assert "?" not in (tmp_path / "http-events.json").read_text()
        assert tls_request(server, ca, "GET", path) == (200, reply)
        assert server.counts[kind] == limit + 1
        assert not server.rejections


@pytest.mark.parametrize("entrypoint", [None, "ENTRYPOINT_SECRET"])
def test_bootstrap_entrypoint_is_optional_bounded_metadata_not_a_model_oracle(tmp_path, entrypoint):
    query = {"model": WIRE["model"]}
    if entrypoint is not None:
        query["entrypoint"] = entrypoint
    ca, cert, key = tls.certificates(tmp_path)
    with fixture.fixture(tmp_path, WIRE, cert, key, port=0) as server:
        assert tls_request(server, ca, "GET", fixture.BOOTSTRAP_PATH + "?" + urlencode(query)) == (
            200,
            {"additional_model_options": []},
        )
        assert "ENTRYPOINT_SECRET" not in (tmp_path / "http-events.json").read_text()
        assert not server.requests


@pytest.mark.parametrize(
    "path",
    [
        fixture.BOOTSTRAP_PATH,
        fixture.BOOTSTRAP_PATH + "?" + BOOTSTRAP_QUERY + "&auth=QUERY_SECRET",
        fixture.BOOTSTRAP_PATH + "?" + BOOTSTRAP_QUERY + "&entrypoint=duplicate",
        fixture.BOOTSTRAP_PATH + "?" + urlencode({"model": "different-model"}),
        fixture.BOOTSTRAP_PATH + "?" + urlencode({"model": WIRE["model"], "entrypoint": "x" * 129}),
        fixture.REGISTRY_PATH,
        fixture.REGISTRY_PATH + "?" + REGISTRY_QUERY + "&cursor=QUERY_SECRET",
        fixture.REGISTRY_PATH + "?" + REGISTRY_QUERY.replace("limit=100", "limit=99"),
        fixture.REGISTRY_PATH + "?" + REGISTRY_QUERY + "&limit=100",
    ],
)
def test_unknown_or_duplicate_startup_query_is_rejected_without_logging_values(tmp_path, path):
    ca, cert, key = tls.certificates(tmp_path)
    with fixture.fixture(tmp_path, WIRE, cert, key, port=0) as server:
        assert tls_request(server, ca, "GET", path)[0] == 400
        assert not any(server.counts.values()) and server.rejections
        assert "QUERY_SECRET" not in (tmp_path / "rejected-http.json").read_text()


@pytest.mark.parametrize(
    "path",
    [
        fixture.BOOTSTRAP_PATH + "?" + BOOTSTRAP_QUERY,
        fixture.PENGUIN_PATH,
        fixture.REGISTRY_PATH + "?" + REGISTRY_QUERY,
    ],
)
def test_startup_gets_reject_other_host_and_method(tmp_path, path):
    ca, cert, key = tls.certificates(tmp_path, hostnames=(tls.HOST, fixture.AUTH_HOST))
    with fixture.fixture(tmp_path, WIRE, cert, key, port=0) as server:
        assert (
            tls_request(
                server, ca, "GET", path, hostname=fixture.AUTH_HOST, request_host=fixture.AUTH_HOST
            )[0]
            == 404
        )
        assert tls_request(server, ca, "POST", path)[0] == 404
        assert not any(server.counts.values())


def test_controller_refuses_host_before_native_lookup_or_pty(tmp_path, monkeypatch):
    case = controller.Scenario(tmp_path, "/must-not-be-read-or-executed")
    monkeypatch.setattr(controller.sys, "platform", "darwin")
    monkeypatch.setattr(controller.platform, "machine", lambda: "unsupported")
    monkeypatch.setattr(controller, "View", lambda *args: pytest.fail("no native/PTY start"))
    with pytest.raises(AssertionError, match="Linux ARM Docker"):
        case.run()
    assert not (tmp_path / "controller.json").exists()


def test_historical_warning_cannot_authorize_current_dialog_input(tmp_path, monkeypatch):
    case = controller.Scenario(tmp_path, "never-executed")
    case.deadline = time.monotonic() + 0.05
    writes = []
    case.view = SimpleNamespace(
        output=bytearray(
            b"WARNING: Loading development channels "
            b"1. I am using this for local development 2. Exit"
        ),
        status=None,
        pump=lambda: None,
        screen=Mock(side_effect=["? for shortcuts"] * 3 + [RuntimeError("observation ended")]),
        write=lambda value: writes.append(value),
    )
    monkeypatch.setattr(case, "selected", lambda: object())
    with pytest.raises(RuntimeError, match="observation ended"):
        case.onboard()
    assert not writes


def test_this_only_mcp_choice_is_not_all_future_servers(tmp_path, monkeypatch):
    title = "New MCP server found in this project: git-harness\n"
    labels = "Use this MCP server\nUse this and all future MCP servers in this project\n"
    frame = [title + labels + "❯ Continue without using this MCP server"]
    writes = []

    def write(raw):
        writes.append(raw)
        if raw == b"\x1b[A" and len(writes) == 1:
            frame[0] = (
                title
                + "Use this MCP server\n❯ Use this and all future MCP servers in this project\n"
                "Continue without using this MCP server"
            )
        elif raw == b"\x1b[A" and len(writes) == 2:
            frame[0] = (
                title
                + "❯ Use this MCP server\nUse this and all future MCP servers in this project\n"
                "Continue without using this MCP server"
            )
        elif raw == b"\r":
            frame[0] = (
                "WARNING: Loading development channels\n"
                "1. I am using this for local development\n2. Exit"
            )
        elif raw == b"1":
            frame[0] = "? for shortcuts"

    case = controller.Scenario(tmp_path, "never-executed")
    case.view = SimpleNamespace(
        output=bytearray(), status=None, pump=lambda: None, screen=lambda: frame[0], write=write
    )
    native = object()
    monkeypatch.setattr(case, "selected", lambda: native)
    assert case.onboard() is native
    assert writes == [b"\x1b[A", b"\x1b[A", b"\r", b"1"]


def test_exact_current_development_dialog_selects_one_once_and_requires_transition(
    tmp_path, monkeypatch
):
    frame = [
        "WARNING: Loading development channels\n1. I am using this for local development\n2. Exit"
    ]
    writes = []

    def write(raw):
        writes.append(raw)
        frame[0] = "? for shortcuts"

    case = controller.Scenario(tmp_path, "never-executed")
    case.view = SimpleNamespace(
        output=bytearray(), status=None, pump=lambda: None, screen=lambda: frame[0], write=write
    )
    native = object()
    monkeypatch.setattr(case, "selected", lambda: native)
    assert case.onboard() is native and writes == [b"1"]
    assert (tmp_path / "screen-normal-local-development-consent-once.txt").exists()


@pytest.mark.parametrize("current", [False, True])
@pytest.mark.parametrize("selected_yes", [False, True])
def test_channel_trust_requires_selected_yes_and_one_enter_before_development_consent(
    tmp_path, monkeypatch, current, selected_yes
):
    case = controller.Scenario(tmp_path, "never-executed")
    header = "Trust this folder?" if current else "Accessing workspace:"
    yes = f"{header}\n{case.target.launch_directory}\n❯ Yes, I trust this folder"
    no = f"{header}\n{case.target.launch_directory}\n❯ No, exit\nYes, I trust this folder"
    frame = [yes if selected_yes else no]
    writes = []
    development = (
        "WARNING: Loading development channels\n1. I am using this for local development\n2. Exit"
    )

    def write(raw):
        writes.append(raw)
        if raw == (b"\x1b[B" if current else b"\x1b[A"):
            assert frame[0] == no
            frame[0] = yes
        elif raw == b"\r":
            assert frame[0] == yes
            frame[0] = development
        elif raw == b"1":
            assert frame[0] == development
            frame[0] = "? for shortcuts"
        else:
            pytest.fail("unexpected consent key")

    case.view = SimpleNamespace(
        status=None, output=bytearray(), pump=lambda: None, screen=lambda: frame[0], write=write
    )
    native = object()
    monkeypatch.setattr(case, "selected", lambda: native)
    monkeypatch.setattr(controller.time, "sleep", lambda _: None)
    assert case.onboard() is native
    assert writes == ([] if selected_yes else [b"\x1b[B" if current else b"\x1b[A"]) + [b"\r", b"1"]


@pytest.mark.parametrize("header", ["Trust this folder?", "Accessing workspace:"])
def test_channel_trust_refuses_another_directory_before_any_key(tmp_path, header):
    case = controller.Scenario(tmp_path, "never-executed")
    writes = []
    case.view = SimpleNamespace(
        status=None,
        pump=lambda: None,
        screen=lambda: f"{header}\n/another/work\n❯ No, exit\nYes, I trust this folder",
        write=lambda raw: writes.append(raw),
    )
    with pytest.raises(AssertionError):
        case.onboard()
    assert not writes


@pytest.mark.parametrize("progress", [False, True])
def test_development_consent_transitions_to_current_trust_without_an_extra_key(
    tmp_path, monkeypatch, progress
):
    path = tmp_path / "public.json"
    case = controller.Scenario(
        tmp_path, "never-executed", progress_report=path if progress else None
    )
    trust = f"Trust this folder?\n{case.target.launch_directory}"
    no, yes = (
        trust + "\n❯ No, exit\nYes, I trust this folder",
        trust + "\n❯ Yes, I trust this folder",
    )
    frame = [
        "WARNING: Loading development channels\n1. I am using this for local development\n2. Exit"
    ]
    writes = []

    def write(raw):
        writes.append(raw)
        if raw == b"1":
            frame[0] = no
        elif raw == b"\x1b[B":
            assert frame[0] == no
            frame[0] = yes
        else:
            assert raw == b"\r" and frame[0] == yes
            frame[0] = "? for shortcuts"

    case.view = SimpleNamespace(
        status=None, output=bytearray(), pump=lambda: None, screen=lambda: frame[0], write=write
    )
    native = object()
    monkeypatch.setattr(case, "selected", lambda: native)
    monkeypatch.setattr(controller.time, "sleep", lambda _: None)
    assert case.onboard() is native
    assert writes == [b"1", b"\x1b[B", b"\r"]
    if progress:
        facts = json.loads(path.read_text())["controller"]["observation"]
        assert facts["controller_dev_step_done"] and facts["controller_trust_step_done"]
        assert facts["onboard_shortcuts_visible"]
        assert not facts["onboard_dev_warning_visible"]
        assert not facts["controller_mcp_step_done"]
    else:
        assert not path.exists()


def test_channel_progress_publication_failure_cannot_change_existing_wait(tmp_path, monkeypatch):
    from scripts import run_native

    case = controller.Scenario(tmp_path, "never-executed", progress_report=tmp_path / "public")
    case.view = SimpleNamespace(status=None, pump=lambda: None)
    monkeypatch.setattr(
        run_native, "write_incomplete_report", Mock(side_effect=OSError("controlled write failure"))
    )
    assert case.wait(lambda: True) is True
    case.save()
    assert (tmp_path / "controller.json").exists()


def test_historical_current_trust_text_cannot_authorize_any_consent_key(tmp_path):
    case = controller.Scenario(tmp_path, "never-executed")
    writes = []
    case.view = SimpleNamespace(
        status=None,
        output=bytearray(b"Trust this folder?\nYes, I trust this folder"),
        pump=lambda: None,
        screen=Mock(side_effect=["unrelated current frame", RuntimeError("observation ended")]),
        write=lambda raw: writes.append(raw),
    )
    with pytest.raises(RuntimeError, match="observation ended"):
        case.onboard()
    assert not writes


@pytest.mark.parametrize("text", ["Trust this folder?\n❯ No, exit", "Yes, I trust this folder"])
def test_channel_trust_refuses_missing_header_or_affirmative_without_retry(tmp_path, text):
    case = controller.Scenario(tmp_path, "never-executed")
    writes = []
    case.view = SimpleNamespace(
        status=None,
        pump=lambda: None,
        screen=Mock(side_effect=[text, RuntimeError("observation ended")]),
        write=lambda raw: writes.append(raw),
    )
    with pytest.raises(RuntimeError, match="observation ended"):
        case.onboard()
    assert not writes


@pytest.mark.parametrize("indexed", [False, True])
def test_unknown_or_untransitioned_dialog_never_gets_a_key_retry(tmp_path, monkeypatch, indexed):
    frame = (
        "WARNING: Loading development channels\n1. I am using this for local development\n2. Exit"
        if indexed
        else "WARNING: Loading development channels\nI am using this for local development\nExit"
    )
    writes = []
    case = controller.Scenario(tmp_path, "never-executed")
    case.deadline = time.monotonic() + 0.05
    case.view = SimpleNamespace(
        output=bytearray(),
        status=None,
        pump=lambda: None,
        screen=Mock(side_effect=[frame] * 3 + [RuntimeError("observation ended")]),
        write=lambda raw: writes.append(raw),
    )
    monkeypatch.setattr(case, "selected", lambda: object())
    with pytest.raises(RuntimeError, match="observation ended"):
        case.onboard()
    assert writes == ([b"1"] if indexed else [])


def test_output_renderer_query_replies_cannot_echo_into_current_frame(monkeypatch):
    calls = []
    attributes = [
        0,
        controller.termios.OPOST | controller.termios.ONLCR,
        0,
        controller.termios.ECHO | controller.termios.ECHONL | controller.termios.ICANON | 1,
        0,
        0,
        [1] * controller.termios.NCCS,
    ]
    original_open, original_close = os.open, os.close

    def tmux(self, *args, **kwargs):
        calls.append(("tmux", args, kwargs))
        return "/private-renderer-tty\n" if args[0] == "display-message" else ""

    def open_private(path, flags, *args, **kwargs):
        if str(path) == "/private-renderer-tty":
            calls.append(("open-tty", flags))
            return 9001
        if Path(path).name == "stream":
            calls.append(("open-fifo", flags))
            return 9002
        return original_open(path, flags, *args, **kwargs)

    def close_private(fd):
        if fd in (9001, 9002):
            calls.append(("close", fd))
        else:
            original_close(fd)

    def get_attributes(fd):
        assert fd == 9001
        return [*attributes[:6], attributes[6].copy()]

    def set_attributes(fd, when, value):
        assert fd == 9001 and when == controller.termios.TCSANOW
        assert value[3] == 1
        assert value[1] == attributes[1] & ~controller.termios.OPOST
        assert value[0] == attributes[0] and value[2] == attributes[2]
        assert value[4:6] == attributes[4:6]
        expected = attributes[6].copy()
        expected[controller.termios.VMIN] = expected[controller.termios.VTIME] = 0
        assert value[6] == expected
        calls.append(("echo-disabled", fd))

    monkeypatch.setattr(controller.Renderer, "tmux", tmux)
    monkeypatch.setattr(os, "open", open_private)
    monkeypatch.setattr(os, "close", close_private)
    monkeypatch.setattr(controller.termios, "tcgetattr", get_attributes)
    monkeypatch.setattr(controller.termios, "tcsetattr", set_attributes)
    renderer = controller.Renderer({"PATH": "/no-tools"})
    try:
        assert renderer.writer == 9002
        assert renderer.reader == 9001
        assert ("open-tty", os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK) in calls
        assert calls.index(("echo-disabled", 9001)) < calls.index(
            ("open-fifo", os.O_WRONLY | os.O_NONBLOCK)
        )
        assert ("close", 9001) not in calls
        assert calls[0][1][-1].startswith("exec /bin/cat ")
    finally:
        renderer.close()
    assert ("close", 9002) in calls
    assert ("close", 9001) in calls
    assert calls[-3][1] == ("kill-server",)


def test_current_plain_pty_is_separate_from_cat_only_renderer(monkeypatch, tmp_path):
    calls = []
    renderer = SimpleNamespace(
        feed=lambda raw: calls.append(("display-only", raw)),
        cursor_reports=lambda: (b"\x1b[7;5R",),
    )

    def create_renderer(environment):
        calls.append(("renderer", environment))
        return renderer

    def fork():
        calls.append(("native-pty",))
        return 1234, 55

    monkeypatch.setattr(controller, "Renderer", create_renderer)
    monkeypatch.setattr(controller.pty, "fork", fork)
    monkeypatch.setattr(
        controller.psutil, "Process", lambda pid: SimpleNamespace(create_time=lambda: 2)
    )
    monkeypatch.setattr(controller.fcntl, "ioctl", lambda *args: None)
    monkeypatch.setattr(controller.select, "select", lambda *args: ([55], [], []))
    monkeypatch.setattr(os, "read", lambda fd, size: b"native output\x1b[6n")

    def write(fd, raw):
        calls.append(("native-input", fd, raw))
        return len(raw)

    monkeypatch.setattr(os, "write", write)
    monkeypatch.setattr(os, "waitpid", lambda *args: (0, 0))
    view = controller.View(["/never-executed"], {"PATH": "/no-tools"}, tmp_path)
    assert calls[:2] == [("renderer", {"PATH": "/no-tools"}), ("native-pty",)]
    assert view.renderer is renderer and view.master == 55
    view.pump()
    assert ("display-only", b"native output\x1b[6n") in calls
    assert ("native-input", 55, b"\x1b[7;5R") in calls
    view.write(b"1")
    assert calls[-1] == ("native-input", 55, b"1")
    view.write(b"\x1b[B")
    assert calls[-1] == ("native-input", 55, b"\x1b[B")
    before = calls.copy()
    with pytest.raises(ValueError, match="unexpected fixture terminal input"):
        view.write(b"unapproved payload")
    assert calls == before


def renderer_with_reads(monkeypatch, chunks):
    renderer = controller.Renderer.__new__(controller.Renderer)
    renderer.reader, renderer.report_pending = 9001, b""
    chunks = iter(chunks)

    def read(fd, maximum):
        assert fd == 9001 and maximum == 65536
        value = next(chunks)
        if isinstance(value, Exception):
            raise value
        return value

    monkeypatch.setattr(os, "read", read)
    return renderer


def test_renderer_preserves_multiple_query_time_reports_and_ignores_other_replies(monkeypatch):
    renderer = renderer_with_reads(
        monkeypatch,
        [b"\x1b[?2026;1$y\x1b[?1;2c\x1b[?4;5R\x1b[1;3R\x1b[10;21R"],
    )
    assert renderer.cursor_reports() == (b"\x1b[1;3R", b"\x1b[10;21R")
    assert renderer.report_pending == b""


def test_renderer_retains_fragmented_report_across_not_ready_reads(monkeypatch):
    renderer = renderer_with_reads(
        monkeypatch, [BlockingIOError(), b"\x1b", b"[1;", BlockingIOError(), b"3", b"R"]
    )
    for _ in range(5):
        assert renderer.cursor_reports() == ()
        assert len(renderer.report_pending) <= 9
    assert renderer.cursor_reports() == (b"\x1b[1;3R",)
    assert renderer.report_pending == b""


@pytest.mark.parametrize("reply", [b"\x1b[0;1R", b"\x1b[41;1R", b"\x1b[1;121R", b"\x1b[999;2R"])
def test_renderer_rejects_report_outside_existing_fixed_geometry(monkeypatch, reply):
    renderer = renderer_with_reads(monkeypatch, [reply])
    with pytest.raises(ValueError, match="outside fixed geometry"):
        renderer.cursor_reports()


def test_pump_drains_delayed_query_report_without_new_native_output(monkeypatch):
    view = controller.View.__new__(controller.View)
    view.master, view.output, view.answered_dsr, view.status = 55, bytearray(b"AB\x1b[6n"), 0, 0
    view.renderer = SimpleNamespace(cursor_reports=lambda: (b"\x1b[1;3R",))
    monkeypatch.setattr(controller.select, "select", lambda *args: ([], [], []))
    writes = []

    def write(fd, raw):
        writes.append((fd, raw))
        return len(raw)

    monkeypatch.setattr(os, "write", write)
    view.pump()
    assert writes == [(55, b"\x1b[1;3R")] and view.answered_dsr == 1


def test_pump_uses_query_time_report_after_later_movement_in_same_native_chunk(monkeypatch):
    chunk = b"\x1b[2J\x1b[HAB\x1b[6n\x1b[10;20HZ"
    view = controller.View.__new__(controller.View)
    view.master, view.output, view.answered_dsr, view.status = 55, bytearray(), 0, 0
    displayed, writes = [], []
    view.renderer = SimpleNamespace(
        feed=displayed.append,
        cursor_reports=lambda: (b"\x1b[1;3R",),
        cursor=lambda: pytest.fail("post-chunk cursor must not be queried"),
    )
    monkeypatch.setattr(controller.select, "select", lambda *args: ([55], [], []))
    monkeypatch.setattr(os, "read", lambda fd, maximum: chunk)

    def write(fd, raw):
        writes.append((fd, raw))
        return len(raw)

    monkeypatch.setattr(os, "write", write)
    view.pump()
    assert displayed == [chunk] and writes == [(55, b"\x1b[1;3R")]
    assert view.answered_dsr == 1


def test_pump_never_forwards_more_reports_than_original_queries(monkeypatch):
    view = controller.View.__new__(controller.View)
    view.master, view.output, view.answered_dsr, view.status = 55, bytearray(), 0, 0
    view.renderer = SimpleNamespace(cursor_reports=lambda: (b"\x1b[1;3R",))
    monkeypatch.setattr(controller.select, "select", lambda *args: ([], [], []))
    monkeypatch.setattr(os, "write", lambda *args: pytest.fail("unsolicited Native input"))
    with pytest.raises(ValueError, match="no original query"):
        view.pump()
    assert view.answered_dsr == 0


def test_pump_handles_original_query_split_across_native_chunks(monkeypatch):
    view = controller.View.__new__(controller.View)
    view.master, view.output, view.answered_dsr, view.status = 55, bytearray(), 0, 0
    chunks = iter([b"AB\x1b[", b"6n"])
    reports = iter([(), (b"\x1b[1;3R",)])
    displayed, writes = [], []
    view.renderer = SimpleNamespace(feed=displayed.append, cursor_reports=lambda: next(reports))
    monkeypatch.setattr(controller.select, "select", lambda *args: ([55], [], []))
    monkeypatch.setattr(os, "read", lambda *args: next(chunks))

    def write(fd, raw):
        writes.append(raw)
        return len(raw)

    monkeypatch.setattr(os, "write", write)
    view.pump()
    assert writes == [] and view.answered_dsr == 0
    view.pump()
    assert displayed == [b"AB\x1b[", b"6n"]
    assert writes == [b"\x1b[1;3R"] and view.answered_dsr == 1


def test_pump_relays_multiple_original_query_reports_once_in_order(monkeypatch):
    view = controller.View.__new__(controller.View)
    view.master, view.output, view.answered_dsr, view.status = (
        55,
        bytearray(b"AB\x1b[6n\x1b[10;20HZ\x1b[6n"),
        0,
        0,
    )
    reports = iter([(b"\x1b[1;3R", b"\x1b[10;21R"), ()])
    view.renderer = SimpleNamespace(cursor_reports=lambda: next(reports))
    monkeypatch.setattr(controller.select, "select", lambda *args: ([], [], []))
    writes = []

    def write(fd, raw):
        writes.append(raw)
        return len(raw)

    monkeypatch.setattr(os, "write", write)
    view.pump()
    view.pump()
    assert writes == [b"\x1b[1;3R", b"\x1b[10;21R"] and view.answered_dsr == 2


def test_renderer_closes_private_input_even_if_writer_close_fails(monkeypatch):
    renderer = controller.Renderer.__new__(controller.Renderer)
    calls = []
    renderer.reader, renderer.writer = 9001, 9002
    renderer.tmux = lambda *args: calls.append(args)
    renderer.temporary = SimpleNamespace(cleanup=lambda: calls.append("cleanup"))

    def close(fd):
        calls.append(fd)
        if fd == 9002:
            raise OSError("writer closed")

    monkeypatch.setattr(os, "close", close)
    with pytest.raises(OSError, match="writer closed"):
        renderer.close()
    assert calls == [("kill-server",), 9002, 9001, "cleanup"]


def automatic_fixture():
    user = {"role": "user", "content": {"text": controller.channel_envelope()}}
    assistant = {"role": "assistant", "content": {"text": fixture.FIXED}}
    before = {
        "events": [user],
        "source": {"harness": "claude", "session_id": fixture.SID},
        "sessions": {"native": {"cursor": 1}},
    }
    after = {
        **copy.deepcopy(before),
        "events": [user, assistant],
        "sessions": {"native": {"cursor": 2}},
    }
    report = {
        "history": {
            "baseline_sync_exit": 0,
            "before_reply": before,
            "before_exit_unsynced": copy.deepcopy(before),
            "after_automatic_end": copy.deepcopy(before),
        },
        "timer_alive_before_exit": True,
        "timer_after_end": {"same_process_alive": False, "records": []},
        "original_descriptor": {"agent_id": "original"},
        "descriptor_after_end": {"agent_id": "original"},
    }
    return report, after


def test_explicit_checkpoint_requires_actual_unsynced_assistant():
    report, after = automatic_fixture()
    controller.validate_checkpoint(report, after)
    after["events"].pop()
    with pytest.raises(AssertionError, match="unsynced assistant"):
        controller.validate_checkpoint(report, after)


@pytest.mark.parametrize("completed_checkpoint", [False, True])
def test_end_stops_original_worker_without_requiring_bulk_history(completed_checkpoint):
    report, after = automatic_fixture()
    snapshot = after if completed_checkpoint else report["history"]["before_reply"]
    controller.validate_end(report, snapshot)


@pytest.mark.parametrize("failure", [None, "sync", "missing_reply", "noop_duplicate"])
def test_actual_direct_exit_history_uses_explicit_checkpoint_then_noop(
    tmp_path, monkeypatch, failure
):
    report, checkpoint = automatic_fixture()
    raw = b"held-user\nfixed-assistant\n"
    native = tmp_path / "native.jsonl"
    native.write_bytes(raw)
    before = report["history"]["before_reply"]
    before["sessions"] = {
        "native": {
            "cursor": {
                "session_id": fixture.SID,
                "byte_offset": 10,
                "prefix_sha256": hashlib.sha256(raw[:10]).hexdigest(),
            }
        }
    }
    report["history"]["before_exit_unsynced"] = copy.deepcopy(before)
    report["history"]["baseline_native"] = {
        "bytes": 10,
        "sha256": hashlib.sha256(raw[:10]).hexdigest(),
    }
    checkpoint["sessions"] = {
        "native": {
            "cursor": {
                "session_id": fixture.SID,
                "byte_offset": len(raw),
                "prefix_sha256": hashlib.sha256(raw).hexdigest(),
            }
        }
    }
    if failure == "missing_reply":
        checkpoint["events"].pop()
    repeated = copy.deepcopy(checkpoint)
    if failure == "noop_duplicate":
        repeated["events"].append(copy.deepcopy(repeated["events"][-1]))
    snapshots = {
        "after_automatic_end": copy.deepcopy(before),
        "after_explicit_sync": checkpoint,
        "after_manual_noop": repeated,
    }
    calls = []

    def canonical(label):
        calls.append(label)
        report["history"][label] = copy.deepcopy(snapshots[label])
        return report["history"][label]

    def sync(*args, **kwargs):
        calls.append("sync")
        assert args == ("sync", "--json")
        return SimpleNamespace(returncode=6 if failure == "sync" else 0)

    case = SimpleNamespace(
        report=report,
        target=object(),
        canonical=canonical,
        core=sync,
        save=lambda: None,
        transcript=lambda _: {"path": str(native), "sha256": hashlib.sha256(raw).hexdigest()},
    )
    monkeypatch.setattr(controller, "process_alive", lambda *args: False)
    monkeypatch.setattr(controller, "read_workers", lambda *args: [])
    monkeypatch.setattr(
        controller, "read_registration", lambda *args: report["original_descriptor"]
    )
    report["timer"] = {"pid": 20, "created_at": 1}
    if failure:
        with pytest.raises(AssertionError):
            controller.Scenario.history(case, object())
    else:
        controller.Scenario.history(case, object())
        assert calls == [
            "after_automatic_end",
            "sync",
            "after_explicit_sync",
            "sync",
            "after_manual_noop",
        ]
        assert report["history"]["native_unchanged_by_manual_sync"]
    assert calls[0] == "after_automatic_end"
    assert native.read_bytes() == raw


@pytest.mark.parametrize("role", ["user", "system", "tool"])
def test_rendered_reply_cannot_replace_actual_assistant_history(role):
    report, after = automatic_fixture()
    after["events"][-1]["role"] = role
    with pytest.raises(AssertionError, match="unsynced assistant"):
        controller.validate_checkpoint(report, after)


@pytest.mark.parametrize(
    "change",
    [
        "presynced",
        "no_cursor",
        "wrong_user",
        "rewrite",
        "wrong_source",
        "live_worker",
        "worker_record",
        "replacement",
    ],
)
def test_explicit_checkpoint_rejects_history_loss_or_replacement(change):
    report, after = automatic_fixture()
    if change == "presynced":
        report["history"]["before_reply"] = copy.deepcopy(after)
        report["history"]["before_exit_unsynced"] = copy.deepcopy(after)
    elif change == "no_cursor":
        after["sessions"] = report["history"]["before_reply"]["sessions"]
    elif change == "wrong_user":
        after["events"][0] = {"role": "user", "content": {"text": "wrong"}}
    elif change == "rewrite":
        after["events"][0] = {"role": "user", "content": {"text": "rewrite"}}
    elif change == "wrong_source":
        after["source"]["session_id"] = "different"
    elif change == "live_worker":
        report["timer_after_end"]["same_process_alive"] = True
    elif change == "worker_record":
        report["timer_after_end"]["records"] = [{"status": "unknown"}]
    else:
        report["descriptor_after_end"]["agent_id"] = "newer"
    with pytest.raises(AssertionError):
        controller.validate_checkpoint(report, after)


def test_complete_graph_retains_nonconversation_parent_and_redacts_other_text():
    values = [
        {
            "type": "user",
            "uuid": "user",
            "parentUuid": None,
            "isMeta": True,
            "version": "2.1.295",
            "cwd": "/private",
            "sessionId": fixture.SID,
            "message": {"role": "user", "content": fixture.ENVELOPE},
        },
        {
            "type": "progress",
            "uuid": "middle",
            "parentUuid": "user",
            "data": "private progress",
            "message": {"role": "system", "content": "TASK027 private"},
        },
        {
            "type": "assistant",
            "uuid": "assistant",
            "parentUuid": "middle",
            "message": {"role": "assistant", "content": [{"type": "text", "text": fixture.FIXED}]},
        },
        {"type": "last-prompt", "leafUuid": "assistant"},
    ]
    raw = b"".join(json.dumps(value).encode() + b"\n" for value in values)
    rows = controller.graph_rows(raw)
    assert len(rows) == 4 and [row["index"] for row in rows] == list(range(4))
    assert rows[1]["parentUuid"] == "user" and rows[2]["parentUuid"] == "middle"
    assert rows[3]["leafUuid"] == "assistant"
    assert rows[0]["synthetic_content"] == fixture.ENVELOPE == controller.channel_envelope()
    assert rows[2]["synthetic_content"] == [{"type": "text", "text": fixture.FIXED}]
    assert "private progress" not in json.dumps(rows)
    assert "TASK027 private" not in json.dumps(rows)
    assert "data" in rows[1]["omitted_fields_sha256"]


@pytest.mark.parametrize("raw", [b"{}", b"[]\n", b"x" * (4 * 1024 * 1024 + 1), b"{}\n" * 4097])
def test_graph_capture_rejects_incomplete_oversize_or_nonobject(raw):
    with pytest.raises(ValueError):
        controller.graph_rows(raw)


@pytest.mark.parametrize("fails", [False, True])
def test_managed_gateway_reuses_normal_policy_fixture_without_replacing_primary(
    tmp_path, monkeypatch, fails
):
    from contextlib import contextmanager
    from types import SimpleNamespace

    root = tmp_path / "managed-root"
    root.mkdir()
    output = tmp_path / "managed-output"
    output.mkdir()
    ca, cert, key = (root / name for name in ("ca", "cert", "key"))
    monkeypatch.setattr(fixture.socket, "gethostbyname", lambda host: "127.0.0.1")
    monkeypatch.setattr(tls, "certificates", lambda *a, **kw: (ca, cert, key))
    checked = []
    monkeypatch.setattr(tls, "verify_mock", lambda *a, **kw: checked.append((a, kw)))
    server = SimpleNamespace(counts={"main": 0, "title": 0}, rejections=[])
    monkeypatch.setattr(fixture, "failure_facts", lambda _: {})

    @contextmanager
    def normal(*args, **kwargs):
        assert args == (output, WIRE, cert, key)
        assert kwargs == {"mac_confined": False}
        yield server

    monkeypatch.setattr(fixture, "fixture", normal)
    environment = {
        "ANTHROPIC_BASE_URL": "http://127.0.0.1:1234",
        "DISABLE_TELEMETRY": "1",
        "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
    }
    original = RuntimeError("original controlled failure")

    def exercise():
        with fixture.startup(output, root, environment, monkeypatch, mac_confined=False):
            assert environment["ANTHROPIC_BASE_URL"] == "http://127.0.0.1:1234"
            assert environment["NODE_EXTRA_CA_CERTS"] == str(ca)
            assert all(
                host in environment["NO_PROXY"] for host in (fixture.HOST, fixture.AUTH_HOST)
            )
            assert "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC" not in environment
            assert "DISABLE_TELEMETRY" not in environment
            if fails:
                server.rejections.append("controlled rejection")
                raise original

    if fails:
        with pytest.raises(RuntimeError) as caught:
            exercise()
        assert caught.value is original
    else:
        exercise()
    assert len(checked) == 1
    assert (output / "channel-startup.json").is_file()


def test_managed_policy_fixture_refuses_nonprivate_canonical_mapping_before_setup(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(fixture.socket, "gethostbyname", lambda _: "192.0.2.1")
    monkeypatch.setattr(tls, "certificates", lambda *a, **kw: pytest.fail("not isolated"))
    with (
        pytest.raises(AssertionError, match="private canonical-host"),
        fixture.startup(tmp_path, tmp_path, {}, monkeypatch, mac_confined=False),
    ):
        pytest.fail("Native must not start")


def test_observed_native_health_head_is_bodyless_and_scoped(tmp_path):
    ca, cert, key = tls.certificates(tmp_path)
    with fixture.fixture(tmp_path, WIRE, cert, key, port=0) as server:
        assert tls_request(server, ca, "HEAD", "/api/hello") == (200, b"")
        assert server.counts["api_hello"] == 1
        assert not server.requests and not server.rejections
        assert server.counts["main"] == server.counts["title"] == 0


@pytest.mark.parametrize(
    "method,host,path",
    [
        ("HEAD", fixture.AUTH_HOST, "/api/hello"),
        ("HEAD", "other.invalid", "/api/hello"),
        ("HEAD", tls.HOST, "/api/hello?extra=true"),
        ("HEAD", tls.HOST, "/api/hello/"),
        ("HEAD", tls.HOST, "/v1/oauth/hello"),
        ("POST", tls.HOST, "/api/hello"),
    ],
)
def test_health_head_preserves_unknown_host_path_method_refusal(tmp_path, method, host, path):
    ca, cert, key = tls.certificates(tmp_path)
    with fixture.fixture(tmp_path, WIRE, cert, key, port=0) as server:
        assert tls_request(server, ca, method, path, request_host=host)[0] == 404
        assert server.counts["api_hello"] == server.counts["head"] == 0
        assert not server.requests and server.counts["main"] == server.counts["title"] == 0


def test_health_head_reuses_existing_counter_bound_without_model_allowance(tmp_path, monkeypatch):
    ca, cert, key = tls.certificates(tmp_path)
    monkeypatch.setitem(fixture.LIMITS, "api_hello", 1)
    with fixture.fixture(tmp_path, WIRE, cert, key, port=0) as server:
        assert tls_request(server, ca, "HEAD", "/api/hello") == (200, b"")
        assert tls_request(server, ca, "HEAD", "/api/hello") == (429, b"")
        assert server.counts["api_hello"] == 1
        assert not server.requests and server.counts["main"] == server.counts["title"] == 0
