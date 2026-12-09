"""Pinned exact-ID absence, independent drains and unchanged uncertainty guards."""

import copy
import json
import time
from dataclasses import replace

import pytest

from git_harness.activation import ActivationState, VerifyResult
from git_harness.defaults import DEFAULTS
from git_harness.delivery import DeliveryStatus
from git_harness.errors import GitHarnessError
from git_harness.harnesses.base import MissingHistory, ProbeRequest
from git_harness.harnesses.opencode import api, origin, read, read_context, witness
from git_harness.harnesses.opencode.api import APIError, SessionAbsent
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession
from git_harness.validation import duration
from tests.unit.test_opencode_api import CWD, PAYLOAD, SID, history_request, server


def absence(sid=SID):
    return {
        "_tag": "SessionNotFoundError",
        "sessionID": sid,
        "message": "Session not found: " + sid,
    }


def missing_export(state, status=404, body=None):
    state["overrides"]["GET", "/api/experimental/session/" + SID + "/export"] = (
        status,
        absence() if body is None else body,
    )


def test_exact_typed_export_absence_is_bracketed_by_native_health():
    with server() as (state, client):
        missing_export(state)
        with pytest.raises(SessionAbsent) as error:
            client.export(SID, CWD, 1)
        assert error.value.session_id == SID and error.value.status == 404
        assert state["info_count"] == 2
        assert all(method == "GET" for method, *_ in state["requests"])


@pytest.mark.parametrize("busy", [False, True])
def test_absent_row_still_queries_independent_actual_drain(busy):
    with server() as (state, client):
        state["overrides"]["GET", "/api/session/" + SID] = (404, absence())
        state["busy"] = busy
        assert client.busy(SID, CWD, 1) is busy
        assert state["info_count"] == 2
        assert any(path == "/api/session/active" for _, path, *_ in state["requests"])


@pytest.mark.parametrize(
    "change",
    ["tag", "sid", "message", "extra", "wrapper", "status200", "status503", "duplicate", "utf8"],
)
def test_other_status_or_nonexact_dto_is_not_missing(change):
    with server() as (state, client):
        body, status = absence(), 404
        if change == "tag":
            body["_tag"] = "MessageNotFoundError"
        elif change == "sid":
            body = absence("ses_unrelated")
        elif change == "message":
            body["message"] = "sensitive untrusted marker"
        elif change == "extra":
            body["future"] = True
        elif change == "wrapper":
            body = {"error": body}
        elif change.startswith("status"):
            status = int(change.removeprefix("status"))
        elif change == "duplicate":
            body = (json.dumps(body)[:-1] + ',"_tag":"SessionNotFoundError"}').encode()
        else:
            body = b"\xff"
        missing_export(state, status, body)
        with pytest.raises(APIError) as error:
            client.export(SID, CWD, 1)
        assert not isinstance(error.value, SessionAbsent)
        assert "sensitive untrusted marker" not in str(error.value)


@pytest.mark.parametrize(
    "path,body",
    [
        ("/api/info", None),
        ("/api/session/active", None),
        ("/api/experimental/session/import", PAYLOAD),
    ],
)
def test_absence_dto_on_health_activity_or_write_path_is_only_api_error(path, body):
    with server() as (state, client):
        state["overrides"]["POST" if body else "GET", path] = (404, absence())
        with pytest.raises(APIError) as error:
            client._request(path, time.monotonic() + 1, body)
        assert not isinstance(error.value, SessionAbsent)
        assert error.value.ambiguous is (body is not None)


def test_delivering_to_absent_session_never_becomes_history_attestation_or_posts():
    with server() as (state, client):
        state["overrides"]["GET", "/api/session/" + SID] = (404, absence())
        assert client.queue(SID, CWD, "fixed owned input", 1).status == DeliveryStatus.UNCERTAIN
        assert all(method == "GET" for method, *_ in state["requests"])


def test_typed_absence_after_changed_health_stays_unverified(monkeypatch):
    with server() as (state, client):
        missing_export(state)
        original = client._info
        calls = []

        def health(deadline):
            original(deadline)
            calls.append(True)
            if len(calls) == 2:
                raise APIError("changed peer after absence")

        monkeypatch.setattr(client, "_info", health)
        with pytest.raises(APIError) as error:
            client.export(SID, CWD, 1)
        assert not isinstance(error.value, SessionAbsent) and len(calls) == 2


@pytest.mark.parametrize("change", ["same", "backend", "origin", "deadline"])
def test_adapter_attests_only_after_backend_origin_and_deadline_recheck(monkeypatch, change):
    from types import SimpleNamespace

    from git_harness import activation

    with server() as (state, client):
        missing_export(state)
        selected = {
            "version": 1,
            "mode": "managed",
            "service_file": "/fixture/service.json",
            "database": "/fixture/opencode.db",
        }
        receipt = read_context.encode(selected, CWD)
        native = NativeSession("opencode", SID, CWD, history_context=receipt)
        request = replace(history_request(), session=native)
        monkeypatch.setattr(origin, "connect", lambda *args, **kw: (client, "actual-backend"))
        monkeypatch.setattr(read, "process_alive", lambda actual: change != "backend")
        calls = []
        deadline_budgets, elapsed = [], [0.0]

        def recheck(*args):
            calls.append(args)
            if change == "origin":
                raise APIError("changed origin")
            if change == "deadline":
                elapsed[0] += deadline_budgets[0].remaining() + 0.01

        monkeypatch.setattr(origin, "recheck", recheck)
        if change == "deadline":
            original_budget = read.Budget

            def tracked_budget(timeout):
                budget = original_budget(timeout)
                deadline_budgets.append(budget)
                return budget

            monkeypatch.setattr(
                activation,
                "time",
                SimpleNamespace(monotonic=lambda: time.monotonic() + elapsed[0]),
            )
            monkeypatch.setattr(read, "Budget", tracked_budget)
            request = replace(request, timeout=duration(DEFAULTS.timeout))
        if change == "same":
            result = read.read(request)
            assert isinstance(result, MissingHistory) and result.session == native
            assert len(calls) == 1
        else:
            with pytest.raises(GitHarnessError) as error:
                read.read(request)
            assert error.value.exit_code == 5
            if change == "deadline":
                assert len(deadline_budgets) == len(calls) == 1


@pytest.mark.parametrize("busy", [False, True])
def test_import_context_probe_preserves_actual_activity_after_row_absence(monkeypatch, busy):
    with server() as (state, client):
        state["overrides"]["GET", "/api/session/" + SID] = (404, absence())
        state["busy"] = busy
        selected = {
            "version": 1,
            "mode": "managed",
            "service_file": "/fixture/service.json",
            "database": "/fixture/opencode.db",
        }
        native = NativeSession(
            "opencode", SID, CWD, history_context=read_context.encode(selected, CWD)
        )
        monkeypatch.setattr(origin, "connect", lambda *args, **kw: (client, "actual-backend"))
        monkeypatch.setattr(origin, "recheck", lambda *args: None)
        assert (
            witness.WitnessAdapter()
            .probe(ProbeRequest(native, duration(DEFAULTS.timeout)))
            .available
            is busy
        )


def test_absent_error_is_size_bounded(monkeypatch):
    with server() as (state, client):
        monkeypatch.setattr(api, "_MAX_RESPONSE", 256)
        value = copy.deepcopy(absence())
        value["message"] = "x" * 512
        missing_export(state, body=value)
        with pytest.raises(APIError) as error:
            client.export(SID, CWD, 1)
        assert not isinstance(error.value, SessionAbsent)


@pytest.mark.parametrize("view", ["current", "unknown", "revoked", "dead", "v1-backend-dead"])
@pytest.mark.parametrize("busy", [False, True])
def test_absent_row_never_bypasses_busy_or_existing_view_rules(monkeypatch, view, busy):
    with server() as (state, client):
        request = history_request()
        enrolled = request.session.enrollment
        value = json.loads(enrolled.responder.identity)
        backend = ProcessIdentity(2222, 2.0)
        value["backend"] = {"pid": backend.pid, "created_at": backend.created_at}
        enrolled = replace(
            enrolled, responder=replace(enrolled.responder, identity=json.dumps(value))
        )
        native = replace(request.session, enrollment=enrolled)
        state["overrides"]["GET", "/api/session/" + SID] = (404, absence())
        state["busy"] = busy
        monkeypatch.setattr(read_context, "enrolled_client", lambda captured: (client, backend))

        def alive(process):
            if process == backend:
                return view != "v1-backend-dead"
            return view != "dead"

        monkeypatch.setattr(witness, "process_alive", alive)
        monkeypatch.setattr(
            witness,
            "verify",
            lambda request: VerifyResult(
                {"current": ActivationState.CURRENT, "revoked": ActivationState.REVOKED}.get(
                    view, ActivationState.UNKNOWN
                )
            ),
        )
        result = witness.WitnessAdapter().probe(ProbeRequest(native, duration(DEFAULTS.timeout)))
        expected = (
            None
            if view == "v1-backend-dead"
            else True
            if busy or view == "current"
            else False
            if view in {"revoked", "dead"}
            else None
        )
        assert result.available is expected
        if view == "v1-backend-dead":
            assert not state["requests"]
        else:
            assert any(path == "/api/session/active" for _, path, *_ in state["requests"])


def test_absence_body_drip_cannot_extend_total_deadline():
    def drip(handler):
        raw = json.dumps(absence()).encode()
        handler.send_response(404)
        handler.send_header("Content-Length", str(len(raw)))
        handler.end_headers()
        try:
            for byte in raw:
                handler.wfile.write(bytes([byte]))
                handler.wfile.flush()
                state["clock"].advance(0.01)
        except OSError:
            pass

    with server() as (state, client):
        state["overrides"]["GET", "/api/experimental/session/" + SID + "/export"] = drip
        with pytest.raises(APIError) as error:
            client.export(SID, CWD, 0.08)
        assert not isinstance(error.value, SessionAbsent)
