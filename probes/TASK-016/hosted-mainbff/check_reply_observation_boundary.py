"""Native0 control of the existing read-only renderer-to-reply boundary.

Run from works/: uv run --locked python ../probes/TASK-016/hosted-mainbff/check_reply_observation_boundary.py
Only fixed synthetic frames and the current Python process are used.
"""

import json
import os
import sys
from pathlib import Path
from types import SimpleNamespace

import psutil

sys.path.insert(0, str(Path.cwd()))
from tests.native.antigravity.controller import Actor  # noqa: E402
from tests.native.antigravity.oracle import rendered_trigger_reply  # noqa: E402
from tests.native.antigravity.protocol import WATCH_REPLY  # noqa: E402
from tests.native.claude.channel_controller import View  # noqa: E402


def check(label, first, second, expected):
    captures = iter((first, second))
    view = View.__new__(View)
    view.pump = lambda: None
    view.renderer = SimpleNamespace(capture=lambda: next(captures))
    view.output, view.status, view.master = bytearray(), None, -1
    view.pid, view.birth = os.getpid(), psutil.Process().create_time()
    actor = Actor.__new__(Actor)
    actor.view, actor.cwd = view, Path.cwd()
    actor.actions, actor.terminal_replies = [], set()
    actor.watch_facts, actor.reply_sources = {}, {}
    frame = actor.frame()
    accepted = actor.trigger_replied(WATCH_REPLY, frame)
    assert accepted is expected
    assert not actor.actions and not actor.terminal_replies
    return {
        "case": label,
        "first_exact_reply": rendered_trigger_reply(WATCH_REPLY, first),
        "second_exact_reply": rendered_trigger_reply(WATCH_REPLY, second),
        "captures_equal": first == second,
        "actor_frame_nonempty": bool(frame),
        "reply_accepted": accepted,
        "any_marker_observed": actor.watch_facts["trigger_reply_any_marker"],
    }


missing = "working status\n>"
marked = "working status\n" + WATCH_REPLY + "\n>"
redrawn = "idle status\n" + WATCH_REPLY + "\n>"
rows = [
    check("stable_missing", missing, missing, False),
    check("stable_exact_reply", marked, marked, True),
    check("exact_reply_unrelated_redraw", marked, redrawn, False),
]
result = {
    "scope": "source-only observation boundary; not a hosted cause or fix",
    "native_invocations": 0,
    "terminal_inputs": 0,
    "cases": rows,
}
Path(__file__).with_name("reply-observation-boundary.json").write_text(
    json.dumps(result, indent=2) + "\n"
)
print(json.dumps(result))
