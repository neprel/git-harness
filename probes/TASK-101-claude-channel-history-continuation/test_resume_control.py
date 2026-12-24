"""Synthetic finite context oracle controls; never starts a Native process."""

import copy
import json
import os
from pathlib import Path

import pytest
from native_resume_control import PROBE, admit, classify, reference_view_type

from tests.native.claude.capsule import (
    FIXED,
    PAYLOAD,
    RESUME_FIXED,
    RESUME_PAYLOAD,
    TITLE_JSON_FORMAT,
    TITLE_TOOLS_PREFIX,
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


def test_actual_writer_exact_once_and_upstream_consent():
    read, write = os.pipe()
    try:
        cls = reference_view_type()
        view = object.__new__(cls)
        view.status, view.master, view.probe_ready = None, write, lambda: True
        view.write(PROBE.encode())
        assert os.read(read, len(PROBE)) == PROBE.encode()
        with pytest.raises(ValueError):
            view.write(PROBE.encode())
        with pytest.raises(ValueError):
            view.write(b"foreign user input")
        view.write(b"\r")
        assert os.read(read, 1) == b"\r"
    finally:
        os.close(read)
        os.close(write)


@pytest.mark.parametrize("ended,associated", [(True, True), (False, False)])
def test_writer_ended_or_unverified_refused_before_write(monkeypatch, ended, associated):
    view = object.__new__(reference_view_type())
    view.status, view.master, view.probe_ready = (0 if ended else None), -1, lambda: associated
    monkeypatch.setattr(os, "write", lambda *_: pytest.fail("must not write"))
    with pytest.raises(ValueError):
        view.write(PROBE.encode())


def test_short_write_fails_without_repeat(monkeypatch):
    view = object.__new__(reference_view_type())
    view.status, view.master, view.probe_ready = None, -1, lambda: True
    writes = []
    monkeypatch.setattr(os, "write", lambda _, raw: writes.append(raw) or len(raw) - 1)
    with pytest.raises(OSError):
        view.write(PROBE.encode())
    with pytest.raises(ValueError):
        view.write(PROBE.encode())
    assert writes == [PROBE.encode()]


def title():
    return {
        "model": WIRE["model"],
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": TITLE_TOOLS_PREFIX
                        + "\n"
                        + WIRE["title_template"].format(payload=PROBE),
                    }
                ],
            }
        ],
        "output_config": {"format": copy.deepcopy(TITLE_JSON_FORMAT)},
    }


@pytest.mark.parametrize("latest", [False, True])
@pytest.mark.parametrize("auxiliary", [False, True])
def test_optional_unique_title_and_one_context(latest, auxiliary):
    classes = []
    if auxiliary:
        assert admit(title(), WIRE, classes) == "aux-title"
    assert admit(request(latest), WIRE, classes) == ("new4" if latest else "old2")
    with pytest.raises(ValueError):
        admit(request(not latest), WIRE, classes)
    if auxiliary:
        with pytest.raises(ValueError):
            admit(title(), WIRE, classes)
    assert len(classes) == (2 if auxiliary else 1)


@pytest.mark.parametrize("change", ["schema", "template", "model", "role", "extra"])
def test_unknown_auxiliary_refused(change):
    value = title()
    if change == "schema":
        value["output_config"]["format"]["schema"]["additionalProperties"] = True
    elif change == "template":
        value["messages"][0]["content"][0]["text"] += "unknown"
    elif change == "model":
        value["model"] = "unknown"
    elif change == "role":
        value["messages"][0]["role"] = "assistant"
    else:
        value["messages"][0]["content"].append({"type": "text", "text": "extra"})
    with pytest.raises(ValueError):
        classify(value, WIRE)
