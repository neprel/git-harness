"""Fixed local tool-context endpoint: actual HTTP positive and refusal controls."""

import copy
import json
import sys
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pytest

sys.path.insert(0, str(Path(__file__).parent))
import tools_fixture as case  # noqa: E402


def body():
    return {
        "contents": [
            {"role": "user", "parts": [{"text": case.SEED}]},
            {
                "role": "model",
                "parts": [
                    {"text": case.REPLY},
                    {"functionCall": {"name": case.TOOL_NAME, "args": {"text": case.TOOL_INPUT}}},
                ],
            },
            {
                "role": "user",
                "parts": [
                    {
                        "functionResponse": {
                            "name": case.TOOL_NAME,
                            "response": {"error": case.ERROR_PREFIX + case.TOOL_OUTPUT},
                        }
                    }
                ],
            },
            {"role": "user", "parts": [{"text": case.SECOND}]},
        ]
    }


def post(server, value):
    request = Request(
        f"http://127.0.0.1:{server.server_port}" + case.PREFIX + ":generateContent",
        data=json.dumps(value).encode(),
        headers={"x-goog-api-key": case.KEY, "Content-Type": "application/json"},
    )
    with urlopen(request, timeout=2) as response:
        return json.load(response)


def test_actual_tool_context_endpoint_and_single_main_cap():
    with case.fixture() as server:
        server.send_ready.set()
        result = post(server, body())
        assert case.base.marker_count(result, case.SECOND_REPLY) == 1
        assert server.main == 1 and server.requests[0]["structure"]["ordered_tool_context"]
        with pytest.raises(HTTPError):
            post(server, body())
        assert server.main == 1 and server.refused.is_set()


@pytest.mark.parametrize("change", ["name", "args", "result", "order", "duplicate", "missing"])
def test_invalid_imported_context_is_refused_before_budget(change):
    value = copy.deepcopy(body())
    if change == "name":
        value["contents"][1]["parts"][1]["functionCall"]["name"] = "wrong"
    elif change == "args":
        value["contents"][1]["parts"][1]["functionCall"]["args"] = {"text": "wrong"}
    elif change == "result":
        value["contents"][2]["parts"][0]["functionResponse"]["response"] = {"error": "wrong"}
    elif change == "order":
        value["contents"][1:3] = value["contents"][1:3][::-1]
    elif change == "duplicate":
        value["contents"].append(value["contents"][-1])
    else:
        del value["contents"][2]
    with case.fixture() as server:
        server.send_ready.set()
        with pytest.raises(HTTPError):
            post(server, value)
        assert server.main == 0 and server.refused.is_set()


def test_no_main_before_owned_send():
    with case.fixture() as server:
        with pytest.raises(HTTPError):
            post(server, body())
        assert server.main == 0


def test_diagnostic_retains_no_raw_unknown_body_values():
    value = body()
    value["contents"][1]["parts"][1]["functionCall"]["name"] = "private sentinel unknown name"
    value["contents"][2]["parts"][0]["functionResponse"]["response"] = {
        "private key sentinel": "private unknown value"
    }
    facts = case.diagnostic(value)
    encoded = json.dumps(facts)
    assert "sentinel" not in encoded and "private unknown" not in encoded
    assert facts["contents"][1]["parts"][1]["functionCall"]["expected_name"] is False
    assert facts["marker_counts"] == {
        "prior_user": 1,
        "prior_assistant": 1,
        "new_user": 1,
        "new_assistant": 0,
        "tool_call_input": 1,
        "tool_result_text": 0,
    }


@pytest.mark.parametrize("wrapper", ["Native wrapper [%s]", "Native wrapper\n%s\n"])
def test_native_error_wrapper_is_not_a_portable_content_requirement(wrapper):
    value = body()
    value["contents"][2]["parts"][0]["functionResponse"]["response"] = {
        "error": wrapper % case.TOOL_OUTPUT
    }
    assert case.validate(value)["result_marker_exact"]


@pytest.mark.parametrize(
    "response",
    [
        {"result": case.TOOL_OUTPUT},
        {"error": case.TOOL_OUTPUT * 2},
        {"error": case.TOOL_OUTPUT, "output": case.TOOL_OUTPUT},
    ],
)
def test_original_error_semantics_and_exactly_once_content_remain_required(response):
    value = body()
    value["contents"][2]["parts"][0]["functionResponse"]["response"] = response
    with pytest.raises(ValueError, match="exact imported tool error result required"):
        case.validate(value)


def test_bounded_isolated_error_reason_redacts_actual_known_secret():
    value = body()
    response = value["contents"][2]["parts"][0]["functionResponse"]["response"]
    response["error"] = "Native failure: task026-actual-secret " + case.TOOL_OUTPUT
    facts = case.diagnostic(value, {"ANTIGRAVITY_CSRF_TOKEN": "task026-actual-secret"})
    retained = facts["contents"][2]["parts"][0]["functionResponse"]["isolated_native_error_value"]
    assert "task026-actual-secret" not in retained
    assert "[credential redacted]" in retained and case.TOOL_OUTPUT in retained
