"""Explicit frontend selection and Native SID refresh without epochs or view files."""

from copy import deepcopy
from uuid import uuid4

import pytest

from git_harness import session
from git_harness.harnesses.antigravity import addressing
from git_harness.history import HistoryConflict


@pytest.fixture
def selected(tmp_path):
    target = session.Target(tmp_path.resolve() / "agent.json", tmp_path.resolve())
    previous = {
        "agent_id": "keep-logical",
        "harness": "claude",
        "claude": {"session_id": "keep-other-native"},
    }
    session.atomic_json(target.path, previous)
    target.runtime_directory.mkdir()
    old = target.runtime_directory / "owners.json"
    old.write_text("old read-origin bytes; not parsed as process admission")
    return target, previous, old


def test_first_addressing_then_native_sid_and_empty_withdrawal_preserve_legacy(selected):
    target, previous, old = selected
    old_bytes = old.read_bytes()
    pinned = addressing.pin(target, "localhost:12345", timeout=1)
    assert pinned == {
        **previous,
        "harness": "antigravity",
        "antigravity": {"api_address": "localhost:12345"},
    }
    sid = str(uuid4())
    confirmed = addressing.refresh(
        target, "localhost:12345", sid, "selected-model", "idle", timeout=1
    )
    assert confirmed["antigravity"] == {
        "session_id": sid,
        "api_address": "localhost:12345",
        "model_id": "selected-model",
        "agent_state": "idle",
    }
    assert addressing.refresh(target, "localhost:12345", "", None, None, timeout=1) == pinned
    assert old.read_bytes() == old_bytes
    assert {p.name for p in target.runtime_directory.iterdir()} == {"owners.json"}
    assert target.path.with_name("." + target.path.name + ".lock").read_bytes() == b""


def test_new_endpoint_clears_action_data_and_old_live_callback_cannot_take_over(selected):
    target, _, _ = selected
    a, b = str(uuid4()), str(uuid4())
    addressing.pin(target, "localhost:12345", a, timeout=1)
    addressing.refresh(target, "localhost:12345", a, "A-model", "idle", timeout=1)
    pinned_b = addressing.pin(target, "localhost:23456", b, timeout=1)
    assert pinned_b["antigravity"] == {"session_id": b, "api_address": "localhost:23456"}
    with pytest.raises(HistoryConflict, match="another selected frontend"):
        addressing.refresh(target, "localhost:12345", a, "A-model", "working", timeout=1)
    assert session.read_registration(target) == pinned_b
    # The selected frontend's real callback can change SID without a second getter.
    next_sid = str(uuid4())
    changed = addressing.refresh(
        target, "localhost:23456", next_sid, "B-model", "working", timeout=1
    )
    assert changed["antigravity"]["session_id"] == next_sid
    assert changed["agent_id"] == pinned_b["agent_id"]


@pytest.mark.parametrize(
    "model, state",
    [
        (None, "idle"),
        ("", "idle"),
        ("bad\0model", "idle"),
        ("model", None),
        ("model", "unknown"),
        ("model", {}),
    ],
)
def test_invalid_status_never_inherits_previous_model_or_activity(selected, model, state):
    target, _, _ = selected
    sid = str(uuid4())
    addressing.pin(target, "localhost:12345", sid, timeout=1)
    addressing.refresh(target, "localhost:12345", sid, "old", "idle", timeout=1)
    result = addressing.refresh(target, "localhost:12345", str(uuid4()), model, state, timeout=1)
    assert set(result["antigravity"]) == {"api_address", "session_id"}


@pytest.mark.parametrize(
    "endpoint", [None, "", "localhost:0", "localhost:65536", "127.0.0.1:12345"]
)
def test_invalid_address_does_not_publish(selected, endpoint):
    target, previous, _ = selected
    before = deepcopy(previous)
    with pytest.raises(HistoryConflict):
        addressing.pin(target, endpoint, timeout=1)
    assert session.read_registration(target) == before
