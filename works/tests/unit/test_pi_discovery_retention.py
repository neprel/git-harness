"""Selected Pi SDK observation only; real local framing, no Native client."""

import ast
import base64
import errno
import json
import re
import threading
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from git_harness.harnesses.base import DiscoverRequest, Unsupported
from git_harness.harnesses.pi import managed, native, protocol, registration
from tests.support.native_isolation import record_failure
from tests.unit.test_pi_protocol import endpoint as endpoint
from tests.unit.test_pi_protocol import serve


def observers(tmp_path, selected):
    source = Path(__file__).parents[1] / "native/pi/controller.py"
    tree = ast.parse(source.read_text())
    functions = [
        n
        for n in tree.body
        if isinstance(n, ast.FunctionDef)
        and n.name
        in {
            "_probe_error_metadata",
            "_observe_probe_call",
            "_observe_probe_json",
            "_observe_probe_exchange",
        }
    ]
    report = {"failure_observation": {}}
    scope = {
        "report": report,
        "protocol": protocol,
        "registration": registration,
        "Path": Path,
        "re": re,
        "base64": base64,
        "SimpleNamespace": SimpleNamespace,
        "_probe_capture": threading.local(),
        "_protocol_json": json,
        "target": object(),
        "read_registration": lambda _: selected,
    }
    exec(compile(ast.Module(body=functions, type_ignores=[]), str(source), "exec"), scope)
    return scope, report


@pytest.mark.parametrize("change", ["valid", "binding", "malformed", "duplicate"])
def test_actual_wire_reply_is_retained_before_parser_and_binding_validation(
    tmp_path,
    endpoint,
    monkeypatch,
    change,
):
    listener, selected, path = endpoint
    data = {
        "harness": "pi",
        "agent_id": selected.owner.agent_id,
        "pi": {"session_id": selected.session_id, "socket": str(path)},
    }
    scope, report = observers(tmp_path, data)
    original = protocol._exchange
    monkeypatch.setattr(protocol, "_exchange", scope["_observe_probe_exchange"](original))

    def mutate(reply):
        if change == "binding":
            reply["agent_id"] = "foreign"
        elif change == "malformed":
            return b"INVALID SDK FRAME\n"
        elif change == "duplicate":
            return b'{"version":1,"version":2}\n'
        return reply

    thread, observed, errors = serve(listener, mutate)
    try:
        if change == "valid":
            assert protocol.exchange(selected, "probe", 1)["status"] == "current"
        else:
            with pytest.raises((ValueError, protocol.ProtocolError)):
                protocol.exchange(selected, "probe", 1)
    finally:
        thread.join()
    assert len(observed) == 1 and not errors and not thread.is_alive()
    raw = base64.b64decode(report["probe_reply"]["raw_base64"])
    assert len(raw) == report["probe_reply"]["byte_count"] <= protocol.MAX_FRAME
    if change == "malformed":
        assert raw == b"INVALID SDK FRAME"
    elif change == "duplicate":
        assert raw == b'{"version":1,"version":2}'
    else:
        assert json.loads(raw)["agent_id"] == (
            "foreign" if change == "binding" else data["agent_id"]
        )
    assert protocol.json is json and scope["_probe_capture"].selected is False
    facts = record_failure(tmp_path, "pi", {"result": "failed", "controller": report})
    public = json.dumps(facts)
    assert "probe_reply" not in public and report["probe_reply"]["raw_base64"] not in public


@pytest.mark.parametrize("change", ["send", "foreign", "extra", "observer_error", "early_error"])
def test_capture_does_not_query_or_change_callback_primary(tmp_path, change):
    data = {"harness": "pi", "agent_id": "logical", "pi": {"session_id": "sid", "socket": "same"}}
    scope, report = observers(tmp_path, data)
    request = {"version": 1, "operation": "probe", "agent_id": "logical", "session_id": "sid"}
    if change == "send":
        request.update(operation="send", message="PRIVATE_MESSAGE")
    elif change == "foreign":
        request["agent_id"] = "foreign"
    elif change == "extra":
        request["message"] = "PRIVATE_MESSAGE"
    elif change == "observer_error":
        scope["base64"] = SimpleNamespace(b64encode=Mock(side_effect=OSError("PRIVATE_OBSERVER")))
    report["probe_reply"] = {"old": "stale"}
    primary = protocol.ProtocolError("PRIVATE_PRIMARY")
    parsed = []

    def callback(endpoint, process, value, budget):
        assert value is request
        if change == "early_error":
            raise primary
        result = protocol.json.loads(b'{"status":"current"}')
        parsed.append(result)
        return result

    actual = Mock(side_effect=callback)
    wrapped = scope["_observe_probe_exchange"](actual)
    if change == "early_error":
        with pytest.raises(protocol.ProtocolError) as error:
            wrapped("same", object(), request, object())
        assert error.value is primary and "probe_reply" not in report
    else:
        result = wrapped("same", object(), request, object())
        assert result is parsed[0]
        if change == "observer_error":
            assert report["probe_observer_error_type"] == "OSError" and "probe_reply" not in report
        else:
            assert report["probe_reply"] == {"old": "stale"}
    assert actual.call_count == 1 and protocol.json is json
    assert scope["_probe_capture"].selected is False


def test_probe_observer_bounds_and_preserves_original_json_options(tmp_path):
    data = {"harness": "pi", "agent_id": "logical", "pi": {"session_id": "sid", "socket": "same"}}
    scope, report = observers(tmp_path, data)
    request = {"version": 1, "operation": "probe", "agent_id": "logical", "session_id": "sid"}
    calls = []

    def callback(*args):
        return protocol.json.loads(
            b'{"x":1}', object_pairs_hook=lambda pairs: calls.append(pairs) or 7
        )

    assert scope["_observe_probe_exchange"](callback)("same", None, request, None) == 7
    assert calls == [[("x", 1)]]

    def oversized(*args):
        return protocol.json.loads(b"x" * (protocol.MAX_FRAME + 1))

    with pytest.raises(json.JSONDecodeError):
        scope["_observe_probe_exchange"](oversized)("same", None, request, None)
    assert "probe_reply" not in report and report["probe_observer_error_type"] == "ValueError"
    assert protocol.json is json


def test_closed_discover_failure_is_observed_before_adapter_suppresses_it(tmp_path, monkeypatch):
    scope, report = observers(tmp_path, {})

    def discover_current(request):
        native.validate_context({})

    monkeypatch.setattr(
        managed, "discover_current", scope["_observe_probe_call"](2, discover_current)
    )
    result = managed.ManagedAdapter().discover(
        DiscoverRequest(
            tmp_path,
            {},
            "sid",
            registration_path=tmp_path / "selected.json",
        )
    )
    assert isinstance(result, Unsupported)
    assert report["discover_failure"]["class"] == "ValueError"
    assert report["discover_failure"]["site"]["file"] == "native.py"
    assert report["discover_failure"]["site"]["function"] == "validate_context"
    assert report["failure_observation"]["probe_error_phase"] == 2
    primary = OSError(errno.EACCES, "PRIVATE_PRIMARY")

    def discover_current(request):
        raise primary

    with pytest.raises(OSError) as error:
        scope["_observe_probe_call"](2, discover_current)(None)
    assert error.value is primary
    # Cleanup/later probes cannot replace the first selected primary failure.
    assert report["discover_failure"]["class"] == "ValueError"
    assert report["discover_failure"]["site"]["function"] == "validate_context"
    facts = record_failure(tmp_path, "pi", {"result": "failed", "controller": report})
    assert "PRIVATE_PRIMARY" not in json.dumps(facts) and "discover_failure" not in json.dumps(
        facts
    )


def test_selected_parser_scope_does_not_capture_another_thread_or_mask_error(tmp_path):
    data = {"harness": "pi", "agent_id": "logical", "pi": {"session_id": "sid", "socket": "same"}}
    scope, report = observers(tmp_path, data)
    request = {"version": 1, "operation": "probe", "agent_id": "logical", "session_id": "sid"}
    primary = ValueError("PRIVATE_PRIMARY")
    result = []

    def callback(*args):
        thread = threading.Thread(
            target=lambda: result.append(protocol.json.loads(b'{"private":1}'))
        )
        thread.start()
        thread.join()
        assert "probe_reply" not in report

        def rejected(pairs):
            raise primary

        return protocol.json.loads(b'{"native":1}', object_pairs_hook=rejected)

    with pytest.raises(ValueError) as failure:
        scope["_observe_probe_exchange"](callback)("same", None, request, None)
    assert failure.value is primary and result == [{"private": 1}]
    assert base64.b64decode(report["probe_reply"]["raw_base64"]) == b'{"native":1}'
    assert protocol.json is json and scope["_probe_capture"].selected is False


def test_first_selected_errno_and_site_survive_later_cleanup_failure(tmp_path):
    scope, report = observers(tmp_path, {})
    first = OSError(errno.ECONNRESET, "PRIVATE_FIRST")
    later = FileNotFoundError(errno.ENOENT, "PRIVATE_CLEANUP")

    def discover_current(request):
        raise first

    observed = scope["_observe_probe_call"](2, discover_current)
    with pytest.raises(OSError) as error:
        observed(None)
    assert error.value is first
    captured = dict(report["discover_failure"])

    def discover_current(request):
        raise later

    with pytest.raises(FileNotFoundError) as error:
        scope["_observe_probe_call"](2, discover_current)(None)
    assert error.value is later
    assert report["discover_failure"] == captured
    assert captured["class"] == "ConnectionResetError" and captured["errno"] == errno.ECONNRESET
    assert "PRIVATE" not in json.dumps(report)
