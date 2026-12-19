"""Portable refusal controls and ordinary-process Darwin exit observation only."""

import copy
import json
import select
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace

import psutil
import pytest

from tests.native.claude import channel_controller, channel_darwin
from tests.support.native_isolation import record_failure
from tests.unit.test_claude_failure_stdout import emit

pytestmark = pytest.mark.unit


def fake_queue(monkeypatch):
    queue = SimpleNamespace(calls=[], events=[], closed=False)

    def control(changes, count, timeout):
        queue.calls.append((changes, count, timeout))
        return queue.events

    queue.control = control
    queue.close = lambda: setattr(queue, "closed", True)
    constants = dict(
        KQ_FILTER_PROC=-5,
        KQ_EV_ADD=1,
        KQ_EV_ENABLE=4,
        KQ_EV_ONESHOT=16,
        KQ_NOTE_EXIT=0x80000000,
        KQ_EV_ERROR=0x4000,
    )
    monkeypatch.setattr(
        channel_darwin,
        "select",
        SimpleNamespace(
            **constants,
            kqueue=lambda: queue,
            kevent=lambda pid, **kw: SimpleNamespace(ident=pid, **kw),
        ),
    )
    monkeypatch.setattr(channel_darwin.sys, "platform", "darwin")
    monkeypatch.setattr(channel_darwin, "alive", lambda *args: True)
    return queue


@pytest.mark.parametrize(
    "change",
    [
        None,
        "absent",
        "pid",
        "filter",
        "error",
        "no_exit",
        "no_status",
        "nonzero",
        "signal",
        "conflict",
        "malformed",
        "undecodable",
    ],
)
@pytest.mark.parametrize("controlled_end", [False, True])
def test_only_exact_positive_original_timer_status_is_evidence(
    monkeypatch, tmp_path, change, controlled_end
):
    queue = fake_queue(monkeypatch)
    record = {"pid": 4321, "created_at": 123.25}
    observer = channel_darwin.OriginalTimerExit(record)
    event = SimpleNamespace(
        ident=4321, filter=-5, flags=0, fflags=0x80000000 | channel_darwin.NOTE_EXITSTATUS, data=0
    )
    if change == "pid":
        event.ident += 1
    elif change == "filter":
        event.filter = -1
    elif change == "error":
        event.flags = 0x4000
    elif change == "no_exit":
        event.fflags = channel_darwin.NOTE_EXITSTATUS
    elif change == "no_status":
        event.fflags = 0x80000000
    elif change == "nonzero":
        event.data = 7 << 8
    elif change == "signal":
        event.data = 15
    elif change == "conflict":
        event.data = 6 << 8
    elif change == "malformed":
        event.data = "PRIVATE_PATH_OUTPUT"
    elif change == "undecodable":
        event.data = 0x7F
    queue.events = [] if change == "absent" else [event]
    state = {}
    if change and not (change == "conflict" and controlled_end):
        error = (
            TypeError
            if change == "malformed"
            else ValueError
            if change == "undecodable"
            else AssertionError
        )
        with pytest.raises(error):
            observer.observed(state, controlled_end=controlled_end)
    else:
        assert observer.observed(state, controlled_end=controlled_end) == {
            **record,
            "exit": 6 if change == "conflict" else 0,
            "method": "known-PID Darwin NOTE_EXITSTATUS",
            "before_fixture_cleanup": True,
        }
    expected = {None: 0, "nonzero": 7, "signal": -15, "conflict": 6}
    observation = state.get("failure_observation", {})
    if change in expected:
        assert observation == {"original_timer_exit_status": expected[change]}
    else:
        assert "original_timer_exit_status" not in observation
    assert_status_report(
        monkeypatch,
        tmp_path,
        state,
        observation.get("original_timer_exit_status"),
        present=change in expected,
    )
    assert queue.calls[-1] == (None, 1, None)
    subscription = queue.calls[0][0]
    assert len(subscription) == 1 and subscription[0].ident == record["pid"]
    assert subscription[0].fflags == 0x80000000 | channel_darwin.NOTE_EXITSTATUS
    observer.close()
    assert queue.closed


@pytest.mark.parametrize("changed_after_registration", [False, True])
def test_original_birth_must_still_be_alive_across_subscription(
    monkeypatch, changed_after_registration
):
    queue = fake_queue(monkeypatch)
    outcomes = iter([True, False] if changed_after_registration else [False])
    monkeypatch.setattr(channel_darwin, "alive", lambda *args: next(outcomes))
    with pytest.raises(AssertionError):
        channel_darwin.OriginalTimerExit({"pid": 4321, "created_at": 123.25})
    assert queue.closed is changed_after_registration


@pytest.mark.darwin_kernel
@pytest.mark.parametrize("status", [0, 6, 7, -15])
@pytest.mark.parametrize("controlled_end", [False, True])
def test_actual_ordinary_python_status_is_not_inferred_from_nonchild_wait(
    monkeypatch, tmp_path, status, controlled_end
):
    process = subprocess.Popen(
        [
            sys.executable,
            "-I",
            "-B",
            "-c",
            "import sys; print('ready',flush=True); assert sys.stdin.buffer.read(1)==b'x'; "
            "raise SystemExit(int(sys.argv[1]))",
            str(status),
        ],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    observer = None
    state = {}
    try:
        assert select.select([process.stdout], [], [])[0]
        assert process.stdout.readline() == b"ready\n"
        observer = channel_darwin.OriginalTimerExit(
            {"pid": process.pid, "created_at": psutil.Process(process.pid).create_time()}
        )
        queue = observer.queue
        observing = threading.Event()

        def control(changes, count, timeout):
            if timeout is None:
                observing.set()
                return queue.control(changes, count, timeout)
            # The old instantaneous poll sees no event while the child is still
            # held at stdin; publish that completed read before releasing it.
            events = queue.control(changes, count, timeout)
            observing.set()
            return events

        observer.queue = SimpleNamespace(control=control, close=queue.close)
        with ThreadPoolExecutor(max_workers=1) as pool:
            result = pool.submit(observer.observed, state, controlled_end=controlled_end)
            try:
                observing.wait()
                assert process.poll() is None
            finally:
                if status < 0:
                    process.terminate()
                    process.communicate()
                else:
                    process.communicate(b"x")
            assert process.returncode == status
            if status and not (status == 6 and controlled_end):
                with pytest.raises(AssertionError, match="zero status"):
                    result.result()
            else:
                assert result.result()["exit"] == status
        assert state["failure_observation"]["original_timer_exit_status"] == status
        assert_status_report(monkeypatch, tmp_path, state, status)
    finally:
        if observer is not None:
            observer.close()
        if process.poll() is None:
            process.kill()
        process.communicate()


def assert_status_report(monkeypatch, tmp_path, state, expected, *, present=True):
    report = {"controller": {**state, "error_type": "AssertionError"}}
    saved = record_failure(tmp_path / "case", "claude-channels", report)
    raw = emit(monkeypatch, [saved])
    public = json.loads(raw)["native_failure_facts"][0]["observation"]
    persisted = json.loads((tmp_path / "native-failure.json").read_text())
    assert persisted == saved
    for observation in (saved["observation"], public):
        if present:
            assert "original_timer_exit_status" in observation
            assert observation["original_timer_exit_status"] == expected
        else:
            assert "original_timer_exit_status" not in observation
    assert b"PRIVATE" not in raw and "PRIVATE" not in json.dumps(saved)


@pytest.mark.parametrize(
    "value",
    [
        None,
        -255,
        255,
        True,
        False,
        -256,
        256,
        7.0,
        "PRIVATE_PATH_OUTPUT",
        {"private": "PRIVATE"},
        [],
    ],
)
def test_timer_exit_status_closed_type_range_and_privacy(monkeypatch, tmp_path, value):
    state = {
        "failure_observation": {"original_timer_exit_status": value},
        "private": "PRIVATE_PATH_OUTPUT",
    }
    valid = value is None or type(value) is int and -255 <= value <= 255
    assert_status_report(monkeypatch, tmp_path, state, value, present=valid)
    # The independent stdout boundary must also reject malformed direct input.
    raw = emit(
        monkeypatch, [{"case": "claude-channels", "observation": state["failure_observation"]}]
    )
    observation = json.loads(raw)["native_failure_facts"][0]["observation"]
    assert ("original_timer_exit_status" in observation) is valid
    assert b"PRIVATE" not in raw


def functional_state():
    user = {"role": "user", "content": {"text": channel_controller.channel_envelope()}}
    before = {
        "events": [user],
        "source": {"harness": "claude", "session_id": channel_controller.SID},
        "sessions": {"native": {"cursor": 1}},
    }
    after = {
        **copy.deepcopy(before),
        "events": [user, {"role": "assistant", "content": {"text": channel_controller.FIXED}}],
        "sessions": {"native": {"cursor": 2}},
    }
    return {
        "result": "observation-complete",
        "native_exit": 0,
        "forced_fixture_cleanup": False,
        "forced_worker_cleanup": False,
        "timer": {"pid": 4321, "created_at": 123.25},
        "original_timer_exit": {
            "pid": 4321,
            "created_at": 123.25,
            "exit": 0,
            "method": "known-PID Darwin NOTE_EXITSTATUS",
            "before_fixture_cleanup": True,
        },
        "timer_alive_before_exit": True,
        "timer_after_end": {"same_process_alive": False, "records": []},
        "original_descriptor": {"agent_id": "original"},
        "descriptor_after_end": {"agent_id": "original"},
        "history": {
            "baseline_sync_exit": 0,
            "before_reply": before,
            "before_exit_unsynced": copy.deepcopy(before),
            "after_automatic_end": copy.deepcopy(before),
            "after_explicit_sync": after,
            "after_manual_noop": copy.deepcopy(after),
            "post_exit_sync_exit": 0,
            "post_exit_noop_sync_exit": 0,
            "native_original_prefix_preserved": True,
            "automatic_cursors_match_native_prefix": True,
            "checkpoint_cursors_match_native_prefix": True,
            "native_unchanged_by_manual_sync": True,
        },
    }


@pytest.mark.parametrize(
    "change",
    [
        None,
        "forced_worker",
        "forced_native",
        "status",
        "birth",
        "pid",
        "late",
        "live",
        "replacement",
        "manual_history",
    ],
)
def test_functional_report_preserves_required_end_facts_without_fabricated_sender(change):
    state = functional_state()
    if change == "forced_worker":
        state["forced_worker_cleanup"] = True
    elif change == "forced_native":
        state["forced_fixture_cleanup"] = True
    elif change == "status":
        state["original_timer_exit"]["exit"] = 7
    elif change == "birth":
        state["original_timer_exit"]["created_at"] += 1
    elif change == "pid":
        state["original_timer_exit"]["pid"] += 1
    elif change == "late":
        state["original_timer_exit"]["before_fixture_cleanup"] = False
    elif change == "live":
        state["timer_after_end"]["same_process_alive"] = True
    elif change == "replacement":
        state["descriptor_after_end"] = {"agent_id": "replacement"}
    elif change == "manual_history":
        state["history"]["after_explicit_sync"]["events"].pop()
    if change:
        with pytest.raises(AssertionError):
            channel_darwin.functional_lifecycle(state)
    else:
        report = channel_darwin.functional_lifecycle(state)
        assert report["signal_sender"] == "not observed"
        assert report["kernel_exit_order"] == "not inferred"
        assert "original_worker_signalled_by_hook" not in report
        assert "hook_exit_zero_before_parent" not in report


@pytest.mark.parametrize("status", [0, 6])
def test_controlled_end_status_is_truthful_only_after_all_functional_proofs(status):
    state = functional_state()
    state["original_timer_exit"]["exit"] = status
    report = channel_darwin.functional_lifecycle(state)
    assert report["original_worker_exit_status"] == status
    assert report["original_worker_exit_zero"] is (status == 0)


@pytest.mark.parametrize("status", [0, 6])
@pytest.mark.parametrize(
    "path,value",
    [
        (("result",), "failed"),
        (("native_exit",), 6),
        (("forced_fixture_cleanup",), True),
        (("forced_worker_cleanup",), True),
        (("forced_fixture_cleanup",), None),
        (("forced_worker_cleanup",), None),
        (("original_timer_exit", "pid"), 4322),
        (("original_timer_exit", "created_at"), 123.5),
        (("original_timer_exit", "before_fixture_cleanup"), False),
        (("original_timer_exit", "method"), "unknown"),
        (("timer_alive_before_exit",), False),
        (("timer_alive_before_exit",), None),
        (("timer_after_end", "same_process_alive"), True),
        (("timer_after_end", "same_process_alive"), None),
        (("timer_after_end", "records"), [{}]),
        (("timer_after_end", "records"), None),
        (("descriptor_after_end",), {"agent_id": "replacement"}),
        (("descriptor_after_end",), None),
        (("history", "baseline_sync_exit"), 1),
        (("history", "before_reply", "events"), []),
        (("history", "before_exit_unsynced"), {}),
        (("history", "after_automatic_end", "events"), []),
        (("history", "after_automatic_end", "sessions"), {}),
        (("history", "after_explicit_sync", "events"), []),
        (("history", "after_explicit_sync", "sessions"), {"native": {"cursor": 1}}),
        (("history", "after_explicit_sync", "source"), {}),
        (("history", "post_exit_noop_sync_exit"), 1),
        (("history", "checkpoint_cursors_match_native_prefix"), False),
        (
            ("history", "after_automatic_end", "source"),
            {"harness": "claude", "session_id": "foreign"},
        ),
        (("history", "post_exit_sync_exit"), 1),
        (("history", "after_manual_noop", "events"), []),
        (("history", "after_manual_noop", "source"), {}),
        (("history", "native_original_prefix_preserved"), False),
        (("history", "automatic_cursors_match_native_prefix"), False),
        (("history", "native_unchanged_by_manual_sync"), False),
    ],
)
def test_every_controlled_end_proof_remains_required_for_both_statuses(status, path, value):
    state = functional_state()
    state["original_timer_exit"]["exit"] = status
    node = state
    for key in path[:-1]:
        node = node[key]
    node[path[-1]] = value
    with pytest.raises(AssertionError):
        channel_darwin.functional_lifecycle(state)


@pytest.mark.parametrize("status", [0, 6])
@pytest.mark.parametrize("change", ["missing_assistant", "wrong_assistant", "missing_channel_user"])
def test_actual_unsynced_reply_and_channel_user_are_required_for_both_statuses(status, change):
    state = functional_state()
    state["original_timer_exit"]["exit"] = status
    history = state["history"]
    if change == "missing_assistant":
        history["after_explicit_sync"]["events"].pop()
    elif change == "wrong_assistant":
        history["after_explicit_sync"]["events"][-1]["content"]["text"] = "other"
    else:
        for name in (
            "before_reply",
            "before_exit_unsynced",
            "after_automatic_end",
            "after_explicit_sync",
        ):
            history[name]["events"][0]["content"]["text"] = "other"
    with pytest.raises(AssertionError):
        channel_darwin.functional_lifecycle(state)


@pytest.mark.parametrize("status", [1, 5, 7, -6, -15, None, True, "6"])
def test_other_or_unknown_worker_status_cannot_pass_functional_end(status):
    state = functional_state()
    state["original_timer_exit"]["exit"] = status
    with pytest.raises(AssertionError):
        channel_darwin.functional_lifecycle(state)
