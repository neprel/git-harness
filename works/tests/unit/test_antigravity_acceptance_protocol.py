"""Finite native acceptance fixtures; these controls never execute a native client."""

import copy
import hashlib
import json
import urllib.error
import urllib.request

import pytest

from tests.native.antigravity import protocol as p

SENDER = "/tmp/native-fixture/.sessions/chosen.json"
WATCH = {
    "event": "fs.changed",
    "changes": [{"type": "created", "path": "trigger.watched"}],
    "message": p.WATCH,
}
TIMER = {"event": "timer.tick", "timestamp": "2026-12-01T00:00:00Z", "message": p.TIMER}


def test_callback_summary_exports_only_existing_fixed_source_categories():
    from tests.native.antigravity.controller import callback_failure_facts

    facts = [
        {
            "pid": 1,
            "stage": "register",
            "error": "GitHarnessError",
            "site": ["remaining", 119],
            "budget_expired": True,
        },
        {"pid": 2, "stage": "after_status", "result": "complete"},
    ]
    assert callback_failure_facts(facts) == {
        "callback_count": 2,
        "callback_failed_count": 1,
        "callback_stage": 4,
        "callback_error": 8,
        "callback_budget_expired": True,
        "callback_site_line": 119,
        "callback_site": 5,
    }
    facts[0].update(error="PRIVATE_CLASS", stage="PRIVATE_MODEL", site=["PRIVATE_TOKEN", 1])
    output = callback_failure_facts(facts)
    assert (
        output["callback_error"] == 99 and output["callback_stage"] == output["callback_site"] == 0
    )
    assert "PRIVATE_" not in json.dumps(output)
    assert callback_failure_facts([])["callback_count"] == 0


@pytest.mark.parametrize("private", [False, True])
def test_callback_observe_phase_export_is_closed_and_content_free(tmp_path, private):
    from tests.native.antigravity.controller import callback_failure_facts
    from tests.support.native_isolation import record_failure

    fact = {
        "pid": 1,
        "stage": "observe",
        "error": "GitHarnessError",
        "site": ["remaining", 120],
        "budget_expired": True,
        "caller": ["observe", 127],
        "observe": {
            "phase": 3,
            "parent_ms": 125,
            "prepare_ms": 250,
            "lock_ms": 125,
            "lock_entered": False,
        },
    }
    if private:
        fact["caller"] = ["PRIVATE_CALLER", "PRIVATE_LINE"]
        fact["observe"]["parent_ms"] = "PRIVATE_PARENT"
    output = callback_failure_facts([fact])
    assert output["callback_caller"] == (0 if private else 2)
    assert output["caller_line"] == (None if private else 127)
    if private:
        assert "observe_phase" not in output
    else:
        assert output["observe_phase"] == 3
        assert (output["parent_ms"], output["prepare_ms"], output["lock_ms"]) == (125, 250, 125)
        assert output["lock_entered"] is False
    folder = tmp_path / "private"
    folder.mkdir()
    exported = record_failure(
        folder, "antigravity-checkpoint", {"controller": {"failure_observation": output}}
    )
    assert exported["observation"] == output and "PRIVATE" not in json.dumps(exported)


@pytest.mark.parametrize("invalid", [False, True])
def test_failed_command_keeps_fixed_pre_send_facts_and_final_public_reason(
    monkeypatch, tmp_path, invalid
):
    import subprocess

    from tests.native.antigravity import controller

    fact = {"stage": 6, "error": 0, "budget_expired": True, "started": False, "reply_kind": 0}
    rpc = {"phase": 2, "status": 200, "content_type": 2, "error": 0}
    if invalid:
        fact["stage"] = "PRIVATE_MODEL"
        rpc["status"] = "PRIVATE_STATUS"
    stderr = "git-harness: Antigravity RPC: " + json.dumps(rpc) + "\n"
    stderr += "git-harness: Antigravity native send: " + json.dumps(fact) + "\n"
    stderr += (
        "unavailable: PRIVATE_TARGET via native: Antigravity current native model is unverified\n"
    )
    monkeypatch.setattr(
        controller.subprocess,
        "run",
        lambda args, **kwargs: subprocess.CompletedProcess(args, 3, "PRIVATE_STDOUT", stderr),
    )
    with pytest.raises(AssertionError) as error:
        controller.call(tmp_path, {}, ["message", "PRIVATE_INPUT", "--timeout", "2s"])
    output = error.value.observation
    assert {key: value for key, value in output.items() if key.startswith("rpc_")} == (
        {} if invalid else {"rpc_" + key: value for key, value in rpc.items()}
    )
    assert output["command_returncode"] == 3
    assert output["command_status"] == 1 and output["command_reason"] == 12
    assert {key: value for key, value in output.items() if key.startswith("send_")} == (
        {}
        if invalid
        else {
            "send_stage": 6,
            "send_error": 0,
            "send_budget_expired": True,
            "send_started": False,
            "send_reply_kind": 0,
        }
    )
    assert "PRIVATE_" not in json.dumps(output)


@pytest.mark.parametrize("held", [False, True])
def test_provider_preserves_admission_and_waits_for_explicit_first_response_release(held):
    from types import SimpleNamespace

    waits = []
    with p.fixture(SENDER, delivery_only=True) as server:
        server.allowed = 0 if held else 1
        server.release_first = SimpleNamespace(
            wait=lambda: waits.append("release event"), set=lambda: None
        )
        request = urllib.request.Request(
            f"http://127.0.0.1:{server.server_port}" + p.PREFIX + ":generateContent",
            data=json.dumps(body(0)).encode(),
            headers={"x-goog-api-key": p.KEY},
        )
        if held:
            with urllib.request.urlopen(request) as response:
                assert response.status == 200
            assert waits == ["release event"] and server.main == 1
            assert not server.first_blocked.is_set()
        else:
            with pytest.raises(urllib.error.HTTPError) as refusal:
                urllib.request.urlopen(request)
            assert refusal.value.code == 400
            refusal.value.close()
            assert server.last_refusal["guard"] == 5
            assert not waits and not server.main


@pytest.mark.parametrize("mode", ["success", "uncertain", "unavailable", "unknown", "timeout"])
def test_failed_public_command_exports_only_fixed_categories(monkeypatch, tmp_path, mode):
    import subprocess
    from types import SimpleNamespace

    from tests.native.antigravity import controller
    from tests.support.native_isolation import record_failure

    secret = "NEVER_EXPORT_PRIVATE_TARGET_OR_BUFFER"
    stderr = {
        "success": "",
        "uncertain": (
            f"uncertain: {secret} via native: Antigravity native admission is unconfirmed\n"
        ),
        "unavailable": (
            f"unavailable: {secret} via native: Antigravity current native model is unverified\n"
        ),
        "unknown": secret,
        "timeout": secret,
    }[mode]
    result = SimpleNamespace(returncode=0 if mode == "success" else 5, stdout=secret, stderr=stderr)
    calls = []

    def run(arguments, **options):
        calls.append((arguments, options))
        if mode == "timeout":
            raise subprocess.TimeoutExpired(arguments, 20, output=secret, stderr=secret)
        return result

    monkeypatch.setattr(controller.subprocess, "run", run)
    clock = iter([10.0, 10.25])
    monkeypatch.setattr(controller.time, "monotonic", lambda: next(clock))
    arguments = ["message", secret, "--timeout", "2s"]
    if mode == "success":
        assert controller.call(tmp_path, {}, arguments) is result
    else:
        kind = subprocess.TimeoutExpired if mode == "timeout" else AssertionError
        with pytest.raises(kind) as failure:
            controller.call(tmp_path, {}, arguments)
        facts = failure.value.observation
        assert facts == {
            "failed_command": "message",
            "command_returncode": None if mode == "timeout" else 5,
            "command_elapsed_ms": 250,
            "command_timeout": mode == "timeout",
            "command_status": {"uncertain": 4, "unavailable": 1}.get(mode, 0),
            "command_error_code": 0,
            "command_reason": {"uncertain": 13, "unavailable": 12}.get(mode, 0),
        }
        output = tmp_path / "private"
        output.mkdir()
        exported = record_failure(
            output, "antigravity-delivery", {"controller": {"failure_observation": facts}}
        )
        assert exported["observation"] == facts
        assert secret not in json.dumps(exported)
    assert len(calls) == 1
    assert calls[0][0][-4:] == arguments
    assert calls[0][1] == {
        "cwd": tmp_path,
        "env": {},
        "capture_output": True,
        "text": True,
    }


def test_existing_caught_history_conflict_is_cached_without_an_extra_read(monkeypatch):
    from types import SimpleNamespace

    from git_harness.history import HistoryConflict
    from tests.native.antigravity import controller

    actor = controller.Actor.__new__(controller.Actor)
    actor.sid, actor.watch_facts, actor.reply_sources = "original", {}, {}
    actor.read_calls, actor.read_result, actor.read_events = 0, 0, None
    calls = []

    def read(request):
        calls.append(request)
        if len(calls) == 1:
            raise HistoryConflict("NEVER_EXPORT_PRIVATE_HISTORY_ERROR")
        return SimpleNamespace(session=SimpleNamespace(session_id="original"), events=())

    monkeypatch.setitem(controller.HARNESSES, "antigravity", SimpleNamespace(read_history=read))
    session = SimpleNamespace(session_id="original")
    assert actor.replied(p.REPLY, session) is False
    assert actor.read_error == 1 and len(calls) == 1
    assert (actor.read_calls, actor.read_result, actor.read_events) == (1, 1, None)
    assert actor.replied(p.REPLY, session) is False
    assert actor.read_error == 0 and len(calls) == 2
    assert (actor.read_calls, actor.read_result, actor.read_events) == (2, 2, 0)
    assert all(request.timeout == 15 for request in calls)


@pytest.mark.parametrize("checkpoint", [True, False])
@pytest.mark.parametrize("native_exit", [None, 0, 7])
def test_both_case_failure_reports_share_cached_provider_and_phase_facts(
    monkeypatch, tmp_path, checkpoint, native_exit
):
    import os
    from contextlib import contextmanager
    from types import SimpleNamespace

    from tests.native.antigravity import controller

    frames = []

    @contextmanager
    def fixture(*args, **kwargs):
        yield SimpleNamespace(
            server_port=1,
            release_first=SimpleNamespace(set=lambda: None),
            refused=SimpleNamespace(is_set=lambda: False),
            main=1,
            aux=1,
            requests=[],
            rejected=[],
            written_turns={0},
            failed_writes=set(),
            last_refusal={},
        )

    class Actor:
        def __init__(self, root, binary, environment, cwd, *, managed=False):
            self.root, self.cwd, self.environment = root, cwd, environment
            self.target = SimpleNamespace(path=cwd / ".sessions/chosen.json")
            self.sid, self.reply_sources, self.watch_facts = "fixture", {}, {}
            self.read_error, self.read_calls, self.read_result, self.read_events = 0, 0, 0, None
            self.actions, self.submission = [], {}
            self.native = SimpleNamespace(pid=os.getpid(), created_at=1)
            self.view = SimpleNamespace(
                status=None,
                pid=os.getpid(),
                birth=1,
                renderer=SimpleNamespace(cursor=lambda: (0, 0)),
                close=lambda: False,
            )

        def frame(self):
            frames.append(self.view.status)
            if native_exit is None:
                raise ValueError("PRIVATE_FRAME_FAILURE")
            if self.view.status is not None:
                raise RuntimeError("completed native view was polled again")
            self.view.status = native_exit
            return ""

        def stops(self):
            return []

    monkeypatch.setattr(controller.wire, "fixture", fixture)
    monkeypatch.setattr(controller, "Actor", Actor)
    monkeypatch.setattr(controller, "configure", lambda *args: None)
    monkeypatch.setattr(controller, "call", lambda *args: SimpleNamespace(stdout="Git Harness"))
    monkeypatch.setattr(controller, "workers", lambda *args: [])
    monkeypatch.setattr(controller, "events", lambda *args: [])
    monkeypatch.setattr(controller, "read_facts", lambda *args: {})
    monkeypatch.setattr(controller.resource, "setrlimit", lambda *args: None)
    monkeypatch.setattr(controller.shutil, "which", lambda *args, **kwargs: "/usr/bin/true")
    clock = iter([10.0, 47.0, 55.0, 57.0])
    monkeypatch.setattr(controller, "time", SimpleNamespace(monotonic=lambda: next(clock)))
    root = tmp_path / "case"
    assert (
        controller.main(
            root,
            tmp_path / "unexecuted.data",
            checkpoint_only=checkpoint,
            delivery_only=not checkpoint,
        )
        == 1
    )
    report = json.loads((root / "evidence/controller.json").read_text())
    facts = report["failure_observation"]
    assert report["error_type"] == ("ValueError" if native_exit is None else "AssertionError")
    assert frames == [None]  # No polling again after a known terminal exit.
    assert facts["setup_ms"] == 37000 and facts["active_ms"] == 8000
    assert facts["provider_main"] == facts["provider_responses_written"] == 1
    assert facts["provider_response_write_errors"] == facts["provider_refused_count"] == 0
    assert facts["history_read_calls"] == facts["history_read_result"] == 0
    assert facts["history_read_events"] is None


@pytest.mark.parametrize("phase", [0, 1])
@pytest.mark.parametrize("status", [0, 7, -9])
def test_actual_readiness_loops_reject_known_exit_without_another_poll(phase, status):
    import ast
    from pathlib import Path
    from types import SimpleNamespace

    from tests.native.antigravity import controller

    tree = ast.parse(Path(controller.__file__).read_text())
    main = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main")
    loops = [
        node
        for node in ast.walk(main)
        if isinstance(node, ast.While)
        and any(
            isinstance(child, ast.Assign)
            and isinstance(child.value, ast.Call)
            and ast.unparse(child.value.func) == "actor.frame"
            for child in node.body
        )
    ]
    assert len(loops) == 2
    frames = []

    def ended_frame():
        assert not frames, "a known terminal exit must not be polled again"
        frames.append(True)
        return ""

    actor = SimpleNamespace(view=SimpleNamespace(status=status), frame=ended_frame)
    with pytest.raises(AssertionError, match="Antigravity exited before"):
        exec(
            compile(ast.Module(body=[loops[phase]], type_ignores=[]), "<readiness>", "exec"),
            {"actor": actor},
        )
    assert frames == [True]


@pytest.mark.parametrize("checkpoint", [True, False])
def test_failed_config_before_actor_keeps_command_facts_in_both_cases(
    monkeypatch, tmp_path, checkpoint
):
    import subprocess
    from contextlib import contextmanager
    from types import SimpleNamespace

    from tests.native.antigravity import controller
    from tests.support.native_isolation import record_failure

    calls = []

    def run(arguments, **options):
        calls.append((arguments, options))
        return subprocess.CompletedProcess(arguments, 1, "PRIVATE_STDOUT", "PRIVATE_STDERR")

    @contextmanager
    def fixture(*args, **kwargs):
        yield SimpleNamespace(
            server_port=1,
            release_first=SimpleNamespace(set=lambda: None),
            main=0,
            aux=0,
            requests=[],
            rejected=[],
            written_turns=set(),
            failed_writes=set(),
            last_refusal={},
        )

    monkeypatch.setattr(controller.subprocess, "run", run)
    monkeypatch.setattr(controller.wire, "fixture", fixture)
    monkeypatch.setattr(controller.resource, "setrlimit", lambda *args: None)
    monkeypatch.setattr(controller.shutil, "which", lambda *args, **kwargs: "/usr/bin/true")
    root = tmp_path / "private"
    assert (
        controller.main(
            root,
            tmp_path / "unexecuted.data",
            checkpoint_only=checkpoint,
            delivery_only=not checkpoint,
        )
        == 1
    )
    report = json.loads((root / "evidence/controller.json").read_text())
    assert report["stage"] == "configure-primary"
    assert len(calls) == 1 and calls[0][0][5] == "config"
    assert "timeout" not in calls[0][1]
    observation = report["failure_observation"]
    assert observation["failed_command"] == "config"
    assert observation["command_returncode"] == 1
    assert observation["command_elapsed_ms"] >= 0
    assert observation["setup_ms"] >= 0 and observation["active_ms"] is None
    assert observation["provider_main"] == observation["provider_responses_written"] == 0
    assert (
        observation["provider_response_write_errors"] == observation["provider_refused_count"] == 0
    )
    assert "probe_observed" not in observation  # Actor was never created.
    facts = record_failure(root / "evidence", "antigravity-checkpoint", {"controller": report})
    assert facts["observation"] == {
        **observation,
        "provider_main_after_cleanup": 0,
        "provider_aux_after_cleanup": 0,
    }
    assert "PRIVATE_" not in json.dumps(facts)


def test_stored_step_observation_distinguishes_native_marker_from_projection(tmp_path):
    import sqlite3
    from contextlib import closing

    from tests.native.antigravity.oracle import stored_step_facts

    path = tmp_path / "native.db"
    with closing(sqlite3.connect(path)) as db:
        db.execute("CREATE TABLE steps(idx,step_type,status,step_payload)")
        db.executemany(
            "INSERT INTO steps VALUES(?,?,?,?)",
            [
                (0, 14, 3, b"private user data"),
                (1, 15, 1, b"prefix\x00" + p.WATCH_REPLY.encode()),
                (2, 777, 3, None),
            ],
        )
        db.commit()
    before = path.read_bytes(), path.stat().st_mtime_ns
    facts = stored_step_facts(path, p.WATCH_REPLY)
    assert facts["native_stored_steps"] == 3
    assert facts["native_watch_marker_steps"] == 1
    assert facts["native_watch_marker_last_type"] == 15
    assert facts["native_watch_marker_last_status"] == 1
    assert facts["native_incomplete_planners"] == 1
    assert stored_step_facts(path, "ABSENT")["native_watch_marker_steps"] == 0
    assert (path.read_bytes(), path.stat().st_mtime_ns) == before
    assert all(type(value) is int or value is None for value in facts.values())


def test_delivery_prefix_allows_exact_five_turns_and_refuses_a_receiver_turn():
    # HTTP only: the counters/context are fixture evidence, never Native proof.
    with p.fixture(SENDER, delivery_only=True) as server:
        server.release_first.set()
        server.timer_started = 0
        for turn in range(5):
            server.allowed = turn
            request = urllib.request.Request(
                f"http://127.0.0.1:{server.server_port}" + p.PREFIX + ":generateContent",
                data=json.dumps(body(turn)).encode(),
                headers={"x-goog-api-key": p.KEY},
            )
            with urllib.request.urlopen(request) as response:
                assert response.status == 200
        assert server.main == server.main_limit == 5 and len(server.requests) == 5
        server.allowed = 5
        request = urllib.request.Request(
            f"http://127.0.0.1:{server.server_port}" + p.PREFIX + ":generateContent",
            data=json.dumps(body(5)).encode(),
            headers={"x-goog-api-key": p.KEY},
        )
        with pytest.raises(urllib.error.HTTPError) as refusal:
            urllib.request.urlopen(request)
        assert refusal.value.code == 400 and server.main == 5
        refusal.value.close()
        assert server.refused.is_set() and len(server.requests) == 5
        assert server.last_refusal["route"] == 1 and server.last_refusal["guard"] == 3
        assert server.last_refusal["main"] == server.last_refusal["limit"] == 5


@pytest.mark.parametrize("data", [b"{}", b"x" * 847, b"x" * 2468])
def test_refused_aux_reports_only_fixed_structural_facts(data):
    with p.fixture(SENDER, delivery_only=True) as server:
        request = urllib.request.Request(
            f"http://127.0.0.1:{server.server_port}" + p.AUX + "?alt=sse",
            data=data,
            headers={"x-goog-api-key": p.KEY},
        )
        with pytest.raises(urllib.error.HTTPError) as refusal:
            urllib.request.urlopen(request)
        assert refusal.value.code == 400
        refusal.value.close()
        facts = server.last_refusal
        assert facts["route"] == facts["guard"] == 2
        assert facts["bytes"] == len(data) and facts["aux_length_match"] == (
            len(data) in p.AUX_SHA256_BY_LENGTH
        )
        assert facts["aux_hash_match"] is False
        assert facts["main"] == facts["aux"] == 0
        assert all(type(value) in (int, bool) or value is None for value in facts.values())


@pytest.mark.parametrize(
    "model", ["gemini-3.1-flash-lite-preview", "gemini-3.1-flash-lite", "gemini-valid_model.2"]
)
@pytest.mark.parametrize("length", [847, 2468])
def test_aux_model_name_keeps_actual_http_hash_length_and_quota_guards(monkeypatch, model, length):
    # Controlled unit bodies; actual Native validation keeps the captured exact pairs.
    raw = b"x" * length
    monkeypatch.setattr(p, "AUX_SHA256_BY_LENGTH", {length: hashlib.sha256(raw).hexdigest()})
    route = "/v1beta/models/" + model + ":streamGenerateContent?alt=sse"
    with p.fixture(SENDER, delivery_only=True) as server:
        for _ in range(2):
            request = urllib.request.Request(
                f"http://127.0.0.1:{server.server_port}" + route,
                data=raw,
                headers={"x-goog-api-key": p.KEY},
            )
            with urllib.request.urlopen(request) as response:
                assert response.status == 200
        assert server.aux == 2 and server.main == 0
        with pytest.raises(urllib.error.HTTPError) as refusal:
            urllib.request.urlopen(request)
        assert refusal.value.code == 400
        refusal.value.close()
        assert server.last_refusal["guard"] == 2 and server.aux == 2 and server.main == 0


@pytest.mark.parametrize(
    "change",
    ["hash", "length", "authority", "query", "operation", "model-slash", "model-empty", "primary"],
)
@pytest.mark.parametrize("length", [847, 2468])
def test_aux_model_template_never_bypasses_other_http_checks(monkeypatch, change, length):
    raw = b"x" * length
    monkeypatch.setattr(p, "AUX_SHA256_BY_LENGTH", {length: hashlib.sha256(raw).hexdigest()})
    route = "/v1beta/models/gemini-valid-model:streamGenerateContent?alt=sse"
    key = p.KEY
    if change == "hash":
        raw = b"y" * length
    elif change == "length":
        raw = raw[:-1]
    elif change == "authority":
        key = "unknown-key"
    elif change == "query":
        route += "&extra=true"
    elif change == "operation":
        route = route.replace("streamGenerateContent", "unknownOperation")
    elif change == "model-slash":
        route = route.replace("gemini-valid-model", "gemini/model")
    elif change == "model-empty":
        route = route.replace("gemini-valid-model", "")
    else:
        route = p.PREFIX + ":streamGenerateContent?alt=sse"
    with p.fixture(SENDER, delivery_only=True) as server:
        request = urllib.request.Request(
            f"http://127.0.0.1:{server.server_port}" + route,
            data=raw,
            headers={"x-goog-api-key": key},
        )
        with pytest.raises(urllib.error.HTTPError) as refusal:
            urllib.request.urlopen(request)
        assert refusal.value.code == 400
        refusal.value.close()
        assert server.main == server.aux == 0
        assert server.last_refusal["guard"] == (
            2
            if change in {"hash", "length"}
            else 7
            if change == "authority"
            else 4
            if change == "primary"
            else 6
        )


def test_timer_log_observation_is_bounded_and_ignores_payloads(tmp_path):
    from tests.native.antigravity.controller import timer_log_facts

    path = tmp_path / "timer.log"
    assert timer_log_facts(path)["timer_due_count"] is None
    path.write_text(
        "private payload\ntick: 1 pending notification\nsend: accepted via native\n"
        "send: deferred via native\nsend: accepted via"
    )
    facts = timer_log_facts(path)
    assert facts == {
        "timer_log_seen": True,
        "timer_due_count": 1,
        "timer_send_count": 2,
        "timer_accepted_count": 1,
    }
    assert "private" not in json.dumps(facts)
    path.write_text("x" * 65537)
    assert timer_log_facts(path)["timer_due_count"] is None
    path.write_text("界" * 30000)
    assert timer_log_facts(path)["timer_due_count"] is None


def test_timer_cleanup_waits_for_one_complete_accepted_send(tmp_path, monkeypatch):
    from tests.native.antigravity import controller

    actor, timer, caller = object(), {"id": "only-timer"}, {}
    stopped = []
    monkeypatch.setattr(controller, "workers", lambda _: [{"status": "running"}])
    monkeypatch.setattr(controller, "stopped", lambda *args: stopped.append(args))
    path = tmp_path / "timer.log"
    for text in (None, "tick: 1 pending notification\n", "send: accepted via native"):
        if text is not None:
            path.write_text(text)
        assert controller.stop_accepted_timer(actor, timer, caller, path) is False
        assert not stopped
    path.write_text("tick: 1 pending notification\nsend: accepted via native\n")
    assert controller.stop_accepted_timer(actor, timer, caller, path) is True
    assert stopped == [(actor, timer, caller)]


def body(turn):
    if turn == 5:
        pairs = [("user", p.SEED), ("model", p.SUMMARY), ("user", p.RECEIVE)]
    else:
        texts = [
            p.SEED,
            p.REPLY,
            json.dumps({"from": SENDER, "message": p.SEND}, ensure_ascii=False),
            p.SEND_REPLY,
            p.IDLE,
            p.IDLE_REPLY,
            json.dumps(WATCH, ensure_ascii=False),
            p.WATCH_REPLY,
            json.dumps(TIMER, ensure_ascii=False),
        ]
        pairs = [
            ("user" if i % 2 == 0 else "model", text)
            for i, text in enumerate(texts[: 2 * turn + 1])
        ]
    return {
        "contents": [
            {"role": role, "parts": [{"text": "Native wrapper\n" + text}]} for role, text in pairs
        ]
    }


@pytest.mark.parametrize("turn", range(6))
def test_exact_native_context_and_notifications(turn):
    result = p.validate(body(turn), turn, SENDER, 0)
    assert result["turn"] == turn


@pytest.mark.parametrize("change", ["sender", "text", "role", "duplicate", "order", "old_model"])
def test_changed_or_duplicated_native_context_refused(change):
    turn = 5 if change == "old_model" else 1
    value = copy.deepcopy(body(turn))
    if change == "role":
        value["contents"][-1]["role"] = "model"
    elif change == "order":
        value["contents"][:2] = reversed(value["contents"][:2])
    elif change == "duplicate":
        value["contents"][-1]["parts"][0]["text"] *= 2
    elif change == "old_model":
        value["contents"][1]["parts"][0]["text"] += p.REPLY
    else:
        part = value["contents"][-1]["parts"][0]
        part["text"] = part["text"].replace(SENDER if change == "sender" else "Привет", "changed")
    with pytest.raises(ValueError):
        p.validate(value, turn, SENDER, 0)


def test_finite_actual_http_recipe_and_imported_summary():
    with p.fixture(SENDER) as server:
        server.release_first.set()
        server.timer_started = 0
        for turn in range(6):
            server.allowed = turn
            request = urllib.request.Request(
                f"http://127.0.0.1:{server.server_port}" + p.PREFIX + ":generateContent",
                data=json.dumps(body(turn)).encode(),
                headers={"x-goog-api-key": p.KEY},
            )
            with urllib.request.urlopen(request) as response:
                assert response.status == 200
        assert server.main == 6 and not server.rejected
        assert server.requests[-1]["facts"]["imported_summary_once"] is True
        assert server.requests[-1]["facts"]["original_model_text_omitted"] is True


@pytest.mark.parametrize("status", [0, 7])
def test_diagnostic_wrapper_preserves_exec_stdin_output_and_exit(tmp_path, status):
    import subprocess

    from tests.native.antigravity.controller import diagnostic_command

    (tmp_path / "evidence").mkdir()
    original = "exec /bin/sh -c 'cat; printf controlled-error >&2; exit " + str(status) + "'"
    result = subprocess.run(
        ["/bin/sh", "-c", diagnostic_command(original, tmp_path)],
        input=b"exact controlled callback input",
        env={"PATH": "/usr/bin:/bin"},
        capture_output=True,
    )
    assert result.returncode == status
    assert result.stdout == b"exact controlled callback input"
    assert result.stderr == b"controlled-error"
    assert len(list((tmp_path / "evidence").glob("managed-*.started"))) == 1
    (record,) = (tmp_path / "evidence").glob("managed-*.json")
    assert json.loads(record.read_text()) == {"exit": status}


def test_previous_stop_cannot_finish_a_later_worker_turn():
    from tests.native.antigravity.oracle import fresh_completed_stop

    previous = [{"observer_callback": [1796119121.02, 250]}]
    assert not fresh_completed_stop(previous, 1)
    timer = [*previous, {"observer_callback": [1796119132.56, 339]}]
    assert fresh_completed_stop(timer, 1)
    assert not fresh_completed_stop(timer, 2)


def test_trigger_completion_retains_current_idle_and_original_stop_identity(tmp_path, monkeypatch):
    from types import SimpleNamespace

    from tests.native.antigravity import controller

    evidence = tmp_path / "evidence"
    evidence.mkdir()
    valid = dict(
        origin_verified=True,
        ppid=77,
        conversation_id="original",
        fully_idle=True,
        continuation_active=False,
    )
    rows = [
        valid,
        *[
            {**valid, **change}
            for change in (
                {"origin_verified": False},
                {"ppid": 88},
                {"conversation_id": "other"},
                {"fully_idle": False},
                {"continuation_active": True},
            )
        ],
    ]
    for i, row in enumerate(rows):
        (evidence / f"hook-Stop-{i}.json").write_text(json.dumps(row))
    actor = controller.Actor.__new__(controller.Actor)
    actor.root, actor.sid, actor.view, actor.watch_facts = (
        tmp_path,
        "original",
        SimpleNamespace(pid=77),
        {},
    )
    actor.native = SimpleNamespace(pid=77)
    assert actor.stops() == [valid]
    from git_harness.harnesses.base import Activity

    session = object()
    monkeypatch.setattr(controller, "same_native_recipient", lambda left, right: left is right)
    actor.current = lambda: (session, SimpleNamespace(available=True, status=Activity.IDLE))
    assert not actor.completed_idle(session, 1)
    assert actor.completed_idle(session, 0)
    actor.current = lambda: (session, SimpleNamespace(available=True, status=Activity.BUSY))

    def forbidden():
        raise AssertionError("nonidle must not read Stops")

    actor.stops = forbidden
    assert not actor.completed_idle(session, 0)


def test_normal_native_exit_keeps_observer_resources_for_postexit_failure():
    import os
    from types import SimpleNamespace

    from tests.native.antigravity.controller import Actor

    read_fd, write_fd = os.pipe()
    closes = []

    def cursor():
        os.fstat(read_fd)  # This exact operation failed after premature cleanup.
        return 0, 0

    def close():
        os.close(read_fd)
        closes.append(True)
        return False

    actor = Actor.__new__(Actor)
    actor.view = SimpleNamespace(status=0, renderer=SimpleNamespace(cursor=cursor), close=close)
    actor.exit_requested = actor.exit_confirmed = True
    try:
        actor.close_normally()
        assert actor.exit_observation == {
            "foreground_exit_status": 0,
            "exit_requested": True,
            "exit_confirmed": True,
        }
        try:
            raise AssertionError("original postexit history refusal")
        except AssertionError as error:
            facts = {"error": str(error), "cursor": actor.view.renderer.cursor()}
        finally:
            assert actor.view.close() is False
        assert facts == {"error": "original postexit history refusal", "cursor": (0, 0)}
        assert closes == [True]
    finally:
        os.close(write_fd)
        if not closes:
            os.close(read_fd)


@pytest.mark.parametrize("condition", ["normal", "nonzero", "draft", "approval", "hint", "pid"])
def test_normal_close_uses_relevant_current_frame_and_actual_child_exit(
    processes, workspace, monkeypatch, condition
):
    import os
    import subprocess
    import sys
    from pathlib import Path
    from types import SimpleNamespace

    import psutil

    from tests.native.antigravity.controller import Actor
    from tests.native.claude.channel_controller import View

    child = processes.spawn(
        [
            sys.executable,
            "-I",
            "-c",
            "import os,sys;assert os.read(0,1)==b'\\x04';"
            "assert os.read(0,1)==b'\\x04';sys.exit("
            + ("7" if condition == "nonzero" else "0")
            + ")",
        ],
        stdin=subprocess.PIPE,
    )
    base = (
        (Path(__file__).parents[1] / "fixtures/antigravity-terminal/idle.txt")
        .read_text()
        .splitlines()
    )
    first, second = list(base), list(base)
    first[18], second[18] = "TASK026_USER_STATUS first", "TASK026_USER_STATUS second"
    second[20] = "unrecognized exit hint" if condition == "hint" else "press ctrl+d again to exit"
    if condition == "draft":
        first[13] = second[13] = "> unsent"
    if condition == "approval":
        first[20] = second[20] = "Requesting permission"
    frames, current, writes = iter((first, second)), [], []
    actor = Actor.__new__(Actor)
    actor.cwd, actor.actions, actor.terminal_replies = workspace.work, [], set()
    actor.exit_requested = actor.exit_confirmed = False
    actor.view = view = SimpleNamespace(
        pid=child.pid,
        birth=psutil.Process(child.pid).create_time() + (1 if condition == "pid" else 0),
        master=child.stdin.fileno(),
        status=None,
        output=b"\x1b[?2004h",
        renderer=SimpleNamespace(cursor=lambda: (2, 13), capture=lambda: "\n".join(current)),
    )

    def pump():
        if actor.exit_confirmed:
            view.status = child.wait()  # Actual owned Python status, never a fabricated exit.
        else:
            current[:] = next(frames)  # Finite controlled frames, no elapsed-time assertion.

    view.pump = pump
    view.screen = lambda: View.screen(view)
    original_write = os.write

    def write(fd, data):
        if fd == view.master:
            writes.append(data)
        return original_write(fd, data)

    monkeypatch.setattr(os, "write", write)
    if condition == "normal":
        actor.close_normally()
        assert view.status == child.returncode == 0
    else:
        with pytest.raises(AssertionError if condition in {"nonzero", "pid"} else StopIteration):
            actor.close_normally()
    expected = (
        [b"\x04", b"\x04"]
        if condition in {"normal", "nonzero"}
        else ([b"\x04"] if condition == "hint" else [])
    )
    assert writes == expected
    if condition == "nonzero":
        assert view.status == child.returncode == 7
        assert actor.exit_observation == {
            "foreground_exit_status": 7,
            "exit_requested": True,
            "exit_confirmed": True,
        }


@pytest.mark.parametrize("role,expected", [("assistant", "native_history"), ("user", None)])
def test_reply_evidence_requires_exact_assistant_native_text(role, expected):
    from types import SimpleNamespace

    from git_harness.history import EventKind, MessageContent, Role
    from tests.native.antigravity.oracle import reply_evidence

    event = SimpleNamespace(
        kind=EventKind.MESSAGE, role=Role(role), content=MessageContent(p.SEND_REPLY)
    )
    assert reply_evidence(p.SEND_REPLY, [event]) == expected
    if expected:
        assert reply_evidence(p.SEND_REPLY, [event, event]) is None


def test_rendered_trigger_reply_requires_the_known_exact_line_once():
    from tests.native.antigravity.oracle import rendered_trigger_reply

    assert rendered_trigger_reply(p.WATCH_REPLY, "  " + p.WATCH_REPLY + "\n>")
    for frame in (
        "> " + p.WATCH_REPLY,
        p.WATCH_REPLY + " extra",
        p.WATCH_REPLY + "\n" + p.WATCH_REPLY,
    ):
        assert not rendered_trigger_reply(p.WATCH_REPLY, frame)
    assert not rendered_trigger_reply("unknown", "unknown")


@pytest.mark.parametrize(
    "marker, frame, accepted",
    [
        (p.WATCH_REPLY, "working status\n" + p.WATCH_REPLY + "\n>", True),
        (p.WATCH_REPLY, "", False),
        (p.WATCH_REPLY, "> " + p.WATCH_REPLY, False),
        (p.WATCH_REPLY, p.WATCH_REPLY + " extra", False),
        (p.WATCH_REPLY, p.WATCH_REPLY + "\n" + p.WATCH_REPLY, False),
        ("unknown", "unknown", False),
    ],
)
def test_readonly_reply_needs_exact_line_not_unrelated_frame_stability(marker, frame, accepted):
    import os
    from pathlib import Path
    from types import SimpleNamespace

    import psutil

    from tests.native.antigravity.controller import Actor
    from tests.native.claude.channel_controller import View

    actor = Actor.__new__(Actor)
    actor.watch_facts, actor.reply_sources = {}, {}
    captures = []

    def capture():
        captures.append(True)
        return "idle status\n" + p.WATCH_REPLY + "\n>"

    actor.view = SimpleNamespace(renderer=SimpleNamespace(capture=capture))
    assert actor.trigger_replied(marker, frame) is accepted
    assert not captures  # Read-only reply proof does not issue another UI capture.
    assert actor.reply_sources == ({marker: "native_rendered_reply"} if accepted else {})
    assert actor.watch_facts["trigger_reply_last_rendered"] is accepted
    assert actor.watch_facts["trigger_reply_any_rendered"] is accepted
    assert all(type(value) is bool for value in actor.watch_facts.values())

    # The unchanged input/consent path rejects a whole-frame redraw. The two
    # read-only trigger callsites instead inspect the current rendered reply.
    view = View.__new__(View)
    frames = iter(("unrelated old status\n" + frame, frame, frame))
    view.renderer = SimpleNamespace(capture=lambda: next(frames))
    view.pump = lambda: None
    view.output, view.status, view.master = bytearray(), None, -1
    view.pid, view.birth = os.getpid(), psutil.Process().create_time()
    actor.view, actor.cwd = view, Path.cwd()
    actor.actions, actor.terminal_replies = [], set()
    actor.watch_facts, actor.reply_sources = {}, {}
    assert actor.frame() == ""
    assert actor.trigger_replied(marker, actor.view.renderer.capture()) is accepted
    assert not actor.actions and not actor.terminal_replies
    assert actor.reply_sources == ({marker: "native_rendered_reply"} if accepted else {})


@pytest.mark.parametrize(
    "bad", [None, "prefix", "duplicate", "role", "notification", "reply", "provenance"]
)
def test_final_trigger_history_preserves_all_available_source_content(bad):
    from types import SimpleNamespace

    from git_harness.history import EventKind, MessageContent, Role
    from tests.native.antigravity.oracle import verify_trigger_history

    notifications = [WATCH, TIMER]

    def event(i, role, text):
        return SimpleNamespace(
            event_id=str(i),
            kind=EventKind.MESSAGE,
            role=Role(role),
            content=MessageContent(text),
            provenance=SimpleNamespace(
                harness="antigravity", session_id="original", record_index=i
            ),
        )

    prefix = [event(i, "user" if i % 2 == 0 else "assistant", "prefix" + str(i)) for i in range(6)]
    events = [
        *prefix,
        event(6, "user", json.dumps(WATCH)),
        event(7, "assistant", p.WATCH_REPLY),
        event(8, "user", json.dumps(TIMER)),
        event(9, "assistant", p.TIMER_REPLY),
    ]
    if bad == "prefix":
        events[0] = event(0, "user", "replaced")
    elif bad == "provenance":
        events[-1].provenance.session_id = "other"
    elif bad == "duplicate":
        events[-1].event_id = "7"
    elif bad == "role":
        events[-1].role = Role.USER
    elif bad == "notification":
        events[6].content = MessageContent(json.dumps(TIMER))
    elif bad == "reply":
        events[-1].content = MessageContent("wrong")
    if bad:
        with pytest.raises(AssertionError):
            verify_trigger_history(prefix, events, notifications, [p.WATCH_REPLY, p.TIMER_REPLY])
    else:
        assert (
            verify_trigger_history(prefix, events, notifications, [p.WATCH_REPLY, p.TIMER_REPLY])
            == 0
        )
        assert (
            verify_trigger_history(
                prefix, events[:7], notifications, [p.WATCH_REPLY, p.TIMER_REPLY]
            )
            == 3
        )
        assert (
            verify_trigger_history(
                prefix, events[:9], notifications, [p.WATCH_REPLY, p.TIMER_REPLY]
            )
            == 1
        )


@pytest.mark.parametrize("os_name, machine", [("linux", "aarch64"), ("darwin", "x86_64")])
def test_actor_constructor_does_not_shadow_reply_method(tmp_path, monkeypatch, os_name, machine):
    import os
    from pathlib import Path
    from types import SimpleNamespace

    import psutil

    from tests.native.antigravity import controller

    monkeypatch.setattr(controller.sys, "platform", os_name)
    # Native0: only this test's existing Python process and a display placeholder.
    view = SimpleNamespace(
        pid=os.getpid(), birth=psutil.Process().create_time(), pump=lambda: None, status=None
    )
    monkeypatch.setattr(controller, "View", lambda *a: view)
    actor = controller.Actor(tmp_path, Path(psutil.Process().exe()).resolve(), {}, Path.cwd())
    assert callable(actor.replied)
    assert isinstance(actor.terminal_replies, set)
    owner = json.loads((tmp_path / "owner.json").read_text())
    with Path(psutil.Process().exe()).open("rb") as stream:
        assert owner["sha256"] == controller.hashlib.file_digest(stream, "sha256").hexdigest()


def checkpoint_body(turn):
    if turn not in (1, 3):
        return body(0)
    return {
        "contents": [
            {"role": role, "parts": [{"text": text}]}
            for role, text in (("user", p.SEED), ("model", p.REPLY), ("user", p.IDLE))
        ]
    }


@pytest.mark.parametrize("turn", range(4))
def test_minimal_checkpoint_context_keeps_prior_turn_and_fresh_regular_session(turn):
    assert p.validate_checkpoint(checkpoint_body(turn), turn, SENDER, 0)["turn"] == turn


def test_minimal_checkpoint_http_has_four_fixed_replies_and_no_busy_hold():
    with p.fixture(SENDER, checkpoint_only=True) as server:
        for turn in range(4):
            server.allowed = turn
            request = urllib.request.Request(
                f"http://127.0.0.1:{server.server_port}" + p.PREFIX + ":generateContent",
                data=json.dumps(checkpoint_body(turn)).encode(),
                headers={"x-goog-api-key": p.KEY},
            )
            with urllib.request.urlopen(request) as response:
                assert response.status == 200
        assert server.main == 4 and not server.rejected and not server.first_blocked.is_set()
    with pytest.raises(ValueError):
        p.validate_checkpoint(
            body(1), 1, SENDER, 0
        )  # Busy/from belongs to the separate full suite.


def test_on_stop_caller_extends_existing_codes_without_reclassifying_unknown():
    from tests.native.antigravity.controller import callback_failure_facts

    callers = (
        "main",
        "observe",
        "mutation_lock",
        "native_parent",
        "parent",
        "private_runtime",
        "on_stop",
        "PRIVATE",
    )
    for expected, caller in enumerate(callers, 1):
        fact = {"stage": "after_status", "error": "GitHarnessError", "caller": [caller, 201]}
        output = callback_failure_facts([fact])
        assert output["callback_caller"] == (expected if expected < 8 else 0)
        assert output["caller_line"] == 201


def test_watcher_log_separates_cli_error_from_diagnostics_and_pairs_rpc():
    from tests.native.antigravity.controller import watcher_log_facts

    rpc = "git-harness: Antigravity RPC: " + json.dumps(
        {"phase": 2, "status": 200, "content_type": 1, "error": 0}
    )

    def native(stage):
        return "git-harness: Antigravity native send: " + json.dumps(
            {"stage": stage, "error": 8, "started": True, "reply_kind": 2, "budget_expired": False}
        )

    lines = [
        "batch: PRIVATE",
        rpc,
        native(11),
        "delivery_uncertain: PRIVATE",
        "git-harness: PRIVATE",
    ]
    facts = watcher_log_facts(lines)
    assert facts["w_cli_errors"] == facts["w_cli_code"] == facts["watcher_batches"] == 1
    assert facts["w_diag_lines"] == 3
    assert facts["w_stage"] == 11 and facts["w_http"] == 200
    assert facts["w_error"] == 8 and facts["w_rpc_error"] == 0
    assert facts["w_started"] is True and facts["w_budget"] is False
    assert facts["watcher_send_uncertain"] == 0  # Raised CLI error is not a returned send status.
    later = watcher_log_facts(lines + [native(3)])
    assert later["w_stage"] == 3 and not any(
        k.startswith("w_rpc") or k == "w_http" or k == "w_media" for k in later
    )
    assert "PRIVATE" not in json.dumps(facts)


@pytest.mark.parametrize(
    "invalid",
    [
        None,
        [],
        {},
        "PRIVATE",
        {"phase": True, "status": 200, "content_type": 1, "error": 0},
        {"stage": 13, "error": 0, "started": False, "reply_kind": 0, "budget_expired": False},
    ],
)
def test_watcher_malformed_or_unknown_frames_remain_unknown(invalid):
    from tests.native.antigravity.controller import watcher_log_facts

    facts = watcher_log_facts(
        [
            "PRIVATE: unknown",
            "git-harness: Antigravity RPC: " + json.dumps(invalid),
            "git-harness: Antigravity native send: " + json.dumps(invalid),
            "git-harness: Antigravity RPC: malformed",
        ]
    )
    assert facts["w_cli_code"] == facts["w_cli_errors"] == 0  # No recognized CLI code, not success.
    assert not any(k in facts for k in ("w_stage", "w_http", "w_error"))
    assert "PRIVATE" not in json.dumps(facts)


@pytest.mark.parametrize(
    "state", [None, [], {}, {"failure_observation": None}, {"failure_observation": []}]
)
def test_failure_summary_ignores_absent_or_malformed_observations(state):
    from tests.native.antigravity.capsule import failure_summary

    report = {"controller": state}
    assert failure_summary(report) is report


def test_failure_summary_preserves_private_data_false_zero_and_old_scalar_records():
    from tests.native.antigravity.capsule import failure_summary

    report = {
        "controller": {
            "failure_observation": {
                "known_false": False,
                "known_zero": 0,
                "unknown": None,
                "measured": 17,
            },
            "other": None,
        }
    }
    original = copy.deepcopy(report)
    summary = failure_summary(report)
    assert summary["controller"]["failure_observation"] == {
        "known_false": False,
        "known_zero": 0,
        "measured": 17,
    }
    assert report == original and summary["controller"]["other"] is None
    assert failure_summary(summary) == summary


@pytest.mark.parametrize(
    "change",
    [
        "valid",
        "SessionStart",
        "uuid",
        "birth",
        "cwd",
        "workspace",
        "executable",
        "ancestry",
        "busy",
        "continuation",
    ],
)
def test_native_hook_publishes_only_mandatory_verified_event_without_enrichment(
    tmp_path, monkeypatch, capsys, change
):
    import hashlib
    import io
    from types import SimpleNamespace

    from tests.native.antigravity import controller, hook

    root = tmp_path / "case"
    (root / "evidence").mkdir(parents=True)
    cwd = root / "workspace"
    cwd.mkdir()
    executable = root / "unexecuted.data"
    executable.write_bytes(b"private fake executable identity")
    sid = "11111111-1111-4111-8111-111111111111"
    owner = {
        "pid": 77,
        "birth": 5.0,
        "cwd": str(cwd),
        "executable": str(executable),
        "sha256": hashlib.sha256(executable.read_bytes()).hexdigest(),
    }
    payload = {
        "conversationId": sid,
        "workspacePaths": [str(cwd)],
        "fullyIdle": True,
        "continuationActive": False,
    }
    if change == "uuid":
        payload["conversationId"] = "invalid"
    if change == "workspace":
        payload["workspacePaths"] = []
    if change == "busy":
        payload["fullyIdle"] = False
    if change == "continuation":
        payload["continuationActive"] = True
    (root / "owner.json").write_text(json.dumps(owner))
    native = SimpleNamespace(
        pid=77,
        create_time=lambda: 6.0 if change == "birth" else 5.0,
        cwd=lambda: "/different" if change == "cwd" else str(cwd),
        exe=lambda: str(root / "different") if change == "executable" else str(executable),
    )
    unrelated = SimpleNamespace(pid=78, parent=lambda: None)
    event = "SessionStart" if change == "SessionStart" else "Stop"
    monkeypatch.setattr(
        hook, "psutil", SimpleNamespace(Process=lambda pid: native if pid == 77 else unrelated)
    )
    monkeypatch.setattr(
        hook,
        "os",
        SimpleNamespace(getpid=lambda: 88, getppid=lambda: 78 if change == "ancestry" else 77),
    )
    monkeypatch.setattr(
        hook,
        "sys",
        SimpleNamespace(
            argv=["hook", str(root), event],
            stdin=SimpleNamespace(buffer=io.BytesIO(json.dumps(payload).encode())),
        ),
    )
    monkeypatch.setattr(
        hook,
        "read_facts",
        lambda *a: pytest.fail("supplemental diagnosis must not gate event publication"),
    )
    hook.main()
    output = capsys.readouterr()
    assert output.out == "{}\n" and output.err == ""
    files = list((root / "evidence").glob("hook-*.json"))
    assert len(files) == 1
    record = json.loads(files[0].read_text())
    verified = change in {"valid", "SessionStart", "busy", "continuation"}
    assert record["origin_verified"] is verified
    assert ("error_type" in record) is (not verified)
    assert "status_observation_error" not in record and "persisted_native_event_count" not in record
    actor = controller.Actor.__new__(controller.Actor)
    actor.root, actor.sid, actor.view = root, sid, SimpleNamespace(pid=77)
    actor.native = SimpleNamespace(pid=77)
    assert len(actor.stops()) == int(change == "valid")


def test_private_observe_extraction_preserves_existing_diagnostic_source_codes():
    from tests.native.antigravity.controller import callback_failure_facts

    facts = callback_failure_facts(
        [
            {
                "error": "GitHarnessError",
                "stage": "observe",
                "site": ["_observe", 125],
                "caller": ["_observe", 130],
            }
        ]
    )
    assert facts["callback_site"] == 1 and facts["callback_caller"] == 2
    assert facts["callback_site_line"] == 125 and facts["caller_line"] == 130


@pytest.mark.parametrize("probe", ["missing", "unknown", "busy"])
@pytest.mark.parametrize("accepted", [False, True])
@pytest.mark.parametrize("already_stopped", [False, True])
def test_actual_primary_iteration_stops_acknowledged_timer_before_unavailable_probe(
    tmp_path, monkeypatch, probe, accepted, already_stopped
):
    import ast
    from pathlib import Path
    from types import SimpleNamespace

    from tests.native.antigravity import controller

    tree = ast.parse(Path(controller.__file__).read_text())
    main = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main")
    loops = [
        n
        for n in ast.walk(main)
        if isinstance(n, ast.While)
        and any(
            isinstance(x, ast.Call)
            and isinstance(x.func, ast.Name)
            and x.func.id == "stop_accepted_timer"
            for x in ast.walk(n)
        )
    ]
    assert len(loops) == 1
    calls = []
    row = {"status": "running", "id": "original-timer"}
    caller = {}
    state = (
        None
        if probe == "missing"
        else SimpleNamespace(
            available=None if probe == "unknown" else True, status=SimpleNamespace(value=probe)
        )
    )

    def current():
        calls.append("probe")
        return None, state

    frames = []

    def frame():
        if frames:
            raise StopIteration("one controlled iteration completed")
        frames.append(True)
        return "frame"

    actor = SimpleNamespace(
        frame=frame,
        view=SimpleNamespace(status=None),
        submission={"submitted": True},
        current=current,
        stops=lambda: pytest.fail("unknown/busy probe cannot satisfy completion"),
    )
    monkeypatch.setattr(controller, "workers", lambda selected: [row])

    def stopped(selected, timer, environment):
        assert selected is actor and timer is row and environment is caller
        calls.append("stop")

    monkeypatch.setattr(controller, "stopped", stopped)
    (tmp_path / "timer.log").write_text(
        "send: accepted via native\n" if accepted else "send: unavailable via native\n"
    )
    ticks = iter([0.0, 1.0])
    namespace = {
        "time": SimpleNamespace(monotonic=lambda: next(ticks)),
        "deadline": 0.5,
        "actor": actor,
        "provider": SimpleNamespace(refused=SimpleNamespace(is_set=lambda: False)),
        "timer": row,
        "timer_stopped": already_stopped,
        "stop_accepted_timer": controller.stop_accepted_timer,
        "root": tmp_path,
        "caller": caller,
        "sent": True,
    }
    with pytest.raises(StopIteration, match="controlled iteration"):
        exec(
            compile(ast.Module(body=loops, type_ignores=[]), "<actual-primary-iteration>", "exec"),
            namespace,
        )
    assert calls == (["stop", "probe"] if accepted and not already_stopped else ["probe"])
    assert namespace["timer_stopped"] is (already_stopped or accepted)


@pytest.mark.parametrize("bad", ["manifest", "binary", "archive"])
def test_native_capsule_requires_recorded_integrity_before_client_or_confinement(
    tmp_path, monkeypatch, bad
):
    from types import SimpleNamespace

    from tests.native.antigravity import capsule

    executable = tmp_path / "unexecuted.data"
    executable.write_bytes(b"synthetic latest native executable")
    archive = tmp_path / "latest.tgz"
    archive.write_bytes(b"synthetic verified download")
    record = {
        "version": "9.0.0",
        "executable": str(executable),
        "sha256": capsule.digest(executable),
        "archive_file": str(archive),
        "archive_sha256": capsule.digest(archive),
    }
    if bad == "manifest":
        record["sha256"] = "0" * 64
    elif bad == "binary":
        executable.write_bytes(b"changed executable")
    else:
        archive.write_bytes(b"changed archive")
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({"schema_version": 1, "clients": {"antigravity": record}}))
    monkeypatch.setattr(capsule, "sys", SimpleNamespace(platform="darwin"))
    monkeypatch.setattr(capsule, "platform", SimpleNamespace(machine=lambda: "x86_64"))
    monkeypatch.setattr(capsule, "current_runtime", lambda: {})
    monkeypatch.setattr(
        capsule, "enable_loopback", lambda: pytest.fail("invalid pin before native preparation")
    )
    monkeypatch.setattr(
        capsule,
        "run_audited_client",
        lambda *a, **k: pytest.fail("invalid pin cannot launch a client"),
    )
    request = SimpleNamespace(config=SimpleNamespace(getoption=lambda name: manifest))
    with pytest.raises(ValueError):
        capsule.exercise(request, tmp_path / "out", delivery_only=True)


@pytest.mark.parametrize(
    "checkpoint_only,delivery_only", [(False, False), (True, False), (False, True)]
)
def test_capsule_capture_observations_identify_each_mode_and_keep_real_exit(
    tmp_path, monkeypatch, checkpoint_only, delivery_only
):
    import subprocess
    import sys
    from pathlib import Path
    from types import SimpleNamespace

    from tests.native.antigravity import capsule

    executable = tmp_path / "never-executed.data"
    executable.touch()
    manifest = tmp_path / "manifest.json"
    manifest.write_text(
        json.dumps(
            {"schema_version": 1, "clients": {"antigravity": {"executable": str(executable)}}}
        )
    )
    public = tmp_path / "public.json"
    monkeypatch.setattr(
        capsule,
        "sys",
        SimpleNamespace(platform="darwin", executable="/unused-python", exc_info=sys.exc_info),
    )
    monkeypatch.setattr(capsule, "platform", SimpleNamespace(machine=lambda: "x86_64"))
    monkeypatch.setattr(capsule, "current_runtime", lambda: {})
    monkeypatch.setattr(capsule, "verify_client", lambda record: None)
    monkeypatch.setattr(capsule, "enable_loopback", lambda: None)
    monkeypatch.setattr(capsule, "verify_isolation", lambda: {"loopback": "connected"})
    observations = []
    observing = checkpoint_only or delivery_only
    case = "antigravity-delivery" if delivery_only else "antigravity-checkpoint"
    if delivery_only:
        from scripts.run_native import write_incomplete_report

        write_incomplete_report(
            public,
            "antigravity-checkpoint",
            "evidence-copied",
            controller={"result": "passed", "root_pid": 123, "root_exit": 0},
        )

    def controlled_capture(argv, **kwargs):
        assert ("progress" in kwargs) == observing
        assert ("--progress-report" in argv) == observing
        root = Path(argv[4])
        evidence = root / "evidence"
        evidence.mkdir(parents=True)
        for stage, code in [
            ("root-started", None),
            ("root-exited", 7),
            ("cleanup-started", 7),
            ("cleanup-complete", 7),
        ]:
            if stage == "root-exited":
                (evidence / "controller.json").write_text(
                    json.dumps({"result": "failed", "payload": "PRIVATE"})
                )
            if observing:
                kwargs["progress"](stage, 321, code)
                observations.append(json.loads(public.read_text()))
        return subprocess.CompletedProcess(argv, 7, b"", b"")

    monkeypatch.setattr(capsule, "run_audited_client", controlled_capture)
    request = SimpleNamespace(
        config=SimpleNamespace(
            getoption=lambda name, default=None: (
                public if name == "--native-progress-report" else manifest
            )
        )
    )
    report = capsule.exercise(
        request, tmp_path / "out", checkpoint_only=checkpoint_only, delivery_only=delivery_only
    )
    assert report["result"] == "failed" and report["controller_exit"] == 7
    if observing:
        assert observations[0] == {
            "result": "incomplete",
            "case": case,
            "phase": "capture-root-started",
            "controller": {"root_pid": 321},
        }
        final = json.loads(public.read_text())
        assert final["case"] == case
        assert final["result"] == "incomplete" and final["phase"] == "evidence-copied"
        assert final["controller"] == {"result": "failed", "root_pid": 321, "root_exit": 7}
        assert all("PRIVATE" not in json.dumps(row) for row in observations)
    else:
        assert not public.exists()


def test_auxiliary_body_pairs_remain_finite_and_length_specific(monkeypatch):
    assert set(p.AUX_SHA256_BY_LENGTH) == {847, 2468}
    raw = b"x" * 847
    # A known digest attached to another length is not a matching request pair.
    monkeypatch.setattr(p, "AUX_SHA256_BY_LENGTH", {2468: hashlib.sha256(raw).hexdigest()})
    with p.fixture(SENDER, delivery_only=True) as server:
        request = urllib.request.Request(
            f"http://127.0.0.1:{server.server_port}" + p.AUX + "?alt=sse",
            data=raw,
            headers={"x-goog-api-key": p.KEY},
        )
        with pytest.raises(urllib.error.HTTPError) as refusal:
            urllib.request.urlopen(request)
        assert refusal.value.code == 400
        refusal.value.close()
        assert server.last_refusal["guard"] == 2
        assert server.main == server.aux == 0


@pytest.mark.parametrize(
    "invalid",
    [
        None,
        "fixture_token",
        "ambiguous",
        "wrong_token",
        "wrong_target",
        "foreign_child",
        "wrong_home",
        "unknown",
        "qualified_death",
        "birth",
    ],
)
def test_managed_actor_uses_public_launch_and_exact_default_native_child(
    tmp_path, monkeypatch, invalid
):
    from types import SimpleNamespace

    from tests.native.antigravity import controller

    binary = tmp_path / "native"
    binary.write_bytes(b"owned synthetic executable")
    cwd = tmp_path / "work"
    cwd.mkdir(exist_ok=True)
    target = cwd / ".sessions/chosen.json"
    child_environment = {
        "HOME": str(tmp_path),
        "ANTIGRAVITY_SERVER_CSRF_TOKEN": "synthetic-matching-pair",
        "ANTIGRAVITY_CSRF_TOKEN": "synthetic-matching-pair",
        controller.runtime.REGISTRATION: str(target),
    }
    if invalid == "wrong_token":
        child_environment["ANTIGRAVITY_CSRF_TOKEN"] = "different"
    if invalid == "wrong_target":
        child_environment[controller.runtime.REGISTRATION] = str(cwd / "other.json")
    if invalid == "wrong_home":
        child_environment["HOME"] = str(cwd)

    def cmdline():
        if invalid == "unknown":
            raise controller.psutil.AccessDenied(22)
        return [str(binary)]

    def child_environ():
        if invalid == "qualified_death":
            raise controller.psutil.NoSuchProcess(22)
        return child_environment

    def child_birth():
        child_birth.calls += 1
        return 3.0 if invalid == "birth" and child_birth.calls > 1 else 2.0

    child_birth.calls = 0
    child = SimpleNamespace(
        pid=22,
        create_time=child_birth,
        cmdline=cmdline,
        status=lambda: "running",
        parents=lambda: [parent],
        exe=lambda: str(binary),
        cwd=lambda: str(cwd if invalid != "foreign_child" else tmp_path),
        uids=lambda: SimpleNamespace(real=controller.os.geteuid()),
        environ=child_environ,
    )
    parent = SimpleNamespace(
        pid=11,
        create_time=lambda: 1.0,
        children=lambda recursive: [child, child] if invalid == "ambiguous" else [child],
    )
    monkeypatch.setattr(controller.psutil, "Process", lambda pid: child if pid == 22 else parent)
    launches = []
    view = SimpleNamespace(pid=11, birth=1.0, status=None)

    def pump():
        # A wrong cwd must never become native authority; end this controlled observation.
        if invalid == "foreign_child":
            pump.calls += 1
            if pump.calls == 2:
                raise RuntimeError("controlled root ended")

    pump.calls = 0
    view.pump = pump
    monkeypatch.setattr(controller, "View", lambda *args: (launches.append(args), view)[1])
    environment = {} if invalid != "fixture_token" else {"ANTIGRAVITY_CSRF_TOKEN": "forbidden"}
    environment.update(
        HOME=str(tmp_path), GIT_HARNESS_DIR=".sessions", GIT_HARNESS_FILE="chosen.json"
    )
    if invalid is not None:
        with pytest.raises((AssertionError, RuntimeError, controller.psutil.Error)):
            controller.Actor(tmp_path, binary, environment, cwd, managed=True)
        assert not (tmp_path / "owner.json").exists()
    else:
        actor = controller.Actor(tmp_path, binary, environment, cwd, managed=True)
        assert actor.native.pid == 22 and actor.native.created_at == 2.0
        assert launches[0][0] == [
            controller.sys.executable,
            "-I",
            "-B",
            "-m",
            "git_harness",
            "run",
            "--harness",
            "antigravity",
            "--target",
            str(cwd),
        ]
        assert (
            not {"ANTIGRAVITY_CSRF_TOKEN", "ANTIGRAVITY_SERVER_CSRF_TOKEN"} & launches[0][1].keys()
        )
        assert launches[0][2] == cwd
        from git_harness.defaults import Environment
        from git_harness.session import resolve_target

        resolved = resolve_target(
            launches[0][0][-1], cwd, Environment.from_environ(environment), create=True
        )
        assert resolved.path == target and resolved.launch_directory == cwd
        assert not target.parent.exists()
        assert json.loads((tmp_path / "owner.json").read_text())["pid"] == 22


@pytest.mark.parametrize("failure", [None, "sync", "canonical"])
def test_managed_delivery_requires_real_explicit_checkpoint_before_canonical_assertion(failure):
    import ast
    from pathlib import Path
    from types import SimpleNamespace

    from tests.native.antigravity import controller

    tree = ast.parse(Path(controller.__file__).read_text())
    branch = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.If) and ast.unparse(node.test) == "not enabled"
    )
    first = next(
        i
        for i, node in enumerate(branch.body)
        if isinstance(node, ast.If) and ast.unparse(node.test) == "delivery_only"
    )
    statements = branch.body[first : first + 3]
    calls = []
    original = RuntimeError("controlled explicit checkpoint failed")

    def call(cwd, environment, args):
        calls.append("sync")
        assert args == ["sync", "--target", "selected.json", "--timeout", "3s"]
        if failure == "sync":
            raise original

    def events(actor):
        assert calls == ["sync"]
        calls.append("canonical")
        return [None] * (2 if failure == "canonical" else 4)

    report = {}
    namespace = dict(
        delivery_only=True,
        checkpoint_only=False,
        report=report,
        call=call,
        cwd=None,
        caller={},
        target=SimpleNamespace(path="selected.json"),
        actor=object(),
        events=events,
    )
    code = compile(
        ast.Module(body=statements, type_ignores=[]), "<actual-explicit-checkpoint-order>", "exec"
    )
    if failure == "sync":
        with pytest.raises(RuntimeError) as caught:
            exec(code, namespace)
        assert caught.value is original and calls == ["sync"]
    elif failure == "canonical":
        with pytest.raises(AssertionError):
            exec(code, namespace)
        assert calls == ["sync", "canonical"]
    else:
        exec(code, namespace)
        assert calls == ["sync", "canonical"]
    assert report["default_managed_native_delivery"]


@pytest.mark.parametrize("matches", [False, True])
def test_existing_private_loss_vectors_survive_precleanup_copy_without_public_export(
    tmp_path, matches
):
    import shutil
    from dataclasses import asdict

    from git_harness.history import LossCounter
    from tests.native.antigravity import controller
    from tests.support.native_isolation import record_failure

    native = tmp_path / "owned-native"
    evidence = native / "evidence"
    evidence.mkdir(parents=True)
    expected = (LossCounter("antigravity.omitted_auxiliary_records", 1),)
    actual = expected if matches else (LossCounter("antigravity.omitted_auxiliary_records", 2),)
    destination = tmp_path / "retained-observations"
    report = {"result": "failed", "controller": {"error_type": "AssertionError"}}
    try:
        if matches:
            controller.assert_source_losses(expected, actual, evidence)
            assert not (evidence / "history-losses.json").exists()
        else:
            with pytest.raises(AssertionError):
                controller.assert_source_losses(expected, actual, evidence)
            assert json.loads((evidence / "history-losses.json").read_text()) == {
                "source_losses": [asdict(value) for value in expected],
                "actual_losses": [asdict(value) for value in actual],
            }
        # Existing capsule copy precedes TemporaryDirectory cleanup; existing retainer is private.
        shutil.copytree(evidence, destination)
    finally:
        shutil.rmtree(native)
    assert (destination / "history-losses.json").exists() is (not matches)
    public = record_failure(tmp_path, "antigravity-delivery", report)
    serialized = json.dumps(public)
    assert "source_losses" not in serialized and "actual_losses" not in serialized
    assert "omitted_auxiliary_records" not in serialized


def test_private_loss_observer_error_never_replaces_original_assertion(tmp_path, monkeypatch):
    from git_harness.history import LossCounter
    from tests.native.antigravity import controller

    original = AssertionError("controlled original mismatch")

    class Captured(tuple):
        def __eq__(self, other):
            raise original

    expected = Captured((LossCounter("antigravity.omitted_auxiliary_records", 1),))
    actual = (LossCounter("antigravity.omitted_auxiliary_records", 2),)
    seen = []

    def denied(path, text):
        seen.append(path.name)
        raise PermissionError("controlled private evidence write denied")

    monkeypatch.setattr(controller.Path, "write_text", denied)
    with pytest.raises(AssertionError) as caught:
        controller.assert_source_losses(expected, actual, tmp_path)
    assert caught.value is original
    assert seen == ["history-losses.json"]


@pytest.mark.parametrize("change", ["current", "owner", "pid", "birth", "sid", "ended"])
def test_fixture_current_requires_the_exact_observed_native_child(
    workspace, processes, monkeypatch, change
):
    import sys
    from types import SimpleNamespace

    import psutil

    from git_harness.harnesses.base import Activity, ProbeResult
    from git_harness.processes import ProcessIdentity
    from git_harness.session import NativeSession, RuntimeOwner, Target
    from tests.native.antigravity import controller

    child = processes.spawn([sys.executable, "-c", "import threading;threading.Event().wait()"])
    identity = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
    observed = identity
    if change == "pid":
        observed = ProcessIdentity(psutil.Process().pid, psutil.Process().create_time())
    elif change == "birth":
        observed = ProcessIdentity(identity.pid, identity.created_at + 1)
    if change == "ended":
        child.terminate()
        child.wait(timeout=2)
    target = Target(workspace.work / "agent.json", workspace.work)
    target.path.write_text("{}")
    selected = NativeSession(
        "antigravity",
        "another" if change == "sid" else "selected",
        workspace.work,
        owner=None if change == "owner" else RuntimeOwner("stable", observed),
    )
    actor = controller.Actor.__new__(controller.Actor)
    actor.target, actor.native, actor.sid = target, identity, "selected"
    monkeypatch.setattr(
        controller,
        "read_registration",
        lambda *args: {
            "harness": "antigravity",
            "antigravity": {"session_id": "selected"},
        },
    )
    monkeypatch.setattr(controller, "current_session", lambda *args, **kwargs: selected)
    requests = []
    monkeypatch.setitem(
        controller.HARNESSES,
        "antigravity",
        SimpleNamespace(
            probe=lambda request: (
                requests.append(request)
                or ProbeResult(True, Activity.IDLE, "synthetic Native observation")
            ),
        ),
    )
    if change == "current":
        assert actor.current()[0] is selected and actor.selected_native is selected
    else:
        with pytest.raises(AssertionError):
            actor.current()
    assert len(requests) == (change == "current")
    assert not target.runtime_directory.exists()


@pytest.mark.parametrize("foreign", [False, True])
@pytest.mark.parametrize("changed", [False, True])
def test_read_facts_uses_current_child_and_readonly_descriptor_basis(
    workspace,
    processes,
    monkeypatch,
    foreign,
    changed,
):
    import sys
    from types import SimpleNamespace

    import psutil

    from git_harness.processes import ProcessIdentity
    from git_harness.session import NativeSession, RuntimeOwner, Target, atomic_json
    from tests.native.antigravity import hook

    child = processes.spawn([sys.executable, "-c", "import threading;threading.Event().wait()"])
    process = psutil.Process(child.pid)
    identity = ProcessIdentity(process.pid, process.create_time())
    selected = NativeSession(
        "antigravity",
        "selected",
        workspace.work,
        owner=RuntimeOwner(
            "stable",
            ProcessIdentity(
                psutil.Process().pid,
                psutil.Process().create_time(),
            )
            if foreign
            else identity,
        ),
    )
    target = Target(workspace.work / "agent.json", workspace.work)
    data = {
        "agent_id": "stable",
        "harness": "antigravity",
        "antigravity": {"session_id": "selected"},
    }
    atomic_json(target.path, data)
    monkeypatch.setattr(hook.runtime, "selected", lambda *args: target)
    monkeypatch.setattr(hook, "current_session", lambda *args, **kwargs: selected)
    requests = []

    def read(request):
        requests.append(request)
        if changed:
            atomic_json(target.path, {**data, "triggers": {}})
        return SimpleNamespace(events=(), cursor=SimpleNamespace(record_count=0))

    monkeypatch.setitem(hook.HARNESSES, "antigravity", SimpleNamespace(read_history=read))
    facts = hook.read_facts(process, workspace.work)
    assert len(requests) == (not foreign)
    if foreign:
        assert facts["native_read_error"] == "ValueError"
        assert "persisted_native_event_count" not in facts
    else:
        assert facts["current_native_matches_child"] is True
        assert facts["persisted_native_event_count"] == 0
    assert facts["descriptor_unchanged_during_read"] is (foreign or not changed)
    assert not target.runtime_directory.exists()


def test_managed_pending_address_polls_without_probe_until_real_child_sid(
    workspace,
    processes,
    monkeypatch,
):
    import sys
    from types import SimpleNamespace

    import psutil

    from git_harness.harnesses.base import Activity, ProbeResult
    from git_harness.processes import ProcessIdentity
    from git_harness.session import NativeSession, RuntimeOwner, Target, atomic_json
    from tests.native.antigravity import controller

    child = processes.spawn([sys.executable, "-c", "import threading;threading.Event().wait()"])
    identity = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
    target = Target(workspace.work / "pending.json", workspace.work)
    pending = {
        "agent_id": "stable",
        "harness": "antigravity",
        "antigravity": {"api_address": "https://127.0.0.1:19999"},
    }
    atomic_json(target.path, pending)
    actor = controller.Actor.__new__(controller.Actor)
    actor.target, actor.native, actor.sid = target, identity, None
    calls = []
    selected = NativeSession(
        "antigravity",
        "11111111-1111-4111-8111-111111111111",
        workspace.work,
        owner=RuntimeOwner("stable", identity),
    )
    monkeypatch.setattr(
        controller, "current_session", lambda *args, **kwargs: calls.append("current") or selected
    )
    monkeypatch.setitem(
        controller.HARNESSES,
        "antigravity",
        SimpleNamespace(
            probe=lambda request: (
                calls.append("probe") or ProbeResult(True, Activity.IDLE, "synthetic Native SDK")
            ),
        ),
    )
    before = target.path.read_bytes()
    assert actor.current() == (None, None)
    assert calls == [] and actor.sid is None and target.path.read_bytes() == before
    ready = {
        **pending,
        "antigravity": {**pending["antigravity"], "session_id": selected.session_id},
    }
    atomic_json(target.path, ready)
    assert actor.current()[0] is selected
    assert actor.sid == selected.session_id and actor.selected_native is selected
    assert calls == ["current", "probe"]


@pytest.mark.parametrize(
    "code", ["owner_changed", "native_pending", "invalid_registration", "owner_unavailable"]
)
def test_current_polls_only_closed_selection_change_and_preserves_other_errors(
    tmp_path,
    monkeypatch,
    code,
):
    from git_harness.errors import GitHarnessError
    from git_harness.session import Target, atomic_json
    from tests.native.antigravity import controller

    target = Target(tmp_path / "selected.json", tmp_path)
    atomic_json(
        target.path,
        {"agent_id": "stable", "harness": "antigravity", "antigravity": {"session_id": "selected"}},
    )
    actor = controller.Actor.__new__(controller.Actor)
    actor.target = target
    error = GitHarnessError(code, "synthetic SDK refusal")

    def refuse(*args, **kwargs):
        raise error

    monkeypatch.setattr(controller, "current_session", refuse)
    if code == "owner_changed":
        assert actor.current() == (None, None)
    else:
        with pytest.raises(GitHarnessError) as captured:
            actor.current()
        assert captured.value is error


@pytest.mark.parametrize("sid", [None, "actual-imported-native-SID"])
def test_existing_receiving_actor_uses_managed_route_without_changing_native_sid(sid):
    import ast
    from pathlib import Path
    from types import SimpleNamespace

    from tests.native.antigravity import controller

    tree = ast.parse(Path(controller.__file__).read_text())
    environment = {
        "HOME": "/private/fixture",
        "MODEL": "receiving-model",
        "ANTIGRAVITY_SERVER_CSRF_TOKEN": "old",
        "ANTIGRAVITY_CSRF_TOKEN": "old",
    }
    start = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == "managed_environment" for t in node.targets)
    )
    actor = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Assign)
        and isinstance(node.value, ast.Call)
        and isinstance(node.value.func, ast.Name)
        and node.value.func.id == "Actor"
        and any(
            keyword.arg == "managed"
            and isinstance(keyword.value, ast.Constant)
            and keyword.value.value is True
            for keyword in node.value.keywords
        )
    )
    calls = []
    namespace = dict(
        environment=environment,
        root="root",
        binary="binary",
        receive="receiver",
        sid=sid,
        Actor=lambda *args, **kwargs: calls.append((args, kwargs)),
    )
    exec(
        compile(
            ast.Module(body=[start, actor], type_ignores=[]), "<existing-receiving-route>", "exec"
        ),
        namespace,
    )
    assert calls == [
        (
            (
                "root",
                "binary",
                {"HOME": "/private/fixture", "MODEL": "receiving-model"},
                "receiver",
                sid,
            ),
            {"managed": True},
        )
    ]
    actor_class = next(
        node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "Actor"
    )
    arguments = next(
        node
        for node in ast.walk(actor_class)
        if isinstance(node, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == "arguments" for t in node.targets)
    )
    argv = eval(
        compile(ast.Expression(arguments.value), "<actual-managed-argv>", "eval"),
        dict(managed=True, sys=SimpleNamespace(executable="python"), cwd="receiver"),
    )
    assert argv == [
        "python",
        "-I",
        "-B",
        "-m",
        "git_harness",
        "run",
        "--harness",
        "antigravity",
        "--target",
        "receiver",
    ]


@pytest.mark.parametrize("count", [0, 4])
def test_receiving_periodic_pair_is_observed_before_any_explicit_repeat(count):
    import ast
    from pathlib import Path
    from types import SimpleNamespace

    from tests.native.antigravity import controller

    tree = ast.parse(Path(controller.__file__).read_text())
    key = "regular_automatic_checkpoint_before_explicit_sync"
    branch = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.If)
        and any(
            isinstance(child, ast.Assign)
            and any(
                isinstance(t, ast.Subscript)
                and isinstance(t.slice, ast.Constant)
                and t.slice.value == key
                for t in child.targets
            )
            for child in node.body
        )
    )
    report, calls = {}, []
    actor = SimpleNamespace(
        replied=lambda *args: True,
        stops=lambda: ["fresh Native Stop"],
        target=SimpleNamespace(path="selected"),
    )
    prefix = ["prior-user", "prior-assistant"]

    def repeat(actor, native, cwd, environment, observed, capture):
        # This statement must be unreachable when the parent has not published
        # the complete pair; explicit sync must never create its own positive.
        assert report[key] is True and count == 4
        assert observed is report
        calls.append("one existing sync")

    namespace = dict(
        provider=SimpleNamespace(main=4),
        checkpoint_only=True,
        actor=actor,
        wire=SimpleNamespace(IDLE_REPLY="reply"),
        session=object(),
        state=SimpleNamespace(status=SimpleNamespace(value="idle")),
        events=lambda _: (prefix + ["new-user", "new-assistant"])[:count],
        prefix=prefix,
        report=report,
        receive="receiver",
        caller={},
        receiving_sync=repeat,
        capture_report=lambda: None,
    )
    # Only the existing gate and its proof/repeat statements; final close is
    # covered by the real fixture's unchanged normal-exit assertions.
    until_sync = next(
        index
        for index, statement in enumerate(branch.body)
        if isinstance(statement, ast.Expr)
        and isinstance(statement.value, ast.Call)
        and isinstance(statement.value.func, ast.Name)
        and statement.value.func.id == "receiving_sync"
    )
    gate = ast.If(test=branch.test, body=branch.body[: until_sync + 1], orelse=[])
    ast.fix_missing_locations(gate)
    exec(
        compile(ast.Module(body=[gate], type_ignores=[]), "<actual-periodic-oracle>", "exec"),
        namespace,
    )
    assert bool(calls) == (count == 4) and bool(report) == (count == 4)


@pytest.mark.parametrize("observer_error", [False, True])
def test_normal_exit_composite_retains_unconfirmed_flags_before_refusal(tmp_path, observer_error):
    from types import SimpleNamespace

    from tests.native.antigravity.controller import Actor
    from tests.support.native_isolation import record_failure

    class ObservedActor(Actor):
        def __setattr__(self, key, value):
            if observer_error and key == "exit_observation":
                raise OSError("private observer unavailable")
            return super().__setattr__(key, value)

    actor = ObservedActor.__new__(ObservedActor)
    actor.view = SimpleNamespace(status=0)
    actor.exit_requested, actor.exit_confirmed = True, False
    with pytest.raises(AssertionError):
        actor.close_normally()
    if observer_error:
        assert not hasattr(actor, "exit_observation")
        return
    facts = record_failure(
        tmp_path / "case",
        "antigravity-checkpoint",
        {"controller": {"failure_observation": actor.exit_observation}},
    )
    assert facts["observation"] == {
        "foreground_exit_status": 0,
        "exit_requested": True,
        "exit_confirmed": False,
    }
