"""Preparation only: synthetic HTTP/PTY/processes, never a Claude invocation."""

import copy
import http.client
import json
import os
import re
import shutil
import socket
import ssl
import subprocess
import sys
import time
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import urlencode

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "works"))
import observation_capsule as capsule  # noqa: E402
import observation_controller as controller  # noqa: E402
import observation_fixture as fixture  # noqa: E402
import observation_strace as audit  # noqa: E402
import run_observation as launcher  # noqa: E402
import tls_bootstrap as tls  # noqa: E402

WIRE = json.loads(
    (Path(__file__).resolve().parents[2] / "works/tests/native/claude/wire.json").read_text()
)
BOOTSTRAP_QUERY = urlencode({"model": WIRE["model"], "entrypoint": "cli"})
REGISTRY_QUERY = urlencode(
    {
        "version": "latest",
        "limit": "100",
        "visibility": "commercial,gsuite,enterprise,health",
    }
)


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
        timeout=10,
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


def test_verified_tls_bootstrap_fixed_reply_and_duplicate_refusal(tmp_path):
    ca, cert, key = tls.certificates(tmp_path)
    (tmp_path / "release-main").touch()
    with fixture.fixture(tmp_path, WIRE, cert, key, port=0) as server:
        assert tls.request(server, ca, "POST", tls.EVAL, {"attributes": {"id": "synthetic"}}) == (
            200,
            tls.FEATURES,
        )
        assert tls.request(server, ca, "GET", tls.POLICY) == (200, tls.ALLOW)
        status, value = tls.request(server, ca, "POST", WIRE["path"], request())
        assert status == 200 and value["content"][0]["text"] == fixture.FIXED
        status, _ = tls.request(server, ca, "POST", WIRE["path"], request())
        assert status == 400 and (tmp_path / "unexpected-request").exists()
        assert server.counts["main"] == 1


def test_unsupported_http_protocol_cannot_bypass_channel_request_budget(tmp_path):
    ca, cert, key = tls.certificates(tmp_path)
    with fixture.fixture(tmp_path, WIRE, cert, key, port=0) as server:
        status, _ = tls.request(server, ca, "POST", "/v1/chat/completions", request())
        assert status == 404 and not server.requests and server.counts["main"] == 0


@pytest.mark.parametrize("host,path", list(fixture.HEALTH))
def test_normal_health_exact_host_path_tls_and_one_request_budget(tmp_path, host, path):
    ca, cert, key = tls.certificates(tmp_path, hostnames=(tls.HOST, fixture.AUTH_HOST))
    with fixture.fixture(tmp_path, WIRE, cert, key, port=0) as server:
        assert tls.request(server, ca, "GET", path, hostname=host, request_host=host) == (
            200,
            {"status": "ok"},
        )
        assert tls.request(server, ca, "GET", path, hostname=host, request_host=host)[0] == 429
        assert server.counts[fixture.HEALTH[(host, path)]] == 1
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
        assert tls.request(server, ca, "GET", path, request_host=host)[0] == 404
        assert server.counts["api_hello"] == server.counts["oauth_hello"] == 0


def test_health_tls_hostname_verification_is_not_disabled(tmp_path):
    ca, cert, key = tls.certificates(tmp_path, hostnames=(tls.HOST, fixture.AUTH_HOST))
    with fixture.fixture(tmp_path, WIRE, cert, key, port=0) as server:
        with pytest.raises(ssl.SSLCertVerificationError):
            tls.request(server, ca, "GET", "/api/hello", hostname="other.invalid")
        assert not any(server.counts.values())


@pytest.mark.parametrize("host,status", [(tls.HOST, 200), (fixture.AUTH_HOST, 404)])
def test_verified_tls_head_is_only_available_on_api_host(tmp_path, host, status):
    ca, cert, key = tls.certificates(tmp_path, hostnames=(tls.HOST, fixture.AUTH_HOST))
    with fixture.fixture(tmp_path, WIRE, cert, key, port=0) as server:
        client = http.client.HTTPSConnection(
            host, server.server_port, context=ssl.create_default_context(cafile=str(ca)), timeout=3
        )
        client._create_connection = lambda address, timeout, source_address=None: (
            socket.create_connection(("127.0.0.1", server.server_port), timeout, source_address)
        )
        try:
            client.request("HEAD", "/", headers={"Host": host})
            response = client.getresponse()
            assert response.status == status
            response.read()
        finally:
            client.close()
        assert server.counts["head"] == (1 if status == 200 else 0)
        assert (tmp_path / "unexpected-request").exists() == (status != 200)


def test_rejection_method_path_capture_is_bounded_and_omits_secrets(tmp_path):
    ca, cert, key = tls.certificates(tmp_path)
    with fixture.fixture(tmp_path, WIRE, cert, key, port=0) as server:
        for _ in range(6):
            assert (
                tls.request(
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


def test_known_event_ack_is_fixed_bounded_and_does_not_retain_body(tmp_path):
    ca, cert, key = tls.certificates(tmp_path)
    with fixture.fixture(tmp_path, WIRE, cert, key, port=0) as server:
        for _ in range(16):
            assert tls.request(
                server,
                ca,
                "POST",
                fixture.EVENT_PATH,
                {"opaque": "EVENT_BODY_SECRET"},
                auth="EVENT_AUTH_SECRET",
            ) == (200, {})
        assert tls.request(server, ca, "POST", fixture.EVENT_PATH, {"last": True})[0] == 429
        assert server.counts["event_ack"] == 16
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
            tls.request(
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
            tls.HOST,
            server.server_port,
            context=ssl.create_default_context(cafile=str(ca)),
            timeout=3,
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


def test_normal_settings_absence_is_expected_404_with_one_request_budget(tmp_path):
    ca, cert, key = tls.certificates(tmp_path)
    with fixture.fixture(tmp_path, WIRE, cert, key, port=0) as server:
        assert tls.request(server, ca, "GET", fixture.SETTINGS_PATH) == (404, {})
        assert not server.rejections and not (tmp_path / "unexpected-request").exists()
        assert server.counts["settings_absent"] == 1 and not server.requests
        assert tls.request(server, ca, "GET", fixture.SETTINGS_PATH)[0] == 429
        assert (tmp_path / "unexpected-request").exists()
        assert server.counts["settings_absent"] == 1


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
            tls.request(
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


def test_metrics_pair_is_optional_and_bounded_without_suppressing_exports(tmp_path):
    ca, cert, key = tls.certificates(tmp_path)
    with fixture.fixture(tmp_path, WIRE, cert, key, port=0) as server:
        assert server.counts["metrics_enabled"] == server.counts["metrics_ack"] == 0
        assert tls.request(server, ca, "GET", fixture.METRICS_ENABLED_PATH) == (
            200,
            {"metrics_logging_enabled": True},
        )
        for _ in range(2):
            assert tls.request(
                server, ca, "POST", fixture.METRICS_PATH, {"opaque": "METRICS_SECRET"}
            ) == (200, {})
        assert not server.rejections and not server.requests
        assert server.counts["main"] == server.counts["title"] == 0
        assert "METRICS_SECRET" not in (tmp_path / "http-events.json").read_text()
        assert tls.request(server, ca, "GET", fixture.METRICS_ENABLED_PATH)[0] == 429
        assert tls.request(server, ca, "POST", fixture.METRICS_PATH, {"opaque": True})[0] == 429
        assert server.counts["metrics_enabled"] == 1 and server.counts["metrics_ack"] == 2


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
            tls.request(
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
def test_three_startup_gets_are_fixed_bounded_and_do_not_retain_queries(
    tmp_path, path, kind, limit, reply
):
    ca, cert, key = tls.certificates(tmp_path)
    with fixture.fixture(tmp_path, WIRE, cert, key, port=0) as server:
        for _ in range(limit):
            assert tls.request(server, ca, "GET", path) == (200, reply)
        assert not server.rejections and not server.requests
        assert server.counts["main"] == server.counts["title"] == 0
        assert "?" not in (tmp_path / "http-events.json").read_text()
        assert tls.request(server, ca, "GET", path)[0] == 429
        assert server.counts[kind] == limit


@pytest.mark.parametrize("entrypoint", [None, "ENTRYPOINT_SECRET"])
def test_bootstrap_entrypoint_is_optional_bounded_metadata_not_a_model_oracle(tmp_path, entrypoint):
    query = {"model": WIRE["model"]}
    if entrypoint is not None:
        query["entrypoint"] = entrypoint
    ca, cert, key = tls.certificates(tmp_path)
    with fixture.fixture(tmp_path, WIRE, cert, key, port=0) as server:
        assert tls.request(server, ca, "GET", fixture.BOOTSTRAP_PATH + "?" + urlencode(query)) == (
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
        assert tls.request(server, ca, "GET", path)[0] == 400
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
            tls.request(
                server, ca, "GET", path, hostname=fixture.AUTH_HOST, request_host=fixture.AUTH_HOST
            )[0]
            == 404
        )
        assert tls.request(server, ca, "POST", path)[0] == 404
        assert not any(server.counts.values())


def test_trace_extension_keeps_network_audit_and_hides_read_buffers():
    args = audit.arguments(
        [
            "-f",
            "-qq",
            "-v",
            "-e",
            "trace=connect,sendto,sendmsg,sendmmsg",
            "-s",
            "0",
            "--",
            "python",
            "fake.py",
        ]
    )
    assert "raw=read" in args and "trace=connect,sendto,sendmsg,sendmmsg,read,close,process" in args
    assert args[-2:] == ["python", "fake.py"]
    events = capsule.ordering(
        "11 1700000000.0 read(0x0, 0x1234, 0x10000) = 0\n"
        "11 1700000000.1 --- SIGTERM {si_pid=12} ---\n"
        "12 1700000000.2 exit_group(0) = ?\n"
        "99 1700000000.3 read(0x0, 0x1234, 0x1) = 0\n",
        11,
        12,
    )
    assert [value["event"] for value in events] == ["stdin-eof", "SIGTERM", "process-exit"]
    assert all("1234" not in json.dumps(value) for value in events)


def test_execution_is_blocked_before_docker_when_manifest_differs(tmp_path, monkeypatch):
    product = tmp_path / "works"
    product.mkdir()
    probe = tmp_path / "probes/TASK-027"
    probe.mkdir(parents=True)
    (probe / "observation-manifest.json").write_text("{}")
    monkeypatch.setattr(
        launcher.subprocess, "run", lambda *args, **kwargs: pytest.fail("no Docker/native call")
    )
    with pytest.raises(AssertionError, match="manifest hash"):
        launcher.execute(product, probe / "result", "changed")
    assert not (probe / "result").exists()


def test_controller_refuses_host_before_native_lookup_or_pty(tmp_path, monkeypatch):
    case = controller.Scenario(tmp_path, "/must-not-be-read-or-executed")
    monkeypatch.setattr(controller.sys, "platform", "darwin")
    monkeypatch.setattr(controller, "View", lambda *args: pytest.fail("no native/PTY start"))
    with pytest.raises(AssertionError, match="Linux ARM Docker"):
        case.run()
    assert not (tmp_path / "controller.json").exists()


def test_changed_reviewed_input_cannot_be_used(tmp_path):
    wheel = tmp_path / "wheel"
    wheel.write_bytes(b"synthetic")
    source = tmp_path / "script.py"
    source.write_text("changed")
    frozen = {
        "image": launcher.IMAGE,
        "source": launcher.PRODUCT_COMMIT,
        "native_sha256": launcher.PIN,
        "wheel": "wheel",
        "wheel_sha256": launcher.digest(wheel),
        "inputs": {"script.py": "0" * 64},
    }
    with pytest.raises(AssertionError, match="script.py"):
        launcher.verify(tmp_path, frozen)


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
        screen=lambda: "? for shortcuts",
        write=lambda value: writes.append(value),
    )
    monkeypatch.setattr(case, "selected", lambda: object())
    with pytest.raises(TimeoutError):
        case.onboard()
    assert not writes


def test_this_only_mcp_choice_is_not_all_future_servers(tmp_path, monkeypatch):
    title = "New MCP server found in this project: git-harness\n"
    labels = "Use this MCP server\nUse this and all future MCP servers in this project\n"
    frame = [title + labels + "❯ Continue without using this MCP server"]
    writes = []

    def write(raw):
        writes.append(raw)
        if raw == b"\x1b[A\x1b[A":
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
    assert writes == [b"\x1b[A\x1b[A", b"\r", b"1"]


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
        screen=lambda: frame,
        write=lambda raw: writes.append(raw),
    )
    monkeypatch.setattr(case, "selected", lambda: object())
    with pytest.raises(TimeoutError):
        case.onboard()
    assert writes == ([b"1"] if indexed else [])


def test_output_renderer_query_replies_cannot_echo_into_current_frame(tmp_path):
    tmux = shutil.which("tmux")
    assert tmux
    home = tmp_path / "home"
    home.mkdir()
    environment = {
        "HOME": str(home),
        "PATH": str(Path(tmux).parent) + os.pathsep + os.defpath,
        "TERM": "xterm-256color",
    }
    renderer = controller.Renderer(environment)
    try:
        renderer.feed(b"\x1b[2J\x1b[HBEFORE QUERY\r\n\x1b[>0q\x1b[c")
        time.sleep(0.1)
        first = renderer.capture()
        assert "BEFORE QUERY" in first
        assert "tmux" not in first and "^[" not in first
        renderer.feed("\x1b[2J\x1b[HDo you want to use this API key?\r\n Yes\r\n❯No\r\n".encode())
        time.sleep(0.1)
        second = renderer.capture()
        assert "DoyouwanttousethisAPIkey?" in "".join(second.split())
        assert "❯No" in second and "BEFORE QUERY" not in second
    finally:
        renderer.close()


def test_current_plain_pty_is_separate_from_cat_only_renderer(tmp_path):
    tmux = shutil.which("tmux")
    assert tmux, "existing tmux test renderer required; do not install automatically"
    home = tmp_path / "home"
    home.mkdir()
    env = {
        "HOME": str(home),
        "PATH": str(Path(tmux).parent) + os.pathsep + os.defpath,
        "TERM": "xterm-256color",
    }
    code = (
        "import os,tty;tty.setraw(0);"
        "os.write(1,b'\\x1b[2J\\x1b[HOLD WARNING\\r\\n');"
        "os.write(1,('TTY='+os.ttyname(0)+'\\r\\n').encode());"
        "assert os.read(0,1)==b'1';"
        "os.write(1,b'\\x1b[2J\\x1b[HNEW FRAME\\r\\n');"
        "assert os.read(0,5)==b'/exit';"
        "os.write(1,b'/exit');assert os.read(0,1)==b'\\r'"
    )
    view = controller.View([sys.executable, "-I", "-B", "-c", code], env, tmp_path)
    try:
        until = time.monotonic() + 3
        while "OLD WARNING" not in view.screen() and time.monotonic() < until:
            view.pump()
        frame = view.screen()
        tty = re.search(r"TTY=(\S+)", frame)
        assert tty is not None
        renderer_tty = view.renderer.tmux(
            "display-message", "-p", "-t", "render", "#{pane_tty}"
        ).strip()
        assert tty[1] != renderer_tty
        view.write(b"1")
        until = time.monotonic() + 3
        frame = ""
        while "NEW FRAME" not in frame and time.monotonic() < until:
            frame = view.screen()
        assert "NEW FRAME" in frame and "OLD WARNING" not in frame
        view.write(b"/exit")
        until = time.monotonic() + 3
        while "/exit" not in view.screen() and time.monotonic() < until:
            view.pump()
        view.write(b"\r")
        until = time.monotonic() + 3
        while view.status is None and time.monotonic() < until:
            view.pump()
        assert view.status == 0
    finally:
        assert not view.close()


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
        },
        "timer_alive_before_exit": True,
        "timer_after_end": {"same_process_alive": False, "records": []},
        "original_descriptor": {"agent_id": "original"},
        "descriptor_after_end": {"agent_id": "original"},
    }
    return report, after


def test_automatic_oracle_requires_actual_unsynced_assistant():
    report, after = automatic_fixture()
    controller.validate_automatic(report, after)
    after["events"].pop()
    with pytest.raises(AssertionError, match="unsynced assistant"):
        controller.validate_automatic(report, after)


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
def test_automatic_oracle_rejects_masked_finalizer_or_replacement(change):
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
        controller.validate_automatic(report, after)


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


def lifecycle_fixture():
    state = {
        "managed_hook_processes": {"30": {"pid": 30, "birth": 9, "ppid": 10}},
        "original_owner": {"process": {"pid": 10}},
        "channel_endpoint": "http://127.0.0.1:1234/claude-channel/v1/20/9.0/" + "a" * 32,
        "exit_submitted_ns": 100_000_000_000,
    }
    trace = "\n".join(
        [
            "20 100.100 +++ killed by SIGINT +++",
            '30 100.200 execve("/bin/sh", [""...], [""...]) = 0',
            "30 100.900 exit_group(0) = ?",
            "10 101.000 exit_group(0) = ?",
        ]
    )
    return state, trace


def test_managed_end_actual_sampled_pid_timing_after_sigint_no_eof_claim():
    state, trace = lifecycle_fixture()
    result = capsule.lifecycle_ordering(trace, state)
    assert result["child_dead_before_managed_end"] and result["managed_exit_zero"]
    assert result["duration_seconds"] == pytest.approx(0.7)
    assert result["stdin_eof"] == "not inferred"


@pytest.mark.parametrize("change", ["slow", "live_child", "wrong_parent", "unsampled", "signal"])
def test_managed_end_timing_refuses_unproved_or_late_invocation(change):
    state, trace = lifecycle_fixture()
    if change == "slow":
        trace = trace.replace("100.900", "104.000").replace("101.000", "105.000")
    elif change == "live_child":
        trace = trace.replace("20 100.100", "20 100.500")
    elif change == "wrong_parent":
        state["managed_hook_processes"]["30"]["ppid"] = 99
    elif change == "unsampled":
        state["managed_hook_processes"] = {}
    else:
        trace = trace.replace(
            "30 100.900 exit_group(0) = ?", "30 100.900 +++ killed by SIGTERM +++"
        )
    with pytest.raises((AssertionError, ValueError)):
        capsule.lifecycle_ordering(trace, state)
