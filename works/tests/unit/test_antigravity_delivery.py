"""Receipt semantics only; no native execution or current-TUI attestation."""

from pathlib import Path

import pytest

from git_harness.delivery import DeliveryStatus
from git_harness.harnesses.antigravity import delivery, native
from git_harness.harnesses.base import SendRequest, Unsupported
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner

OWNER = RuntimeOwner("test", ProcessIdentity(123, 42.0), "native-test")
SID = "11111111-1111-4111-8111-111111111111"
SESSION = NativeSession("antigravity", SID, Path("/workspace"), owner=OWNER)
REQUEST = SendRequest(SESSION, "Привет\nλ🙂", 1.5, OWNER)


def receipt(recipient=SID, content=REQUEST.message):
    return {"sendMessage": {"recipientId": recipient, "content": content}}


def test_exact_payload_and_owner_one_call_translated_to_common_admission(monkeypatch):
    calls = []
    monkeypatch.setattr(native, "SUPPORTED", True)

    def invoke(*args, **kwargs):
        calls.append((args, kwargs))
        return native.Result(True, True, 0, receipt())

    monkeypatch.setattr(native, "invoke", invoke)
    result = delivery.send(REQUEST)
    assert result.status == DeliveryStatus.ACCEPTED and result.transport == "native"
    assert calls == [
        ((SESSION, "send-message", 1.5), {"message": REQUEST.message, "expected_owner": OWNER})
    ]


@pytest.mark.parametrize(
    "outcome",
    [
        native.Result(True, False),
        native.Result(True, True, 1, receipt()),
        native.Result(True, True, 0, receipt(), "native refusal"),
        native.Result(True, True, 0, None),
        native.Result(True, True, 0, {}),
        native.Result(True, True, 0, receipt("different-id")),
        native.Result(True, True, 0, receipt(content="different text")),
        native.Result(True, True, 0, receipt(content="")),
        native.Result(True, True, 0, receipt(content=None)),
        native.Result(True, True, 0, {"sendMessage": "invalid"}),
    ],
)
def test_started_without_correlated_receipt_stays_uncertain_without_retry(monkeypatch, outcome):
    calls = []
    monkeypatch.setattr(native, "SUPPORTED", True)
    monkeypatch.setattr(native, "invoke", lambda *a, **kw: calls.append((a, kw)) or outcome)
    assert delivery.send(REQUEST).status == DeliveryStatus.UNCERTAIN
    assert len(calls) == 1


def test_prelaunch_refusal_is_definite_non_delivery(monkeypatch):
    monkeypatch.setattr(native, "SUPPORTED", True)
    monkeypatch.setattr(native, "invoke", lambda *a, **kw: native.Result(False, False))
    assert delivery.send(REQUEST).status == DeliveryStatus.UNAVAILABLE


def test_owner_mismatch_and_unsupported_platform_do_not_invoke(monkeypatch):
    from dataclasses import replace

    monkeypatch.setattr(native, "invoke", lambda *a, **kw: pytest.fail("must not invoke"))
    monkeypatch.setattr(native, "SUPPORTED", False)
    assert isinstance(delivery.send(REQUEST), Unsupported)
    monkeypatch.setattr(native, "SUPPORTED", True)
    other = RuntimeOwner("other", ProcessIdentity(456, 43.0), "different")
    assert (
        delivery.send(replace(REQUEST, expected_owner=other)).status == DeliveryStatus.UNAVAILABLE
    )


@pytest.mark.parametrize(
    "outcome,status",
    [
        (native.ConfiguredSend(False), DeliveryStatus.UNAVAILABLE),
        (native.ConfiguredSend(True), DeliveryStatus.UNCERTAIN),
        (native.ConfiguredSend(True, True), DeliveryStatus.ACCEPTED),
    ],
)
def test_current_configured_native_send_distinguishes_pre_send_failure_and_admission(
    monkeypatch, outcome, status
):
    calls = []

    def configured(session, message, owner, timeout):
        calls.append((session, message, owner, timeout))
        return outcome

    monkeypatch.setattr(native, "send_configured", configured)
    request = REQUEST
    result = delivery.send_configured(request)
    assert result.status == status
    assert len(calls) == 1
