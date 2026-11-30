"""Finite alternate comes only from Native-advertised same-base model IDs; Native0."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from configured_initialize import alternate_model  # noqa: E402

from git_harness.harnesses.antigravity.wire import (  # noqa: E402
    bytes_field,
    integer_field,
    text_field,
)

A = "gemini-3.8-flash-low"
B = "gemini-3.8-flash-high"


def entry(name, number, disabled=False):
    return bytes_field(
        1,
        text_field(21, name)
        + bytes_field(2, integer_field(1, number))
        + integer_field(4, int(disabled)),
    )


def test_alternate_is_actual_advertised_distinct_same_mock_base_not_a_default():
    raw = entry(A, 111) + entry("unrelated-provider-model", 222) + entry(B, 777)
    assert alternate_model(raw, A) == {"id": B, "plan_model": 777}


@pytest.mark.parametrize(
    "raw",
    [
        entry(A, 111),
        entry(A, 111) + entry("unrelated-provider-model", 222),
        entry(A, 111) + entry(B, 777, True),
        entry(B, 777),
    ],
)
def test_missing_disabled_or_cross_provider_alternate_fails_without_a_launch(raw):
    with pytest.raises(ValueError):
        alternate_model(raw, A)
