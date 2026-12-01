"""Finite native acceptance fixtures; these controls never execute a native client."""

import copy
import json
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
