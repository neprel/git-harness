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


@pytest.mark.parametrize(
    "outcome", ["success", "echo", "observer", "cleanup", "pair-first", "pair-second"]
)
def test_direct_case_manual_sync_and_exact_cleanup_are_not_end_claims(
    tmp_path, monkeypatch, outcome
):
    import json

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
    state = {"snapshot": None, "pin": 0, "timer_alive": True}
    primary = RuntimeError("PRIVATE_ECHO_NOT_OBSERVED")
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
            self.output = b"PRIVATE_TERMINAL" + b"x" * (1024**2 + 32)
            self.renderer = SimpleNamespace(capture=lambda: capsule.FIXED + capsule.RESUME_FIXED)

        def screen(self):
            calls.append(("exit-frame",))
            return (
                "❯/exit"
                if outcome == "success" or outcome.startswith("pair-")
                else "PRIVATE_ECHO_FRAME"
            )

        def close(self):
            calls.append(("close", self.status))
            if outcome == "cleanup":
                raise ValueError("PRIVATE_CLEANUP")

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
            state["timer_alive"] = False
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
    monkeypatch.setattr(
        module,
        "process_alive",
        lambda identity: (
            state["timer_alive"] if identity.pid == timer["pid"] else case.view.status is None
        ),
    )
    monkeypatch.setattr(
        module,
        "HistoryStore",
        lambda _: SimpleNamespace(snapshot=lambda: state["snapshot"], pin=lambda: state["pin"]),
    )

    def pair(events, observed, payload, reply, *, source, output, state):
        assert observed is native and source is native
        assert state is case.report
        if payload == capsule.PAYLOAD:
            assert events == ("first-user", "first-reply") and reply == capsule.FIXED
        else:
            assert events == ("busy-user", "busy-reply") and reply == capsule.RESUME_FIXED
            assert payload == capsule.RESUME_PAYLOAD
        calls.append(("pair", case.view.status))
        if (
            outcome == "pair-first"
            and payload == capsule.PAYLOAD
            or (outcome == "pair-second" and payload == capsule.RESUME_PAYLOAD)
        ):
            raise AssertionError("strict pair refused")

    retained = []
    monkeypatch.setattr(
        module,
        "retain_closed_native_history",
        lambda *args, **kwargs: retained.append((args, kwargs)),
    )
    monkeypatch.setattr(module, "require_channel_pair", pair)
    case.onboard = lambda **kwargs: calls.append(("onboard", kwargs))
    case.selected = lambda: native

    def wait(predicate):
        result = predicate()
        if not result:
            raise primary
        return result

    case.wait = wait
    case.wait_ready = lambda *a, **kw: calls.append(("ready", kw))
    case.start_timer = start_timer
    case.core = command
    case.action = action
    case.save = lambda: None
    (tmp_path / "main-seen").touch()
    (tmp_path / "resume-main-seen").touch()
    if outcome == "observer":
        monkeypatch.setattr(
            module, "atomic_json", lambda *args: (_ for _ in ()).throw(OSError("PRIVATE_OBSERVER"))
        )
    if outcome.startswith("pair-"):
        with pytest.raises(AssertionError, match="strict pair refused"):
            case.run()
        assert len(retained) == 1
        args, kwargs = retained[0]
        assert args[0] is native and args[1] is state["snapshot"]
        assert kwargs["state"] is case.report
        assert kwargs["payload"] == (
            capsule.PAYLOAD if outcome == "pair-first" else capsule.RESUME_PAYLOAD
        )
        assert case.view.status == 0
        assert case.report["error_type"] == "AssertionError"
        assert not case.report.get("explicit_history_pair")
        assert sum(row[0] == "pair" for row in calls) == (1 if outcome == "pair-first" else 2)
        return
    if outcome != "success":
        with pytest.raises(RuntimeError) as caught:
            case.run()
        assert caught.value is primary
        assert sum(row == ("exit-frame",) for row in calls) == 1
        assert not any(row[:2] == ("action", "submit-native-exit") for row in calls)
        assert not any(row[:2] == ("core", ("sync", "--json")) for row in calls)
        assert not case.report.get("explicit_history_pair") and "native_exit" not in case.report
        assert case.report["error_type"] == "RuntimeError"
        assert case.report["error_file"] == "test_claude_inbox_native_suite.py"
        if outcome == "cleanup":
            assert case.report["cleanup_error_type"] == "ValueError"
        assert (tmp_path / "last-frame.txt").read_text() == "PRIVATE_ECHO_FRAME"
        assert len((tmp_path / "terminal.bin").read_bytes()) == 1024**2
        assert (tmp_path / "last-frame.txt").stat().st_mode & 0o777 == 0o600
        assert (tmp_path / "terminal.bin").stat().st_mode & 0o777 == 0o600
        if outcome == "observer":
            assert not (tmp_path / "controller.json").exists()
        else:
            assert (
                json.loads((tmp_path / "controller.json").read_bytes())["error_type"]
                == "RuntimeError"
            )
        from tests.support.native_isolation import record_failure

        public = record_failure(tmp_path, "claude-ordinary", {"controller": case.report})
        assert "PRIVATE" not in json.dumps(public)
        return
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
    assert not (tmp_path / "last-frame.txt").exists() and not (tmp_path / "terminal.bin").exists()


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


def test_direct_owning_record_envelope_failure_emits_only_measured_facts(tmp_path, monkeypatch):
    import hashlib
    import json

    from git_harness.history import MessageContent
    from tests.native.claude import failure_projection
    from tests.support.native_isolation import record_failure
    from tests.unit.test_claude_native_context import chronological_closed_pair_case

    value = chronological_closed_pair_case(tmp_path)
    events = value.current.events[:2]
    payload, reply = capsule.RESUME_PAYLOAD, capsule.RESUME_FIXED
    from dataclasses import replace

    prefix, suffix = "P" * 39, "S" * 543
    events = (replace(events[0], content=MessageContent(prefix + payload + suffix)), events[1])
    state = {}
    with pytest.raises(AssertionError, match="Inbox USER envelope") as original:
        inbox_controller.require_channel_pair(
            events, value.native, payload, reply, source=events[0].provenance, state=state
        )
    facts = state["failure_observation"]
    assert facts["pair_event_count"] == 2 and type(facts["pair_event_count"]) is int
    assert facts["pair_first_message"] is facts["pair_first_user"] is True
    assert facts["envelope_payload_once"] is True
    assert facts["envelope_prefix_length_match"] is facts["envelope_suffix_length_match"] is True
    assert facts["envelope_prefix_digest_match"] is facts["envelope_suffix_digest_match"] is False
    # Controlled expected bytes qualify through the SAME strict decision; no Native claim.
    monkeypatch.setattr(
        capsule, "_INBOX_PREFIX_DIGEST", hashlib.sha256(prefix.encode()).hexdigest()
    )
    monkeypatch.setattr(
        capsule, "_INBOX_SUFFIX_DIGEST", hashlib.sha256(suffix.encode()).hexdigest()
    )
    inbox_controller.require_channel_pair(
        events, value.native, payload, reply, source=events[0].provenance
    )
    assert str(original.value) == "Inbox USER envelope"
    for case in ("claude-channels", "claude-ordinary"):
        public = record_failure(tmp_path / case, case, {"controller": state})
        assert all(public["observation"][key] == flag for key, flag in facts.items())
        rendered = json.dumps(public)
        assert (
            payload not in rendered
            and prefix not in rendered
            and value.native.session_id not in rendered
        )
    from tests.unit.test_claude_failure_stdout import emit, fact

    row = fact()
    row["observation"] = facts
    stdout = json.loads(emit(monkeypatch, [row]))["native_failure_facts"][0]["observation"]
    assert all(stdout[key] == flag for key, flag in facts.items())
    malformed = {
        "failure_observation": {
            "history_prior_count": True,
            "history_current_count": -1,
            "history_new_count": 1_000_001,
            "pair_event_count": 0,
            "pair_first_user": 1,
            "envelope_payload_once": True,
        }
    }
    assert failure_projection.closed_channel_wait(malformed)["observation"] == {
        "pair_event_count": 0,
        "envelope_payload_once": True,
    }
    assert value.path.read_bytes() == value.native_bytes
    with pytest.raises(AssertionError, match="exact saved pair"):
        inbox_controller.require_channel_pair(
            events,
            value.native,
            payload,
            "wrong reply",
            source=events[0].provenance,
            state={"failure_observation": None},
        )
