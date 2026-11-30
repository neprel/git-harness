"""Current native log/owner association and one read-only client, no Native."""

import importlib
import io
import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

SID = "11111111-2222-4333-8444-555555555555"


@pytest.fixture
def hook(monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(str(Path(__file__).parent))
    module = importlib.import_module("own_server_hook")
    monkeypatch.setattr(module, "ROOT", tmp_path / "root")
    monkeypatch.setattr(module, "OUTPUT", tmp_path / "out")
    module.ROOT.mkdir()
    module.OUTPUT.mkdir()
    return module


def endpoint_fixture(hook, monkeypatch, *, birth=5, listener=12345, pid=100, host="localhost"):
    (hook.ROOT / "owner.json").write_text(json.dumps({"pid": 100, "birth": 5}))
    directory = hook.ROOT / "home/.gemini/antigravity-cli/log"
    directory.mkdir(parents=True)
    text = (
        f"I server.go:2812] Starting language server process with pid {pid}\n"
        f"I server.go:1332] Language server will attempt to listen on host {host}\n"
        "I server.go:1347] Language server listening on random port at 54321 for HTTPS (gRPC)\n"
        "I server.go:1355] Language server listening on random port at 12345 for HTTP\n"
    )
    (directory / "cli-20261130_test.log").write_text(text)
    native = SimpleNamespace(
        pid=100,
        create_time=lambda: birth,
        cwd=lambda: str(hook.ROOT / "work"),
        exe=lambda: str(hook.CLIENT),
        net_connections=lambda **kw: [
            SimpleNamespace(
                status=hook.psutil.CONN_LISTEN, laddr=SimpleNamespace(ip="127.0.0.1", port=listener)
            )
        ],
    )
    monkeypatch.setattr(hook.psutil, "Process", lambda pid: native)
    return directory


def test_exact_current_native_report_plus_owned_listener_without_csrf(hook, monkeypatch):
    endpoint_fixture(hook, monkeypatch)
    monkeypatch.delenv("ANTIGRAVITY_CSRF_TOKEN", raising=False)
    address, facts = hook.logged_endpoint()
    assert address == "localhost:12345"
    assert facts == {
        "pid": 100,
        "birth": 5,
        "port": 12345,
        "native_log_and_listener_verified": True,
        "reported_transport": "HTTP",
    }


@pytest.mark.parametrize(
    "changed", [{"birth": 6}, {"listener": 54321}, {"pid": 101}, {"host": "example.com"}]
)
def test_stale_foreign_or_unowned_endpoint_refuses(hook, monkeypatch, changed):
    endpoint_fixture(hook, monkeypatch, **changed)
    with pytest.raises(ValueError):
        hook.logged_endpoint()


def test_multiple_native_logs_are_not_latest_selected(hook, monkeypatch):
    directory = endpoint_fixture(hook, monkeypatch)
    (directory / "cli-another.log").write_text("unrelated")
    with pytest.raises(ValueError):
        hook.logged_endpoint()


def test_native_metadata_arguments_no_invented_secret_and_private_shape_only(hook, monkeypatch):
    monkeypatch.setattr(hook, "guard", lambda: None)
    (hook.ROOT / "work").mkdir()
    original = subprocess.Popen
    calls = []

    def local_fake(argv, **kwargs):
        calls.append(argv)
        assert argv == [str(hook.CLIENT), "agentapi", "get-conversation-metadata", SID]
        assert kwargs["env"] == {"ANTIGRAVITY_LS_ADDRESS": "localhost:12345"}
        assert kwargs["stdin"] == subprocess.DEVNULL and kwargs["start_new_session"]
        return original(
            [
                sys.executable,
                "-I",
                "-B",
                "-c",
                "import json;print(json.dumps({'id':'"
                + SID
                + "','private':'DO_NOT_EXPORT','error':'csrf required'}))",
            ],
            **kwargs,
        )

    monkeypatch.setattr(hook.subprocess, "Popen", local_fake)
    result = hook.metadata(SID, {"ANTIGRAVITY_LS_ADDRESS": "localhost:12345"})
    assert result["exit"] == 0 and result["stdout"]["refusal_categories"] == ["csrf"]
    assert result["json_shape"]["id"] == "native-id-match"
    assert "DO_NOT_EXPORT" not in json.dumps(result)
    with pytest.raises(FileExistsError):
        hook.metadata(SID, {})
    assert len(calls) == 1


@pytest.mark.parametrize("event", ["SessionStart", "Stop"])
def test_only_verified_session_start_gets_one_observed_address_read(hook, monkeypatch, event):
    monkeypatch.setattr(hook.sys, "argv", ["own_server_hook.py", event])
    monkeypatch.setattr(
        hook.sys,
        "stdin",
        SimpleNamespace(
            buffer=io.BytesIO(
                json.dumps(
                    {"conversationId": SID, "workspacePaths": [str(hook.ROOT / "work")]}
                ).encode()
            )
        ),
    )
    monkeypatch.setattr(hook, "verified_origin", lambda payload: True)
    monkeypatch.setattr(hook, "logged_endpoint", lambda: ("localhost:12345", {"pid": 100}))
    monkeypatch.delenv("ANTIGRAVITY_CSRF_TOKEN", raising=False)
    calls = []

    def metadata(sid, env):
        calls.append(sid)
        assert env["ANTIGRAVITY_LS_ADDRESS"] == "localhost:12345"
        assert "ANTIGRAVITY_CSRF_TOKEN" not in env
        return {"attempted": True, "exit": 1}

    monkeypatch.setattr(hook, "metadata", metadata)
    hook.main()
    assert calls == ([SID] if event == "SessionStart" else [])


@pytest.mark.parametrize(
    "controller_exit,api_exit,refusal,expected",
    [(0, 0, False, 0), (0, 1, False, 1), (1, 0, False, 1), (0, 0, True, 1), (0, 0, "text", 1)],
)
def test_capsule_retains_native_refusal_and_controller_failure(
    monkeypatch, tmp_path, controller_exit, api_exit, refusal, expected
):
    monkeypatch.syspath_prepend(str(Path(__file__).parents[2] / "works"))
    monkeypatch.syspath_prepend(str(Path(__file__).parent))
    probe = importlib.import_module("own_server_probe")
    from tests.support import native_isolation

    output = tmp_path / "out"
    monkeypatch.setattr(probe, "__file__", str(tmp_path / "own_server_probe.py"))
    monkeypatch.setattr(probe, "OUTPUT", output)
    monkeypatch.setattr(probe, "guard", lambda: None)
    monkeypatch.setattr(probe.resource, "setrlimit", lambda *a: None)
    monkeypatch.setattr(native_isolation, "enable_loopback", lambda: None)
    (tmp_path / "own-server-csrf-manifest.json").write_text(json.dumps({"inputs": {}}))
    calls = []

    def audited(argv, **kwargs):
        calls.append(argv)
        assert kwargs["strace"] == "/usr/bin/strace" and kwargs["timeout"] == 60
        kwargs["trace"].write_bytes(b"1 connect(AF_UNIX) = 0\n")
        (output / "terms.json").write_text("{}")
        (output / "hook-SessionStart-1.json").write_text(
            json.dumps(
                {
                    "metadata": {
                        "exit": api_exit,
                        "timed_out": False,
                        "output_bound": False,
                        "stdout": {
                            "refusal_categories": ["csrf"] if refusal is True else [],
                            "error_text": "native refusal" if refusal == "text" else "",
                        },
                    }
                }
            )
        )
        return SimpleNamespace(returncode=controller_exit)

    monkeypatch.setattr(native_isolation, "run_audited_client", audited)
    assert probe.capsule() == expected
    report = json.loads((output / "capsule.json").read_text())
    assert report["audit_status"] == "passed" and report["metadata_attempts"] == 1
    assert report["acceptance"] is False and len(calls) == 1


def test_error_text_keeps_protocol_reason_but_redacts_actual_credentials(hook):
    raw = json.dumps(
        {
            "response": {},
            "error": (
                "rpc error: Unavailable: error reading server preface: EOF; csrf=ACTUAL_SECRET"
            ),
        }
    ).encode()
    value = hook.error_text(
        raw, {"ANTIGRAVITY_CSRF_TOKEN": "ACTUAL_SECRET"}, stdout=True, failed=True
    )
    assert "error reading server preface: EOF" in value and "csrf=" in value
    assert "ACTUAL_SECRET" not in value and "[credential redacted]" in value
    assert len(hook.error_text(b"x" * 5000, {}, stdout=False, failed=True)) == 4096
    assert (
        hook.error_text(b'{"response":{"private":"DO_NOT_EXPORT"}}', {}, stdout=True, failed=False)
        == ""
    )
    assert (
        hook.error_text(b'{"error":"native refusal"}', {}, stdout=True, failed=False)
        == "native refusal"
    )


def test_reported_https_port_is_not_adopted_as_http_counterpart(hook, monkeypatch):
    directory = endpoint_fixture(hook, monkeypatch)
    path = directory / "cli-20261130_test.log"
    path.write_text(
        path.read_text().replace(
            "I server.go:1355] Language server listening on random port at 12345 for HTTP\n", ""
        )
    )
    with pytest.raises(ValueError):
        hook.logged_endpoint()


def test_actual_controller_configures_one_native_server_client_token_without_file_store(
    monkeypatch, tmp_path
):
    from contextlib import contextmanager

    monkeypatch.syspath_prepend(str(Path(__file__).parents[2] / "works"))
    monkeypatch.syspath_prepend(str(Path(__file__).parent))
    probe = importlib.import_module("own_server_probe")
    monkeypatch.setattr(probe, "ROOT", tmp_path / "profile")
    output = tmp_path / "out"
    output.mkdir()
    monkeypatch.setattr(probe, "OUTPUT", output)
    monkeypatch.setattr(probe, "guard", lambda: None)
    monkeypatch.setattr(probe.resource, "setrlimit", lambda *a: None)
    secret = "PRIVATE_CONFIGURED_LOCAL_VALUE"
    generated = []

    def generate(size):
        generated.append(size)
        return secret

    monkeypatch.setattr(probe.secrets, "token_urlsafe", generate)
    calls = []

    class View:
        status, pid, birth = 0, 100, 5

        def __init__(self, argv, env, cwd):
            calls.append(argv)
            assert env["ANTIGRAVITY_SERVER_CSRF_TOKEN"] == secret
            assert env["ANTIGRAVITY_CSRF_TOKEN"] == secret
            assert "ANTIGRAVITY_LS_ADDRESS" not in env
            assert not any(key.startswith("XDG_") for key in env)

        def close(self):
            return False

    @contextmanager
    def fixture():
        yield SimpleNamespace(
            server_port=1, main=0, discovery=0, requests=[], rejected=[], negative=[]
        )

    monkeypatch.setitem(
        probe.sys.modules, "tests.native.claude.channel_controller", SimpleNamespace(View=View)
    )
    monkeypatch.setitem(
        probe.sys.modules,
        "ready_fixture",
        SimpleNamespace(
            KEY="local-dummy", REPLY="local-reply", SELECTOR="local-model", fixture=fixture
        ),
    )
    assert probe.controller() == 1  # no model/API happened in this stand-in.
    assert generated == [32] and len(calls) == 1
    assert secret not in (output / "terms.json").read_text()
    for path in probe.ROOT.rglob("*"):
        if path.is_file():
            assert secret.encode() not in path.read_bytes()
