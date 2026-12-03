"""Finite cycle policies and OS gates, without Native client execution."""

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from tests.native import cycle_controller as controller
from tests.native import test_cross_harness_cycle as capsule
from tests.support.acceptance import cycle_timing


@pytest.mark.parametrize(
    "os_name, architecture",
    [("darwin", "arm64"), ("linux", "x86_64"), ("win32", "x86_64"), ("freebsd", "x86_64")],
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


@pytest.mark.parametrize("mac", [True, False])
def test_capsule_verifies_os_pins_then_uses_same_confined_child_and_canonical_paths(
    monkeypatch, tmp_path, mac
):
    monkeypatch.setattr(capsule.sys, "platform", "darwin" if mac else "linux")
    monkeypatch.setattr(capsule.platform, "machine", lambda: "x86_64" if mac else "aarch64")
    original_exists = Path.exists
    monkeypatch.setattr(
        Path, "exists", lambda path: True if str(path) == "/.dockerenv" else original_exists(path)
    )
    node_sha = (
        "8dfcb31593f4a20818bdf4484e025fe3a55602cf68a3028fad9bffc07acf5133"
        if mac
        else "79e8b4bcffeb26e6062a162c80125ea725ad1500f72c97f134a453ec557be32f"
    )
    codex_sha = (
        "f8096ee535ca7af9c57e315e5680f58457ff49dcc5fc619e5ba5eca24293ffe2"
        if mac
        else "b32ece31af06440da980b733fb8fefdd1f193439595fda84096f1caaceec543f"
    )
    claude_sha = (
        "a6066492288585a1ef5e482cb28ad22714ab12cd48e367c0cee988b00cff724c"
        if mac
        else "cfb9dc1332fb6f92a683f835823e91b3179a803398ca7852cd2381a3cb1dea3b"
    )
    root = Path(capsule.__file__).resolve().parents[2]
    pin_file = root / "tests/native/antigravity" / ("pin-macos-x64.json" if mac else "pin.json")
    pin = json.loads(pin_file.read_text())
    clients, hashes = {}, {}
    for name, version in capsule.VERSIONS.items():
        path = tmp_path / f"never-execute-{name}"
        path.write_text("data only")
        sha = codex_sha if name == "codex" else claude_sha if name == "claude" else "controlled"
        record = {"version": version, "executable": str(path), "sha256": sha}
        if name == "antigravity":
            record.update(pin)
            record["pin_sha256"] = "controlled-pin"
            hashes[pin_file] = "controlled-pin"
        else:
            record["lock_sha256"] = "controlled-lock"
            hashes[root / f"tests/native/locks/{name}.json"] = "controlled-lock"
        hashes[path] = record["sha256"]
        clients[name] = record
    node = tmp_path / "node"
    hashes[node / "bin/node"] = node_sha
    manifest = tmp_path / "manifest.json"
    manifest.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "clients": clients,
                "node": {"directory": str(node), "version": "22.19.0", "sha256": node_sha},
            }
        )
    )
    alias = tmp_path / "case-alias"
    target = tmp_path / "case"
    target.mkdir()
    alias.symlink_to(target, target_is_directory=True)
    monkeypatch.setattr(capsule, "digest", lambda path: hashes[path])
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
        assert kwargs["strace"] == (None if mac else "/usr/bin/strace")
        assert kwargs["timeout"] == 1427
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
    assert report["runtime_unchanged"]
    assert ("network_observation" in report) is mac
    assert report["result"] == "incomplete" and report["audit_bytes"] == 0


def case(monkeypatch, *, active=True):
    value = object.__new__(controller.Cycle)
    value.deadline, value.report = 100, {}
    value.env, value.cwd = {}, Path("/ordinary")
    if active:
        value.timing = cycle_timing()
    clock = [10.0]
    monkeypatch.setattr(controller.time, "monotonic", lambda: clock[0])
    return value, clock


def test_operation_windows_are_fresh_but_never_extend_global(monkeypatch):
    value, clock = case(monkeypatch)
    assert value.operation_deadline(45, 11) == 55
    assert value.deadline == 100
    clock[0] = 90
    assert value.operation_deadline(45, 11) == 100
    assert value.positive_timeout() == 10
    clock[0] = 100
    with pytest.raises(TimeoutError):
        value.operation_deadline(20, 11)
    with pytest.raises(TimeoutError):
        value.positive_timeout()
    assert value.deadline == 100


def test_diagnostic_windows_keep_original_until_and_three_second_positive(monkeypatch):
    value, clock = case(monkeypatch, active=False)
    assert value.operation_deadline(20, 31) == 31
    assert value.positive_timeout() == 3
    clock[0] = 99
    assert value.operation_deadline(20, 31) == 31
    assert value.positive_timeout() == 3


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
    assert "--timeout" not in argv and kwargs["timeout"] == expected
    assert value.deadline == 100


@pytest.mark.parametrize("name", ["claude", "antigravity"])
def test_empty_composer_and_echo_have_separate_windows_and_no_added_input(monkeypatch, name):
    value, clock = case(monkeypatch)
    writes, deadlines = [], []
    value.view = SimpleNamespace(write=writes.append)

    def wait(_name, _actions, _seen, _predicate, until):
        deadlines.append(until)
        clock[0] += 4

    value.wait = wait
    value.enter(name, [], {}, "ordinary literal", 11)
    assert deadlines == [30, 19]  # empty20 at10, echo5 at14.
    assert writes == [b"\x1b[200~ordinary literal\x1b[201~", b"\r"]
    assert value.deadline == 100


def test_wait_polling_never_resets_operation_or_global_deadline(monkeypatch):
    value, clock = case(monkeypatch)
    value.server = SimpleNamespace(rejections=[])
    value.view = SimpleNamespace(status=None)
    observed = []

    def frame(*args):
        observed.append(clock[0])
        clock[0] += 4
        return ""

    value.frame = frame
    with pytest.raises(TimeoutError):
        value.wait("codex", [], {}, lambda _: None, 17)
    assert observed == [10, 14] and clock[0] == 18
    assert value.deadline == 100


@pytest.mark.parametrize(
    "status,forced,succeeds", [(0, False, True), (1, False, False), (0, True, False)]
)
def test_normal_close_gets_new_exit_window_but_keeps_exit_and_force_oracles(
    monkeypatch, status, forced, succeeds
):
    value, clock = case(monkeypatch)
    value.view = SimpleNamespace(status=None, pump=lambda: None, close=lambda: forced)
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
        value.close_normally("codex", [], {}, 11)
        assert value.view is None
    else:
        with pytest.raises(AssertionError):
            value.close_normally("codex", [], {}, 11)
    assert seen == [70] and value.deadline == 100


def test_cycle_policy_covers_source_selected_serial_composition():
    from tests.support.acceptance import (
        antigravity_timing,
        claude_timing,
        codex_timing,
        pi_timing,
    )

    value = cycle_timing()
    assert value == {
        "default": 15,
        "command": 20,
        "startup": 45,
        "wait": 20,
        "close": 35,
        "controller": 1362,
        "capsule": 1427,
        "runner": 1542,
    }
    serial = codex_timing()["capsule"]
    serial += sum(claude_timing(name)["capsule"] for name in ["ordinary", "imported", "channels"])
    serial += 4 * 100 + pi_timing()["capsule"]
    serial += antigravity_timing(checkpoint_only=True)["capsule"]
    serial += antigravity_timing(delivery_only=True)["capsule"]
    serial += value["capsule"]
    assert serial == 5560 and serial + 847 <= 110 * 60
