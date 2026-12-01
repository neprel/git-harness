"""Real local HTTP controls for imported public summary context; no Native."""

import sys
from pathlib import Path
from urllib.error import HTTPError

import pytest

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).resolve().parents[0] / "works")]
import compaction_fixture as case  # noqa: E402
from test_tools_fixture import post  # noqa: E402


def body():
    return {
        "contents": [
            {"role": "user", "parts": [{"text": "Known native wrapper\n" + case.SUMMARY}]},
            {"role": "user", "parts": [{"text": case.SECOND}]},
        ]
    }


def test_summary_context_permits_exactly_one_fixed_http_main():
    with case.fixture() as server:
        server.send_ready.set()
        reply = post(server, body())
        assert case.base.base.marker_count(reply, case.SECOND_REPLY) == 1
        assert server.main == 1 and not server.rejected
        assert server.requests[0]["structure"]["public_summary_exact_once"]


@pytest.mark.parametrize(
    "change",
    ["missing", "duplicate", "wrongsummary", "role", "order", "image", "rawprefix", "newtext"],
)
def test_invalid_summary_context_refuses_before_main(change):
    value = body()
    if change == "missing":
        value["contents"].pop(0)
    elif change == "duplicate":
        value["contents"][0]["parts"][0]["text"] += case.SUMMARY
    elif change == "wrongsummary":
        value["contents"][0]["parts"][0]["text"] = "unrelated summary"
    elif change == "role":
        value["contents"][0]["role"] = "model"
    elif change == "order":
        value["contents"][1], value["contents"][0] = value["contents"][0], value["contents"][1]
    elif change == "newtext":
        value["contents"][1]["parts"][0]["text"] = case.SECOND.replace("🙂", "x")
    elif change == "rawprefix":
        value["contents"].insert(0, {"role": "user", "parts": [{"text": case.SEED}]})
    else:
        value["contents"][0]["parts"].append(
            {"inlineData": {"mimeType": "image/png", "data": "eA=="}}
        )
    with case.fixture() as server:
        server.send_ready.set()
        with pytest.raises(HTTPError):
            post(server, value)
        assert server.main == 0 and server.refused.is_set() and not server.requests
        count = server.rejected[0]["diagnostic"]["public_summary_occurrences"]
        assert count == (
            0 if change in ("missing", "wrongsummary") else 2 if change == "duplicate" else 1
        )


def test_native_message_wrapper_can_surround_exact_original_user_content():
    value = body()
    value["contents"][1]["parts"][0]["text"] = (
        "<SYSTEM_MESSAGE>\n" + case.SECOND + "\n</SYSTEM_MESSAGE>"
    )
    with case.fixture() as server:
        server.send_ready.set()
        post(server, value)
        facts = server.requests[0]["structure"]
        assert facts["new_user_original_exact_once"]
        assert facts["public_summary_exact_once"]
        assert server.main == 1 and not server.rejected
