"""Fresh Native lookup uses kernel peer plus existing RPC/current-root checks."""

import os
import socket
import tempfile
from pathlib import Path
from types import SimpleNamespace

import pytest

from git_harness import session
from git_harness.harnesses.base import DiscoverRequest
from git_harness.harnesses.codex import api, owned, read_context, runtime, storage

pytestmark = pytest.mark.unit


@pytest.fixture
def recipient(tmp_path, monkeypatch):
    sid = "10000000-0000-4000-8000-000000000001"
    home = tmp_path.resolve()
    native = session.NativeSession("codex", sid, home)
    calls = []
    row = api.Thread(sid, home, None, "idle", (), True, True, None, False, "0.180.0")

    def native_home(environment):
        assert isinstance(environment.get("HOME"), str)  # actual peer, not empty caller environment
        return home

    monkeypatch.setattr(storage, "native_home", native_home)
    with tempfile.TemporaryDirectory(prefix="gh-codex-") as directory:
        path = Path(directory) / "native.sock"
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as server:
            server.bind(str(path))
            server.listen()
            request = DiscoverRequest(
                home,
                {},
                sid,
                {"socket": str(path)},
                history_context=read_context.encode(native, home, "0.180.0"),
                timeout=1,
            )
            monkeypatch.setattr(owned, "endpoint_identity", lambda endpoint: owned.Endpoint(
                (1, 1), path, (2, 2)
            ))

            def verify(identity, endpoint, cwd, profile, budget, *, selected=None):
                assert identity.pid == os.getpid()
                assert (endpoint, cwd, profile) == (path, home, home)
                assert 0 < budget.remaining() <= 1
                assert selected == request.registration_path
                calls.append("server")

            monkeypatch.setattr(owned, "server", verify)

            class Client:
                def __init__(self, endpoint, identity, profile, timeout):
                    assert identity.pid == os.getpid() and endpoint == path and profile == home
                    assert 0 < timeout <= 1
                    calls.append("client")

                def __enter__(self):
                    return self

                def __exit__(self, *args):
                    pass

                def loaded(self):
                    calls.append("loaded")
                    return [sid]

                def thread(self, selected, cwd):
                    assert (selected, cwd) == (sid, home)
                    calls.append("thread")
                    return row

            monkeypatch.setattr(api, "Client", Client)
            for name in ("registered_owner", "_proofs", "owner_from_entry"):
                monkeypatch.setattr(
                    session, name, lambda *a: pytest.fail("legacy owner lookup"), raising=False
                )
            yield SimpleNamespace(request=request, calls=calls, server=server)


@pytest.mark.parametrize("saved_origin", [True, False])
def test_fresh_daemon_and_direct_root_discovery_has_no_owner_ledger_or_model_call(
    recipient,
    saved_origin,
):
    from dataclasses import replace

    request = (
        recipient.request if saved_origin else replace(recipient.request, history_context=None)
    )
    result = runtime.discover(request)
    assert result.session.owner.process.pid == os.getpid()
    assert result.session.session_id == recipient.request.session_id
    assert result.session.runtime_context is None
    assert recipient.calls == ["server", "client", "loaded", "thread"]
    with recipient.server.accept()[0] as connection:
        assert connection.recv(1) == b""  # The preliminary peer lookup writes no request.


@pytest.mark.parametrize("change", ["uid", "server", "root", "endpoint"])
def test_changed_or_unverified_native_root_never_becomes_current(recipient, monkeypatch, change):
    if change == "uid":
        monkeypatch.setattr(runtime, "peer_identity", lambda _: (os.getpid(), os.getuid() + 1))
    elif change == "server":

        def unknown(*args, **kwargs):
            raise api.APIError("Native process association cannot be established")

        monkeypatch.setattr(owned, "server", unknown)
    elif change == "root":
        monkeypatch.setattr(owned, "root", lambda *args: None)
    else:
        calls = []

        def replaced(endpoint):
            calls.append(endpoint)
            return owned.Endpoint((1, len(calls)), endpoint, (2, 2))

        monkeypatch.setattr(owned, "endpoint_identity", replaced)
    with pytest.raises(api.APIError):
        runtime.discover(recipient.request)


def test_discovery_forwards_requested_target_before_any_native_rpc(recipient, monkeypatch):
    from dataclasses import replace

    target = recipient.request.launch_directory / "foreign.json"
    calls = []

    def selected(identity, endpoint, cwd, home, budget, *, selected=None):
        calls.append("target-check")
        assert selected == target
        raise api.APIError("managed native target differs")

    monkeypatch.setattr(owned, "server", selected)
    monkeypatch.setattr(api, "Client", lambda *args: pytest.fail("foreign target RPC"))
    with pytest.raises(api.APIError, match="managed native target differs"):
        runtime.discover(replace(recipient.request, registration_path=target))
    assert calls == ["target-check"]
