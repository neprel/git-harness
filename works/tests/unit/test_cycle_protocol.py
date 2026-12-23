"""The cycle mock rejects missing, duplicate, reordered and wrong-role context."""

import copy
import json
import urllib.error
import urllib.request

import pytest

from tests.native import cycle_protocol as p


def body(phase):
    name = p.ORDER[phase]
    messages = [{"role": role, "content": value} for role, value in p.expected(phase)]
    if name == "antigravity":
        return {
            "contents": [
                {
                    "role": "model" if message["role"] == "assistant" else message["role"],
                    "parts": [{"text": message["content"]}],
                }
                for message in messages
            ]
        }, "gemini"
    result = {"model": p.MODELS[name], "messages": messages, "stream": True}
    if name == "codex":
        result["input"] = [
            {
                "type": "message",
                "role": message["role"],
                "content": [
                    {
                        "type": "input_text" if message["role"] == "user" else "output_text",
                        "text": message["content"],
                    }
                ],
            }
            for message in result.pop("messages")
        ]
        result["client_metadata"] = {
            "thread_id": "current",
            "session_id": "current",
            "turn_id": "turn",
            "x-codex-turn-metadata": json.dumps(
                {
                    "thread_id": "current",
                    "session_id": "current",
                    "turn_id": "turn",
                    "request_kind": "turn",
                }
            ),
        }
    return result, "responses" if name == "codex" else "messages" if name == "claude" else "chat"


def state_for(phase):
    state = p.State()
    state.begin(0, "current")
    if phase:
        state.admit(*body(0))
    for index in range(1, phase + 1):
        state.begin(index, "current")
        if index < phase:
            value, protocol = body(index)
            state.admit(value, protocol)
    return state


def test_exact_fresh_turn_and_five_switch_context_single_fixed_reply_each():
    state = p.State()
    with pytest.raises(ValueError, match="registered"):
        state.admit(*body(0))
    for phase in range(6):
        state.begin(phase, "current")
        value, protocol = body(phase)
        assert state.admit(value, protocol) == p.REPLIES[phase]
        with pytest.raises(ValueError, match="ceiling"):
            state.admit(value, protocol)
    assert state.main == [1] * 6
    assert not any(state.aux)


@pytest.mark.parametrize("phase", range(1, 6))
@pytest.mark.parametrize("change", ["missing", "duplicate", "order", "role", "text"])
def test_changed_imported_context_is_not_echoed_as_a_positive(phase, change):
    state = state_for(phase)
    value, protocol = body(phase)
    field = (
        "contents" if protocol == "gemini" else "input" if protocol == "responses" else "messages"
    )
    messages = value[field]
    if change == "missing":
        messages.pop(0)
    elif change == "duplicate":
        messages.insert(0, copy.deepcopy(messages[0]))
    elif change == "order":
        messages[:2] = reversed(messages[:2])
    elif change == "role":
        messages[0]["role"] = "assistant" if protocol != "gemini" else "model"
    else:
        key = "parts" if protocol == "gemini" else "content"
        messages[0][key] = (
            [{"text": "changed"}]
            if protocol == "gemini"
            else (
                [{"type": "input_text", "text": "changed"}]
                if protocol == "responses"
                else "changed"
            )
        )
    with pytest.raises(ValueError):
        state.admit(value, protocol)
    assert state.main[phase] == 0


def test_current_root_identity_and_phase_cannot_be_invented():
    state = p.State()
    with pytest.raises(ValueError):
        state.begin(2, "unpaired")
    state = state_for(5)
    value, protocol = body(5)
    value["client_metadata"]["session_id"] = "unrelated"
    with pytest.raises(ValueError, match="identity"):
        state.admit(value, protocol)
    assert state.main[5] == 0


@pytest.mark.parametrize("phase", [1, 2, 5])
def test_known_title_is_bounded_and_never_counts_as_main(phase):
    state = state_for(phase)
    value, protocol = body(phase)
    if phase == 1:
        value["messages"] = [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": p.CLAUDE["title_template"].format(payload=p.USERS[phase]),
                    }
                ],
            }
        ]
    elif phase == 2:
        value["messages"] = [
            {"role": "system", "content": p.WIRE["opencode_title_system"]},
            {"role": "user", "content": p.USERS[0]},
        ]
    else:
        value["input"] = [
            {
                "type": "message",
                "role": "user",
                "content": [{"type": "input_text", "text": p.TITLE_PREFIX + p.USERS[phase]}],
            }
        ]
        value["text"] = p.TITLE_FORMAT
        metadata = value["client_metadata"]
        metadata["thread_id"] = metadata["session_id"] = "title-thread"
        metadata["x-codex-turn-metadata"] = json.dumps(
            {
                "thread_id": "title-thread",
                "session_id": "title-thread",
                "turn_id": "turn",
                "request_kind": "turn",
                "thread_source": "thread_title",
            }
        )
    state.admit(value, protocol)
    assert state.main[phase] == 0 and state.aux[phase] == 1
    with pytest.raises(ValueError, match="ceiling"):
        state.admit(value, protocol)
    altered = copy.deepcopy(value)
    key = "input" if phase == 5 else "messages"
    altered[key][-1]["content"] = "unrecognized title payload"
    with pytest.raises(ValueError):
        state_for(phase).admit(altered, protocol)


def test_unknown_gemini_auxiliary_bytes_cannot_consume_main_or_aux_budget():
    state = state_for(4)
    with pytest.raises(ValueError):
        state.admit_gemini_title(b"unknown title")
    assert not state.main[4] and not state.aux[4]


def test_codex_known_wrapped_title_keeps_exact_last_user_identity_and_ceiling():
    value, protocol = body(5)
    metadata = value["client_metadata"]
    metadata["thread_id"] = metadata["session_id"] = "title-thread"
    turn = json.loads(metadata["x-codex-turn-metadata"])
    turn.update(thread_id="title-thread", session_id="title-thread", thread_source="thread_title")
    metadata["x-codex-turn-metadata"] = json.dumps(turn)
    value["text"] = p.TITLE_FORMAT
    value["input"] = [
        {"role": "developer", "content": "native wrapper modeled; never main context"},
        {"role": "developer", "content": "native wrapper modeled"},
        {"role": "user", "content": "native environment modeled"},
        {
            "type": "message",
            "role": "user",
            "content": [{"type": "input_text", "text": p.TITLE_PREFIX + p.USERS[5]}],
        },
    ]
    state = state_for(5)
    assert state.admit(value, protocol) == p.TITLE_REPLY
    assert state.main[5] == 0 and state.aux[5] == 1
    with pytest.raises(ValueError, match="ceiling"):
        state.admit(value, protocol)
    for change in ("payload", "type", "schema", "root", "source", "last_user"):
        altered = copy.deepcopy(value)
        if change == "payload":
            altered["input"][-1]["content"][0]["text"] += "/quit"
        elif change == "type":
            altered["input"][-1]["content"][0]["type"] = "output_text"
        elif change == "schema":
            altered["text"] = {}
        elif change == "root":
            altered["client_metadata"]["session_id"] = "current"
        elif change == "source":
            turn["thread_source"] = "other"
            altered["client_metadata"]["x-codex-turn-metadata"] = json.dumps(turn)
        else:
            altered["input"].append({"role": "user", "content": "/quit"})
        with pytest.raises(ValueError):
            state_for(5).admit(altered, protocol)


@pytest.mark.parametrize("phase", [1, 2, 3, 4, 5])
def test_loopback_envelope_returns_fixed_reply_and_refuses_duplicate(phase):
    from tests.native.cycle_provider import provider

    with provider() as server:
        server.state = state_for(phase)
        value, protocol = body(phase)
        value["stream"] = phase == 5
        path = {
            "messages": "/v1/messages?beta=true",
            "chat": "/v1/chat/completions",
            "responses": "/v1/responses",
            "gemini": p.gemini.PREFIX + ":generateContent",
        }[protocol]
        headers = {"Content-Type": "application/json", "Authorization": "Bearer local-dummy"}
        if phase == 4:
            headers["x-goog-api-key"] = "local-dummy"
        request = urllib.request.Request(
            server.url + path, json.dumps(value).encode(), headers=headers
        )
        with urllib.request.urlopen(request) as response:
            assert p.REPLIES[phase] in response.read().decode()
        assert server.state.main[phase] == 1
        server.assert_clean()
        with pytest.raises(urllib.error.HTTPError) as error:
            urllib.request.urlopen(request)
        assert error.value.code == 400 and server.state.main[phase] == 1
        assert server.rejections
        if phase != 4:
            assert len(server.refusal_facts) == 1
            fact = server.refusal_facts[0]
            assert fact["phase"] == phase and fact["protocol"] == protocol
            assert fact["error_type"] == "ValueError" and fact["error_site"]


def test_verified_destination_model_discovery_is_metadata_only_and_bounded():
    from tests.native.cycle_provider import provider

    with provider() as server:
        request = urllib.request.Request(
            server.url + "/v1beta/models", headers={"x-goog-api-key": "local-dummy"}
        )
        with urllib.request.urlopen(request) as response:
            value = json.load(response)
        assert value["models"][0]["name"] == "models/" + p.gemini.MODEL
        assert server.discoveries == 1 and not any(server.state.main)
        with pytest.raises(urllib.error.HTTPError):
            urllib.request.urlopen(request)
        assert server.discoveries == 1 and not any(server.state.main)


@pytest.mark.parametrize(
    "last,field",
    [
        (p.USERS[5], "last_user_known"),
        (p.TITLE_PREFIX + p.USERS[5], "title_prompt_known"),
        (p.USERS[5] + "/quit", "last_user_known_plus_quit"),
        ("/quit", "last_user_is_quit"),
    ],
)
def test_refusal_facts_classify_only_fixed_templates_without_exporting_body(last, field):
    from tests.native.cycle_provider import refusal_shape

    value, protocol = body(5)
    secret = "NEVER_EXPORT_BODY_OR_ERROR"
    value["input"][-1]["content"][0]["text"] = last
    value["private"] = secret
    try:
        raise ValueError(secret)
    except ValueError as error:
        fact = refusal_shape(value, protocol, 2, state_for(5), error)
    assert fact[field] == (True if field == "last_user_is_quit" else [5])
    assert fact["current_root"] and fact["model_matches"]
    assert (
        fact["error_site"][0]
        == "test_refusal_facts_classify_only_fixed_templates_without_exporting_body"
    )
    serialized = json.dumps(fact)
    assert secret not in serialized and last not in serialized
    assert p.USERS[5] not in serialized and "current" not in fact.values()


def test_refusal_facts_accept_malformed_shapes_without_exposing_unknown_values():
    from tests.native.cycle_provider import refusal_shape

    secret = "NEVER_EXPORT_UNKNOWN_VALUES"
    value = {
        "input": [{"role": [secret]}, {"role": "user", "content": {secret: secret}}],
        "client_metadata": {"x-codex-turn-metadata": json.dumps({"thread_source": [secret]})},
    }
    fact = refusal_shape(value, "responses", 2, state_for(5), ValueError(secret))
    assert fact["input_roles"] == ["other", "user"]
    assert fact["thread_source"] == "other"
    assert not fact["last_user_known"] and not fact["title_prompt_known"]
    assert secret not in json.dumps(fact)
    value["client_metadata"] = [secret]
    value["input"] = secret
    assert refusal_shape(value, "responses", 2, state_for(5), ValueError())["input_roles"] == []


@pytest.mark.parametrize("prefixed", [False, True])
@pytest.mark.parametrize("formatted", [False, True])
def test_claude_known_cycle_title_keeps_exact_payload_reply_format_and_quota(prefixed, formatted):
    from tests.native.claude.capsule import TITLE_JSON_FORMAT, TITLE_TOOLS_PREFIX

    value, protocol = body(1)
    title = p.CLAUDE["title_template"].format(payload=p.USERS[1])
    if prefixed:
        title = TITLE_TOOLS_PREFIX + "\n" + title
    value["messages"] = [{"role": "user", "content": [{"type": "text", "text": title}]}]
    if formatted:
        value["output_config"] = {"format": copy.deepcopy(TITLE_JSON_FORMAT)}
    state = state_for(1)
    assert state.admit(value, protocol) == (
        json.dumps({"title": "Cycle fixture"}) if formatted else "Cycle fixture"
    )
    assert state.main[1] == 0 and state.aux[1] == 1
    with pytest.raises(ValueError, match="ceiling"):
        state.admit(value, protocol)
    assert state.admit(*body(1)) == p.REPLIES[1]


@pytest.mark.parametrize(
    "change", ["prefix", "payload", "role", "extra", "schema", "zero", "float"]
)
def test_claude_cycle_unknown_title_or_schema_refuses_without_consuming_quota(change):
    from tests.native.claude.capsule import TITLE_JSON_FORMAT, TITLE_TOOLS_PREFIX

    value, protocol = body(1)
    title = TITLE_TOOLS_PREFIX + "\n" + p.CLAUDE["title_template"].format(payload=p.USERS[1])
    value["messages"] = [{"role": "user", "content": [{"type": "text", "text": title}]}]
    value["output_config"] = {"format": copy.deepcopy(TITLE_JSON_FORMAT)}
    if change == "prefix":
        value["messages"][0]["content"][0]["text"] = "unknown" + title
    elif change == "payload":
        value["messages"][0]["content"][0]["text"] += "unknown"
    elif change == "role":
        value["messages"][0]["role"] = "assistant"
    elif change == "extra":
        value["messages"].append(copy.deepcopy(value["messages"][0]))
    elif change == "schema":
        value["output_config"]["format"]["schema"]["required"] = ["other"]
    else:
        value["output_config"]["format"]["schema"]["additionalProperties"] = (
            0 if change == "zero" else 0.0
        )
    state = state_for(1)
    with pytest.raises(ValueError):
        state.admit(value, protocol)
    assert not state.main[1] and not state.aux[1]


@pytest.mark.parametrize(
    "change", [None, "hash", "length", "pair", "phase", "query", "primary", "auth"]
)
@pytest.mark.parametrize("length", [847, 2468])
def test_cycle_aux_model_route_retains_phase_digest_body_query_and_quota(
    monkeypatch, change, length
):
    import hashlib

    from tests.native.antigravity import protocol as gemini
    from tests.native.cycle_provider import provider

    # Controlled bodies; actual Native uses only the two captured exact body pairs.
    raw = b'{"unit":"' + b"x" * (length - 11) + b'"}'
    assert len(raw) == length
    digest = hashlib.sha256(raw).hexdigest()
    monkeypatch.setattr(gemini, "AUX_SHA256_BY_LENGTH", {length: digest})
    path = "/v1beta/models/gemini-3.1-flash-lite:streamGenerateContent?alt=sse"
    if change == "hash":
        raw = raw.replace(b"x", b"y")
    elif change == "length":
        raw += b" "
    elif change == "pair":
        monkeypatch.setattr(
            gemini, "AUX_SHA256_BY_LENGTH", {2468 if length == 847 else 847: digest}
        )
    elif change == "query":
        path += "&unknown=true"
    elif change == "primary":
        path = gemini.PREFIX + ":streamGenerateContent?alt=sse"
    with provider() as server:
        server.state = state_for(4)
        if change == "phase":
            server.state.phase = 3
        request = urllib.request.Request(
            server.url + path,
            data=raw,
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": "other" if change == "auth" else "local-dummy",
            },
        )
        if change is not None:
            with pytest.raises(urllib.error.HTTPError):
                urllib.request.urlopen(request)
            assert not server.state.aux[4] and not server.state.main[4]
        else:
            assert urllib.request.urlopen(request).status == 200
            assert server.state.aux[4] == 1 and not server.state.main[4]
            with pytest.raises(urllib.error.HTTPError):
                urllib.request.urlopen(request)
            assert server.state.aux[4] == 1
