"""Fixed-loopback HTTP service must not depend on host-name resolution."""

import http.client
import json
import socket
import threading
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from git_harness.harnesses.claude.channel_server import Ingress


@pytest.mark.parametrize("after_idle_poll", [False, True])
def test_actual_loopback_bind_and_HTTP_response_with_resolver_forbidden(
    monkeypatch, after_idle_poll
):
    lookup = Mock(side_effect=AssertionError("loopback ingress needs no lookup"))
    monkeypatch.setattr(socket, "getfqdn", lookup)
    with Ingress(SimpleNamespace()) as server:
        assert server.server_name == "127.0.0.1"
        assert server.server_address == ("127.0.0.1", server.server_port)
        assert server.url == f"http://127.0.0.1:{server.server_port}{server.path}"
        idle = threading.Event()
        server.service_actions = idle.set
        worker = threading.Thread(target=server.serve_forever)
        worker.start()
        client = http.client.HTTPConnection("127.0.0.1", server.server_port)
        try:
            if after_idle_poll:
                # A completed empty accept poll is not the end of the service.
                idle.wait()
                assert worker.is_alive()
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
            server.shutdown()
            worker.join()
            assert not worker.is_alive()
    assert server.socket.fileno() == -1
    lookup.assert_not_called()
