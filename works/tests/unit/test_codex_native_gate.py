"""Portable regressions for the current-runtime Codex native gate; no native client."""

import ast
import json
import threading
import urllib.request
from dataclasses import asdict
from pathlib import Path
from types import SimpleNamespace

import psutil
import pytest

from git_harness.processes import ProcessIdentity
from tests.native.codex import capsule, protocol
from tests.support.offline_provider import Handler, offline_provider


@pytest.mark.parametrize(
    "system,machine,docker",
    [("darwin", "arm64", False), ("linux", "x86_64", True), ("linux", "aarch64", False)],
)
def test_environment_guard_precedes_native_manifest_lookup(
    monkeypatch, tmp_path, system, machine, docker
):
    monkeypatch.setattr(capsule, "sys", SimpleNamespace(platform=system))
    monkeypatch.setattr(capsule, "platform", SimpleNamespace(machine=lambda: machine))
    monkeypatch.setattr(capsule, "Path", lambda *args: SimpleNamespace(is_file=lambda: docker))
    request = SimpleNamespace(
        config=SimpleNamespace(getoption=lambda *args: pytest.fail("native lookup forbidden"))
    )
    with pytest.raises(AssertionError, match="Linux ARM Docker"):
        capsule.exercise(request, monkeypatch, tmp_path / "out", tmp_path / "native")
    assert not (tmp_path / "out").exists()


def main_body(source="user"):
    sid = "01900000-0000-7000-8000-000000000001"
    turn = {"thread_id": sid, "session_id": sid, "turn_id": "turn-1", "request_kind": "turn"}
    if source != "absent":
        turn["thread_source"] = source
    return {
        "model": "fixture-model",
        "stream": True,
        "input": [
            {
                "type": "message",
                "role": "user",
                "content": [{"type": "input_text", "text": "TASK011_CORE_IMPORTED"}],
            }
        ],
        "client_metadata": {
            "thread_id": sid,
            "session_id": sid,
            "turn_id": "turn-1",
            "x-codex-turn-metadata": json.dumps(turn),
        },
    }


def test_missing_analytics_source_requires_sealed_imported_root():
    body = main_body("absent")
    sid = body["client_metadata"]["thread_id"]
    root = {"sid": sid, "sealed_import_sid": sid}
    assert protocol.recognize(body, root)["kind"] == "main"
    with pytest.raises(ValueError):
        protocol.recognize(body, {"sid": sid})
    with pytest.raises(ValueError):
        protocol.recognize(body, {"sid": sid, "sealed_import_sid": "different"})


@pytest.mark.parametrize("source", [None, "subagent", "thread_title", "unknown"])
def test_import_label_does_not_accept_explicit_other_sources(source):
    body = main_body(source)
    sid = body["client_metadata"]["thread_id"]
    with pytest.raises(ValueError):
        protocol.recognize(body, {"sid": sid, "sealed_import_sid": sid})


def test_real_get_prevents_metadata_zero_http_claim(monkeypatch, tmp_path):
    # Extract the exact callbacks without executing the native controller/module.
    parsed = ast.parse(Path(capsule.__file__).read_text())
    parser = next(
        n for n in ast.walk(parsed) if isinstance(n, ast.FunctionDef) and n.name == "parse_request"
    )
    controller = ast.parse((capsule.SUPPORT / "controller.py").read_text())
    functions = [
        n
        for n in controller.body
        if isinstance(n, ast.FunctionDef) and n.name in {"provider_http_count", "write_import"}
    ]
    attempts = []
    scope = {
        "original_parse": Handler.parse_request,
        "http_attempts": attempts,
        "state_lock": threading.Lock(),
        "out": tmp_path,
        "json": json,
    }
    exec(
        compile(ast.Module(body=[parser], type_ignores=[]), "<current all-method parser>", "exec"),
        scope,
    )
    monkeypatch.setattr(Handler, "parse_request", scope["parse_request"])
    with offline_provider(steps=(), max_requests=1) as provider:
        child = SimpleNamespace(pid=55, poll=lambda: 0)

        def original(*args, **kwargs):
            return child

        processes = SimpleNamespace(Popen=original)
        report = {"known_native": []}

        def write(request):
            processes.Popen(
                [
                    "/opt/native/codex",
                    "app-server",
                    "--listen",
                    "unix:///tmp/gh-codex-import-fake/control.sock",
                ],
                cwd=tmp_path,
            )
            with urllib.request.urlopen(provider.url + "/models", timeout=2) as response:
                assert response.status == 200
                response.read()
            return request

        observe = {
            "import_config": SimpleNamespace(subprocess=processes),
            "report": report,
            "identity": lambda pid: ProcessIdentity(pid, 25.0),
            "asdict": asdict,
            "psutil": psutil,
            "ADAPTER": SimpleNamespace(write_history=write),
            "ProcessIdentity": ProcessIdentity,
            "process_alive": lambda x: False,
            "CLIENT": Path("/opt/native/codex"),
            "OUT": tmp_path,
            "json": json,
        }
        exec(
            compile(
                ast.Module(body=functions, type_ignores=[]),
                "<current metadata observation>",
                "exec",
            ),
            observe,
        )
        with pytest.raises(AssertionError):
            observe["write_import"](object())
        assert processes.Popen is original
        assert attempts == [{"method": "GET", "path": "/models"}]
        assert len(provider.requests) == 0
        assert "native_import_config_no_provider_HTTP" not in report
        provider.assert_clean()
