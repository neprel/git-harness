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
    ] + [{"type": "text", "text": capsule.channel_payload(module.PAYLOAD)}]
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


@pytest.mark.parametrize("slot", range(9))
def test_optional_project_envelope_preserves_every_required_context_position(request_case, slot):
    module, wire, body = request_case
    original = copy.deepcopy(body)
    block = {
        "type": "text",
        "text": wire["project_instruction_context_prefix"]
        + "\nContents of /generated/work/AGENTS.md:\ncontrolled instructions\n</system-reminder>",
    }
    body["messages"][-1]["content"].insert(slot, block)
    before = copy.deepcopy(body)
    assert module.classify(body, wire) == "main"
    assert body == before
    assert module.classify(original, wire) == "main"


@pytest.mark.parametrize(
    "change", ["unknown", "truncated", "nested", "duplicate", "required_order", "payload"]
)
def test_project_envelope_cannot_relax_required_context_or_exact_turn(request_case, change):
    module, wire, body = request_case
    content = body["messages"][-1]["content"]
    block = {
        "type": "text",
        "text": wire["project_instruction_context_prefix"] + "\n</system-reminder>",
    }
    if change == "unknown":
        block["text"] = "<system-reminder>\nUnknown native framing\n</system-reminder>"
    elif change == "truncated":
        block["text"] = block["text"].removesuffix("</system-reminder>")
    elif change == "nested":
        block["text"] += "<system-reminder>extra</system-reminder>"
    elif change == "duplicate":
        content.insert(0, copy.deepcopy(block))
    elif change == "required_order":
        content[0], content[1] = content[1], content[0]
    else:
        content[-1]["text"] += " another turn"
    content.insert(0, block)
    with pytest.raises(ValueError):
        module.classify(body, wire)


@pytest.mark.parametrize("current", [False, True])
def test_imported_title_keeps_only_known_legacy_or_observed_native_format(current):
    wire = json.loads((Path(capsule.__file__).parent / "import_wire.json").read_text())
    payload = import_capsule.PAYLOAD.replace("\n", " ") if current else import_capsule.PAYLOAD
    text = wire["title_template"].format(payload=payload)
    if current:
        text = capsule.TITLE_TOOLS_PREFIX + "\n" + text
    body = {
        "model": wire["model"],
        "messages": [{"role": "user", "content": [{"type": "text", "text": text}]}],
    }
    classes = []
    assert import_capsule.admit(body, wire, classes) == "title"
    with pytest.raises(ValueError, match="duplicate"):
        import_capsule.admit(body, wire, classes)
    body["messages"][0]["content"][0]["text"] += " unknown suffix"
    with pytest.raises(ValueError):
        import_capsule.classify(body, wire)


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


def ordinary_title(current):
    wire = json.loads((Path(capsule.__file__).parent / "wire.json").read_text())
    payload = capsule.PAYLOAD.replace("\n", " ") if current else capsule.PAYLOAD
    text = wire["title_template"].format(payload=payload)
    if current:
        text = (
            "<tools-used-before-summary>unreadable-tools-used-before-summary</tools-used-before-summary>"
            "\n" + text
        )
    return wire, {
        "model": wire["model"],
        "messages": [{"role": "user", "content": [{"type": "text", "text": text}]}],
    }


@pytest.mark.parametrize("current", [False, True], ids=["original", "observed-title"])
def test_known_title_recipes_preserve_single_admission(current):
    wire, body = ordinary_title(current)
    before = copy.deepcopy(body)
    classes = []
    assert capsule.admit(body, wire, classes) == "title"
    assert body == before and classes == ["title"]
    with pytest.raises(ValueError, match="duplicate request class"):
        capsule.admit(body, wire, classes)
    assert classes == ["title"]


@pytest.mark.parametrize(
    "change",
    [
        "payload",
        "prefix",
        "truncated",
        "separator",
        "suffix",
        "wrapper",
        "model",
        "extra-user",
        "extra-block",
    ],
)
def test_title_compatibility_does_not_accept_other_requests(change):
    wire, body = ordinary_title(True)
    block = body["messages"][0]["content"][0]
    if change == "payload":
        block["text"] = block["text"].replace(capsule.PAYLOAD.replace("\n", " "), "another request")
    elif change == "prefix":
        block["text"] = block["text"].replace(
            "unreadable-tools-used-before-summary", "unknown-tools"
        )
    elif change == "truncated":
        block["text"] = block["text"].replace("</tools-used-before-summary>", "")
    elif change == "separator":
        block["text"] = block["text"].replace(
            "</tools-used-before-summary>\n", "</tools-used-before-summary>\n\n"
        )
    elif change == "suffix":
        block["text"] += " another instruction"
    elif change == "wrapper":
        block["text"] = block["text"].replace("<session>\n", "<session>")
    elif change == "model":
        body["model"] = "unknown-model"
    elif change == "extra-user":
        body["messages"].append(copy.deepcopy(body["messages"][0]))
    else:
        body["messages"][0]["content"].append(copy.deepcopy(block))
    with pytest.raises(ValueError):
        capsule.classify(body, wire)


def test_title_payload_flattening_does_not_apply_to_main(request_case):
    module, wire, body = request_case
    body["messages"][-1]["content"][-1]["text"] = module.PAYLOAD.replace("\n", " ")
    with pytest.raises(ValueError):
        module.classify(body, wire)


@pytest.mark.parametrize("current", [False, True])
@pytest.mark.parametrize("structured", [False, True])
def test_title_reply_honors_only_its_known_requested_format(current, structured):
    wire, body = ordinary_title(current)
    if structured:
        body["output_config"] = {"format": copy.deepcopy(capsule.TITLE_JSON_FORMAT)}
    assert capsule.classify(body, wire) == "title"
    reply = capsule.title_reply(body)
    if structured:
        assert json.loads(reply) == {"title": "Owned fixture"}
    else:
        assert reply == "Owned fixture"


@pytest.mark.parametrize(
    "change",
    ["type", "property", "required", "additional", "numeric-zero", "float-zero", "malformed"],
)
def test_unknown_title_output_schema_is_not_admitted(change):
    wire, body = ordinary_title(True)
    output = {"format": copy.deepcopy(capsule.TITLE_JSON_FORMAT)}
    if change == "type":
        output["format"]["type"] = "unknown-format"
    elif change == "property":
        output["format"]["schema"]["properties"] = {"other": {"type": "string"}}
    elif change == "required":
        output["format"]["schema"]["required"] = []
    elif change == "additional":
        output["format"]["schema"]["additionalProperties"] = True
    elif change == "numeric-zero":
        output["format"]["schema"]["additionalProperties"] = 0
    elif change == "float-zero":
        output["format"]["schema"]["additionalProperties"] = 0.0
    else:
        output = "unknown-config"
    body["output_config"] = output
    classes = []
    with pytest.raises(ValueError, match="title response format"):
        capsule.admit(body, wire, classes)
    assert not classes


def test_title_output_format_never_changes_main_classification(request_case, monkeypatch):
    module, wire, body = request_case
    body["output_config"] = {"format": {"type": "unknown-title-format"}}
    monkeypatch.setattr(capsule, "title_reply", lambda _: pytest.fail("Main used title reply"))
    assert module.classify(body, wire) == "main"


def test_resumed_channel_requires_actual_prior_pair_and_new_notification(request_case):
    module, wire, body = request_case
    if module is not capsule:
        return
    first = copy.deepcopy(body["messages"][0])
    body["messages"] = [
        first,
        {"role": "assistant", "content": capsule.FIXED},
        {
            "role": "user",
            "content": [{"type": "text", "text": capsule.channel_payload(capsule.RESUME_PAYLOAD)}],
        },
    ]
    assert capsule.classify(body, wire) == "resume-main"
    for change in ("prior", "plain", "foreign", "error"):
        wrong = copy.deepcopy(body)
        if change == "prior":
            wrong["messages"][1]["content"] = "wrong prior reply"
        elif change == "plain":
            wrong["messages"][-1]["content"][-1]["text"] = capsule.RESUME_PAYLOAD
        elif change == "foreign":
            wrong["messages"][-1]["content"][-1]["text"] = capsule.channel_payload("foreign")
        else:
            wrong["messages"][-1]["content"].append({"type": "tool_result", "is_error": True})
        with pytest.raises(ValueError):
            capsule.classify(wrong, wire)
    classes = ["main", "title"]
    assert capsule.admit(body, wire, classes) == "resume-main"
    with pytest.raises(ValueError, match="duplicate"):
        capsule.admit(body, wire, classes)


def channel_first_request():
    wire = json.loads((Path(capsule.__file__).parent / "wire.json").read_text())
    content = [
        {
            "type": "text",
            "text": wire["main_context_prefixes"][i] + "\ncontrolled\n</system-reminder>",
        }
        for i in (6, 7)
    ]
    content.append(
        {"type": "text", "text": wire["channel_tool_context_prefix"] + "\n</system-reminder>"}
    )
    content.append({"type": "text", "text": capsule.channel_payload(capsule.PAYLOAD)})
    return wire, {"model": wire["model"], "messages": [{"role": "user", "content": content}]}


def test_exact_observed_channel_first_context_inventory_preserves_literal_admission():
    wire, body = channel_first_request()
    before = copy.deepcopy(body)
    classes = []
    assert capsule.admit(body, wire, classes) == "main"
    assert body == before and classes == ["main"]
    with pytest.raises(ValueError, match="duplicate"):
        capsule.admit(body, wire, classes)


@pytest.mark.parametrize(
    "change",
    [
        "subset",
        "empty",
        "order",
        "duplicate",
        "unknown",
        "truncated",
        "nested",
        "model",
        "payload",
        "feedback",
    ],
)
def test_channel_first_inventory_refuses_other_context_or_payload(change):
    wire, body = channel_first_request()
    content = body["messages"][0]["content"]
    if change == "subset":
        content.pop(0)
    elif change == "empty":
        del content[:2]
    elif change == "order":
        content[0], content[1] = content[1], content[0]
    elif change == "duplicate":
        content.insert(0, copy.deepcopy(content[0]))
    elif change == "unknown":
        content[0]["text"] = "<system-reminder>unknown</system-reminder>"
    elif change == "truncated":
        content[0]["text"] = content[0]["text"].removesuffix("</system-reminder>")
    elif change == "nested":
        content[0]["text"] += "<system-reminder>extra</system-reminder>"
    elif change == "model":
        body["model"] = "unknown"
    elif change == "payload":
        content[-1]["text"] = capsule.channel_payload("another request")
    else:
        content.insert(-1, {"type": "text", "text": "unknown retry feedback"})
    with pytest.raises(ValueError):
        capsule.classify(body, wire)


@pytest.mark.parametrize("imported", [False, True])
def test_channel_history_oracle_preserves_actual_decoder_envelope_and_source(tmp_path, imported):
    from types import SimpleNamespace

    from git_harness.harnesses.claude import history as codec
    from tests.native.claude import controller, import_controller
    from tests.unit.test_claude_channel_history import SID, raw, records

    module = import_controller.base if imported else controller
    payload = import_controller.PAYLOAD if imported else capsule.PAYLOAD
    reply = import_controller.FIXED if imported else capsule.FIXED
    rows = records(tmp_path)
    rows[0]["message"]["content"] = capsule.channel_payload(payload)
    rows[1]["message"]["content"][0]["text"] = reply
    decoded = codec.decode(raw(rows), SID, tmp_path)
    native = SimpleNamespace(harness="claude", session_id=SID)
    module.require_channel_pair(decoded.events, native, payload, reply, source=native)
    assert all(event.content.text != payload for event in decoded.events)


@pytest.mark.parametrize(
    "change",
    [
        "bare",
        "foreign-envelope",
        "payload",
        "reply",
        "order",
        "role",
        "kind",
        "sid",
        "harness",
        "extra",
        "prefix",
        "missing",
        "source",
    ],
)
@pytest.mark.parametrize("imported", [False, True])
def test_channel_history_oracle_refuses_nonliteral_or_foreign_pairs(tmp_path, change, imported):
    from dataclasses import replace
    from types import SimpleNamespace

    from git_harness.harnesses.claude import history as codec
    from git_harness.history import EventKind, MessageContent, Role
    from tests.native.claude import controller, import_controller
    from tests.unit.test_claude_channel_history import SID, raw, records

    module = import_controller.base if imported else controller
    payload = import_controller.PAYLOAD if imported else capsule.PAYLOAD
    reply = import_controller.FIXED if imported else capsule.FIXED
    rows = records(tmp_path)
    rows[0]["message"]["content"] = capsule.channel_payload(payload)
    rows[1]["message"]["content"][0]["text"] = reply
    events = list(codec.decode(raw(rows), SID, tmp_path).events)
    if change in {"bare", "foreign-envelope", "payload"}:
        text = {
            "bare": payload,
            "foreign-envelope": capsule.channel_payload(payload).replace(
                'source="git-harness"', 'source="foreign"'
            ),
            "payload": capsule.channel_payload("another message"),
        }[change]
        events[0] = replace(events[0], content=MessageContent(text))
    elif change == "reply":
        events[1] = replace(events[1], content=MessageContent("another reply"))
    elif change == "order":
        events.reverse()
    elif change == "role":
        events[0] = replace(events[0], role=Role.ASSISTANT)
    elif change == "kind":
        events[0] = replace(events[0], kind=EventKind.TOOL_CALL)
    elif change in {"sid", "harness"}:
        field = "session_id" if change == "sid" else "harness"
        events[0] = replace(
            events[0], provenance=replace(events[0].provenance, **{field: "foreign"})
        )
    elif change == "extra":
        events.append(events[1])
    elif change == "missing":
        events = []
    with pytest.raises(AssertionError):
        module.require_channel_pair(
            events,
            SimpleNamespace(harness="claude", session_id=SID),
            payload,
            reply,
            source=None
            if change == "source"
            else SimpleNamespace(harness="claude", session_id=SID),
            prefix_matches=change != "prefix",
        )


def test_private_canonical_comparison_survives_existing_retainer_cleanup_and_stays_private(
    tmp_path,
):
    import tempfile
    from types import SimpleNamespace

    from git_harness.harnesses.claude import history as codec
    from scripts.run_native import retain_private_evidence
    from tests.native.claude import controller
    from tests.support.native_isolation import record_failure
    from tests.unit.test_claude_channel_history import SID, raw, records

    with tempfile.TemporaryDirectory(dir=tmp_path) as folder:
        output = Path(folder) / "claude-evidence"
        output.mkdir()
        rows = records(tmp_path)
        rows[0]["message"]["content"] = capsule.channel_payload(capsule.PAYLOAD)
        rows[1]["message"]["content"][0]["text"] = capsule.FIXED
        events = codec.decode(raw(rows), SID, tmp_path).events
        native = SimpleNamespace(harness="claude", session_id=SID)
        controller.require_channel_pair(
            events, native, capsule.PAYLOAD, capsule.FIXED, source=native, output=output
        )
        assert not (output / "canonical-comparison.private.json").exists()
        with pytest.raises(AssertionError):
            controller.require_channel_pair(
                events,
                native,
                capsule.PAYLOAD,
                capsule.FIXED,
                source=SimpleNamespace(harness="claude", session_id="foreign"),
                output=output,
            )
        private = (output / "canonical-comparison.private.json").read_bytes()
        vector = json.loads(private)
        assert vector["actual_count"] == vector["expected_count"] == 2
        assert vector["source_matches"] is False
        assert SID.encode() not in private and capsule.PAYLOAD.encode() not in private
        assert capsule.FIXED.encode() not in private
        public = record_failure(output, "claude-ordinary", {"error_type": "AssertionError"})
        assert "canonical-comparison" not in json.dumps(public)
        retained = tmp_path / "retained.private"
        retain_private_evidence(Path(folder), retained)
    assert (retained / "claude-evidence/canonical-comparison.private.json").read_bytes() == private


def test_private_comparison_write_error_preserves_exact_primary_assertion(tmp_path, monkeypatch):
    import sys
    from types import SimpleNamespace

    from git_harness.harnesses.claude import history as codec
    from tests.native.claude import controller
    from tests.unit.test_claude_channel_history import SID, raw, records

    rows = records(tmp_path)
    rows[0]["message"]["content"] = capsule.channel_payload(capsule.PAYLOAD)
    rows[1]["message"]["content"][0]["text"] = capsule.FIXED
    events = codec.decode(raw(rows), SID, tmp_path).events
    native = SimpleNamespace(harness="claude", session_id=SID)
    observed = []

    def refuse_write(*args, **kwargs):
        observed.append(sys.exc_info()[1])
        raise PermissionError("synthetic private observer error")

    monkeypatch.setattr(Path, "write_text", refuse_write)
    with pytest.raises(AssertionError) as captured:
        controller.require_channel_pair(
            events, native, "wrong payload", capsule.FIXED, source=native, output=tmp_path
        )
    assert observed == [captured.value]


@pytest.mark.parametrize(
    "mode", ["none", "early", "nonzero", "false-zero", "missing", "prefix", "sid", "cleared-sid"]
)
def test_closed_checkpoint_requires_normal_exit_and_captured_original_sid(
    tmp_path, monkeypatch, mode
):
    from dataclasses import replace
    from types import SimpleNamespace

    from git_harness.harnesses.claude import history as codec
    from tests.native.claude import controller
    from tests.unit.test_claude_channel_history import ASSISTANT, SID, raw, records

    rows = records(tmp_path)
    rows[0]["message"]["content"] = capsule.channel_payload(capsule.PAYLOAD)
    rows[1]["message"]["content"][0]["text"] = capsule.FIXED
    resumed = copy.deepcopy(rows)
    resumed[0].update(uuid="37000000-0000-4000-8000-000000000003", parentUuid=ASSISTANT)
    resumed[0]["message"]["content"] = capsule.channel_payload(capsule.RESUME_PAYLOAD)
    resumed[1].update(uuid="37000000-0000-4000-8000-000000000004", parentUuid=resumed[0]["uuid"])
    resumed[1]["message"]["content"][0]["text"] = capsule.RESUME_FIXED
    events = codec.decode(raw(rows + resumed), SID, tmp_path).events
    prefix = events[:2]
    source = SimpleNamespace(harness="claude", session_id="foreign" if mode == "sid" else SID)
    snapshot = SimpleNamespace(events=events, source=source)
    if mode == "missing":
        snapshot.events = prefix
    elif mode == "prefix":
        snapshot.events = (
            replace(events[0], content=replace(events[0].content, text="changed")),
            *events[1:],
        )
    code = (
        None
        if mode == "early"
        else 5
        if mode == "nonzero"
        else False
        if mode == "false-zero"
        else 0
    )
    case = SimpleNamespace(
        phase="resume",
        state={"normal_core_exit": {"resume": code}},
        target=object(),
        output=tmp_path,
    )
    reads = []
    monkeypatch.setattr(
        controller,
        "HistoryStore",
        lambda target: SimpleNamespace(snapshot=lambda: reads.append(target) or snapshot),
    )
    monkeypatch.setattr(
        controller,
        "native_session",
        lambda *args: pytest.fail("must not borrow current cleared SID"),
    )
    captured = SimpleNamespace(
        harness="claude", session_id="current-after-clear" if mode == "cleared-sid" else SID
    )
    if mode == "none":
        assert (
            controller.Scenario.checkpoint_closed_channel(
                case, captured, capsule.RESUME_PAYLOAD, capsule.RESUME_FIXED, prefix=prefix
            )
            is snapshot
        )
    else:
        with pytest.raises(AssertionError):
            controller.Scenario.checkpoint_closed_channel(
                case, captured, capsule.RESUME_PAYLOAD, capsule.RESUME_FIXED, prefix=prefix
            )
    assert reads == ([] if mode in {"early", "nonzero", "false-zero"} else [case.target])


@pytest.mark.parametrize("title", [False, True])
@pytest.mark.parametrize("resume_title", [False, True])
def test_two_required_channel_turns_allow_only_finite_optional_title_calls(title, resume_title):
    classes = [
        "main",
        *(["title"] if title else []),
        "resume-main",
        *(["resume-title"] if resume_title else []),
    ]
    capsule.require_channel_requests(classes, len(classes))


@pytest.mark.parametrize(
    "classes,count",
    [
        (["main"], 1),
        (["resume-main", "title"], 2),
        (["main", "title"], 2),
        (["main", "resume-main", "main"], 3),
        (["main", "resume-main", "title", "title"], 4),
        (["main", "resume-main", "unknown"], 3),
        (["resume-main", "main"], 2),
        (["main", "resume-main"], 3),
        (["main", "resume-main"], False),
    ],
)
def test_request_inventory_refuses_missing_foreign_duplicate_or_unrecorded_calls(classes, count):
    with pytest.raises(AssertionError):
        capsule.require_channel_requests(classes, count)
