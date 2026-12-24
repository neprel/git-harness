"""Synthetic finite context oracle controls; never starts a Native process."""

import copy
import json
from pathlib import Path

import pytest
from native_resume_control import PROBE, classify

from tests.native.claude.capsule import (
    FIXED,
    PAYLOAD,
    RESUME_FIXED,
    RESUME_PAYLOAD,
    channel_payload,
)

WIRE = json.loads((Path(__file__).parents[2] / "works/tests/native/claude/wire.json").read_text())


def request(latest):
    turns = [("user", channel_payload(PAYLOAD)), ("assistant", FIXED)]
    if latest:
        turns += [("user", channel_payload(RESUME_PAYLOAD)), ("assistant", RESUME_FIXED)]
    turns.append(("user", PROBE))
    return {
        "model": WIRE["model"],
        "messages": [
            {"role": role, "content": [{"type": "text", "text": text}]} for role, text in turns
        ],
    }


@pytest.mark.parametrize("latest", [False, True])
@pytest.mark.parametrize("envelope", [(), (6, 7), tuple(range(8))])
def test_exact_two_finite_sequences(latest, envelope):
    value = request(latest)
    value["messages"][0]["content"][:0] = [
        {"type": "text", "text": WIRE["main_context_prefixes"][index] + "\n</system-reminder>"}
        for index in envelope
    ]
    assert classify(value, WIRE) == ("new4" if latest else "old2")


@pytest.mark.parametrize(
    "change",
    [
        "model",
        "probe",
        "payload",
        "role",
        "reply",
        "duplicate",
        "missing",
        "reorder",
        "tool",
        "unknown-envelope",
        "partial-envelope",
        "duplicate-envelope",
    ],
)
def test_unknown_mixed_or_incomplete_refused(change):
    value = copy.deepcopy(request(True))
    messages = value["messages"]
    if change == "model":
        value["model"] = "other-model"
    elif change == "probe":
        messages[-1]["content"][0]["text"] += " changed"
    elif change == "payload":
        messages[2]["content"][0]["text"] += " changed"
    elif change == "role":
        messages[2]["role"] = "assistant"
    elif change == "reply":
        messages[3]["content"][0]["text"] += " changed"
    elif change == "duplicate":
        messages.insert(0, copy.deepcopy(messages[0]))
    elif change == "missing":
        del messages[2]
    elif change == "reorder":
        messages[0], messages[2] = messages[2], messages[0]
    elif change == "tool":
        messages[-1]["content"][0]["type"] = "tool_result"
    else:
        prefixes = WIRE["main_context_prefixes"]
        known = [{"type": "text", "text": prefixes[i] + "\n</system-reminder>"} for i in (6, 7)]
        if change == "unknown-envelope":
            known[0]["text"] = "unknown"
        elif change == "partial-envelope":
            known[0]["text"] = prefixes[6]
        else:
            known.insert(0, copy.deepcopy(known[0]))
        messages[0]["content"][:0] = known
    with pytest.raises(ValueError):
        classify(value, WIRE)
