"""A real selected endpoint may precede Native's first conversation ID."""

from copy import deepcopy

import pytest

from git_harness import session
from git_harness.delivery import DeliveryStatus, deliver
from git_harness.errors import GitHarnessError


@pytest.fixture
def pending(tmp_path, monkeypatch):
    target = session.Target(tmp_path.resolve() / "agent.json", tmp_path.resolve())
    data = {
        "agent_id": "stable-logical",
        "harness": "antigravity",
        "antigravity": {"api_address": "localhost:12345"},
        "claude": {"session_id": "saved-other-conversation"},
    }
    session.atomic_json(target.path, data)
    for name in ("_proofs", "registered_owner", "retained_native_sessions"):
        monkeypatch.setattr(
            session, name, lambda *a, **kw: pytest.fail("pending owner lookup"), raising=False
        )
    return target, data


def test_pending_is_valid_addressing_but_never_a_native_session(pending):
    target, data = pending
    assert session.read_registration(target) == data
    with pytest.raises(GitHarnessError, match="not selected a conversation"):
        session.native_session(target, data)
    with pytest.raises(GitHarnessError, match="not selected a conversation"):
        session.current_session(target, {}, 1)
    assert deliver(target, "literal", {}, 1).status is DeliveryStatus.UNAVAILABLE
    report = session.check_registration(target, {}, 1)
    assert report["agent_id"] == data["agent_id"]
    assert report["session_id"] is None
    assert report["available"] is None and report["status"] == "unknown"
    assert session.read_registration(target) == data
    assert not target.runtime_directory.exists()
    assert not report["watchers"] and not report["timers"]


@pytest.mark.parametrize(
    "harness, record",
    [
        ("antigravity", {}),
        ("antigravity", {"api_address": ""}),
        ("antigravity", {"api_address": "localhost:12345", "session_id": None}),
        ("antigravity", {"api_address": "localhost:12345", "model_id": "old-model"}),
        ("antigravity", {"api_address": "localhost:12345", "pending": "true"}),
        ("claude", {"socket": "/some/socket"}),
    ],
)
def test_pending_shape_does_not_admit_other_malformed_descriptors(pending, harness, record):
    _, data = pending
    changed = deepcopy(data)
    changed["harness"] = harness
    changed[harness] = record
    with pytest.raises(GitHarnessError, match="invalid identity"):
        session.validate_registration(changed)
