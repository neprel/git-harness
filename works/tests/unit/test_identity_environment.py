"""Adapter-declared identities are removed without native names in common policy."""

from dataclasses import replace

import pytest

from git_harness.harnesses.base import Capabilities, clean_environment

pytestmark = pytest.mark.unit


def test_declared_union_is_removed_without_mutating_configuration_or_input(fake_harness):
    other = type(
        "Other", (), {"capabilities": Capabilities(identity_environment=("OTHER_RUNTIME",))}
    )()
    fake_harness.capabilities = replace(
        fake_harness.capabilities, identity_environment=("FAKE_SESSION",)
    )
    environment = {
        "HOME": "/isolated",
        "PATH": "/literal",
        "FAKE_SESSION": "old-A",
        "OTHER_RUNTIME": "old-B",
        "PROVIDER_API_KEY": "dummy-test-only",
        "OTHER_CONFIG": "retained",
    }
    cleaned = clean_environment({"fake": fake_harness, "other": other}, environment)
    assert cleaned == {
        key: value
        for key, value in environment.items()
        if key not in {"FAKE_SESSION", "OTHER_RUNTIME"}
    }
    assert environment["FAKE_SESSION"] == "old-A" and environment["OTHER_RUNTIME"] == "old-B"


@pytest.mark.parametrize("keys", [["NOT_A_TUPLE"], ("",), ("BAD=KEY",), ("BAD\x00KEY",), (1,)])
def test_invalid_identity_declarations_are_explicit_not_guessed(fake_harness, keys):
    fake_harness.capabilities = replace(fake_harness.capabilities, identity_environment=keys)
    with pytest.raises(ValueError):
        clean_environment({"fake": fake_harness}, {})


@pytest.mark.parametrize(
    "environment", [{"BAD=KEY": "value"}, {"KEY": None}, {"KEY": "bad\x00value"}]
)
def test_invalid_environment_is_rejected_before_launch(fake_harness, environment):
    with pytest.raises(ValueError):
        clean_environment({"fake": fake_harness}, environment)
