"""No Native: protocol fixtures, privacy, origin/context and finite UI/API guards."""

import hashlib
import http.client
import importlib
import io
import json
import os
import sqlite3
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace

import pytest


@pytest.fixture
def modules(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).parent))
    monkeypatch.setattr(
        subprocess, "Popen", lambda *args, **kwargs: pytest.fail("no Native process")
    )
    return tuple(
        importlib.import_module("context_" + name)
        for name in ("fixture", "hook", "history", "probe")
    )


def request(server, fixture, *, path=None, body=None, key=None):
    client = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=3)
    try:
        client.request(
            "POST",
            path or fixture.PREFIX + ":streamGenerateContent?alt=sse",
            json.dumps(body or {"contents": [{"role": "user", "parts": [{"text": fixture.SEED}]}]}),
            headers={"x-goog-api-key": key or fixture.KEY, "Content-Type": "application/json"},
        )
        response = client.getresponse()
        return response.status, response.read()
    finally:
        client.close()


def test_source_import_and_host_execution_guard(modules, monkeypatch):
    _, hook, _, probe = modules
    monkeypatch.setattr(sys, "platform", "darwin")
    with pytest.raises(AssertionError):
        probe.controller()
    with pytest.raises(AssertionError):
        hook.metadata("never-used")


def test_fixed_gemini_reply_and_content_free_evidence(modules):
    fixture, _, _, _ = modules
    with fixture.fixture() as server:
        status, raw = request(server, fixture)
        assert status == 200
        response = json.loads(raw.decode().removeprefix("data: ").strip())
        assert response["candidates"][0]["content"]["parts"] == [{"text": fixture.REPLY}]
        assert server.main == 1
        assert "contents" not in server.requests[0]
        assert fixture.SEED not in json.dumps(server.requests)
        assert server.requests[0]["received_at_ns"] > 0
        assert request(server, fixture)[0] == 400 and server.refused.is_set()


@pytest.mark.parametrize("change", ["path", "query", "key", "seed", "role", "prior-assistant"])
def test_unknown_protocol_never_gets_model_response(modules, change):
    fixture, _, _, _ = modules
    body = {"contents": [{"role": "user", "parts": [{"text": fixture.SEED}]}]}
    args = {}
    if change == "path":
        args["path"] = "/v1beta/models/unknown:generateContent"
    elif change == "query":
        args["path"] = fixture.PREFIX + ":streamGenerateContent?unexpected=1"
    elif change == "key":
        args["key"] = "wrong"
    elif change == "seed":
        body["contents"][0]["parts"][0]["text"] += " changed"
    elif change == "role":
        body["contents"][0]["role"] = "model"
    else:
        body["contents"].insert(0, {"role": "model", "parts": [{"text": "unapproved prior turn"}]})
    with fixture.fixture() as server:
        assert request(server, fixture, body=body, **args)[0] == 400
        assert server.main == 0 and not server.requests


def test_concurrent_calls_share_one_response_budget(modules):
    fixture, _, _, _ = modules
    with fixture.fixture() as server, ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(request, server, fixture) for _ in range(2)]
        assert sorted(f.result()[0] for f in futures) == [200, 400]
        assert server.main == 1


def test_normal_private_config_and_no_ignored_telemetry_setting(modules):
    _, _, _, probe = modules
    value = probe.settings(12345)
    assert value["modelProvider"] == "gemini" and "enableTelemetry" not in value
    entry = value["customModelsConfig"]["customModels"]["task026-fixture"]
    assert entry["modelName"] == "gemini-api://http://127.0.0.1:12345/models/task026-fixture"
    assert (
        "trustedWorkspaces" not in value and "permissions" not in value and "agentMode" not in value
    )


def test_consent_only_on_explicit_normal_current_state(modules):
    _, _, _, probe = modules
    assert probe.consent("Choose your color scheme\nLight\nDark", []) == "theme"
    assert probe.consent("Choose your color scheme\nLight\nDark", ["theme"]) is None
    assert probe.consent("Terms of Service\n❯ Accept", []) == "terms"
    assert probe.consent("Terms of Service\n❯ Decline\nAccept", []) is None
    assert probe.consent("Approve command?\n❯ Yes", []) is None
    assert probe.consent("Choose your color scheme\nApprove command?\n❯ Yes", []) is None
    assert probe.consent("Sign in with Google\nPress Enter", []) is None
    assert probe.consent("Welcome to Antigravity\nPress Enter to continue", []) == "continue"
    assert probe.consent("TASK026_NATIVE_CONTEXT_SEED\nTerms of Service\n❯ Accept", []) is None


def test_redacted_diagnostics_never_export_auth_or_opaque_values(modules):
    _, _, _, probe = modules
    text = (
        "Gemini API key\nAPI key: private-key\nCSRF token: private-native\n"
        "Account a@example.com\nError abcdefghijklmnopqrstuvwxyz012345"
    )
    exported = json.dumps(probe.diagnostic(text))
    assert "Gemini API key" in exported and "[email]" in exported
    assert "private-key" not in exported and "private-native" not in exported
    assert "abcdefghijklmnopqrstuvwxyz012345" not in exported


def test_live_stop_record_required_before_eof(modules, tmp_path):
    _, _, _, probe = modules
    assert not probe.stop_recorded(tmp_path)
    p = tmp_path / "hook-Stop-1.json"
    p.write_text("{")
    assert not probe.stop_recorded(tmp_path)
    p.write_text(json.dumps({"origin_verified": False}))
    assert not probe.stop_recorded(tmp_path)
    p.write_text(json.dumps({"origin_verified": True}))
    assert probe.stop_recorded(tmp_path)


def test_native_context_requires_parent_listener_and_matching_id(modules, tmp_path, monkeypatch):
    _, hook, _, _ = modules
    monkeypatch.setattr(hook, "ROOT", tmp_path)
    (tmp_path / "owner.json").write_text(json.dumps({"pid": 123, "birth": 5}))
    native = SimpleNamespace(
        create_time=lambda: 5,
        net_connections=lambda **kwargs: [
            SimpleNamespace(
                status=hook.psutil.CONN_LISTEN, laddr=SimpleNamespace(ip="127.0.0.1", port=12345)
            )
        ],
    )
    monkeypatch.setattr(hook.psutil, "Process", lambda pid: native)
    monkeypatch.setenv("ANTIGRAVITY_LS_ADDRESS", "127.0.0.1:12345")
    monkeypatch.setenv("ANTIGRAVITY_CSRF_TOKEN", "private-native-value")
    monkeypatch.setenv("ANTIGRAVITY_CONVERSATION_ID", "synthetic-id")
    assert hook.verified_context({"conversationId": "synthetic-id"})
    assert not hook.verified_context({"conversationId": "other-id"})
    monkeypatch.setenv("ANTIGRAVITY_LS_ADDRESS", "127.0.0.1:9999")
    assert not hook.verified_context({"conversationId": "synthetic-id"})
    monkeypatch.setenv("ANTIGRAVITY_LS_ADDRESS", "198.51.100.1:12345")
    assert not hook.verified_context({"conversationId": "synthetic-id"})


def test_origin_requires_actual_parent_birth_workspace_and_pin(modules, tmp_path, monkeypatch):
    _, hook, _, _ = modules
    monkeypatch.setattr(hook, "ROOT", tmp_path)
    client = tmp_path / "agy-data-only"
    client.write_bytes(b"synthetic data, never execute")
    monkeypatch.setattr(hook, "CLIENT", client)
    monkeypatch.setattr(hook, "PIN", hashlib.sha256(client.read_bytes()).hexdigest())
    (tmp_path / "owner.json").write_text(json.dumps({"pid": 123, "birth": 5}))
    native = SimpleNamespace(
        pid=123, create_time=lambda: 5, cwd=lambda: str(tmp_path / "work"), exe=lambda: str(client)
    )
    parent = SimpleNamespace(pid=456, parent=lambda: native)
    monkeypatch.setattr(hook.psutil, "Process", lambda pid: native if pid == 123 else parent)
    payload = {
        "conversationId": "11111111-1111-4111-8111-111111111111",
        "workspacePaths": [str(tmp_path / "work")],
    }
    assert hook.verified_origin(payload)
    payload["workspacePaths"] = ["/different-target"]
    assert not hook.verified_origin(payload)
    payload["workspacePaths"] = [str(tmp_path / "work")]
    native.create_time = lambda: 6
    assert not hook.verified_origin(payload)


def test_metadata_exact_read_only_command_and_no_secret_export(modules, tmp_path, monkeypatch):
    _, hook, _, _ = modules
    monkeypatch.setattr(hook, "ROOT", tmp_path)
    monkeypatch.setattr(hook, "guard", lambda: None)
    calls = []

    def spawn(argv, **kwargs):
        calls.append(argv)

        def pipe(raw):
            reader, writer = os.pipe()
            os.write(writer, raw)
            os.close(writer)
            return os.fdopen(reader, "rb")

        return SimpleNamespace(
            pid=321,
            returncode=0,
            wait=lambda **kwargs: None,
            stdout=pipe(
                json.dumps({"id": "synthetic-id", "secret": "private-native-value"}).encode()
            ),
            stderr=pipe(b""),
        )

    monkeypatch.setattr(subprocess, "Popen", spawn)
    monkeypatch.setattr(hook.os, "killpg", lambda *args: None)
    result = hook.metadata("synthetic-id")
    assert calls == [[str(hook.CLIENT), "agentapi", "get-conversation-metadata", "synthetic-id"]]
    assert result["json_shape"] == {"id": "native-id-match", "secret": "string"}
    assert "private-native-value" not in json.dumps(result)
    assert not (tmp_path / "metadata.stdout").exists()
    with pytest.raises(FileExistsError):
        hook.metadata("synthetic-id")
    assert len(calls) == 1


@pytest.mark.parametrize(
    "event,origin,context,expected",
    [
        ("SessionStart", True, True, False),
        ("Stop", False, True, False),
        ("Stop", True, False, False),
        ("Stop", True, True, True),
    ],
)
def test_hook_metadata_branch_is_native_origin_and_context_conditional(
    modules, tmp_path, monkeypatch, event, origin, context, expected
):
    _, hook, _, _ = modules
    monkeypatch.setattr(hook, "ROOT", tmp_path)
    monkeypatch.setattr(hook, "OUTPUT", tmp_path)
    monkeypatch.setattr(sys, "argv", ["context_hook.py", event])
    payload = {"conversationId": "synthetic-id", "lastUserInput": "private-user-data"}
    monkeypatch.setattr(
        sys, "stdin", SimpleNamespace(buffer=io.BytesIO(json.dumps(payload).encode()))
    )
    monkeypatch.setattr(hook, "verified_origin", lambda value: origin)
    monkeypatch.setattr(hook, "verified_context", lambda value: context)
    monkeypatch.setenv("ANTIGRAVITY_CSRF_TOKEN", "private-native-value")
    calls = []
    monkeypatch.setattr(hook, "metadata", lambda sid: calls.append(sid) or {"attempted": True})
    hook.main()
    assert calls == (["synthetic-id"] if expected else [])
    exported = next(tmp_path.glob("hook-*.json")).read_text()
    assert "private-native-value" not in exported and "private-user-data" not in exported


def wire(number, value):
    def varint(number):
        out = bytearray()
        while number > 127:
            out.append((number & 127) | 128)
            number >>= 7
        return bytes(out + bytes([number]))

    return varint(number << 3 | 2) + varint(len(value)) + value


def test_synthetic_history_only_and_source_database_unchanged(modules, tmp_path):
    fixture, _, history, _ = modules
    path = tmp_path / "native.db"
    with sqlite3.connect(path) as db:
        db.execute(
            "CREATE TABLE steps(idx INTEGER PRIMARY KEY,step_type INTEGER,status INTEGER,"
            "step_format INTEGER,step_payload BLOB)"
        )
        db.execute("CREATE TABLE gen_metadata(data BLOB)")
        db.execute("INSERT INTO gen_metadata VALUES(?)", (b"private-native-instructions",))
        db.execute(
            "INSERT INTO steps VALUES(0,14,3,0,?)", (wire(19, wire(2, fixture.SEED.encode())),)
        )
        db.execute(
            "INSERT INTO steps VALUES(1,15,3,0,?)",
            (wire(20, wire(1, fixture.REPLY.encode()) + wire(2, b"private-thinking")),),
        )
    before = path.read_bytes()
    report = history.snapshot(path)
    assert [r["idx"] for r in report["steps"]] == [0, 1]
    assert [r["synthetic"][0]["text"] for r in report["steps"]] == [fixture.SEED, fixture.REPLY]
    assert "private-native-instructions" not in json.dumps(report)
    assert "private-thinking" not in json.dumps(report)
    assert path.read_bytes() == before
    assert report["source_file_sha256"] == hashlib.sha256(before).hexdigest()
    assert len(report["snapshot_sha256"]) == 64


def test_history_unknown_text_and_malformed_wire_stay_unexported(modules):
    _, _, history, _ = modules
    assert history.payload_metadata(wire(19, wire(2, b"unknown-user-text")))["synthetic"] == []
    with pytest.raises(ValueError):
        history.fields(b"\xff" * 11)
