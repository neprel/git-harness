"""Existing owned traceback distinguishes server argument and actual inner capture."""

import json

import pytest

from tests.native.claude import failure_projection as projection


@pytest.mark.parametrize(
    "frames",
    [True, {}, [[1, True]], [[13, 1]], [[1, 0]], [[1, 1, 1]], [[1, 1]] * 65, [["PRIVATE", 1]]],
)
def test_untrusted_or_unbounded_chain_never_retained(frames):
    tag = {key: None for key in projection._CHANNEL_SCHEMA}
    tag["frames"] = frames
    assert projection._channel_tag(projection._CHANNEL_PREFIX + json.dumps(tag)) is None
