"""Content-free rejection diagnostics and unchanged finite response contract."""

import http.client
import importlib
import json
from pathlib import Path

import pytest


@pytest.fixture
def modules(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).parent))
    original = importlib.import_module("ready_fixture")
    variant = importlib.import_module("request_fixture")
    return original, variant


def request(module, value, *, raw=None, main_ready=True):
    with module.fixture() as server:
        if main_ready:
            server.main_ready.set()
        body = json.dumps(value).encode() if raw is None else raw
        connection = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=2)
        connection.request(
            "POST",
            module.PREFIX + ":streamGenerateContent?alt=sse",
            body,
            {"x-goog-api-key": module.KEY, "Content-Type": "application/json"},
        )
        response = connection.getresponse()
        status, answer = response.status, response.read()
        connection.close()
        return status, answer, server


def exact(module):
    return {"contents": [{"role": "user", "parts": [{"text": module.SEED}]}]}


@pytest.mark.parametrize(
    "kind", ["valid", "context", "extra_field", "assistant", "duplicate", "empty"]
)
def test_positive_matcher_parity_is_unchanged(modules, kind):
    original, variant = modules
    value = exact(variant)
    if kind == "context":
        value["contents"][-1]["parts"].append({"text": "private controlled context"})
    elif kind == "extra_field":
        value["contents"][-1]["parts"][0]["extra"] = True
    elif kind == "assistant":
        value["contents"].insert(0, {"role": "model", "parts": [{"text": "prior"}]})
    elif kind == "duplicate":
        value["contents"].insert(0, {"role": "user", "parts": [{"text": variant.SEED}]})
    elif kind == "empty":
        value["contents"] = []
    outcomes = []
    for module in (original, variant):
        try:
            module.validate_seed(value)
            outcomes.append("accepted")
        except ValueError as error:
            outcomes.append(str(error))
    assert outcomes[0] == outcomes[1]
    assert (outcomes[0] == "accepted") is (kind == "valid")


def test_rejected_native_context_shape_is_diagnostic_not_positive_wildcard(modules):
    _, module = modules
    value = exact(module)
    value["contents"][-1]["parts"].append({"text": "NEVER_EXPORT_PRIVATE_CONTEXT"})
    value["private_unknown_key"] = "NEVER_EXPORT_PRIVATE_VALUE"
    status, answer, server = request(module, value)
    assert status == 400 and server.main == 0 and server.requests == []
    assert server.refused.is_set() and len(server.rejected) == 1
    diagnostic = server.rejected[0]["diagnostic"]
    assert diagnostic["stage"] == "exact_seed_validation"
    assert diagnostic["condition"] == "exact_final_user_turn"
    assert diagnostic["seed_occurrences"] == 1
    assert diagnostic["structure"]["has_seed"] and not diagnostic["structure"]["has_reply"]
    assert len(diagnostic["structure"]["contents"][0]["parts"]) == 2
    assert "PRIVATE" not in json.dumps(server.rejected)
    assert "private_unknown_key" not in json.dumps(server.rejected)
    assert module.REPLY.encode() not in answer


@pytest.mark.parametrize(
    "raw,stage", [(b"{", "json_parse"), (b"[]", "structure"), (b"", "content_length")]
)
def test_parse_or_length_refusal_has_bounded_stage_without_raw_body(modules, raw, stage):
    _, module = modules
    status, _, server = request(module, None, raw=raw)
    assert status == 400 and server.main == 0
    diagnostic = server.rejected[0]["diagnostic"]
    assert diagnostic["stage"] == stage
    assert len(json.dumps(diagnostic)) < 1024


def test_valid_main_still_requires_submit_gate_and_preserves_response(modules):
    _, module = modules
    status, answer, server = request(module, exact(module))
    assert status == 200 and module.REPLY.encode() in answer and server.main == 1
    assert not server.refused.is_set() and len(server.requests) == 1
    status, answer, server = request(module, exact(module), main_ready=False)
    assert status == 400 and server.main == 0 and module.REPLY.encode() not in answer
    assert server.rejected[0]["reason"] == "Main before verified composer submission"
