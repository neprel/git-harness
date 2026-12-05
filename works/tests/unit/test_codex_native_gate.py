"""Portable regressions for the current-runtime Codex native gate; no native client."""

import ast
import json
import subprocess
import sys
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


def test_isolated_controller_imports_test_helper_without_changing_product_origin(tmp_path):
    import git_harness

    controller = capsule.SUPPORT / "controller.py"
    code = """import ast,sys
from pathlib import Path
from types import SimpleNamespace
path=Path(sys.argv[1])
tree=ast.parse(path.read_text())
prefix=[]
for node in tree.body:
 if isinstance(node,ast.Assert):break
 prefix.append(node)
scope={'__file__':str(path)}
exec(compile(ast.Module(body=prefix,type_ignores=[]),str(path),'exec'),scope)
assert Path(scope['git_harness'].__file__).resolve()==Path(sys.argv[2]).resolve()
scope['sys']=SimpleNamespace(platform='unsupported')
try:exec(compile(ast.Module(body=[node],type_ignores=[]),str(path),'exec'),scope)
except AssertionError:pass
else:raise AssertionError('native platform guard did not refuse')
print('isolated helper import and product origin verified')
"""
    result = subprocess.run(
        [sys.executable, "-I", "-c", code, str(controller), git_harness.__file__],
        cwd=tmp_path,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "isolated helper import and product origin verified"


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


def test_mac_intel_confinement_failure_precedes_native_lookup(monkeypatch, tmp_path):
    from tests.support.native_isolation import IsolationUnavailable

    monkeypatch.setattr(capsule, "sys", SimpleNamespace(platform="darwin"))
    monkeypatch.setattr(capsule, "platform", SimpleNamespace(machine=lambda: "x86_64"))
    monkeypatch.setattr(capsule, "enable_loopback", lambda: None)

    def refused():
        raise IsolationUnavailable("synthetic confinement failure")

    monkeypatch.setattr(capsule, "verify_isolation", refused)
    request = SimpleNamespace(
        config=SimpleNamespace(getoption=lambda *args: pytest.fail("native lookup forbidden"))
    )
    with pytest.raises(AssertionError):
        capsule.exercise(request, monkeypatch, tmp_path / "out", tmp_path / "native")
    report = json.loads((tmp_path / "out/report.json").read_text())
    assert report["audited_root_invocations"] == 0
    assert "synthetic confinement failure" in report["error"]


@pytest.mark.parametrize("mode", ["normal", "timeout", "wrong-birth"])
def test_darwin_failure_cleanup_signals_only_known_current_identity(tmp_path, mode):
    source = ast.parse((capsule.SUPPORT / "controller.py").read_text())
    loop = next(
        node
        for node in ast.walk(source)
        if isinstance(node, ast.For)
        and isinstance(node.target, ast.Name)
        and node.target.id == "row"
        and isinstance(node.iter, ast.Name)
        and node.iter.id == "candidates"
    )
    calls = []
    identity = ProcessIdentity(1234, 56.0)

    def wait(timeout):
        calls.append(("wait", timeout))
        if mode == "timeout" and calls.count(("wait", 1)) == 1:
            raise psutil.TimeoutExpired(timeout)

    child = SimpleNamespace(
        create_time=lambda: 57.0 if mode == "wrong-birth" else 56.0,
        terminate=lambda: calls.append("TERM"),
        kill=lambda: calls.append("KILL"),
        wait=wait,
    )

    def process(pid):
        assert pid == identity.pid
        return child

    report = {"forced_cleanup": []}
    scope = {
        "candidates": [asdict(identity)],
        "ProcessIdentity": ProcessIdentity,
        "process_alive": lambda incoming: incoming == identity,
        "sys": SimpleNamespace(platform="darwin"),
        "psutil": SimpleNamespace(Process=process, TimeoutExpired=psutil.TimeoutExpired),
        "report": report,
    }
    exec(compile(ast.Module(body=[loop], type_ignores=[]), "<owned cleanup>", "exec"), scope)
    expected = [] if mode == "wrong-birth" else ["TERM", ("wait", 1)]
    if mode == "timeout":
        expected += ["KILL", ("wait", 1)]
    assert calls == expected
    assert report["forced_cleanup"] == ([] if mode == "wrong-birth" else [asdict(identity)])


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
                    "unix://" + str(Path("/tmp").resolve() / "gh-codex-import-fake/control.sock"),
                ],
                cwd=tmp_path,
            )
            with urllib.request.urlopen(provider.url + "/models", timeout=2) as response:
                assert response.status == 200
                response.read()
            return request

        observe = {
            "checkpoint": capsule.checkpoint,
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
            "Path": Path,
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
