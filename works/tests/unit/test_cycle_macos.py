"""Finite cycle policies and OS gates, without Native client execution."""

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from tests.native import cycle_controller as controller
from tests.native import test_cross_harness_cycle as capsule


@pytest.mark.parametrize(
    "os_name, architecture",
    [("darwin", "unsupported"), ("linux", "x86_64"), ("win32", "x86_64"), ("freebsd", "x86_64")],
)
def test_capsule_refuses_unsupported_before_manifest_lookup(
    monkeypatch, tmp_path, os_name, architecture
):
    monkeypatch.setattr(capsule.sys, "platform", os_name)
    monkeypatch.setattr(capsule.platform, "machine", lambda: architecture)
    request = SimpleNamespace(
        config=SimpleNamespace(getoption=lambda *a: pytest.fail("manifest lookup"))
    )
    with pytest.raises(AssertionError, match="before any native lookup"):
        capsule.exercise(request, tmp_path)


@pytest.mark.parametrize(
    "os_name,architecture", [("darwin", "arm64"), ("darwin", "x86_64"), ("linux", "aarch64")]
)
def test_capsule_verifies_installation_then_uses_confined_child_and_canonical_paths(
    monkeypatch, tmp_path, os_name, architecture
):
    mac = os_name == "darwin"
    monkeypatch.setattr(capsule.sys, "platform", os_name)
    monkeypatch.setattr(capsule.platform, "machine", lambda: architecture)
    original_exists = Path.exists
    monkeypatch.setattr(
        Path, "exists", lambda path: True if str(path) == "/.dockerenv" else original_exists(path)
    )
    from tests.support.provisioning import NODE_ARCHIVES, NODE_BINARIES, sha256

    clients = {}
    for index, name in enumerate(capsule.CLIENT_NAMES):
        path = tmp_path / f"never-execute-{name}"
        path.write_text("data only " + name)
        provenance = tmp_path / f"integrity-{name}"
        provenance.write_text("verified artifact " + name)
        key = "archive" if name == "antigravity" else "lock"
        clients[name] = {
            "version": f"9.{index}.0",
            "executable": str(path),
            "sha256": sha256(path),
            key + "_file": str(provenance),
            key + "_sha256": sha256(provenance),
        }
    node = tmp_path / "node"
    binary = node / "bin/node"
    binary.parent.mkdir(parents=True)
    binary.write_text("synthetic Node data; never executed")
    node_sha = sha256(binary)
    monkeypatch.setitem(NODE_BINARIES, (os_name, architecture), node_sha)
    manifest = tmp_path / "manifest.json"
    manifest.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "clients": clients,
                "node": {
                    "directory": str(node),
                    "version": "22.19.0",
                    "sha256": node_sha,
                    "archive_sha256": NODE_ARCHIVES[(os_name, architecture)][1],
                },
            }
        )
    )
    alias = tmp_path / "case-alias"
    target = tmp_path / "case"
    target.mkdir()
    alias.symlink_to(target, target_is_directory=True)
    monkeypatch.setattr(capsule, "current_runtime", lambda: {"unchanged": "bytes"})
    monkeypatch.setattr(capsule, "enable_loopback", lambda: None)
    monkeypatch.setattr(
        capsule,
        "verify_isolation",
        lambda: {"loopback": "connected", "child_denials": {"ipv4": 1, "ipv6": 1, "dns": 1}},
    )
    calls = []

    class BeforeNative(Exception):
        pass

    def audited(argv, **kwargs):
        calls.append((argv, kwargs))
        assert "strace" not in kwargs and "trace" not in kwargs
        assert "timeout" not in kwargs
        assert argv[-1] == str(manifest.resolve() if mac else manifest)
        if mac:
            assert kwargs["cwd"] == kwargs["cwd"].resolve()
            assert kwargs["environment"]["HOME"] == str(kwargs["cwd"])
            assert kwargs["environment"]["TMPDIR"] == str(kwargs["cwd"])
            assert Path(argv[-2]).is_relative_to(kwargs["cwd"])
        raise BeforeNative

    monkeypatch.setattr(capsule, "run_audited_client", audited)
    request = SimpleNamespace(config=SimpleNamespace(getoption=lambda _key: manifest))
    with pytest.raises(BeforeNative):
        capsule.exercise(request, alias)
    assert len(calls) == 1
    report = json.loads((target / "cycle-evidence/report.json").read_text())
    assert report["versions"] == {name: record["version"] for name, record in clients.items()}
    assert report["runtime_unchanged"]
    assert ("network_observation" in report) is mac
    assert report["result"] == "incomplete"


def case(monkeypatch, *, active=True):
    value = object.__new__(controller.Cycle)
    value.deadline, value.report = 100, {}
    value.env, value.cwd = {}, Path("/ordinary")
    clock = [10.0]
    monkeypatch.setattr(controller.time, "monotonic", lambda: clock[0])
    return value, clock


@pytest.mark.parametrize("active,now,expected", [(True, 10, 20), (True, 95, 5), (False, 10, 15)])
def test_cli_uses_positive_wrapper_and_global_residual_without_changing_command(
    monkeypatch, active, now, expected
):
    value, clock = case(monkeypatch, active=active)
    clock[0] = now
    calls = []

    def run(argv, **kwargs):
        calls.append((argv, kwargs))
        return SimpleNamespace(returncode=0, stderr=b"")

    monkeypatch.setattr(controller.subprocess, "run", run)
    value.cli("sync", "--target", "/ordinary", "--json")
    argv, kwargs = calls[0]
    assert argv[-4:] == ["sync", "--target", "/ordinary", "--json"]
    assert "--timeout" not in argv and "timeout" not in kwargs
    assert value.deadline == 100


@pytest.mark.parametrize("name", ["claude", "antigravity"])
def test_empty_composer_and_echo_have_separate_windows_and_no_added_input(monkeypatch, name):
    value, clock = case(monkeypatch)
    writes, deadlines = [], []
    value.view = SimpleNamespace(write=writes.append)

    def wait(_name, _actions, _seen, _predicate):
        deadlines.append("state")
        clock[0] += 4

    value.wait = wait
    value.enter(name, [], {}, "ordinary literal")
    assert deadlines == ["state", "state"]
    assert writes == [b"\x1b[200~ordinary literal\x1b[201~", b"\r"]
    assert value.deadline == 100


@pytest.mark.parametrize(
    "status,forced,succeeds", [(0, False, True), (1, False, False), (0, True, False)]
)
def test_normal_close_gets_new_exit_window_but_keeps_exit_and_force_oracles(
    monkeypatch, status, forced, succeeds
):
    value, clock = case(monkeypatch)
    value.view = SimpleNamespace(
        pid=123, birth=4.0, status=None, pump=lambda: None, close=lambda: forced
    )
    view = value.view
    seen = []

    def enter(*args, **kwargs):
        clock[0] = 70  # Prior operation's old shared deadline11 has elapsed.

    def pump():
        seen.append(clock[0])
        clock[0] += 1
        view.status = status

    view.pump = pump
    value.enter = enter
    if succeeds:
        value.close_normally("codex", [], {})
        assert value.view is None
    else:
        with pytest.raises(AssertionError):
            value.close_normally("codex", [], {})
    assert seen == [70] and value.deadline == 100
