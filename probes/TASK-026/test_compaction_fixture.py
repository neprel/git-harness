"""Real local HTTP controls for imported public summary context; no Native."""

import sys
from pathlib import Path
from urllib.error import HTTPError

import pytest

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).resolve().parents[2] / "works")]
import compaction_fixture as case  # noqa: E402
from test_tools_fixture import post  # noqa: E402


def body():
    return {
        "contents": [
            {"role": "user", "parts": [{"text": case.SEED}]},
            {"role": "model", "parts": [{"text": case.REPLY}]},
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
    "change", ["missing", "duplicate", "wrongsummary", "role", "order", "image"]
)
def test_invalid_summary_context_refuses_before_main(change):
    value = body()
    if change == "missing":
        value["contents"].pop(2)
    elif change == "duplicate":
        value["contents"][2]["parts"][0]["text"] += case.SUMMARY
    elif change == "wrongsummary":
        value["contents"][2]["parts"][0]["text"] = "unrelated summary"
    elif change == "role":
        value["contents"][2]["role"] = "model"
    elif change == "order":
        value["contents"][1], value["contents"][2] = value["contents"][2], value["contents"][1]
    else:
        value["contents"][2]["parts"].append(
            {"inlineData": {"mimeType": "image/png", "data": "eA=="}}
        )
    with case.fixture() as server:
        server.send_ready.set()
        with pytest.raises(HTTPError):
            post(server, value)
        assert server.main == 0 and server.refused.is_set() and not server.requests
