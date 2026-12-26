"""Finite callback-publication interleavings; no Native process or input."""

import copy
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from git_harness import runtime
from git_harness.errors import GitHarnessError
from git_harness.session import NativeSession, ProcessIdentity, RuntimeOwner
from tests.native.claude import controller
from tests.support.clock import FakeClock


@pytest.mark.parametrize(
    "change",
    [
        "none",
        "third_sid",
        "endpoint",
        "logical",
        "harness",
        "unknown",
        "ended",
        "timeout",
    ],
)
def test_pending_clear_requires_real_same_frontend_publication(tmp_path, monkeypatch, change):
    clock = FakeClock()
    monkeypatch.setattr(runtime, "time", SimpleNamespace(monotonic=clock.monotonic))
    monkeypatch.setattr(controller, "time", SimpleNamespace(sleep=clock.advance))
    old = NativeSession(
        "claude",
        "old",
        tmp_path,
        {"socket": "same-native"},
        owner=RuntimeOwner("logical", ProcessIdentity(123, 1)),
    )
    descriptor = {
        "agent_id": "logical",
        "harness": "claude",
        "claude": {"session_id": "old", "socket": "same-native"},
    }
    checks = []

    def read(target):
        checks.append(True)
        data = copy.deepcopy(descriptor)
        if len(checks) >= 3 and change != "timeout":
            data["claude"]["session_id"] = "changed"
        if change == "third_sid":
            data["claude"]["session_id"] = "foreign"
        elif change == "endpoint":
            data["claude"]["socket"] = "other-view"
        elif change == "logical":
            data["agent_id"] = "foreign"
        elif change == "harness":
            data["harness"] = "pi"
        return data

    monkeypatch.setattr(controller, "read_registration", read)

    def associated(original, sid, *, timeout):
        assert original == old and sid == "changed" and timeout > 0
        if change in {"unknown", "ended"}:
            raise AssertionError("actual same frontend is unconfirmed")
        return True

    case = controller.Scenario.__new__(controller.Scenario)
    case.target, case.state, case.client = object(), {}, SimpleNamespace(pump=Mock())
    case.remaining = lambda maximum: 0.11
    case.cleared_native_idle = Mock(side_effect=associated)
    case.view = Mock(side_effect=AssertionError("current lookup before publication"))
    if change == "none":
        case.await_clear_publication(old, "changed")
        assert len(checks) == 3 and case.client.pump.call_count == 2
        assert case.state["clear_publication"] == {"old_selected": False, "new_selected": True}
    else:
        with pytest.raises((AssertionError, GitHarnessError)):
            case.await_clear_publication(old, "changed")
        if change != "timeout":
            assert len(checks) <= 1 and not case.client.pump.called
    case.view.assert_not_called()
    assert descriptor["claude"]["session_id"] == "old"
