"""Fixed-loopback HTTP service must not depend on host-name resolution."""

import http.client
import json
import socket
import threading
from types import SimpleNamespace
from unittest.mock import Mock

from git_harness.harnesses.claude.channel_server import Ingress


def test_actual_loopback_bind_and_HTTP_response_with_resolver_forbidden(monkeypatch):
    lookup = Mock(side_effect=AssertionError("loopback ingress needs no lookup"))
    monkeypatch.setattr(socket, "getfqdn", lookup)
    with Ingress(SimpleNamespace()) as server:
        assert server.server_name == "127.0.0.1"
        assert server.server_address == ("127.0.0.1", server.server_port)
        assert server.url == f"http://127.0.0.1:{server.server_port}{server.path}"
        worker = threading.Thread(target=server.handle_request)
        worker.start()
        client = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=2)
        try:
            client.request(
                "POST", server.path + "/probe", "{}", {"Content-Type": "application/json"}
            )
            response = client.getresponse()
            assert response.status == 200
            assert response.getheader("Content-Type") == "application/json"
            assert response.getheader("Connection") == "close"
            assert json.loads(response.read()) == {"status": "unavailable"}
        finally:
            client.close()
            worker.join(3)
            assert not worker.is_alive()
    assert server.socket.fileno() == -1
    lookup.assert_not_called()
