"""Portable checks of the native gate's platform boundary; never execute a client."""

from types import SimpleNamespace

import pytest

from tests.native.claude import capsule, import_capsule

pytestmark = pytest.mark.unit


@pytest.mark.parametrize("gate", [capsule, import_capsule])
def test_wrong_architecture_refuses_before_manifest_or_native_lookup(monkeypatch, tmp_path, gate):
    monkeypatch.setattr(gate.platform, "machine", lambda: "unverified-architecture")
    with pytest.raises(AssertionError, match="before client lookup"):
        gate.exercise(SimpleNamespace(), monkeypatch, tmp_path / "evidence", tmp_path / "native")
    assert not (tmp_path / "evidence").exists()
    assert not (tmp_path / "native").exists()
