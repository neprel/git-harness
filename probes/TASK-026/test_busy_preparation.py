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
    return importlib.import_module("busy_fixture"), importlib.import_module("busy_probe")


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


def test_real_first_main_blocks_until_release_second_preserves_unicode_and_caps(modules):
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
        for marker in (f.SEED, f.SEED, f.SECOND, f.SECOND):
            assert post(server, f.AUX, {"contents": [{"parts": [{"text": marker}]}]})[0] == 400
        assert server.auxiliary_turns == [2, 2] and not server.refused.is_set()
        assert post(server, f.AUX, body(f))[0] == 400 and server.refused.is_set()


def test_provider_rejects_unsubmitted_draft_anywhere_and_duplicate_unicode(modules):
    f, _ = modules
    f.validate_seed(body(f, True), 1)
    value = body(f, True)
    value["contents"][-1]["parts"].append({"text": f.SECOND})
    with pytest.raises(ValueError):
        f.validate_seed(value, 1)
    with pytest.raises(ValueError, match="unsubmitted draft"):
        f.classify({"systemInstruction": {"parts": [{"text": f.DRAFT}]}})


def test_real_draft_predicate_permits_busy_hint_and_keeps_modal_exact_input_guards(modules):
    _, probe = modules
    frame = "> " + probe.DRAFT + "\nGemini 3.8 Flash · low\nGemini API key\nesc to interrupt"
    cursor = (2 + len(probe.DRAFT), 0)
    paste = b"\x1b[?2004h"
    assert probe.draft_composer(frame, cursor, paste, probe.DRAFT)
    empty = frame.replace("> " + probe.DRAFT, "> ")
    assert probe.draft_composer(empty, (2, 0), paste, "")
    assert not probe.draft_composer(frame, cursor, paste, "different")
    assert not probe.draft_composer(frame, cursor, b"", probe.DRAFT)
    for modal in ("permission request", "esc to cancel", "terms of service", "approve"):
        assert not probe.draft_composer(frame + "\n" + modal, cursor, paste, probe.DRAFT)
    assert not probe.draft_composer(frame + "\n> duplicate", cursor, paste, probe.DRAFT)


def test_actual_controller_sends_once_while_main_held_after_draft_readback(
    modules, monkeypatch, tmp_path
):
    from git_harness.delivery import DeliveryResult, DeliveryStatus
    from git_harness.harnesses.antigravity import delivery

    f, probe = modules
    root, output = tmp_path / "profile", tmp_path / "evidence"
    output.mkdir()
    sid = "11111111-2222-4333-8444-555555555555"
    sent, pasted = [], []
    server = SimpleNamespace(
        server_port=1,
        main=1,
        discovery=0,
        requests=[],
        rejected=[],
        negative=[],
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
            return "> " + (probe.DRAFT if pasted else "") + ("\n" + f.SECOND_REPLY if sent else "")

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
        events = probe.expected_turns()[: 4 if sent else 1]
        return {
            "steps": [],
            "codec": {
                "events": events,
                "cursor": {"record_count": 1},
                "record_count": len(events),
                "provided_prefix_verified": prefix is not None,
            },
        }

    def send(request):
        assert server.first_main_blocked.is_set() and not server.release_first_main.is_set()
        assert pasted == [b"\x1b[200~" + probe.DRAFT.encode() + b"\x1b[201~"]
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
    monkeypatch.setattr(probe.os, "write", lambda fd, raw: pasted.append(raw) or len(raw))
    monkeypatch.setattr(probe, "consent", lambda *a: None)
    monkeypatch.setattr(probe, "submit_step", lambda *a: None)
    monkeypatch.setattr(probe, "composer_candidate", lambda *a: True)
    monkeypatch.setattr(probe, "read_cursor", lambda *a: (2 + len(probe.DRAFT) if pasted else 2, 0))
    monkeypatch.setattr(delivery, "send", send)
    monkeypatch.setattr(importlib.import_module("busy_history"), "snapshot", snapshot)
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
            "draft_readback_before_send",
            "draft_retained_after_turns",
            "native_prefix_same",
            "completed_send_turn",
        )
    )


@pytest.mark.parametrize(
    "missing",
    [None, "api", "history", "reply", "identity", "held", "draft_before", "draft_after", "prefix"],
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
    monkeypatch.setattr(probe, "__file__", str(tmp_path / "busy_probe.py"))
    (tmp_path / "busy-r1-manifest.json").write_text(json.dumps({"inputs": {}}))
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
        "draft_readback_before_send": missing != "draft_before",
        "draft_retained_after_turns": missing != "draft_after",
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
