"""Local bounded held-response mechanism; no Native client or inference."""

import http.client
import json
import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from configured_busy_fixture import KEY, PREFIX, SEED, fixture  # noqa: E402


def test_first_main_is_held_until_explicit_release_without_extra_requests():
    with fixture() as server:
        server.main_ready.set()
        result = []

        def request():
            connection = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=2)
            try:
                connection.request(
                    "POST",
                    PREFIX + ":streamGenerateContent?alt=sse",
                    json.dumps({"contents": [{"role": "user", "parts": [{"text": SEED}]}]}),
                    {"Content-Type": "application/json", "x-goog-api-key": KEY},
                )
                response = connection.getresponse()
                result.append((response.status, response.read()))
            finally:
                connection.close()

        thread = threading.Thread(target=request)
        thread.start()
        try:
            assert server.first_main_blocked.wait(1)
            assert not result and server.main == 1
        finally:
            server.release_first_main.set()
            thread.join(2)
        assert not thread.is_alive() and result[0][0] == 200
        assert len(server.requests) == 1 and not server.rejected
