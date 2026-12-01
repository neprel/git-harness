"""Finite native acceptance fixtures; these controls never execute a native client."""

import copy
import json
import urllib.error
import urllib.request

import pytest

from tests.native.antigravity import protocol as p

SENDER = "/tmp/native-fixture/.sessions/chosen.json"
WATCH = {
    "event": "fs.changed",
    "changes": [{"type": "created", "path": "trigger.watched"}],
    "message": p.WATCH,
}
TIMER = {"event": "timer.tick", "timestamp": "2026-12-01T00:00:00Z", "message": p.TIMER}


def test_stored_step_observation_distinguishes_native_marker_from_projection(tmp_path):
    import sqlite3
    from contextlib import closing

    from tests.native.antigravity.oracle import stored_step_facts

    path = tmp_path / "native.db"
    with closing(sqlite3.connect(path)) as db:
        db.execute("CREATE TABLE steps(idx,step_type,status,step_payload)")
        db.executemany(
            "INSERT INTO steps VALUES(?,?,?,?)",
            [
                (0, 14, 3, b"private user data"),
                (1, 15, 1, b"prefix\x00" + p.WATCH_REPLY.encode()),
                (2, 777, 3, None),
            ],
        )
        db.commit()
    before = path.read_bytes(), path.stat().st_mtime_ns
    facts = stored_step_facts(path, p.WATCH_REPLY)
    assert facts["native_stored_steps"] == 3
    assert facts["native_watch_marker_steps"] == 1
    assert facts["native_watch_marker_last_type"] == 15
    assert facts["native_watch_marker_last_status"] == 1
    assert facts["native_incomplete_planners"] == 1
    assert stored_step_facts(path, "ABSENT")["native_watch_marker_steps"] == 0
    assert (path.read_bytes(), path.stat().st_mtime_ns) == before
    assert all(type(value) is int or value is None for value in facts.values())


def test_delivery_prefix_allows_exact_five_turns_and_refuses_a_receiver_turn():
    # HTTP only: the counters/context are fixture evidence, never Native proof.
    with p.fixture(SENDER, delivery_only=True) as server:
        server.release_first.set()
        server.timer_started = 0
        for turn in range(5):
            server.allowed = turn
            request = urllib.request.Request(
                f"http://127.0.0.1:{server.server_port}" + p.PREFIX + ":generateContent",
                data=json.dumps(body(turn)).encode(),
                headers={"x-goog-api-key": p.KEY},
            )
            with urllib.request.urlopen(request, timeout=2) as response:
                assert response.status == 200
        assert server.main == server.main_limit == 5 and len(server.requests) == 5
        server.allowed = 5
        request = urllib.request.Request(
            f"http://127.0.0.1:{server.server_port}" + p.PREFIX + ":generateContent",
            data=json.dumps(body(5)).encode(),
            headers={"x-goog-api-key": p.KEY},
        )
        with pytest.raises(urllib.error.HTTPError) as refusal:
            urllib.request.urlopen(request, timeout=2)
        assert refusal.value.code == 400 and server.main == 5
        refusal.value.close()
        assert server.refused.is_set() and len(server.requests) == 5


def body(turn):
    if turn == 5:
        pairs = [("user", p.SEED), ("model", p.SUMMARY), ("user", p.RECEIVE)]
    else:
        texts = [
            p.SEED,
            p.REPLY,
            json.dumps({"from": SENDER, "message": p.SEND}, ensure_ascii=False),
            p.SEND_REPLY,
            p.IDLE,
            p.IDLE_REPLY,
            json.dumps(WATCH, ensure_ascii=False),
            p.WATCH_REPLY,
            json.dumps(TIMER, ensure_ascii=False),
        ]
        pairs = [
            ("user" if i % 2 == 0 else "model", text)
            for i, text in enumerate(texts[: 2 * turn + 1])
        ]
    return {
        "contents": [
            {"role": role, "parts": [{"text": "Native wrapper\n" + text}]} for role, text in pairs
        ]
    }


@pytest.mark.parametrize("turn", range(6))
def test_exact_native_context_and_notifications(turn):
    result = p.validate(body(turn), turn, SENDER, 0)
    assert result["turn"] == turn


@pytest.mark.parametrize("change", ["sender", "text", "role", "duplicate", "order", "old_model"])
def test_changed_or_duplicated_native_context_refused(change):
    turn = 5 if change == "old_model" else 1
    value = copy.deepcopy(body(turn))
    if change == "role":
        value["contents"][-1]["role"] = "model"
    elif change == "order":
        value["contents"][:2] = reversed(value["contents"][:2])
    elif change == "duplicate":
        value["contents"][-1]["parts"][0]["text"] *= 2
    elif change == "old_model":
        value["contents"][1]["parts"][0]["text"] += p.REPLY
    else:
        part = value["contents"][-1]["parts"][0]
        part["text"] = part["text"].replace(SENDER if change == "sender" else "Привет", "changed")
    with pytest.raises(ValueError):
        p.validate(value, turn, SENDER, 0)


def test_finite_actual_http_recipe_and_imported_summary():
    with p.fixture(SENDER) as server:
        server.release_first.set()
        server.timer_started = 0
        for turn in range(6):
            server.allowed = turn
            request = urllib.request.Request(
                f"http://127.0.0.1:{server.server_port}" + p.PREFIX + ":generateContent",
                data=json.dumps(body(turn)).encode(),
                headers={"x-goog-api-key": p.KEY},
            )
            with urllib.request.urlopen(request, timeout=2) as response:
                assert response.status == 200
        assert server.main == 6 and not server.rejected
        assert server.requests[-1]["facts"]["imported_summary_once"] is True
        assert server.requests[-1]["facts"]["original_model_text_omitted"] is True


@pytest.mark.parametrize("status", [0, 7])
def test_diagnostic_wrapper_preserves_exec_stdin_output_and_exit(tmp_path, status):
    import subprocess

    from tests.native.antigravity.controller import diagnostic_command

    (tmp_path / "evidence").mkdir()
    original = "exec /bin/sh -c 'cat; printf controlled-error >&2; exit " + str(status) + "'"
    result = subprocess.run(
        ["/bin/sh", "-c", diagnostic_command(original, tmp_path)],
        input=b"exact controlled callback input",
        env={"PATH": "/usr/bin:/bin"},
        capture_output=True,
        timeout=2,
    )
    assert result.returncode == status
    assert result.stdout == b"exact controlled callback input"
    assert result.stderr == b"controlled-error"
    assert len(list((tmp_path / "evidence").glob("managed-*.started"))) == 1
    (record,) = (tmp_path / "evidence").glob("managed-*.json")
    assert json.loads(record.read_text()) == {"exit": status}


def test_previous_idle_or_stop_cannot_finish_a_later_worker_turn():
    from tests.native.antigravity.oracle import fresh_completed_idle

    previous = [{"observer_callback": [1796119121.02, 250]}]
    assert not fresh_completed_idle(previous, [1796119122.98, 273], 1)
    timer = [*previous, {"observer_callback": [1796119132.56, 339]}]
    assert not fresh_completed_idle(timer, [1796119122.98, 273], 1)
    assert fresh_completed_idle(timer, [1796119134.0, 361], 1)


@pytest.mark.parametrize("role,expected", [("assistant", "native_history"), ("user", None)])
def test_reply_evidence_requires_exact_assistant_native_text(role, expected):
    from types import SimpleNamespace

    from git_harness.history import EventKind, MessageContent, Role
    from tests.native.antigravity.oracle import reply_evidence

    event = SimpleNamespace(
        kind=EventKind.MESSAGE, role=Role(role), content=MessageContent(p.SEND_REPLY)
    )
    assert reply_evidence(p.SEND_REPLY, [event]) == expected
    if expected:
        assert reply_evidence(p.SEND_REPLY, [event, event]) is None


def test_actor_constructor_does_not_shadow_reply_method(tmp_path, monkeypatch):
    import os
    from pathlib import Path
    from types import SimpleNamespace

    import psutil

    from tests.native.antigravity import controller

    # Native0: only this test's existing Python process and a display placeholder.
    view = SimpleNamespace(pid=os.getpid(), birth=psutil.Process().create_time(), pump=lambda: None)
    monkeypatch.setattr(controller, "View", lambda *a: view)
    actor = controller.Actor(tmp_path, Path(psutil.Process().exe()).resolve(), {}, Path.cwd())
    assert callable(actor.replied)
    assert isinstance(actor.terminal_replies, set)


def checkpoint_body(turn):
    if turn not in (1, 3):
        return body(0)
    return {
        "contents": [
            {"role": role, "parts": [{"text": text}]}
            for role, text in (("user", p.SEED), ("model", p.REPLY), ("user", p.IDLE))
        ]
    }


@pytest.mark.parametrize("turn", range(4))
def test_minimal_checkpoint_context_keeps_prior_turn_and_fresh_regular_session(turn):
    assert p.validate_checkpoint(checkpoint_body(turn), turn, SENDER, 0)["turn"] == turn


def test_minimal_checkpoint_http_has_four_fixed_replies_and_no_busy_hold():
    with p.fixture(SENDER, checkpoint_only=True) as server:
        for turn in range(4):
            server.allowed = turn
            request = urllib.request.Request(
                f"http://127.0.0.1:{server.server_port}" + p.PREFIX + ":generateContent",
                data=json.dumps(checkpoint_body(turn)).encode(),
                headers={"x-goog-api-key": p.KEY},
            )
            with urllib.request.urlopen(request, timeout=2) as response:
                assert response.status == 200
        assert server.main == 4 and not server.rejected and not server.first_blocked.is_set()
    with pytest.raises(ValueError):
        p.validate_checkpoint(
            body(1), 1, SENDER, 0
        )  # Busy/from belongs to the separate full suite.
