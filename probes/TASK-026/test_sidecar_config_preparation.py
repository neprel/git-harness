"""Minimum normal-HOME/config-open/launcher-log witness, no Native execution."""

import importlib
import json
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest


@pytest.fixture
def probe(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).parents[2] / "works"))
    monkeypatch.syspath_prepend(str(Path(__file__).parent))
    monkeypatch.setattr(subprocess, "Popen", lambda *a, **kw: pytest.fail("no Native process"))
    return importlib.import_module("sidecar_config_probe")


def test_fixed_strace_extension_preserves_network_payload_suppression(probe):
    from file_witness_strace import NETWORK, arguments

    original = [
        "-f",
        "-qq",
        "-v",
        "-e",
        NETWORK,
        "-s",
        "0",
        "-o",
        "/tmp/trace",
        "--",
        "python",
        "-c",
        "pass",
    ]
    changed = arguments(original)
    assert changed == ["-y", *[x + ",openat,openat2" if x == NETWORK else x for x in original]]
    assert original[4] == NETWORK and changed[6:8] == ["-s", "0"]
    with pytest.raises(ValueError):
        arguments(["-e", "trace=openat", "--", "python"])
    with pytest.raises(ValueError):
        arguments([*original, "-P", "/tmp/only-one-file"])


def test_exact_command_config_readback_and_normal_home_before_one_spawn(
    probe, monkeypatch, tmp_path
):
    from contextlib import contextmanager

    monkeypatch.setattr(probe, "ROOT", tmp_path / "root")
    output = tmp_path / "evidence"
    output.mkdir()
    monkeypatch.setattr(probe, "OUTPUT", output)
    monkeypatch.setattr(probe, "guard", lambda: None)
    monkeypatch.setattr(probe.resource, "setrlimit", lambda *a: None)
    calls = []

    class View:
        status, pid, birth = 0, 100, 5

        def __init__(self, argv, environment, cwd):
            calls.append(argv)
            assert environment["HOME"] == str(probe.ROOT / "home")
            assert not any(key.startswith("XDG_") for key in environment)
            config = probe.ROOT / "home/.gemini/config/config.json"
            assert json.loads(config.read_text())["sidecars"]["task026-startup-observe"]["enabled"]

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

    monkeypatch.setattr(importlib.import_module("ready_fixture"), "fixture", fixture)
    assert probe.controller() == 0 and len(calls) == 1
    result = json.loads((output / "terms.json").read_text())
    config = result["configuration"]
    assert config["xdg_overrides"] == {} and config["enabled_readback"] is True
    assert config["command_exists"] and config["command_executable"] and config["marker_exists"]
    assert len(config["command_sha256"]) == len(config["marker_sha256"]) == 64
    assert config["configured_home"] == str(tmp_path / "root/home")


def test_runtime_and_launcher_logs_are_bounded_and_redact_secrets(probe, monkeypatch, tmp_path):
    monkeypatch.setattr(probe, "ROOT", tmp_path)
    logs = tmp_path / "home/.gemini/antigravity/sidecar_data/task026-startup-observe/logs"
    logs.mkdir(parents=True)
    (logs / "stderr").write_text(
        "Traceback: controlled launcher failure\nCSRF_TOKEN=PRIVATE_VALUE\n" + "x" * 70000
    )
    (logs / "escape").symlink_to("/etc/hosts")
    result = probe.runtime_logs()
    assert len(result) == 1 and result[0]["truncated"]
    assert result[0]["bytes_captured"] == 65536
    encoded = json.dumps(result)
    assert "controlled launcher failure" in encoded and "PRIVATE_VALUE" not in encoded
    assert "[sensitive line omitted]" in encoded


def test_file_open_witness_preserves_actor_failure_and_controller_readback(probe, monkeypatch):
    monkeypatch.setattr(probe, "ROOT", Path("/private/g"))
    raw = "\n".join(
        [
            ('45 openat(AT_FDCWD, "/private/g/home/.gemini/config/config.json", O_RDONLY) = 3'),
            (
                '49 openat(AT_FDCWD, "/private/g/home/.gemini/config/sidecars/id/sidecar.json", '
                "O_RDONLY) = -1 ENOENT"
            ),
            "49 connect(3, {sa_family=AF_INET}, 16) = 0",
            '49 openat(AT_FDCWD, "/unrelated/file", O_RDONLY) = 3',
        ]
    )
    result = probe.open_evidence(raw, 45)
    assert len(result) == 2
    assert result[0]["controller_actor"] and not result[1]["controller_actor"]
    assert "ENOENT" in result[1]["record"]  # an open attempt is not declared successful parsing


def test_actual_capsule_retains_metadata_without_changing_startup_scope(
    probe, monkeypatch, tmp_path
):
    from tests.support import native_isolation

    output = tmp_path / "evidence"
    script = tmp_path / "sidecar_config_probe.py"
    (tmp_path / "sidecar-config-manifest.json").write_text(json.dumps({"inputs": {}}))
    (tmp_path / "file_witness_strace.py").write_text("unused fake tracer")
    monkeypatch.setattr(probe, "__file__", str(script))
    monkeypatch.setattr(probe, "OUTPUT", output)
    monkeypatch.setattr(probe, "guard", lambda: None)
    monkeypatch.setattr(probe.resource, "setrlimit", lambda *a: None)
    monkeypatch.setattr(native_isolation, "enable_loopback", lambda: None)

    def fake(argv, **kw):
        assert kw["strace"].endswith("/file_witness_strace.py")
        kw["trace"].write_bytes(b"1 connect(AF_UNIX) = 0\n")
        (output / "terms.json").write_text(
            json.dumps(
                {"controller_pid": 45, "provider": {"main": 0, "requests": [], "rejected": []}}
            )
        )
        (output / "sidecar-start.json").write_text(json.dumps({"origin_verified": True}))
        return SimpleNamespace(returncode=1)

    monkeypatch.setattr(native_isolation, "run_audited_client", fake)
    assert probe.capsule() == 0
    report = json.loads((output / "capsule.json").read_text())
    assert report["acceptance"] is False and report["api_invocations"] == 0
    assert report["config_file_opens"] == []


def test_nonexecutable_marker_command_is_rejected_before_native_spawn(probe, monkeypatch, tmp_path):
    monkeypatch.setattr(probe, "ROOT", tmp_path / "root")
    executable = tmp_path / "not-executable"
    executable.write_text("data only")
    executable.chmod(0o600)
    monkeypatch.setattr(probe.sys, "executable", str(executable))
    with pytest.raises(AssertionError):
        probe.sidecar_configuration()
