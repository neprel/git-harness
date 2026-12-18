"""Ordinary OS creation time and native PID publication freshness, no token parser."""

from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from git_harness.harnesses.claude import metadata


def process(birth=100.000123456):
    return birth, "darwin", (1, 2, 3, 4, 5), "/cwd"


STAMP = (1, 2, 3, 100002000000, 100002000000)


@pytest.mark.parametrize("publication", [100001, 100002])
def test_published_time_after_os_birth_and_not_after_file_is_current(publication):
    assert metadata._matches_start({"startedAt": publication}, process(), STAMP)


@pytest.mark.parametrize(
    "value",
    [
        None,
        True,
        False,
        "100001",
        100001.0,
        -1,
        0,
        [],
        {},
        float("nan"),
        float("inf"),
        100000,
        100003,
        10**100,
    ],
)
def test_present_malformed_stale_or_unpublished_time_cannot_claim_new_process(value):
    assert not metadata._matches_start({"startedAt": value}, process(), STAMP)


@pytest.mark.parametrize("token", [None, 1, True, "bad", "old native spelling"])
def test_optional_native_birth_token_is_not_a_second_identity_protocol(token):
    assert metadata._matches_start({"procStart": token, "startedAt": 100001}, process(), STAMP)


def test_absent_optional_native_time_uses_existing_publication_stamp():
    assert metadata._matches_start({}, process(), STAMP)
    assert not metadata._matches_start({}, process(101), STAMP)
    assert not metadata._matches_start({}, process(), None)


def test_touched_old_pid_publication_does_not_override_current_os_birth():
    assert not metadata._matches_start(
        {"startedAt": 150000}, process(200.654321), (1, 2, 3, 202000000000, 202000000000)
    )


@pytest.mark.parametrize("milliseconds", [100001, 100002, 1796295600001, 1796295600002])
def test_equal_observed_millisecond_boundary_is_unknown(milliseconds):
    stamp = (1, 2, 3, (milliseconds + 2) * 1000000, (milliseconds + 2) * 1000000)
    assert not metadata._matches_start(
        {"startedAt": milliseconds}, process(milliseconds / 1000), stamp
    )


def test_freshness_predicate_uses_only_captured_os_and_file_observations(monkeypatch):
    denied = Mock(side_effect=AssertionError("predicate queried new state"))
    monkeypatch.setattr(metadata, "psutil", SimpleNamespace(Process=denied))
    monkeypatch.setattr(metadata, "os", SimpleNamespace(stat=denied))
    monkeypatch.setattr(metadata, "time", SimpleNamespace(time=denied))
    assert metadata._matches_start({"startedAt": 100001}, process(), STAMP)
    denied.assert_not_called()
