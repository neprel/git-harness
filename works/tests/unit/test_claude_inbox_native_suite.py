"""Finite Inbox fixture boundaries; no Native client or private request fixture."""

from types import SimpleNamespace

import pytest

from git_harness.processes import ProcessIdentity
from git_harness.session import Target
from tests.native.claude import capsule, inbox_controller
from tests.unit.test_current_native_session import current as current_fixture

current = current_fixture


@pytest.mark.parametrize(
    "text",
    [
        None,
        "",
        "literal",
        capsule.channel_payload("literal"),
        "X" * 39 + "literal" + "Y" * 543,
        "literal" * 2,
    ],
)
def test_observed_inbox_oracle_refuses_unknown_or_old_envelope(text):
    assert not capsule.inbox_user(text, "literal")


def test_request_capture_precedes_interpretation_and_is_private_exclusive(tmp_path):
    import json
    import stat

    body = {"unknown": "retained before refusal"}
    capsule.capture_request(tmp_path, 1, body)
    path = tmp_path / "request-1.private.json"
    assert stat.S_IMODE(path.stat().st_mode) == 0o600
    assert json.loads(path.read_text()) == body
    with pytest.raises(FileExistsError):
        capsule.capture_request(tmp_path, 1, {})
    assert json.loads(path.read_text()) == body


def test_direct_case_manual_sync_and_exact_cleanup_are_not_end_claims(tmp_path, monkeypatch):
    module = inbox_controller
    calls = []
    target = Target(tmp_path / "selected/agent.json", tmp_path)
    native = SimpleNamespace(
        owner=SimpleNamespace(agent_id="logical", process=ProcessIdentity(42, 1)),
        harness="claude",
        session_id="sid",
        endpoints={"socket": "native"},
    )
    descriptor = {"agent_id": "logical"}
    timer = {"id": "captured-uuid", "pid": 43, "created_at": 2}
    state = {"snapshot": None, "pin": 0}
    case = module.DirectInbox.__new__(module.DirectInbox)
    case.target, case.output, case.client = target, tmp_path, "/actual/native"
    case.report = {}
    case.view = None
    monkeypatch.setenv("DISABLE_TELEMETRY", "1")
    monkeypatch.setenv("CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC", "1")
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path))

    class View:
        def __init__(self, argv, environment, cwd):
            calls.append(("launch", argv, cwd))
            self.status = None
            self.renderer = SimpleNamespace(capture=lambda: capsule.FIXED + capsule.RESUME_FIXED)

        def screen(self):
            return "❯/exit"

        def close(self):
            calls.append(("close", self.status))

    def command(*args, expected=0):
        calls.append(("core", args, case.view.status))
        if args[0] == "sync":
            assert case.view.status == 0
            state["snapshot"] = SimpleNamespace(
                events=("first-user", "first-reply", "busy-user", "busy-reply"), source=native
            )
            state["pin"] = 1
        if args[:2] == ("stop", "--timer"):
            assert args[2] == timer["id"]
        if args[:2] == ("message", capsule.RESUME_PAYLOAD):
            assert not (tmp_path / "allow-response").exists() and case.view.status is None
        refused = args[0] == "message" and args[1] not in (capsule.PAYLOAD, capsule.RESUME_PAYLOAD)
        return SimpleNamespace(
            returncode=5 if refused else 0,
            stdout="Message sent.\n" if not refused else "",
            stderr="",
        )

    def action(name, raw, expected=None):
        if expected is not None:
            assert expected("❯/exit") and not expected("permission modal")
        calls.append(("action", name, raw))
        if raw == b"\r":
            case.view.status = 0

    def start_timer():
        case.report.update(timer=timer, workers=1, timers=1)

    monkeypatch.setattr(
        module,
        "refuse_foreign_capture",
        lambda *a, **kw: calls.append(("foreign-capture-negative",)),
    )
    monkeypatch.setattr(module, "View", View)
    monkeypatch.setattr(module, "read_registration", lambda target: descriptor)
    monkeypatch.setattr(module, "process_alive", lambda _: case.view.status is None)
    monkeypatch.setattr(
        module,
        "HistoryStore",
        lambda _: SimpleNamespace(snapshot=lambda: state["snapshot"], pin=lambda: state["pin"]),
    )

    def pair(events, observed, payload, reply, *, source, output):
        assert observed is native and source is native
        if payload == capsule.PAYLOAD:
            assert events == ("first-user", "first-reply") and reply == capsule.FIXED
        else:
            assert events == ("busy-user", "busy-reply") and reply == capsule.RESUME_FIXED
            assert payload == capsule.RESUME_PAYLOAD
        calls.append(("pair", case.view.status))

    monkeypatch.setattr(module, "require_channel_pair", pair)
    case.onboard = lambda **kwargs: calls.append(("onboard", kwargs))
    case.selected = lambda: native
    case.wait = lambda predicate: predicate()
    case.wait_ready = lambda *a, **kw: calls.append(("ready", kw))
    case.start_timer = start_timer
    case.core = command
    case.action = action
    case.save = lambda: None
    (tmp_path / "main-seen").touch()
    (tmp_path / "resume-main-seen").touch()
    case.run()
    assert calls[0] == ("launch", ["/actual/native", "--session-id", module.SID], tmp_path)
    assert [c for c in calls if c[0] == "core" and c[1][0] == "sync"] == [
        ("core", ("sync", "--json"), 0),
        ("core", ("sync", "--json"), 0),
    ]
    assert case.report["explicit_history_pair"] and case.report["callbacks_no_bulk_history"]
    assert case.report["external_timer_explicit_cleanup"]
    assert not case.report["forced_fixture_cleanup"]
    assert calls[-2:] == [("core", ("stop", "--timer", "captured-uuid"), 0), ("close", 0)]


def test_busy_fixture_foreign_capture_runs_real_core_guard_without_probe_or_send(
    current,
    monkeypatch,
):
    from tests.native.claude import controller

    monkeypatch.setattr(controller, "HARNESSES", {"fixture": current.adapter})
    current.adapter.probe = lambda _: pytest.fail("foreign capture reached Native probe")
    current.adapter.send = lambda _: pytest.fail("foreign capture reached Native write")
    controller.refuse_foreign_capture(current.target, current.native, 1)
    assert len(current.calls) == 1
