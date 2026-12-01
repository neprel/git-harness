"""Finite actual trigger fixture controls; no Native execution."""

import copy
import json
import subprocess
import sys
import urllib.request
from pathlib import Path

import pytest
import trigger_fixture as case

WATCH = {
    "event": "fs.changed",
    "changes": [{"type": "created", "path": "trigger.watched"}],
    "message": case.WATCH_MESSAGE,
}
TIMER = {"event": "timer.tick", "timestamp": "2026-12-01T00:00:08Z", "message": case.TIMER_MESSAGE}


def context(turn):
    messages = [("user", case.SEED)]
    if turn >= 1:
        messages += [
            ("model", case.REPLY),
            ("user", "Native wrapper\n" + json.dumps(WATCH, ensure_ascii=False)),
        ]
    if turn >= 2:
        messages += [
            ("model", case.WATCH_REPLY),
            ("user", "Native wrapper\n" + json.dumps(TIMER, ensure_ascii=False)),
        ]
    return {"contents": [{"role": role, "parts": [{"text": text}]} for role, text in messages]}


def test_exact_worker_notifications_and_prior_context():
    assert case.validate(context(1), 1) == WATCH
    assert case.validate(context(2), 2) == TIMER


@pytest.mark.parametrize(
    "change", ["context", "duplicate", "role", "wrongpath", "unknownfield", "badtime"]
)
def test_changed_context_or_notification_refused(change):
    turn = 2 if change in ("unknownfield", "badtime") else 1
    value = copy.deepcopy(context(turn))
    if change == "context":
        value["contents"][0]["parts"][0]["text"] = "lost seed"
    elif change == "role":
        value["contents"][-1]["role"] = "model"
    else:
        part = value["contents"][-1]["parts"][0]
        if change == "duplicate":
            part["text"] *= 2
        elif change == "wrongpath":
            part["text"] = part["text"].replace("trigger.watched", "other.watched")
        else:
            item = dict(TIMER)
            if change == "unknownfield":
                item["other"] = True
            else:
                item["timestamp"] = "not-a-timestamp"
            part["text"] = json.dumps(item, ensure_ascii=False)
    with pytest.raises(ValueError):
        case.validate(value, turn)


def test_finite_three_turn_http_provider():
    with case.fixture() as server:
        server.main_ready.set()
        server.watch_ready.set()
        server.timer_ready.set()
        server.timer_started_at = 0
        for turn in range(3):
            request = urllib.request.Request(
                f"http://127.0.0.1:{server.server_port}" + case.base.PREFIX + ":generateContent",
                data=json.dumps(context(turn)).encode(),
                headers={"x-goog-api-key": case.KEY},
            )
            with urllib.request.urlopen(request, timeout=2) as response:
                assert response.status == 200
        assert server.main == 3 and not server.rejected
        assert server.requests[1]["structure"]["notification"] == WATCH
        assert server.requests[2]["structure"]["notification"] == TIMER


def test_actual_trigger_entry_setup_without_native(tmp_path):
    code = r"""
import json,sys
from pathlib import Path
sys.path.insert(0,sys.argv[1])
sys.path.insert(0,sys.argv[3])
import trigger_probe as p
from git_harness.harnesses.antigravity import native
from tests.native.claude import channel_controller
native.SUPPORTED=True
class NoNative:
    def __init__(self,argv,*args,**kwargs):
        assert '--mode' not in argv
        assert argv[-2]=='--settings' and Path(argv[-1]).is_file()
        raise RuntimeError('trigger setup Native0 stop before launch')
channel_controller.View=NoNative
p.ROOT=Path(sys.argv[2])/'root'
p.OUTPUT=Path(sys.argv[2])/'out'
p.OUTPUT.mkdir()
p.guard=lambda:None
assert p.controller()==1
value=json.loads((p.OUTPUT/'terms.json').read_text())
assert value['error_reason']=='trigger setup Native0 stop before launch'
assert value['provider']['main']==0
print('trigger setup Native0 PASS')
"""
    result = subprocess.run(
        [
            sys.executable,
            "-I",
            "-B",
            "-c",
            code,
            str(Path(__file__).parent),
            str(tmp_path),
            str(Path(__file__).parents[2] / "works"),
        ],
        capture_output=True,
        text=True,
        timeout=5,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "trigger setup Native0 PASS"
