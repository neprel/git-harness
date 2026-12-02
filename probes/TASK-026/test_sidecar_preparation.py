"""Documented activation, redacted context and actual zero-input controller path."""

import hashlib
import importlib
import json
import subprocess
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace

import pytest


@pytest.fixture
def modules(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).parents[2] / "works"))
    monkeypatch.syspath_prepend(str(Path(__file__).parent))
    monkeypatch.setattr(
        subprocess, "Popen", lambda *a, **kw: pytest.fail("no Native or API process")
    )
    return importlib.import_module("sidecar_marker"), importlib.import_module("sidecar_probe")


def native(monkeypatch, marker, tmp_path, *, stale=False, foreign=False):
    root = tmp_path / "root"
    client = tmp_path / "pinned-client-data"
    client.write_bytes(b"not executable native fixture")
    monkeypatch.setattr(marker, "ROOT", root)
    monkeypatch.setattr(marker, "CLIENT", client)
    monkeypatch.setattr(marker, "PIN", hashlib.sha256(client.read_bytes()).hexdigest())
    monkeypatch.setattr(marker.shutil, "which", lambda *a, **kw: "/private/agentapi")
    owner = SimpleNamespace(
        pid=100,
        create_time=lambda: 9 if stale else 5,
        cwd=lambda: str(root / "work"),
        exe=lambda: str(client),
        net_connections=lambda **kw: [
            SimpleNamespace(
                status=marker.psutil.CONN_LISTEN, laddr=SimpleNamespace(port=1234, ip="127.0.0.1")
            )
        ],
    )
    parent = SimpleNamespace(pid=999, parent=lambda: None) if foreign else owner
    monkeypatch.setattr(marker.psutil, "Process", lambda pid: owner if pid == 100 else parent)
    return {"pid": 100, "birth": 5}


def test_actual_native_context_presence_and_ownership_never_export_secret(
    modules, monkeypatch, tmp_path
):
    marker, _ = modules
    owner = native(monkeypatch, marker, tmp_path)
    env = {
        "ANTIGRAVITY_LS_ADDRESS": "127.0.0.1:1234",
        "ANTIGRAVITY_CSRF_TOKEN": "PRIVATE_CSRF_VALUE",
    }
    report = marker.collect(env, owner)
    assert report["origin_verified"] and report["owner_context_verified"]
    assert report["agentapi_on_path"] and report["api_invocations"] == 0
    assert "PRIVATE_CSRF_VALUE" not in json.dumps(report) and "1234" not in json.dumps(report)


def test_startup_without_context_is_observed_without_inventing_endpoint(
    modules, monkeypatch, tmp_path
):
    marker, _ = modules
    report = marker.collect({}, native(monkeypatch, marker, tmp_path))
    assert report["origin_verified"] and not report["owner_context_verified"]
    assert not any(report["native_env_present"].values()) and report["api_invocations"] == 0


@pytest.mark.parametrize("stale,foreign", [(True, False), (False, True)])
def test_changed_birth_or_foreign_parent_does_not_attest_origin(
    modules, monkeypatch, tmp_path, stale, foreign
):
    marker, _ = modules
    owner = native(monkeypatch, marker, tmp_path, stale=stale, foreign=foreign)
    assert not marker.collect({}, owner)["origin_verified"]


@pytest.mark.parametrize(
    "address", ["192.0.2.1:1234", "user@127.0.0.1:1234", "127.0.0.1:1234/path"]
)
def test_injected_unqualified_address_is_not_followed(modules, monkeypatch, tmp_path, address):
    marker, _ = modules
    owner = native(monkeypatch, marker, tmp_path)
    report = marker.collect(
        {"ANTIGRAVITY_LS_ADDRESS": address, "ANTIGRAVITY_CSRF_TOKEN": "private"}, owner
    )
    assert report["origin_verified"] and not report["owner_context_verified"]
    assert report["api_invocations"] == 0


def test_real_controller_writes_both_native_config_files_before_one_zero_input_spawn(
    modules, monkeypatch, tmp_path
):
    _, probe = modules
    monkeypatch.setattr(probe, "ROOT", tmp_path / "root")
    output = tmp_path / "evidence"
    output.mkdir()
    monkeypatch.setattr(probe, "OUTPUT", output)
    monkeypatch.setattr(probe, "guard", lambda: None)
    monkeypatch.setattr(probe.resource, "setrlimit", lambda *a: None)
    spawns = []

    class View:
        status, pid, birth = 0, 100, 5

        def __init__(self, argv, environment, cwd):
            spawns.append(argv)
            base = probe.ROOT / "home/.gemini/config"
            config = json.loads((base / "config.json").read_text())
            assert config == {"sidecars": {"task026-startup-observe": {"enabled": True}}}
            manifest = json.loads(
                (base / "sidecars/task026-startup-observe/sidecar.json").read_text()
            )
            assert (
                manifest["restart_policy"] == "never"
                and manifest["command"] == probe.sys.executable
            )
            assert manifest["args"][-1].endswith("/sidecar_marker.py")
            assert not (probe.ROOT / "work/.agents/hooks.json").exists()
            assert "--prompt-interactive" not in argv

        def close(self):
            return False

    monkeypatch.setitem(
        probe.sys.modules, "tests.native.claude.channel_controller", SimpleNamespace(View=View)
    )

    @contextmanager
    def fixture():
        yield SimpleNamespace(
            server_port=1234, main=0, discovery=0, requests=[], rejected=[], negative=[]
        )

    ready = importlib.import_module("ready_fixture")
    monkeypatch.setattr(ready, "fixture", fixture)
    assert probe.controller() == 0  # normal fake exit; capsule separately requires a marker
    assert len(spawns) == 1
    report = json.loads((output / "terms.json").read_text())
    assert report["submission"] == {} and report["actions"] == []
    assert report["provider"]["main"] == 0


@pytest.mark.parametrize(
    "started,main,rejected,expected",
    [
        (True, 0, False, 0),
        (False, 0, False, 1),
        (True, 1, False, 1),
        (True, 0, True, 1),
    ],
)
def test_actual_capsule_qualifies_only_zero_model_startup_observation(
    modules, monkeypatch, tmp_path, started, main, rejected, expected
):
    from tests.support import native_isolation

    _, probe = modules
    output = tmp_path / "evidence"
    script = tmp_path / "sidecar_probe.py"
    (tmp_path / "sidecar-manifest.json").write_text(json.dumps({"inputs": {}}))
    monkeypatch.setattr(probe, "__file__", str(script))
    monkeypatch.setattr(probe, "OUTPUT", output)
    monkeypatch.setattr(probe, "guard", lambda: None)
    monkeypatch.setattr(probe.resource, "setrlimit", lambda *a: None)
    monkeypatch.setattr(native_isolation, "enable_loopback", lambda: None)

    def fake_tracer(argv, **kw):
        kw["trace"].write_bytes(b"1 connect(AF_UNIX) = 0\n")
        (output / "terms.json").write_text(
            json.dumps(
                {
                    "provider": {
                        "main": main,
                        "requests": [],
                        "rejected": ["controlled"] if rejected else [],
                    }
                }
            )
        )
        if started:
            (output / "sidecar-start.json").write_text(
                json.dumps(
                    {"origin_verified": True, "owner_context_verified": False, "api_invocations": 0}
                )
            )
        return SimpleNamespace(returncode=1)

    monkeypatch.setattr(native_isolation, "run_audited_client", fake_tracer)
    assert probe.capsule() == expected
    report = json.loads((output / "capsule.json").read_text())
    assert report["observation"] == "native_sidecar_startup_only" and report["acceptance"] is False
    assert report["api_invocations"] == 0
