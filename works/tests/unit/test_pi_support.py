"""Support metadata advertises only the verified platform and interfaces."""

import importlib.util
from types import SimpleNamespace

import pytest

from git_harness.harnesses.base import Capability
from git_harness.harnesses.pi import adapter, native

pytestmark = pytest.mark.unit


@pytest.mark.parametrize("verified", [True, False])
def test_exact_platform_support_includes_uncertain_native_submission(monkeypatch, verified):
    monkeypatch.setattr(native, "supported_platform", lambda: verified)
    spec = importlib.util.spec_from_file_location(
        "git_harness.harnesses.pi.support_fixture", adapter.__file__
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    capabilities = module.Adapter.capabilities
    assert capabilities.supported == (
        frozenset(
            {
                Capability.DISCOVER,
                Capability.PROBE,
                Capability.LAUNCH,
                Capability.READ_HISTORY,
                Capability.WRITE_HISTORY,
                Capability.CONFIGURE,
                Capability.SEND,
            }
        )
        if verified
        else frozenset()
    )
    assert capabilities.tested_versions == (("0.80.6",) if verified else ())
    assert (Capability.SEND in capabilities.supported) is verified
    assert not capabilities.activation_ownership


def test_native_acceptance_refuses_unverified_platform_before_any_client_lookup(
    monkeypatch, tmp_path
):
    from tests.native.pi import capsule

    monkeypatch.setattr(capsule, "sys", SimpleNamespace(platform="linux"))
    monkeypatch.setattr(capsule.platform, "machine", lambda: "x86_64")
    monkeypatch.setattr(
        capsule, "verify_isolation", lambda: pytest.fail("no native isolation/client lookup")
    )
    out = tmp_path / "not-created"
    with pytest.raises(AssertionError, match="before client lookup"):
        capsule.exercise(object(), monkeypatch, out, tmp_path / "native")
    assert not out.exists()
