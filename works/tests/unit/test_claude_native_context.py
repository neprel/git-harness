"""Latest ToolSearch reminder in fixed mocks; payload and prior context stay exact."""

import copy
import json
from pathlib import Path

import pytest

from tests.native.claude import capsule, import_capsule


@pytest.fixture(params=[capsule, import_capsule], ids=["ordinary", "imported"])
def request_case(request):
    module = request.param
    name = "wire.json" if module is capsule else "import_wire.json"
    wire = json.loads((Path(capsule.__file__).parent / name).read_text())
    content = [
        {"type": "text", "text": prefix + "\ncontrolled native context\n</system-reminder>"}
        for prefix in wire["main_context_prefixes"]
    ] + [{"type": "text", "text": module.PAYLOAD}]
    messages = []
    if module is import_capsule:
        messages = [
            {"role": "user", "content": module.PRIOR_USER},
            {"role": "assistant", "content": [{"type": "text", "text": module.PRIOR_REPLY}]},
        ]
    messages.append({"role": "user", "content": content})
    return module, wire, {"model": wire["model"], "messages": messages}


def test_specific_complete_native_reminder_keeps_fixed_main_turn(request_case):
    module, wire, body = request_case
    assert module.classify(body, wire) == "main"


@pytest.mark.parametrize("change", ["unknown", "truncated", "nested", "wrong_slot", "payload"])
def test_unknown_or_malformed_reminder_does_not_relax_request(request_case, change):
    module, wire, original = request_case
    body = copy.deepcopy(original)
    content = body["messages"][-1]["content"]
    if change == "unknown":
        content[2]["text"] = "<system-reminder>\nUnknown context\n</system-reminder>"
    elif change == "truncated":
        content[2]["text"] = content[2]["text"].removesuffix("</system-reminder>")
    elif change == "nested":
        content[2]["text"] += "<system-reminder>extra</system-reminder>"
    elif change == "wrong_slot":
        content[2], content[3] = content[3], content[2]
    else:
        content[-1]["text"] = "another turn"
    with pytest.raises(ValueError):
        module.classify(body, wire)


def test_imported_prior_context_still_must_match_exactly():
    wire = json.loads((Path(capsule.__file__).parent / "import_wire.json").read_text())
    with pytest.raises(ValueError, match="ordered imported context"):
        import_capsule.classify(
            {"model": wire["model"], "messages": [{"role": "user", "content": "different"}]},
            wire,
        )
