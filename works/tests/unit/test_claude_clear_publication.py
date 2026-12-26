"""Finite callback-publication interleavings; no Native process or input."""

import copy
import hashlib
import json
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from git_harness import history, history_origins, runtime
from git_harness.errors import GitHarnessError
from git_harness.harnesses.claude import read_context
from git_harness.session import (
    NativeSession,
    ProcessIdentity,
    RuntimeOwner,
    Target,
    atomic_json,
    read_registration,
)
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


@pytest.mark.parametrize("unknown_action", [False, True])
def test_clear_publication_uses_action_fields_with_real_saved_history(
    tmp_path, monkeypatch, unknown_action
):
    target = Target(tmp_path / "agent.json", tmp_path)
    path = tmp_path / "native.jsonl"
    path.write_bytes(b"unchanged captured Native bytes\n")
    old = NativeSession(
        "claude",
        "11111111-1111-4111-8111-111111111111",
        tmp_path,
        {"socket": str(tmp_path / "native.sock")},
        owner=RuntimeOwner("logical", ProcessIdentity(123, 1)),
        history_path=path,
    )
    old = replace(old, history_context=read_context.encode(old, tmp_path / "profile"))
    archived = replace(old, session_id="22222222-2222-4222-8222-222222222222")
    archived = replace(
        archived, history_context=read_context.encode(archived, tmp_path / "profile")
    )
    archived_data = history_origins.preserve(
        target,
        archived,
        data={
            "agent_id": "logical",
            "harness": "claude",
            "claude": {"session_id": archived.session_id, **archived.endpoints},
        },
    )
    selected = history_origins.retain_previous(
        {"session_id": old.session_id, **old.endpoints}, archived_data["claude"]
    )
    selected["history_import"] = json.dumps(
        {
            "imports": {
                old.session_id: {
                    "canonical": [
                        history.canonical_event_id(history.Provenance("fixture", "canonical", 0))
                    ],
                    "native": {
                        "copied-native-event": hashlib.sha256(b"copied content").hexdigest()
                    },
                    "location": history_origins.native_location(old),
                }
            },
            "unresolved": None,
        }
    )
    descriptor = history_origins.preserve(
        target,
        old,
        data={"agent_id": "logical", "harness": "claude", "claude": selected},
    )
    assert history_origins.saved_sources(descriptor["claude"])
    assert history_origins.import_metadata(descriptor["claude"])["imports"]
    if unknown_action:
        descriptor["claude"]["history_unknown"] = "not-a-declared-history-field"
    atomic_json(target.path, descriptor)
    original_bytes = target.path.read_bytes()
    changed = replace(old, session_id="33333333-3333-4333-8333-333333333333")
    changed = replace(changed, history_context=read_context.encode(changed, tmp_path / "profile"))
    publications = []

    def native_callback():
        data = read_registration(target)
        data["claude"] = history_origins.retain_previous(
            {"session_id": changed.session_id, **changed.endpoints}, data["claude"]
        )
        data = history_origins.preserve(target, changed, data=data)
        atomic_json(target.path, data)
        publications.append(target.path.read_bytes())

    clock = FakeClock()
    monkeypatch.setattr(runtime, "time", SimpleNamespace(monotonic=clock.monotonic))
    monkeypatch.setattr(controller, "time", SimpleNamespace(sleep=clock.advance))
    case = controller.Scenario.__new__(controller.Scenario)
    case.target, case.state = target, {}
    case.client = SimpleNamespace(pump=Mock(side_effect=native_callback))
    case.remaining = lambda maximum: 0.11
    case.cleared_native_idle = Mock(return_value=True)
    case.view = Mock(side_effect=AssertionError("current lookup before publication"))
    if unknown_action:
        with pytest.raises(AssertionError):
            case.await_clear_publication(old, changed.session_id)
        assert not case.client.pump.called and not publications
        assert target.path.read_bytes() == original_bytes
    else:
        case.await_clear_publication(old, changed.session_id)
        assert case.client.pump.call_count == 1
        assert target.path.read_bytes() == publications[0]
        assert case.state["clear_publication"] == {"old_selected": False, "new_selected": True}
        assert read_registration(target)["claude"]["history_import"] == selected["history_import"]
    case.view.assert_not_called()
    for call in case.cleared_native_idle.call_args_list:
        assert call.args == (old, changed.session_id) and call.kwargs["timeout"] > 0
    assert path.read_bytes() == b"unchanged captured Native bytes\n"
    assert not target.runtime_directory.exists()
