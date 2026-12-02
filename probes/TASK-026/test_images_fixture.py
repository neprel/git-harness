"""Actual local HTTP imported-image context and bounded omission/corruption controls."""

import base64
import json
import sys
from pathlib import Path
from urllib.error import HTTPError

import pytest

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).resolve().parents[2] / "works")]
import images_fixture as case  # noqa: E402
from test_tools_fixture import body as text_body  # noqa: E402
from test_tools_fixture import post  # noqa: E402


def part(label):
    return {
        "inlineData": {
            "mimeType": "image/png",
            "data": base64.b64encode(case.PICTURES[label]).decode(),
        }
    }


def body():
    value = text_body()
    value["contents"][0]["parts"].append(part("prior_user"))
    value["contents"][1]["parts"].append(part("prior_assistant"))
    response = value["contents"][2]
    response["role"] = "model"
    response["parts"][0]["functionResponse"]["parts"] = [part("tool_result")]
    return value


def test_actual_http_imported_images_preserve_mime_bytes_and_linked_error_context():
    with case.fixture() as server:
        server.send_ready.set()
        result = post(server, body())
        assert case.base.base.marker_count(result, case.SECOND_REPLY) == 1
        assert server.main == 1 and not server.rejected
        facts = server.requests[0]["structure"]
        assert facts["ordered_user_assistant_tool_images"]
        assert [x["known_picture"] for x in facts["images"]] == list(case.PICTURES)


@pytest.mark.parametrize("change", ["missing", "mime", "data", "order", "unlinked"])
def test_incorrect_image_context_refuses_before_main_response(change):
    value = body()
    if change == "missing":
        value["contents"][0]["parts"].pop()
    elif change == "mime":
        value["contents"][0]["parts"][-1]["inlineData"]["mimeType"] = "image/jpeg"
    elif change == "data":
        value["contents"][0]["parts"][-1]["inlineData"]["data"] = "eA=="
    elif change == "order":
        value["contents"][0]["parts"][-1], value["contents"][1]["parts"][-1] = (
            value["contents"][1]["parts"][-1],
            value["contents"][0]["parts"][-1],
        )
    else:
        response = value["contents"][2]["parts"][0]["functionResponse"]
        value["contents"][2]["parts"].append(response.pop("parts")[0])
    with case.fixture() as server:
        server.send_ready.set()
        with pytest.raises(HTTPError):
            post(server, value)
        assert server.main == 0 and server.refused.is_set()
        assert not server.requests
        diagnostic = json.dumps(server.rejected)
        assert all(
            base64.b64encode(data).decode() not in diagnostic for data in case.PICTURES.values()
        )


def default_body():
    value = body()
    value["contents"][1]["parts"].pop()  # Actual tested serializer omits this image.
    return value


def test_default_serializer_images_and_explicit_omission_have_exact_http_context():
    with case.default_serializer_fixture() as server:
        server.send_ready.set()
        result = post(server, default_body())
        assert case.base.base.marker_count(result, case.SECOND_REPLY) == 1
        assert server.main == 1 and not server.rejected
        facts = server.requests[0]["structure"]
        assert facts["ordered_user_tool_images"]
        assert facts["assistant_image_absent_in_tested_default_context"]
        assert [p["known_picture"] for p in facts["images"]] == ["prior_user", "tool_result"]


@pytest.mark.parametrize("change", ["missing", "mime", "data", "order", "unlinked", "assistant"])
def test_default_serializer_oracle_does_not_waive_other_image_defects(change):
    value = default_body()
    if change == "missing":
        value["contents"][0]["parts"].pop()
    elif change == "mime":
        value["contents"][0]["parts"][-1]["inlineData"]["mimeType"] = "image/jpeg"
    elif change == "data":
        value["contents"][0]["parts"][-1]["inlineData"]["data"] = "eA=="
    elif change == "order":
        value["contents"][0]["parts"][-1] = part("tool_result")
    elif change == "assistant":
        value["contents"][1]["parts"].append(part("prior_assistant"))
    else:
        response = value["contents"][2]["parts"][0]["functionResponse"]
        value["contents"][2]["parts"].append(response.pop("parts")[0])
    with case.default_serializer_fixture() as server:
        server.send_ready.set()
        with pytest.raises(HTTPError):
            post(server, value)
        assert server.main == 0 and server.refused.is_set()
        assert not server.requests
