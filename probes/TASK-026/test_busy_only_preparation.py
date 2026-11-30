"""Busy gate fixture and actual controller stand-ins; no Native process."""

import importlib
import json
import threading
import time
import urllib.error
import urllib.request
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace

import pytest


@pytest.fixture
def modules(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).parent))
    monkeypatch.syspath_prepend(str(Path(__file__).parents[2] / "works"))
    return importlib.import_module("busy_only_fixture"), importlib.import_module("busy_only_probe")


def body(f, second=False):
    rows = [{"role": "user", "parts": [{"text": f.SEED}]}]
    if second:
        rows += [
            {"role": "model", "parts": [{"text": f.REPLY}]},
            {"role": "user", "parts": [{"text": f.SECOND}]},
        ]
    return {"contents": rows}


def post(server, path, value):
    request = urllib.request.Request(
        f"http://127.0.0.1:{server.server_port}" + path,
        data=json.dumps(value).encode(),
        headers={"x-goog-api-key": "task026-local-dummy", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=3) as response:
            return response.status, json.load(response)
    except urllib.error.HTTPError as error:
        return error.code, json.load(error)


def test_real_first_main_blocks_then_fixed_title_is_exact_and_bounded(modules, monkeypatch):
    import hashlib

    f, _ = modules
    replies = []
    with f.fixture() as server:
        server.main_ready.set()
        thread = threading.Thread(
            target=lambda: replies.append(post(server, f.PREFIX + ":generateContent", body(f)))
        )
        thread.start()
        try:
            assert server.first_main_blocked.wait(1) and not replies
        finally:
            server.release_first_main.set()
            thread.join(2)
        assert not thread.is_alive() and replies[0][0] == 200
        server.send_ready.set()
        assert post(server, f.PREFIX + ":generateContent", body(f, True))[0] == 200
        # A reconstructed synthetic request exercises HTTP response/cap handling;
        # its test-only hash is NOT the retained native847byte request's hash.
        raw = json.dumps(body(f)).encode().ljust(847, b" ")
        monkeypatch.setattr(f, "AUX_HASH", hashlib.sha256(raw).hexdigest())
        request = urllib.request.Request(
            f"http://127.0.0.1:{server.server_port}" + f.AUX + "?alt=sse",
            data=raw,
            headers={"x-goog-api-key": f.KEY},
        )
        with urllib.request.urlopen(request, timeout=2) as response:
            assert response.status == 200
            payload = response.read()
            assert payload.startswith(b"data: ")
            assert (
                json.loads(payload[6:])["candidates"][0]["content"]["parts"][0]["text"] == f.TITLE
            )
        assert len(server.fixed_auxiliary) == 1 and not server.refused.is_set()
        with pytest.raises(urllib.error.HTTPError):
            urllib.request.urlopen(request, timeout=2)
        assert server.refused.is_set()


def test_exact_auxiliary_hash_refuses_unobserved_request_and_unicode_is_unique(modules):
    f, _ = modules
    f.validate_seed(body(f, True), 1)
    value = body(f, True)
    value["contents"][-1]["parts"].append({"text": f.SECOND})
    with pytest.raises(ValueError):
        f.validate_seed(value, 1)
    with f.fixture() as server:
        assert post(server, f.AUX + "?alt=sse", body(f))[0] == 400
        assert not server.fixed_auxiliary and server.refused.is_set()


def test_history_conflict_keeps_static_reason_and_all_row_facts(modules, monkeypatch, tmp_path):
    from git_harness.harnesses.antigravity import history
    from git_harness.history import (
        EventKind,
        HistoryConflict,
        MessageContent,
        PortableEvent,
        Provenance,
        Role,
        canonical_event_id,
    )

    f, _ = modules
    helper = importlib.import_module("busy_only_history")
    sid = "11111111-1111-4111-8111-111111111111"
    trajectory = "22222222-2222-4222-8222-222222222222"
    provenance = Provenance("codex", "source", 0)
    event = PortableEvent(
        canonical_event_id(provenance),
        provenance,
        EventKind.MESSAGE,
        MessageContent(f.SEED),
        Role.USER,
    )
    raw, _ = history.serialize_candidate(
        (event,), sid, trajectory, tmp_path, "2026-11-30T00:00:00Z"
    )
    path = tmp_path / (sid + ".db")
    path.write_bytes(raw)

    def conflict(*args):
        raise HistoryConflict("Antigravity database identity is ambiguous or changed")

    monkeypatch.setattr(helper, "decode", conflict)
    report = helper.snapshot(path)
    assert report["sqlite_header_versions"] == [1, 1]
    assert "codec" not in report
    assert "identity is ambiguous" in report["codec_error"]["reason"]
    assert report["native_rows"][0]["status"] == 3
    assert report["native_rows"][0]["has_subtrajectory"] == 0
    assert report["native_rows"][0]["step_payload"]["bytes"] > 0
    assert "sha256" in report["native_rows"][0]["metadata"]


def test_actual_controller_sends_while_main_held_without_keyboard_or_codec_prerequisite(
    modules, monkeypatch, tmp_path
):
    from git_harness.delivery import DeliveryResult, DeliveryStatus
    from git_harness.harnesses.antigravity import delivery

    f, probe = modules
    root, output = tmp_path / "profile", tmp_path / "evidence"
    output.mkdir()
    sid = "11111111-2222-4333-8444-555555555555"
    sent = []
    server = SimpleNamespace(
        server_port=1,
        main=1,
        discovery=0,
        requests=[],
        rejected=[],
        fixed_auxiliary=[],
        first_main_blocked=threading.Event(),
        release_first_main=threading.Event(),
        send_ready=threading.Event(),
        refused=threading.Event(),
        first_main_wait_started=time.monotonic(),
    )
    server.first_main_blocked.set()

    @contextmanager
    def fixture():
        yield server

    class Renderer:
        def capture(self):
            return "> \nesc to cancel" + ("\n" + f.SECOND_REPLY if sent else "")

    class View:
        status, pid, birth, master = None, 100, 5.0, 9
        output = b"\x1b[?2004h"
        renderer = Renderer()

        def __init__(self, argv, env, cwd):
            event = {"origin_verified": True, "conversation_id": sid}
            (output / "hook-SessionStart-1.json").write_text(json.dumps(event))

        def pump(self):
            pass

        def screen(self):
            return self.renderer.capture()

        def close(self):
            self.status = -9
            return True

    def snapshot(path, prefix=None):
        first = {"idx": 0, "step_type": 14, "status": 3, "step_payload": {"sha256": "fixed"}}
        if not sent:
            return {
                "native_rows": [first],
                "codec_error": {"reason": "controlled incomplete metadata"},
            }
        return {
            "native_rows": [first, {"idx": 1, "status": 3}],
            "codec": {"events": probe.expected_turns()},
        }

    def send(request):
        assert server.first_main_blocked.is_set() and not server.release_first_main.is_set()
        assert request.message == f.SECOND and request.session.session_id == sid
        sent.append(request)
        (output / "hook-Stop-1.json").write_text(
            json.dumps(
                {
                    "origin_verified": True,
                    "conversation_id": sid,
                    "fully_idle": True,
                }
            )
        )
        return DeliveryResult(DeliveryStatus.ACCEPTED, "test receipt", "native")

    monkeypatch.setattr(probe, "ROOT", root)
    monkeypatch.setattr(probe, "OUTPUT", output)
    monkeypatch.setattr(probe, "guard", lambda: None)
    monkeypatch.setattr(probe.resource, "setrlimit", lambda *a: None)
    monkeypatch.setattr(probe.psutil, "Process", lambda pid: SimpleNamespace(create_time=lambda: 5))
    monkeypatch.setattr(probe.os, "write", lambda *a: pytest.fail("no keyboard prerequisite"))
    monkeypatch.setattr(probe, "consent", lambda *a: None)
    monkeypatch.setattr(probe, "submit_step", lambda *a: None)
    monkeypatch.setattr(probe, "composer_candidate", lambda *a: True)
    monkeypatch.setattr(probe, "read_cursor", lambda *a: (2, 0))
    monkeypatch.setattr(delivery, "send", send)
    monkeypatch.setattr(importlib.import_module("busy_only_history"), "snapshot", snapshot)
    monkeypatch.setitem(
        probe.sys.modules,
        "ready_fixture",
        SimpleNamespace(
            KEY=f.KEY,
            SELECTOR=f.SELECTOR,
            fixture=fixture,
        ),
    )
    monkeypatch.setitem(
        probe.sys.modules, "tests.native.claude.channel_controller", SimpleNamespace(View=View)
    )
    assert probe.controller() == 0
    report = json.loads((output / "terms.json").read_text())
    assert len(sent) == 1 and server.release_first_main.is_set()
    assert all(
        report[key]
        for key in (
            "main_held_at_send",
            "main_held_through_api",
            "native_prefix_same",
            "completed_send_turn",
        )
    )


@pytest.mark.parametrize(
    "missing",
    [None, "api", "history", "reply", "identity", "held", "prefix"],
)
def test_capsule_keeps_queue_admission_distinct_from_completed_busy_turn(
    modules, monkeypatch, tmp_path, missing
):
    from tests.support import native_isolation

    _, probe = modules
    output = tmp_path / "out"
    monkeypatch.setattr(probe, "OUTPUT", output)
    monkeypatch.setattr(probe, "guard", lambda: None)
    monkeypatch.setattr(probe.resource, "setrlimit", lambda *a: None)
    monkeypatch.setattr(probe, "__file__", str(tmp_path / "busy_only_probe.py"))
    (tmp_path / "busy-only-manifest.json").write_text(json.dumps({"inputs": {}}))
    monkeypatch.setattr(native_isolation, "enable_loopback", lambda: None)
    observation = {
        "native_send": {
            "attempted": True,
            "result": {"status": "uncertain" if missing == "api" else "accepted"},
        },
        "completed_send_turn": True,
        "saw_api_reply": missing != "reply",
        "verified_ids": ["current", "other"] if missing == "identity" else ["current"],
        "history": {
            "codec": {"events": probe.expected_turns()[: 2 if missing == "history" else 4]}
        },
        "main_held_at_send": missing != "held",
        "main_held_through_api": missing != "held",
        "native_prefix_same": missing != "prefix",
    }

    def audited(argv, **kwargs):
        kwargs["trace"].write_bytes(b"1 connect(AF_UNIX) = 0\n")
        (output / "terms.json").write_text(json.dumps(observation))
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(native_isolation, "run_audited_client", audited)
    assert probe.capsule() == (0 if missing is None else 1)
    result = json.loads((output / "capsule.json").read_text())
    assert result["acceptance"] is False and result["audit_status"] == "passed"
