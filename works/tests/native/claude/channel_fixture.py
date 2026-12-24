"""Finite normal HTTP fixtures; no native invocation or outbound client here."""

import hashlib
import json
import os
import socket
import ssl
import threading
import time
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from tests.native.claude.channel_tls import ALLOW, EVAL, FEATURES, HOST, POLICY
from tests.support.offline_provider import Handler, OfflineProvider, Step

ROOT = Path(os.environ.get("GIT_HARNESS_CHANNEL_CASE_ROOT", "/tmp/gh-claude-channels"))
AUTH_HOST = "platform.claude.com"
EVENT_PATH = "/api/event_logging/v2/batch"
SETTINGS_PATH = "/api/claude_code/settings"
METRICS_ENABLED_PATH = "/api/claude_code/organizations/metrics_enabled"
METRICS_PATH = "/api/claude_code/metrics"
BOOTSTRAP_PATH = "/api/claude_cli/bootstrap"
PENGUIN_PATH = "/api/claude_code_penguin_mode"
REGISTRY_PATH = "/mcp-registry/v0/servers"
REGISTRY_URLS_PATH = "/api/directory/server-urls"
HEALTH = {(HOST, "/api/hello"): "api_hello", (AUTH_HOST, "/v1/oauth/hello"): "oauth_hello"}
TARGET = ROOT / "work/selected/channel.json"
SID = "27000000-0000-4000-8000-000000000001"
TEXT = "/TASK027 世界\nexact literal second line"
BUSY = "TASK027_BUSY_MUST_NOT_BECOME_A_TURN"
FIXED = "TASK027_FIXED_CHANNEL_REPLY"
PAYLOAD = json.dumps({"from": str(TARGET), "message": TEXT}, ensure_ascii=False)
ENVELOPE = '<channel source="git-harness">\n' + PAYLOAD + "\n</channel>"


def scope(root):
    global ROOT, TARGET, PAYLOAD, ENVELOPE
    ROOT = Path(root)
    TARGET = ROOT / "work/selected/channel.json"
    PAYLOAD = json.dumps({"from": str(TARGET), "message": TEXT}, ensure_ascii=False)
    ENVELOPE = '<channel source="git-harness">\n' + PAYLOAD + "\n</channel>"


LIMITS = {
    "eval": None,
    "policy": None,
    "head": None,
    "api_hello": None,
    "oauth_hello": None,
    "event_ack": None,
    "settings_absent": None,
    "metrics_enabled": None,
    "metrics_ack": None,
    "bootstrap": None,
    "penguin": None,
    "registry": None,
    "registry_urls": None,
    "main": 1,
    "title": 1,
}
BODY_LIMIT = 1024 * 1024

# Closed diagnostic IDs, not response or admission rules. Never export request text.
REJECTION_CODES = (
    "body_limit",
    "invalid_framing",
    "invalid_request",
    "nonlocal_credential",
    "request_limit",
    "unknown_endpoint",
    "busy_observation_deadline",
    "unexpected_ack_body",
    "unexpected_eval",
    "unexpected_get",
    "unexpected_get_host",
    "unexpected_head",
    "unexpected_head_host",
    "unexpected_host",
    "unexpected_or_duplicate_model_request",
    "unexpected_post",
    "unexpected_startup_query",
    "event_ack_bound",
    "metrics_ack_bound",
)
HTTP_FACTS = {
    **{"channel_http_" + kind: 1_000_000 for kind in LIMITS},
    **{
        "channel_http_reject_" + slot: len(REJECTION_CODES)
        for slot in ("first", "second", "third", "fourth")
    },
}


def failure_facts(server):
    facts = {"channel_http_" + kind: server.counts[kind] for kind in LIMITS}
    for slot, code in zip(
        ("first", "second", "third", "fourth"), server.rejections[:4], strict=False
    ):
        facts["channel_http_reject_" + slot] = (
            REJECTION_CODES.index(code) + 1 if code in REJECTION_CODES else 0
        )
    return {
        key: value if type(value) is int and 0 <= value <= HTTP_FACTS[key] else None
        for key, value in facts.items()
    }


def classify(body, wire):
    """Only the exact synthetic turn or known title template can receive a reply."""
    from tests.native.claude.capsule import (
        complete_system_reminder,
        deferred_tools_reminder,
        without_project_instructions,
    )

    if body.get("model") != wire["model"]:
        raise ValueError("unexpected model")
    messages = body.get("messages")
    if not isinstance(messages, list) or len(messages) != 1 or messages[0].get("role") != "user":
        raise ValueError("unexpected message context")
    content = messages[0].get("content")
    if isinstance(content, str):
        content = [{"type": "text", "text": content}]
    if (
        not isinstance(content, list)
        or not content
        or any(
            not isinstance(block, dict)
            or block.get("type") != "text"
            or not isinstance(block.get("text"), str)
            for block in content
        )
    ):
        raise ValueError("unexpected content")
    if len(content) == 1 and content[0]["text"] in {
        wire["title_template"].format(payload=value) for value in (PAYLOAD, ENVELOPE)
    }:
        return "title"
    context = without_project_instructions(content[:-1], wire)
    if content[-1]["text"] != ENVELOPE or any(
        not any(
            block["text"].startswith(prefix)
            for prefix in [*wire["main_context_prefixes"], wire["channel_tool_context_prefix"]]
        )
        or block["text"].startswith(wire["main_context_prefixes"][2])
        and not deferred_tools_reminder(block, wire)
        or block["text"].startswith(wire["channel_tool_context_prefix"])
        and (
            not complete_system_reminder(block["text"])
            or block["text"].count("<tools-used-before-summary>") != 1
            or block["text"].count("</tools-used-before-summary>") != 1
        )
        for block in context
    ):
        raise ValueError("channel payload or context differs")
    return "main"


class Normal(Handler):
    def reject(self, status, code):
        self.server.output.joinpath("unexpected-request").touch()
        with self.server.lock:
            if len(self.server.rejected_events) < 4:
                try:
                    path = urlsplit(self.path).path[:256]
                except ValueError:
                    path = "<invalid-path>"
                self.server.rejected_events.append(
                    {"method": self.command[:16], "path": path, "status": status, "code": code}
                )
                self.server.output.joinpath("rejected-http.json").write_text(
                    json.dumps(self.server.rejected_events, indent=2)
                )
        return super().reject(status, code)

    def record(self, kind, body=None):
        with self.server.lock:
            limit = LIMITS[kind]
            if limit is not None and self.server.counts[kind] >= limit:
                raise ValueError("fixture request bound exceeded")
            self.server.counts[kind] += 1
            row = {
                "kind": kind,
                "method": self.command,
                "path": urlsplit(self.path).path,
                "time_ns": time.time_ns(),
            }
            if body is not None:
                row["body_sha256"] = hashlib.sha256(
                    json.dumps(body, sort_keys=True).encode()
                ).hexdigest()
            self.server.events.append(row)
            self.server.output.joinpath("http-events.json").write_text(
                json.dumps(self.server.events, indent=2)
            )

    def do_HEAD(self):
        if self.headers.get("Host") != HOST:
            return self.reject(404, "unexpected_head_host")
        if self.path not in {"/", "/api/hello"}:
            return self.reject(404, "unexpected_head")
        try:
            self.record("head" if self.path == "/" else HEALTH[(HOST, self.path)])
            self.body(b"", "application/json")
        except ValueError:
            self.reject(429, "head_bound")

    def do_GET(self):
        kind = HEALTH.get((self.headers.get("Host"), self.path))
        if kind:
            try:
                self.record(kind)
                return self.json({"status": "ok"})
            except ValueError:
                return self.reject(429, "health_bound")
        if self.headers.get("Host") != HOST:
            return self.reject(404, "unexpected_get_host")
        parsed = urlsplit(self.path)
        if self.path == REGISTRY_URLS_PATH:
            try:
                self.record("registry_urls")
                return self.json({"urls": []})
            except ValueError:
                return self.reject(429, "registry_urls_bound")
        if parsed.path in {BOOTSTRAP_PATH, REGISTRY_PATH}:
            try:
                if parsed.scheme or parsed.netloc or parsed.fragment:
                    raise ValueError("non-origin request")
                query = parse_qs(
                    parsed.query, keep_blank_values=True, strict_parsing=True, max_num_fields=3
                )
                if parsed.path == BOOTSTRAP_PATH:
                    if (
                        not set(query) <= {"entrypoint", "model"}
                        or query.get("model") != [self.server.wire["model"]]
                        or "entrypoint" in query
                        and (len(query["entrypoint"]) != 1 or len(query["entrypoint"][0]) > 128)
                    ):
                        raise ValueError("unexpected bootstrap metadata")
                    kind, reply = "bootstrap", {"additional_model_options": []}
                else:
                    expected = {
                        "version": ["latest"],
                        "limit": ["100"],
                        "visibility": ["commercial,gsuite,enterprise,health"],
                    }
                    kind, reply = "registry", {"servers": [], "metadata": {}}
                if parsed.path == REGISTRY_PATH and query != expected:
                    raise ValueError("unexpected native query")
            except ValueError:
                return self.reject(400, "unexpected_startup_query")
            try:
                self.record(kind)
                return self.json(reply)
            except ValueError:
                return self.reject(429, "startup_bound")
        if self.path == PENGUIN_PATH:
            try:
                self.record("penguin")
                return self.json({"enabled": False, "disabled_reason": "preference"})
            except ValueError:
                return self.reject(429, "penguin_bound")
        if self.path == SETTINGS_PATH:
            try:
                self.record("settings_absent")
                # Source-supported ordinary absence, with the same HTTP status
                # observed in r5; no remote setting or grant is synthesized.
                return self.json({}, status=404)
            except ValueError:
                return self.reject(429, "settings_bound")
        if self.path == METRICS_ENABLED_PATH:
            try:
                self.record("metrics_enabled")
                return self.json({"metrics_logging_enabled": True})
            except ValueError:
                return self.reject(429, "metrics_enabled_bound")
        if self.path != POLICY:
            return self.reject(404, "unexpected_get")
        try:
            self.record("policy")
            self.json(ALLOW)
        except ValueError:
            self.reject(429, "policy_bound")

    def do_POST(self):
        if self.headers.get("Host") != HOST:
            return self.reject(400, "unexpected_host")
        if self.path in {EVENT_PATH, METRICS_PATH}:
            kind = "event_ack" if self.path == EVENT_PATH else "metrics_ack"
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if (
                    self.headers.get("Transfer-Encoding") is not None
                    or not 0 < length <= BODY_LIMIT
                ):
                    raise ValueError("event body bound")
                if len(self.rfile.read(length)) != length:
                    raise ValueError("incomplete event body")
                # Native transport accepts 200{}; discard bounded opaque event
                # data without capture or a duplicate ingest schema.
            except (ValueError, TypeError, TimeoutError, OSError):
                return self.reject(400, "unexpected_ack_body")
            try:
                self.record(kind)
                return self.json({})
            except ValueError:
                return self.reject(429, kind + "_bound")
        if self.path != EVAL:
            if self.path != self.server.wire["path"]:
                return self.reject(404, "unexpected_post")
            return super().do_POST()
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= BODY_LIMIT:
                raise ValueError("eval body bound")
            body = json.loads(self.rfile.read(length))
            if not isinstance(body, dict) or not isinstance(body.get("attributes"), dict):
                raise ValueError("eval body shape")
            self.record("eval", body)
            self.json(FEATURES)
        except (ValueError, TypeError):
            self.reject(400, "unexpected_eval")

    def _messages(self, request, step, sequence):
        try:
            kind = classify(request, self.server.wire)
            self.record(kind, request)
        except (ValueError, TypeError, KeyError):
            return self.reject(400, "unexpected_or_duplicate_model_request")
        # Capture only the synthetic channel content and content-free shape/hash,
        # never the native system prompt, credentials or other private data.
        self.server.output.joinpath("model-" + kind + ".json").write_text(
            json.dumps(
                {
                    "kind": kind,
                    "model": request["model"],
                    "stream": request.get("stream", False),
                    "last_user_text": request["messages"][0]["content"]
                    if isinstance(request["messages"][0]["content"], str)
                    else request["messages"][0]["content"][-1]["text"],
                    "content_type": type(request["messages"][0]["content"]).__name__,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        if kind == "main":
            self.server.output.joinpath("main-held").touch()
            while not self.server.output.joinpath("release-main").exists():
                if self.server.release.wait(0.02):
                    break
            if not self.server.output.joinpath("release-main").exists():
                return self.reject(504, "busy_observation_deadline")
        return super()._messages(
            request, Step(text=FIXED if kind == "main" else "Fixture title"), sequence
        )


@contextmanager
def fixture(output, wire, certificate, key, *, port=443, mac_confined=False):
    if mac_confined:
        from tests.support.native_isolation import verify_isolation

        # Darwin unprivileged low-port bind requires INADDR_ANY. The unchanged
        # inherited sandbox still permits inbound traffic only from loopback.
        verify_isolation()
    server = OfflineProvider((Step(), Step()), BODY_LIMIT, 2)
    server.socket.close()
    server.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.server_address = ("0.0.0.0" if mac_confined else "127.0.0.1", port)
    server.server_bind()
    server.server_activate()
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(certificate, key)
    server.socket = context.wrap_socket(server.socket, server_side=True)
    server.RequestHandlerClass = Normal
    server.output, server.wire = output, wire
    server.counts, server.events = dict.fromkeys(LIMITS, 0), []
    server.rejected_events = []
    thread = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.02})
    thread.start()
    try:
        yield server
    finally:
        server.release.set()
        server.shutdown()
        server.server_close()
        thread.join()
        assert not thread.is_alive(), "fixture server was not joined"


@contextmanager
def startup(output, root, environment, monkeypatch, *, mac_confined):
    """Reuse the ordinary canonical-host policy/feature mock beside a gateway model."""
    from tests.native.claude.channel_tls import certificates, verify_mock

    assert all(socket.gethostbyname(host) == "127.0.0.1" for host in (HOST, AUTH_HOST)), (
        "private canonical-host mappings required before Native execution"
    )
    tls = root / "tls"
    tls.mkdir(mode=0o700)
    with monkeypatch.context() as tools:
        tools.setenv("PATH", "/usr/bin:/bin")
        ca, cert, key = certificates(tls, hostnames=(HOST, AUTH_HOST))
    environment["NODE_EXTRA_CA_CERTS"] = str(ca)
    local = HOST + "," + AUTH_HOST + ",127.0.0.1,localhost,::1"
    environment.update(NO_PROXY=local, no_proxy=local)
    for name in ("DISABLE_TELEMETRY", "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC"):
        environment.pop(name, None)
    wire = json.loads(Path(__file__).with_name("wire.json").read_text())
    with fixture(output, wire, cert, key, mac_confined=mac_confined) as server:
        verify_mock(ca, environment, root, hostnames=(HOST, AUTH_HOST))
        try:
            yield server
        finally:
            output.joinpath("channel-startup.json").write_text(
                json.dumps(
                    {
                        "counts": server.counts,
                        "rejections": server.rejections,
                        "failure_facts": failure_facts(server),
                    }
                )
            )
        assert not server.rejections, "normal Channels startup mock refused a request"
        assert server.counts["main"] == server.counts["title"] == 0, (
            "model traffic must use the separately verified fixed gateway"
        )
