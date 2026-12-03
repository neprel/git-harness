"""Exact existing selection failures, with no extra read/probe or raw data export."""

import json
from types import SimpleNamespace

import pytest

from git_harness.errors import GitHarnessError
from tests.native.claude import channel_controller as controller
from tests.support.native_isolation import record_failure

pytestmark = pytest.mark.unit


def model(monkeypatch, fail_at=None, failure=None):
    calls = []
    data = {}
    owner = SimpleNamespace(
        process=SimpleNamespace(pid=123, created_at=4.5), runtime_id="claude-channel-v1:controlled"
    )
    native = SimpleNamespace(session_id=controller.SID, endpoints={"url": "controlled-endpoint"})
    state = SimpleNamespace(data=data, owner=owner, live=True, native=native)
    case = controller.Scenario.__new__(controller.Scenario)
    case.target = object()
    case.view = SimpleNamespace(pid=123, birth=4.5)
    case.report = {"failure_observation": {"wait_call_line": 608}}

    def invoke(number, name, result):
        calls.append(name)
        if fail_at == number:
            raise failure
        return result

    monkeypatch.setattr(controller, "read_registration", lambda target: invoke(1, "read", data))
    monkeypatch.setattr(
        controller, "registered_owner", lambda *args: invoke(2, "owner", (state.owner, state.live))
    )
    monkeypatch.setattr(controller, "native_session", lambda *args: invoke(3, "native", native))
    monkeypatch.setattr(controller, "endpoint", lambda value: invoke(4, "endpoint", None))
    return case, state, calls


@pytest.mark.parametrize("predicate", range(1, 8))
def test_exact_first_existing_rejection_preserves_query_order(monkeypatch, predicate):
    case, state, calls = model(monkeypatch)
    if predicate == 1:
        state.live = None
    elif predicate == 2:
        state.owner = None
    elif predicate == 3:
        state.native.session_id = "PRIVATE_OTHER_SID"
    elif predicate == 4:
        state.owner.process.pid += 1
    elif predicate == 5:
        state.owner.process.created_at += 1
    elif predicate == 6:
        state.owner.runtime_id = "PRIVATE_OTHER_RUNTIME"
    else:
        state.data["tmux"] = {}
    assert case.selected() is None
    assert calls == ["read", "owner", "native"]
    observed = case.report["failure_observation"]
    assert observed["selection_reject_predicate"] == predicate
    assert observed["selection_observed"] is False
    assert observed["selection_error_at_call"] is None
    assert observed["wait_call_line"] == 608
    assert "PRIVATE" not in json.dumps(observed)


@pytest.mark.parametrize("call", range(1, 5))
@pytest.mark.parametrize("group", range(1, 5))
def test_existing_caught_exception_only_reports_closed_group_and_call(monkeypatch, call, group):
    failures = [
        OSError("PRIVATE"),
        ValueError("PRIVATE"),
        KeyError("PRIVATE"),
        GitHarnessError("PRIVATE_CODE", "PRIVATE"),
    ]
    case, _, calls = model(monkeypatch, call, failures[group - 1])
    assert case.selected() is None
    assert calls == ["read", "owner", "native", "endpoint"][:call]
    observed = case.report["failure_observation"]
    assert observed["selection_error_at_call"] == call
    assert observed["selection_error_group"] == group
    assert observed["selection_missing_file_cause"] is False
    assert observed["selection_reject_predicate"] is None
    assert observed["selection_observed"] is False
    assert "PRIVATE" not in json.dumps(observed)


def test_original_success_returns_same_native_with_same_four_calls(monkeypatch):
    case, state, calls = model(monkeypatch)
    assert case.selected() is state.native
    assert calls == ["read", "owner", "native", "endpoint"]
    assert case.report["failure_observation"]["selection_observed"] is True


def test_predicate_exception_is_not_misattributed_to_the_previous_call(monkeypatch):
    case, state, calls = model(monkeypatch)

    class BrokenValue:
        def __eq__(self, other):
            raise ValueError("PRIVATE")

    state.native.session_id = BrokenValue()
    assert case.selected() is None
    assert calls == ["read", "owner", "native"]
    observation = case.report["failure_observation"]
    assert observation["selection_error_at_call"] is None
    assert observation["selection_error_group"] == 2
    assert observation["selection_reject_predicate"] is None


def test_first_rejection_does_not_evaluate_later_owner_fields(monkeypatch):
    case, state, _ = model(monkeypatch)
    state.live = False

    class LaterOwner:
        @property
        def process(self):
            raise AssertionError("later predicate must not be evaluated")

    state.owner = LaterOwner()
    assert case.selected() is None
    assert case.report["failure_observation"]["selection_reject_predicate"] == 1


@pytest.mark.parametrize("direct", [True, False])
def test_missing_file_flag_uses_only_existing_exception_and_immediate_cause(monkeypatch, direct):
    failure = FileNotFoundError("PRIVATE") if direct else GitHarnessError("private", "PRIVATE")
    if not direct:
        failure.__cause__ = FileNotFoundError("PRIVATE")
    case, _, _ = model(monkeypatch, 1, failure)
    assert case.selected() is None
    assert case.report["failure_observation"]["selection_missing_file_cause"] is True


def test_unexpected_error_propagates_same_object_with_no_inferred_observation(monkeypatch):
    failure = RuntimeError("PRIVATE")
    case, _, _ = model(monkeypatch, 3, failure)
    with pytest.raises(RuntimeError) as caught:
        case.selected()
    assert caught.value is failure
    observed = case.report["failure_observation"]
    assert all(value is None for key, value in observed.items() if key.startswith("selection_"))


@pytest.mark.parametrize("result", ["success", "rejected", "caught_error"])
def test_observer_failure_cannot_replace_existing_result_or_error(monkeypatch, result):
    case, state, _ = model(monkeypatch, 1 if result == "caught_error" else None, OSError("PRIVATE"))
    if result == "rejected":
        state.live = False

    class Broken:
        def setdefault(self, *args):
            raise RuntimeError("private observation failure")

    case.report = Broken()
    assert case.selected() is (state.native if result == "success" else None)


def test_existing_public_filter_exports_only_the_closed_selection_facts(monkeypatch, tmp_path):
    case, _, _ = model(monkeypatch, 1, FileNotFoundError("PRIVATE_PATH"))
    assert case.selected() is None
    output = tmp_path / "private"
    output.mkdir()
    facts = record_failure(
        output,
        "claude-channels",
        {
            "result": "failed",
            "controller": {
                "error_type": "TimeoutError",
                "failure_observation": case.report["failure_observation"],
            },
        },
    )
    assert facts["observation"]["selection_missing_file_cause"] is True
    assert "PRIVATE" not in json.dumps(facts)
