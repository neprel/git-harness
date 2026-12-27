"""Latest ToolSearch reminder in fixed mocks; payload and prior context stay exact."""

import copy
import json
from pathlib import Path

import pytest

from tests.native.claude import capsule, import_capsule


@pytest.fixture(autouse=True)
def synthetic_native_envelope(monkeypatch):
    # Controlled Native boundary only. Legacy Channel graph rows below still
    # exercise the historical codec; actual Inbox bytes have a private replay.
    monkeypatch.setattr(
        capsule, "inbox_user", lambda text, payload: text == capsule.channel_payload(payload)
    )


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


def test_exact_ordered_date_attribution_variant_preserves_one_admission(request_case):
    module, wire, body = request_case
    content = body["messages"][-1]["content"]
    body["messages"][-1]["content"] = [content[6], content[7], content[-1]]
    before = copy.deepcopy(body)
    classes = []
    assert module.admit(body, wire, classes) == "main"
    assert body == before and classes == ["main"]
    with pytest.raises(ValueError, match="duplicate"):
        module.admit(body, wire, classes)


@pytest.mark.parametrize(
    "change",
    ["subset", "order", "duplicate", "unclosed", "unknown", "model", "payload", "prior", "type"],
)
def test_short_inventory_cannot_relax_other_context_or_payload(request_case, change):
    module, wire, body = request_case
    content = body["messages"][-1]["content"]
    content[:] = [content[6], content[7], content[-1]]
    if change == "subset":
        del content[0]
    elif change == "order":
        content[0], content[1] = content[1], content[0]
    elif change == "duplicate":
        content.insert(0, copy.deepcopy(content[0]))
    elif change == "unclosed":
        content[0]["text"] = content[0]["text"].removesuffix("</system-reminder>")
    elif change == "unknown":
        content[0]["text"] = "<system-reminder>unknown</system-reminder>"
    elif change == "model":
        body["model"] = "unknown-model"
    elif change == "payload":
        content[-1]["text"] += " changed"
    elif change == "prior":
        if module is import_capsule:
            body["messages"][0]["content"] += " changed"
        else:
            body["messages"].insert(0, {"role": "user", "content": "foreign prior"})
    else:
        content[0]["type"] = "image"
    with pytest.raises(ValueError):
        module.classify(body, wire)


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
    state = {}
    with pytest.raises(AssertionError) as refused:
        module.require_channel_pair(
            events,
            SimpleNamespace(harness="claude", session_id=SID),
            payload,
            reply,
            source=None
            if change == "source"
            else SimpleNamespace(harness="claude", session_id=SID),
            prefix_matches=change != "prefix",
            state=state,
        )
    expected_predicate = (
        "Inbox USER envelope"
        if change in {"bare", "foreign-envelope", "payload", "order", "missing"}
        else "saved source identity"
        if change == "source"
        else "saved prior prefix"
        if change == "prefix"
        else "exact saved pair"
    )
    assert str(refused.value) == expected_predicate
    from tests.native.claude.failure_projection import closed_channel_wait

    facts = closed_channel_wait(state)["observation"]
    assert type(facts["pair_event_count"]) is int and facts["pair_event_count"] == len(events)
    assert type(facts["pair_first_message"]) is bool
    assert type(facts["pair_first_user"]) is bool
    assert facts["envelope_payload_once"] is (bool(events) and change not in {"payload", "order"})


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
        assert (output / "canonical-comparison.private.json").stat().st_mode & 0o777 == 0o600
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

    monkeypatch.setattr(controller, "atomic_json", refuse_write)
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
    elif mode == "sid":
        snapshot.events = (
            *events[:2],
            *(
                replace(event, provenance=replace(event.provenance, session_id="foreign"))
                for event in events[2:]
            ),
        )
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
        raising=False,
    )
    captured = SimpleNamespace(
        harness="claude", session_id="current-after-clear" if mode == "cleared-sid" else SID
    )
    if mode == "none":
        assert (
            controller.Scenario.closed_channel_history(
                case,
                captured,
                capsule.RESUME_PAYLOAD,
                capsule.RESUME_FIXED,
                baseline=SimpleNamespace(events=prefix),
            )
            is snapshot
        )
    else:
        with pytest.raises(AssertionError):
            controller.Scenario.closed_channel_history(
                case,
                captured,
                capsule.RESUME_PAYLOAD,
                capsule.RESUME_FIXED,
                baseline=SimpleNamespace(events=prefix),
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


def closed_native_capture_case(root):
    from dataclasses import replace

    from git_harness.harnesses.claude import history as codec
    from git_harness.harnesses.claude import read_context, storage
    from git_harness.history import HistorySnapshot, SessionCheckpoint, SourceIdentity
    from git_harness.processes import ProcessIdentity
    from git_harness.session import NativeSession, RuntimeOwner
    from tests.unit.test_claude_channel_history import ASSISTANT, SID, raw, records

    root = root / "capture-case"
    root.mkdir()
    home, cwd, output = root / "profile", root / "work", root / "evidence"
    for folder in (home, cwd, output):
        folder.mkdir()
    native = NativeSession(
        "claude",
        SID,
        cwd,
        owner=RuntimeOwner("synthetic", ProcessIdentity(900001, 1.0)),
    )
    native = replace(
        native, history_context=read_context.encode(native, home, client_version="synthetic")
    )
    rows = records(cwd)
    rows[0]["message"]["content"] = capsule.channel_payload(capsule.PAYLOAD)
    rows[1]["message"]["content"][0]["text"] = capsule.FIXED
    first = codec.decode(raw(rows), SID, cwd)
    resumed = copy.deepcopy(rows)
    resumed[0].update(uuid="37000000-0000-4000-8000-000000000003", parentUuid=ASSISTANT)
    resumed[0]["message"]["content"] = capsule.channel_payload(capsule.RESUME_PAYLOAD)
    resumed[1].update(uuid="37000000-0000-4000-8000-000000000004", parentUuid=resumed[0]["uuid"])
    resumed[1]["message"]["content"][0]["text"] = capsule.RESUME_FIXED
    data = raw(rows + resumed)
    full = codec.decode(data, SID, cwd)
    source = SourceIdentity("claude", SID)
    baseline = HistorySnapshot(1, 1, first.events, (), source, {}, ())
    baseline = replace(
        baseline,
        sessions={
            source.key: SessionCheckpoint(
                source, first.cursor, baseline.boundary, history_context=native.history_context
            )
        },
    )
    # Controlled missing suffix/later cursor, not a claimed Native failure cause.
    current = replace(
        baseline,
        generation=2,
        sessions={
            source.key: SessionCheckpoint(
                source, full.cursor, baseline.boundary, history_context=native.history_context
            )
        },
    )
    path = home / storage._relative({}, cwd, SID)
    path.parent.mkdir(parents=True)
    path.write_bytes(data)
    return native, baseline, current, full, path, output


def test_selected_native_failure_capture_precedes_cleanup_and_replays_without_provider_data(
    tmp_path, monkeypatch
):
    import tempfile
    from dataclasses import asdict
    from types import SimpleNamespace

    from git_harness.harnesses.claude import history as codec
    from git_harness.history import NativeCursor
    from scripts.run_native import retain_private_evidence
    from tests.native.claude import controller
    from tests.support.native_isolation import record_failure

    with tempfile.TemporaryDirectory(dir=tmp_path) as directory:
        native, baseline, current, full, path, output = closed_native_capture_case(Path(directory))
        from dataclasses import replace

        from git_harness.history import SessionCheckpoint, SourceIdentity

        foreign = SourceIdentity("claude", "37000000-0000-4000-8000-000000000009")
        current = replace(
            current,
            sessions={
                **current.sessions,
                foreign.key: SessionCheckpoint(
                    foreign,
                    replace(full.cursor, session_id=foreign.session_id),
                    baseline.boundary,
                    history_context="DO_NOT_CAPTURE_SIBLING_CONTEXT",
                ),
            },
        )
        (path.parent / "foreign-session.jsonl").write_text("DO_NOT_CAPTURE_SIBLING")
        (path.parents[2] / ".claude.json").write_text("DO_NOT_CAPTURE_AUTH_PROFILE")
        case = SimpleNamespace(
            phase="resume",
            state={"normal_core_exit": {"resume": 0}},
            target=object(),
            home=path.parents[2],
            output=output,
        )
        monkeypatch.setattr(
            controller, "HistoryStore", lambda target: SimpleNamespace(snapshot=lambda: current)
        )
        monkeypatch.setattr(controller, "process_alive", lambda identity: False)
        with pytest.raises(AssertionError):
            controller.Scenario.closed_channel_history(
                case, native, capsule.RESUME_PAYLOAD, capsule.RESUME_FIXED, baseline=baseline
            )
        bundle = output / "closed-native-history.private"
        assert {p.name for p in bundle.iterdir()} == {"native.jsonl", "basis.json"}
        assert (bundle / "native.jsonl").read_bytes() == path.read_bytes()
        assert case.state["failure_observation"]["native_candidate_count"] == 1
        assert case.state["failure_observation"]["native_candidate_birth_present"] is False
        basis = json.loads((bundle / "basis.json").read_text())
        assert basis["baseline"]["checkpoint"]["cursor"] == asdict(
            baseline.sessions[current.source.key].cursor
        )
        assert basis["current"]["checkpoint"]["cursor"] == asdict(
            current.sessions[current.source.key].cursor
        )
        assert "events" not in basis["current"] and "sessions" not in basis["current"]
        packed = b"".join(p.read_bytes() for p in bundle.iterdir())
        assert b"DO_NOT_CAPTURE" not in packed
        assert all(p.stat().st_mode & 0o077 == 0 for p in bundle.iterdir())
        public = record_failure(output, "claude-ordinary", {"error_type": "AssertionError"})
        assert "closed-native-history" not in json.dumps(public)
        retained = tmp_path / "retained.private"
        retain_private_evidence(output, retained)
    copied = retained / "closed-native-history.private"
    basis = json.loads((copied / "basis.json").read_text())
    raw = (copied / "native.jsonl").read_bytes()
    baseline_cursor = NativeCursor(**basis["baseline"]["checkpoint"]["cursor"])
    current_cursor = NativeCursor(**basis["current"]["checkpoint"]["cursor"])
    # Python-only diagnostic separation: full vs each genuine indexed cursor.
    assert len(codec.decode(raw, native.session_id, native.launch_directory).events) == 4
    assert (
        len(codec.decode(raw, native.session_id, native.launch_directory, baseline_cursor).events)
        == 2
    )
    assert not codec.decode(raw, native.session_id, native.launch_directory, current_cursor).events


def test_successful_closed_pair_does_not_read_or_copy_native_evidence(tmp_path, monkeypatch):
    from dataclasses import replace
    from types import SimpleNamespace

    from tests.native.claude import controller

    native, baseline, current, full, path, output = closed_native_capture_case(tmp_path)
    complete = replace(current, events=full.events)
    case = SimpleNamespace(
        phase="resume",
        state={"normal_core_exit": {"resume": 0}},
        target=object(),
        home=path.parents[2],
        output=output,
    )
    monkeypatch.setattr(
        controller, "HistoryStore", lambda target: SimpleNamespace(snapshot=lambda: complete)
    )
    monkeypatch.setattr(
        controller,
        "retain_closed_native_history",
        lambda *args: pytest.fail("success captured native data"),
    )
    assert (
        controller.Scenario.closed_channel_history(
            case, native, capsule.RESUME_PAYLOAD, capsule.RESUME_FIXED, baseline=baseline
        )
        is complete
    )
    assert not (output / "closed-native-history.private").exists()


@pytest.mark.parametrize(
    "failure", ["missing", "oversize", "alias", "short-read", "changed", "live"]
)
def test_unavailable_or_unstable_selected_native_file_is_not_copied(tmp_path, monkeypatch, failure):
    from contextlib import contextmanager
    from types import SimpleNamespace

    from git_harness.harnesses.claude import storage
    from tests.native.claude import controller

    native, baseline, current, _, path, output = closed_native_capture_case(tmp_path)
    monkeypatch.setattr(controller, "process_alive", lambda identity: failure == "live")
    if failure == "missing":
        path.unlink()
    elif failure == "oversize":
        path.write_bytes(b"x" * (4 * 1024 * 1024 + 1))
    elif failure == "alias":
        foreign = path.with_name("foreign.jsonl")
        foreign.write_text("DO_NOT_COPY")
        path.unlink()
        path.symlink_to(foreign)
    elif failure == "short-read":
        original = storage._regular_file

        @contextmanager
        def short_read(selected):
            with original(selected) as stream:
                yield SimpleNamespace(
                    fileno=stream.fileno, read=lambda size: stream.read(size)[:-1]
                )

        monkeypatch.setattr(storage, "_regular_file", short_read)
    elif failure == "changed":
        original = Path.stat

        def changed(selected, *args, **kwargs):
            info = original(selected, *args, **kwargs)
            if selected == path:
                return SimpleNamespace(
                    st_dev=info.st_dev,
                    st_ino=info.st_ino,
                    st_size=info.st_size,
                    st_mtime_ns=info.st_mtime_ns + 1,
                )
            return info

        monkeypatch.setattr(Path, "stat", changed)
    state = {}
    controller.retain_closed_native_history(
        native,
        current,
        baseline,
        path.parents[2],
        output,
        payload=capsule.RESUME_PAYLOAD,
        state=state,
    )
    assert not state.get("failure_observation")
    bundle = output / "closed-native-history.private"
    assert not (bundle / "native.jsonl").exists()
    assert json.loads((bundle / "basis.json").read_text())["native_read_error_type"]


def test_failed_native_capture_preserves_exact_primary_and_missing_baseline_is_not_invented(
    tmp_path, monkeypatch
):
    import sys
    from types import SimpleNamespace

    from tests.native.claude import controller

    native, baseline, current, _, path, output = closed_native_capture_case(tmp_path)
    case = SimpleNamespace(
        phase="resume",
        state={"normal_core_exit": {"resume": 0}},
        target=object(),
        home=path.parents[2],
        output=output,
    )
    monkeypatch.setattr(
        controller, "HistoryStore", lambda target: SimpleNamespace(snapshot=lambda: current)
    )
    seen = []

    def failed_capture(*args, **kwargs):
        assert kwargs["payload"] == capsule.RESUME_PAYLOAD and kwargs["state"] is case.state
        seen.append(sys.exc_info()[1])
        raise PermissionError("synthetic capture write failure")

    actual = controller.retain_closed_native_history
    monkeypatch.setattr(controller, "retain_closed_native_history", failed_capture)
    with pytest.raises(AssertionError) as captured:
        controller.Scenario.closed_channel_history(
            case, native, capsule.RESUME_PAYLOAD, capsule.RESUME_FIXED, baseline=baseline
        )
    assert seen == [captured.value]
    monkeypatch.setattr(controller, "process_alive", lambda identity: False)
    actual(native, current, None, path.parents[2], output)
    assert (
        json.loads((output / "closed-native-history.private/basis.json").read_text())["baseline"]
        is None
    )


def test_fresh_exit_flag_cannot_authorize_resumed_failure_capture(tmp_path, monkeypatch):
    from types import SimpleNamespace

    from tests.native.claude import controller

    case = SimpleNamespace(phase="resume", state={"normal_core_exit": {"fresh": 0}})
    monkeypatch.setattr(
        controller, "HistoryStore", lambda *args: pytest.fail("stale phase read storage")
    )
    monkeypatch.setattr(
        controller,
        "retain_closed_native_history",
        lambda *args: pytest.fail("stale phase captured"),
    )
    with pytest.raises(AssertionError, match="actual normal Core exit"):
        controller.Scenario.closed_channel_history(case, object(), "payload", "reply")


def chronological_closed_pair_case(tmp_path, different_source=False):
    from dataclasses import replace
    from types import SimpleNamespace

    from git_harness.harnesses.base import ReadHistoryRequest
    from git_harness.harnesses.claude import read_context, storage
    from git_harness.harnesses.claude.adapter import Adapter
    from git_harness.history import HistoryStore, SourceIdentity
    from git_harness.session import NativeSession, Target
    from tests.unit.test_claude_channel_history import ASSISTANT, SID, raw, records

    root = tmp_path.resolve() / "chronological-control"
    root.mkdir()
    home, cwd, output = (root / name for name in ("home", "work", "evidence"))
    for folder in (home, cwd, output):
        folder.mkdir()
    native = NativeSession("claude", SID, cwd)
    path = home / storage._relative({}, cwd, SID)
    path.parent.mkdir(parents=True)
    native = replace(native, history_path=path, history_context=read_context.encode(native, home))
    rows = records(cwd)
    rows[0]["message"]["content"] = capsule.channel_payload(capsule.PAYLOAD)
    rows[1]["message"]["content"][0]["text"] = capsule.FIXED
    rows[0]["timestamp"] = "2026-12-01T12:00:00Z"
    rows[1]["timestamp"] = "2026-12-01T12:00:01Z"
    path.write_bytes(raw(rows))
    original = path.read_bytes()
    target = Target(cwd / "agent.json", cwd)
    store = HistoryStore(target)
    store.enable(timeout=2)
    first = Adapter().read_history(ReadHistoryRequest(native, 2))
    with store.writer(timeout=2) as writer:
        writer.collect(SourceIdentity("claude", SID), first.events, losses=first.losses)
    baseline = store.snapshot()
    resumed = copy.deepcopy(rows)
    resumed[0].update(
        uuid="37000000-0000-4000-8000-000000000003",
        parentUuid=ASSISTANT,
        timestamp="2025-12-01T12:00:00Z",
    )
    resumed[0]["message"]["content"] = capsule.channel_payload(capsule.RESUME_PAYLOAD)
    resumed[1].update(
        uuid="37000000-0000-4000-8000-000000000004",
        parentUuid=resumed[0]["uuid"],
        timestamp="2025-12-01T12:00:01Z",
    )
    resumed[1]["message"]["content"][0]["text"] = capsule.RESUME_FIXED
    if different_source:
        receiving = "47000000-0000-4000-8000-000000000001"
        for row in resumed:
            row["sessionId"] = receiving
        resumed[0]["parentUuid"] = None
        native = NativeSession("claude", receiving, cwd)
        selected = home / storage._relative({}, cwd, receiving)
        selected.write_bytes(raw(resumed))
        native = replace(
            native, history_path=selected, history_context=read_context.encode(native, home)
        )
    else:
        path.write_bytes(original + raw(resumed))
        selected = path
    selected_bytes = selected.read_bytes()
    readback = Adapter().read_history(ReadHistoryRequest(native, 2))
    with store.writer(timeout=2) as writer:
        writer.collect(
            SourceIdentity("claude", native.session_id), readback.events, losses=readback.losses
        )
    current = store.snapshot()
    assert current.events[: len(baseline.events)] != baseline.events
    assert len(current.events) == len(baseline.events) + 2
    assert all(event in current.events for event in baseline.events)
    assert path.read_bytes().startswith(original) and selected.read_bytes() == selected_bytes
    case = SimpleNamespace(
        phase="resume",
        state={"normal_core_exit": {"resume": 0}},
        target=target,
        output=output,
        home=home,
    )
    return SimpleNamespace(
        case=case,
        baseline=baseline,
        current=current,
        native=native,
        path=selected,
        native_bytes=selected_bytes,
    )


@pytest.mark.parametrize("different_source", [False, True])
def test_owning_file_core_union_qualifies_pair_by_identity_not_common_tail(
    tmp_path, monkeypatch, different_source
):
    from tests.native.claude import controller

    value = chronological_closed_pair_case(tmp_path, different_source)
    if different_source:
        assert value.current.source.session_id != value.native.session_id
    monkeypatch.setattr(
        controller,
        "retain_closed_native_history",
        lambda *args: pytest.fail("successful union copied Native evidence"),
    )
    actual = controller.Scenario.closed_channel_history(
        value.case,
        value.native,
        capsule.RESUME_PAYLOAD,
        capsule.RESUME_FIXED,
        baseline=value.baseline,
    )
    assert actual.events == value.current.events
    assert value.path.read_bytes() == value.native_bytes
    assert not tuple(value.case.output.iterdir())


@pytest.mark.parametrize(
    "damage", ["missing", "mutation", "duplicate", "extra", "source", "content", "order"]
)
def test_identity_pair_keeps_independent_preservation_and_receiving_refusals(
    tmp_path, monkeypatch, damage
):
    from dataclasses import replace
    from types import SimpleNamespace

    from git_harness.history import MessageContent, canonical_event_id
    from tests.native.claude import controller

    value = chronological_closed_pair_case(tmp_path)
    events = value.current.events
    prior_id = value.baseline.events[0].event_id
    if damage == "missing":
        events = tuple(event for event in events if event.event_id != prior_id)
    elif damage == "mutation":
        events = tuple(
            replace(event, content=MessageContent("PRIVATE_MUTATION"))
            if event.event_id == prior_id
            else event
            for event in events
        )
    elif damage == "duplicate":
        events = (*events, events[0])
    elif damage == "extra":
        origin = replace(
            events[0].provenance, source_id="57000000-0000-4000-8000-000000000001", record_index=9
        )
        events = (
            *events,
            replace(events[0], event_id=canonical_event_id(origin), provenance=origin),
        )
    elif damage == "source":
        origin = replace(events[0].provenance, session_id="foreign")
        events = (
            replace(events[0], event_id=canonical_event_id(origin), provenance=origin),
            *events[1:],
        )
    elif damage == "content":
        events = (
            events[0],
            replace(events[1], content=MessageContent("PRIVATE_WRONG_REPLY")),
            *events[2:],
        )
    else:
        events = tuple(reversed(events))
    damaged = replace(value.current, events=events)
    monkeypatch.setattr(
        controller, "HistoryStore", lambda target: SimpleNamespace(snapshot=lambda: damaged)
    )
    monkeypatch.setattr(controller, "retain_closed_native_history", lambda *args: None)
    with pytest.raises(AssertionError):
        controller.Scenario.closed_channel_history(
            value.case,
            value.native,
            capsule.RESUME_PAYLOAD,
            capsule.RESUME_FIXED,
            baseline=value.baseline,
        )
    private = value.case.output / "canonical-comparison.private.json"
    assert private.stat().st_mode & 0o777 == 0o600
    assert len(json.loads(private.read_bytes())["prior_events"]) == 2
    assert value.path.read_bytes() == value.native_bytes
    from tests.support.native_isolation import record_failure

    public = record_failure(value.case.output, "claude-ordinary", {"controller": value.case.state})
    assert "PRIVATE" not in json.dumps(public) and value.native.session_id not in json.dumps(public)
    facts = public["observation"]
    assert facts["history_prior_count"] == 2
    assert facts["history_current_count"] == len(events)
    assert facts["history_new_count"] == len(
        [
            event
            for event in events
            if event.event_id not in {row.event_id for row in value.baseline.events}
        ]
    )
    assert facts["history_prior_retained"] is (damage not in {"missing", "mutation"})


def test_actual_closed_guard_records_zero_new_without_changing_cardinality(tmp_path, monkeypatch):
    from tests.native.claude import controller
    from tests.support.native_isolation import record_failure

    value = chronological_closed_pair_case(tmp_path)
    monkeypatch.setattr(controller, "retain_closed_native_history", lambda *args: None)
    with pytest.raises(AssertionError, match="exact two new identities"):
        controller.Scenario.closed_channel_history(
            value.case,
            value.native,
            capsule.RESUME_PAYLOAD,
            capsule.RESUME_FIXED,
            baseline=value.current,
        )
    facts = record_failure(value.case.output, "claude-ordinary", {"controller": value.case.state})[
        "observation"
    ]
    assert facts["history_current_count"] == facts["history_prior_count"] == 4
    assert facts["history_new_count"] == 0 and type(facts["history_new_count"]) is int
    assert facts["history_prior_retained"] is True and facts["history_chronological"] is True
    assert value.path.read_bytes() == value.native_bytes


@pytest.mark.parametrize(
    "shape",
    [
        "numeric",
        "opaque",
        "missing",
        "nonstring",
        "empty",
        "nul",
        "blocks",
        "foreign",
        "multiple",
        "near-family",
    ],
)
def test_selected_retained_user_predicates_do_not_depend_on_codec_admission(
    tmp_path, monkeypatch, shape
):
    from tests.native.claude import controller, failure_projection
    from tests.support.native_isolation import record_failure

    native, baseline, current, _, path, output = closed_native_capture_case(tmp_path)
    row = json.loads(path.read_bytes().splitlines()[0])
    row.update(
        type="user",
        isMeta=True,
        turnOrigin="peer",
        promptSource="system",
        origin={
            "kind": "peer",
            "from": "PRIVATE_SENDER",
            "verifiedPeerPid": 12,
            "verifiedPeerProcStart": "12345",
        },
        message={"role": "user", "content": "PRIVATE_PREFIX" + capsule.RESUME_PAYLOAD},
    )
    if shape == "opaque":
        row["origin"]["verifiedPeerProcStart"] = "PRIVATE_OPAQUE_START"
    elif shape == "missing":
        row["origin"].pop("verifiedPeerProcStart")
    elif shape == "nonstring":
        row["origin"]["verifiedPeerProcStart"] = 12
    elif shape == "empty":
        row["origin"]["verifiedPeerProcStart"] = ""
    elif shape == "nul":
        row["origin"]["verifiedPeerProcStart"] = "PRIVATE\0START"
    elif shape == "blocks":
        row["message"]["content"] = [{"type": "text", "text": capsule.RESUME_PAYLOAD}]
    elif shape == "foreign":
        row["sessionId"] = "foreign-selected-SID"
    elif shape == "near-family":
        row["isMeta"] = False
        row["origin"].update(kind="other", verifiedPeerPid=True, **{"from": ""})
        row["isSidechain"] = True
    rows = [row, copy.deepcopy(row)] if shape == "multiple" else [row]
    raw = b"".join(json.dumps(value).encode() + b"\n" for value in rows)
    path.write_bytes(raw)
    monkeypatch.setattr(controller, "process_alive", lambda _: False)
    state = {}
    controller.retain_closed_native_history(
        native,
        current,
        baseline,
        path.parents[2],
        output,
        payload=capsule.RESUME_PAYLOAD,
        state=state,
    )
    assert (output / "closed-native-history.private/native.jsonl").read_bytes() == raw
    facts = state["failure_observation"]
    count = 0 if shape == "foreign" else 2 if shape == "multiple" else 1
    assert facts["native_candidate_count"] == count
    assert type(facts["native_candidate_count"]) is int
    assert facts["native_candidate_user_count"] == count
    assert facts["native_candidate_assistant_count"] == facts["native_candidate_other_count"] == 0
    assert facts["native_candidate_duplicate_uuid"] is (shape == "multiple")
    if count != 1:
        assert "native_candidate_birth_present" not in facts
    else:
        assert all(type(value) is int for key, value in facts.items() if key.endswith("_count"))
        assert all(
            type(value) is bool for key, value in facts.items() if not key.endswith("_count")
        )
        assert facts["native_candidate_birth_present"] is (shape != "missing")
        assert facts["native_candidate_birth_string"] is (shape not in {"missing", "nonstring"})
        assert facts["native_candidate_birth_nonempty"] is (
            shape not in {"missing", "nonstring", "empty"}
        )
        assert facts["native_candidate_birth_decimal"] is (
            shape not in {"opaque", "missing", "nonstring", "empty", "nul"}
        )
        assert facts["native_candidate_birth_nul_free"] is (
            shape not in {"missing", "nonstring", "nul"}
        )
        assert facts["native_candidate_content_string"] is (shape != "blocks")
        assert facts["native_candidate_meta"] is (shape != "near-family")
        assert facts["native_candidate_peer"] is (shape != "near-family")
        assert facts["native_candidate_pid_valid"] is (shape != "near-family")
        assert facts["native_candidate_sidechain"] is (shape == "near-family")
    for case in ("claude-ordinary", "claude-channels"):
        public = record_failure(output, case, {"controller": state})
        assert public["observation"] == facts
        rendered = json.dumps(public)
        assert "PRIVATE" not in rendered and capsule.RESUME_PAYLOAD not in rendered
        assert native.session_id not in rendered and str(path) not in rendered
    from tests.unit.test_claude_failure_stdout import emit, fact

    row = fact()
    row["observation"] = facts
    stdout = json.loads(emit(monkeypatch, [row]))["native_failure_facts"][0]["observation"]
    assert all(stdout[key] == value for key, value in facts.items())
    assert (
        failure_projection.closed_channel_wait(
            {"failure_observation": {"native_candidate_count": True, "native_candidate_user": 1}}
        )
        == {}
    )
    assert path.read_bytes() == raw


@pytest.mark.parametrize("damage", ["malformed", "duplicate", "truncated"])
def test_retained_user_diagnostic_errors_do_not_replace_original_guard(
    tmp_path, monkeypatch, damage
):
    from tests.native.claude import controller

    native, baseline, current, _, path, output = closed_native_capture_case(tmp_path)
    raw = path.read_bytes()
    if damage == "malformed":
        raw = b"{malformed}\n"
    elif damage == "duplicate":
        raw = b'{"sessionId":"one","sessionId":"two"}\n'
    else:
        raw = raw[:-1]
    path.write_bytes(raw)
    monkeypatch.setattr(controller, "process_alive", lambda _: False)
    state = {}
    controller.retain_closed_native_history(
        native,
        current,
        baseline,
        path.parents[2],
        output,
        payload=capsule.RESUME_PAYLOAD,
        state=state,
    )
    assert not state.get("failure_observation")
    assert (output / "closed-native-history.private/native.jsonl").read_bytes() == raw
    assert path.read_bytes() == raw


def test_candidate_observer_failure_preserves_closed_history_primary(tmp_path, monkeypatch):
    from types import SimpleNamespace

    from tests.native.claude import controller

    native, baseline, current, _, path, output = closed_native_capture_case(tmp_path)
    case = SimpleNamespace(
        phase="resume",
        state={"normal_core_exit": {"resume": 0}},
        target=object(),
        home=path.parents[2],
        output=output,
    )
    monkeypatch.setattr(
        controller, "HistoryStore", lambda _: SimpleNamespace(snapshot=lambda: current)
    )
    monkeypatch.setattr(controller, "process_alive", lambda _: False)

    def failed_observer(*args):
        raise OSError("PRIVATE_OBSERVER_FAILURE")

    monkeypatch.setattr(controller, "retained_user_facts", failed_observer)
    with pytest.raises(AssertionError, match="exact two new identities"):
        controller.Scenario.closed_channel_history(
            case, native, capsule.RESUME_PAYLOAD, capsule.RESUME_FIXED, baseline=baseline
        )
    assert not any(key.startswith("native_candidate_") for key in case.state["failure_observation"])
    assert (output / "closed-native-history.private/native.jsonl").read_bytes() == path.read_bytes()


@pytest.mark.parametrize(
    "shape",
    ["echo", "two-users", "duplicate-user", "role-conflict", "foreign", "missing-uuid", "no-user"],
)
def test_retained_witness_roles_and_identities_preserve_user_ambiguity(
    tmp_path, monkeypatch, shape
):
    from git_harness.harnesses.claude import history as codec
    from git_harness.history import HistoryConflict
    from tests.native.claude import controller
    from tests.support.native_isolation import record_failure
    from tests.unit.test_claude_failure_stdout import emit, fact

    native, baseline, current, _, path, output = closed_native_capture_case(tmp_path)
    original = [json.loads(line) for line in path.read_bytes().splitlines()]
    user, assistant = copy.deepcopy(original[0]), copy.deepcopy(original[1])
    payload = capsule.RESUME_PAYLOAD
    user.update(
        type="user",
        isMeta=True,
        turnOrigin="peer",
        promptSource="system",
        origin={
            "kind": "peer",
            "from": "PRIVATE_FROM",
            "verifiedPeerPid": 12,
            "verifiedPeerProcStart": "PRIVATE_OPAQUE_START",
        },
        message={"role": "user", "content": payload},
    )
    assistant["message"]["content"] = [{"type": "text", "text": payload}]
    if shape in {"two-users", "duplicate-user"}:
        assistant = copy.deepcopy(user)
        if shape == "two-users":
            assistant["uuid"] = original[1]["uuid"]
            assistant["parentUuid"] = user["uuid"]
    elif shape == "role-conflict":
        assistant["message"]["role"] = "user"
    elif shape == "foreign":
        assistant["sessionId"] = "foreign-session"
    elif shape == "missing-uuid":
        assistant.pop("uuid")
    rows = [assistant] if shape == "no-user" else [user, assistant]
    raw = b"".join(json.dumps(row).encode() + b"\n" for row in rows)
    path.write_bytes(raw)
    monkeypatch.setattr(controller, "process_alive", lambda _: False)
    state = {}
    controller.retain_closed_native_history(
        native,
        current,
        baseline,
        path.parents[2],
        output,
        payload=payload,
        state=state,
    )
    facts = state["failure_observation"]
    users = 0 if shape == "no-user" else 2 if shape in {"two-users", "duplicate-user"} else 1
    assistants = int(shape in {"echo", "missing-uuid", "no-user"})
    other = int(shape == "role-conflict")
    assert facts["native_candidate_count"] == users + assistants + other
    assert facts["native_candidate_user_count"] == users
    assert facts["native_candidate_assistant_count"] == assistants
    assert facts["native_candidate_other_count"] == other
    assert facts["native_candidate_uuid_count"] == (
        2 if shape in {"echo", "two-users", "role-conflict"} else 1
    )
    assert facts["native_candidate_unknown_uuid_count"] == int(shape == "missing-uuid")
    assert facts["native_candidate_duplicate_uuid"] is (shape == "duplicate-user")
    if users == 1:
        assert facts["native_candidate_user"] is facts["native_candidate_role_user"] is True
        assert facts["native_candidate_birth_nonempty"] is True
        assert facts["native_candidate_birth_decimal"] is False
    else:
        assert "native_candidate_birth_present" not in facts
    if shape == "duplicate-user":
        with pytest.raises(HistoryConflict, match="reuses a record UUID"):
            codec.decode(raw, native.session_id, native.launch_directory)
    for case in ("claude-ordinary", "claude-channels"):
        public = record_failure(output, case, {"controller": state})
        assert public["observation"] == facts
        rendered = json.dumps(public)
        assert payload not in rendered and "PRIVATE" not in rendered
        assert native.session_id not in rendered and str(path) not in rendered
    row = fact()
    row["observation"] = facts
    observed = json.loads(emit(monkeypatch, [row]))["native_failure_facts"][0]["observation"]
    assert observed == facts
    assert all(type(value) is int for key, value in facts.items() if key.endswith("_count"))
    assert all(type(value) is bool for key, value in facts.items() if not key.endswith("_count"))
    assert path.read_bytes() == raw
    assert (output / "closed-native-history.private/native.jsonl").read_bytes() == raw
