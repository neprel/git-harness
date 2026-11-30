"""Support metadata advertises only the verified platform and interfaces."""

import importlib.util

import pytest

from git_harness.harnesses.base import Capability
from git_harness.harnesses.claude import adapter, supervisor

pytestmark = pytest.mark.unit


@pytest.mark.parametrize("verified", [True, False])
def test_exact_platform_support_includes_uncertain_send_without_native_admission(
    monkeypatch, verified
):
    monkeypatch.setattr(supervisor, "supported_platform", lambda: verified)
    spec = importlib.util.spec_from_file_location(
        "git_harness.harnesses.claude.support_fixture", adapter.__file__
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
                Capability.SEND,
                Capability.READ_HISTORY,
                Capability.WRITE_HISTORY,
                Capability.CONFIGURE,
            }
        )
        if verified
        else frozenset()
    )
    assert capabilities.tested_versions == (("2.1.295",) if verified else ())
    assert (Capability.SEND in capabilities.supported) is verified
    assert not capabilities.activation_ownership
