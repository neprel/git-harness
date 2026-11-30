"""Portable checks of the native gate's platform boundary; never execute a client."""

from types import SimpleNamespace

import pytest

from tests.native.claude import capsule, channel_capsule, import_capsule

pytestmark = pytest.mark.unit


@pytest.mark.parametrize("gate", [capsule, channel_capsule, import_capsule])
def test_wrong_architecture_refuses_before_manifest_or_native_lookup(monkeypatch, tmp_path, gate):
    monkeypatch.setattr(gate.platform, "machine", lambda: "unverified-architecture")
    with pytest.raises(AssertionError, match="before client lookup"):
        gate.exercise(SimpleNamespace(), monkeypatch, tmp_path / "evidence", tmp_path / "native")
    assert not (tmp_path / "evidence").exists()
    assert not (tmp_path / "native").exists()


def test_channels_requires_private_canonical_hosts_before_native_lookup(monkeypatch, tmp_path):
    actual_path = channel_capsule.Path
    monkeypatch.setattr(channel_capsule.sys, "platform", "linux")
    monkeypatch.setattr(channel_capsule.platform, "machine", lambda: "aarch64")
    monkeypatch.setattr(
        channel_capsule,
        "Path",
        lambda value: (
            SimpleNamespace(is_file=lambda: True) if value == "/.dockerenv" else actual_path(value)
        ),
    )
    monkeypatch.setattr(channel_capsule.socket, "gethostbyname", lambda host: "198.51.100.1")
    with pytest.raises(AssertionError, match="before client lookup"):
        channel_capsule.exercise(
            SimpleNamespace(), monkeypatch, tmp_path / "evidence", tmp_path / "native"
        )
    assert not (tmp_path / "evidence").exists()
    assert not (tmp_path / "native").exists()


def test_channel_delivery_map_preserves_unverified_queue_and_nested_gates():
    import json
    from pathlib import Path

    from tests.support.acceptance import acceptance_nodes

    product = Path(__file__).parents[2]
    cases = json.loads((product / "tests/native/acceptance.json").read_text())["clients"]["claude"][
        "cases"
    ]
    assert cases["native_delivery"] == "tests/native/test_claude.py::test_channels_existing_tui"
    assert "busy_queue" not in cases and "nested_layout" not in cases
    with pytest.raises(ValueError, match="busy_queue, nested_layout"):
        acceptance_nodes("claude", include_routes=False)
