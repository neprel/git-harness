"""Ordinary controlled SQLite/wire/receipt/export checks; no executable runs."""

import ast
import importlib.util
import json
import sqlite3
import sys
import textwrap
from contextlib import closing
from pathlib import Path
from types import SimpleNamespace

import pytest
import selection_capture as capture

from git_harness.harnesses.antigravity import history, read_context, selection, wire
from git_harness.history import HistoryStore, ProjectionBoundary, SourceIdentity
from git_harness.session import NativeSession, Target
from tests.native.cycle_controller import pairs
from tests.unit.test_antigravity_selection import SID, TIME, TRAJECTORY, candidate


@pytest.fixture
def context(tmp_path):
    home, cwd, client = tmp_path / "home", tmp_path / "work", tmp_path / "bin/agy"
    home.mkdir()
    cwd.mkdir()
    client.parent.mkdir()
    client.write_bytes(b"fixture only; never execute")
    raw = candidate(cwd)
    profile = home / ".gemini/antigravity-cli"
    selection.publish_fresh(profile, raw, SID, TRAJECTORY, cwd, TIME)
    decoded = history.decode(raw, SID)
    session = NativeSession("antigravity", SID, cwd)
    target = Target(cwd / ".sessions/cycle.json", cwd)
    read_context.publish(
        session,
        home,
        client,
        target,
        ProjectionBoundary(0, 2, decoded.events[-1].event_id),
        decoded.cursor,
    )
    settings = cwd / ".agents/git-harness-antigravity-settings.json"
    settings.parent.mkdir()
    settings.write_text(
        json.dumps(
            {
                "statusLine": {"type": "command", "command": "printf SECRET_COMMAND"},
                "auth": "SECRET_AUTH",
            }
        )
    )
    (profile / "settings.json").write_text(
        json.dumps({"modelProvider": "gemini", "apiKey": "SECRET_KEY"})
    )
    (cwd / ".agents/hooks.json").write_text(
        json.dumps({"git-harness": {"Stop": [{"type": "command", "command": "SECRET_HOOK"}]}})
    )
    return {
        "root": str(tmp_path),
        "home": str(home),
        "cwd": str(cwd),
        "target": str(target.path),
        "client": str(client),
        "settings": str(settings),
        "sid": SID,
        "expected": [[v.role.value, v.content.text] for v in decoded.events],
    }


def profile(context):
    return Path(context["home"]) / ".gemini/antigravity-cli"


def test_selected_parts_export_without_auth_commands_or_unrelated_entries(context, tmp_path):
    p = profile(context)
    with sqlite3.connect(p / "conversation_summaries.db") as db:
        db.execute(
            "INSERT INTO conversation_summaries SELECT ?,title,?,step_count,last_modified_time,"
            "workspace_uris,status,source,project_id,agent_name,parent_conversation_id,nesting_depth,"
            "battle_id,winning_conversation_id,not_fully_idle,killed,last_user_input_time,"
            "last_user_input_step_index,app_data_dir,raw_summary,group_id "
            "FROM conversation_summaries",
            ("33333333-3333-4333-8333-333333333333", "SECRET_UNRELATED"),
        )
    cache = p / "jetbox_summaries_proto.pb"
    with cache.open("ab") as stream:
        stream.write(
            wire.bytes_field(
                1,
                wire.text_field(1, "33333333-3333-4333-8333-333333333333")
                + wire.bytes_field(2, b"SECRET_UNRELATED"),
            )
        )
    result = capture.capture(context, "before-native", tmp_path / "capture")
    assert result["available"] and all(v["available"] for v in result["parts"].values())
    facts = json.loads((tmp_path / "capture/before-native/facts.json").read_text())
    assert facts["relations"] == {
        "receipt_cursor_matches_conversation": True,
        "summary_cache_same_wire": True,
    }
    assert (
        facts["parts"]["summary"]["selected_rows"]
        == facts["parts"]["cache"]["selected_entries"]
        == 1
    )
    assert facts["parts"]["configuration"]["local_hooks"]["Stop_handler_count"] == 1
    assert history.decode(
        (tmp_path / "capture/before-native/conversation.db").read_bytes(), SID
    ).events
    for path in (tmp_path / "capture").rglob("*"):
        if path.is_file():
            assert b"SECRET_" not in path.read_bytes(), path


@pytest.mark.parametrize(
    "part,file",
    [
        ("conversation", "conversations/" + SID + ".db"),
        ("summary", "conversation_summaries.db"),
        ("cache", "jetbox_summaries_proto.pb"),
        ("receipt", ".git-harness-imports/" + SID + ".json"),
    ],
)
def test_missing_part_is_explicit_and_other_parts_are_preserved(context, part, file):
    (profile(context) / file).unlink()
    facts, artifacts = capture.collect(context)
    if part in {"cache", "receipt"}:
        assert facts["parts"][part]["available"] and not facts["parts"][part]["present"]
    else:
        assert not facts["parts"][part]["available"]
    assert len([v for v in facts["parts"].values() if v["available"]]) >= (
        3 if part == "conversation" else 4
    )


@pytest.mark.parametrize(
    "file",
    [
        "conversations/" + SID + ".db",
        "conversation_summaries.db",
        "jetbox_summaries_proto.pb",
        ".git-harness-imports/" + SID + ".json",
    ],
)
def test_malformed_selected_conversation_retained_without_whole_profile(context, file):
    (profile(context) / file).write_bytes(b"CONTROLLED_BAD_DATA")
    facts, artifacts = capture.collect(context)
    assert any(not v["available"] for v in facts["parts"].values())
    assert "CONTROLLED_BAD_DATA" not in json.dumps(facts)
    if file.startswith("conversations/"):
        assert artifacts["conversation-main.db"] == b"CONTROLLED_BAD_DATA"
    else:
        assert all(b"CONTROLLED_BAD_DATA" not in raw for raw in artifacts.values())


def test_mismatched_prefix_is_labeled_and_requested_backup_retained(context):
    context["expected"][0][1] = "different controlled text"
    facts, artifacts = capture.collect(context)
    assert not facts["parts"]["conversation"]["available"]
    assert "conversation.db" in artifacts
    assert history.decode(artifacts["conversation.db"], SID).events


def test_oversize_file_is_unavailable_not_read(context):
    path = profile(context) / "jetbox_summaries_proto.pb"
    with path.open("wb") as stream:
        stream.truncate(capture.LIMIT + 1)
    facts, artifacts = capture.collect(context)
    assert not facts["parts"]["cache"]["available"] and "cache-entry.pb" not in artifacts


def test_foreign_or_symlink_path_fails_before_capture(context, tmp_path):
    context["home"] = "/"
    result = capture.capture(context, "before-native", tmp_path / "capture")
    assert not result["available"] and result["error_class"] == "ValueError"


def test_export_failure_and_duplicate_stage_are_explicit(context, tmp_path):
    output = tmp_path / "blocked"
    output.write_bytes(b"existing unrelated artifact")
    assert not capture.capture(context, "before-native", output)["available"]
    assert output.read_bytes() == b"existing unrelated artifact"
    first = capture.capture(context, "before-native", tmp_path / "capture")
    assert first["available"]
    assert not capture.capture(context, "before-native", tmp_path / "capture")["available"]


def test_readonly_snapshot_includes_wal_and_refuses_busy(tmp_path):
    path = tmp_path / "database.db"
    with closing(sqlite3.connect(path)) as db:
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("CREATE TABLE controlled(value INTEGER)")
        db.execute("INSERT INTO controlled VALUES(7)")
        db.commit()
        raw = capture.sqlite_snapshot(path)
        with closing(capture.memory_database(raw)) as copied:
            assert copied.execute("SELECT value FROM controlled").fetchone() == (7,)
    with closing(sqlite3.connect(path)) as locked:
        locked.execute("PRAGMA journal_mode=DELETE")
        locked.execute("BEGIN EXCLUSIVE")
        with pytest.raises((sqlite3.Error, ValueError)):
            capture.sqlite_snapshot(path)


def test_malformed_configuration_is_unavailable_without_export(context):
    Path(context["settings"]).write_bytes(b"SECRET_INVALID_JSON")
    facts, artifacts = capture.collect(context)
    assert not facts["parts"]["configuration"]["available"]
    assert "SECRET_INVALID_JSON" not in json.dumps(facts)


def test_partial_export_failure_never_reports_complete(context, tmp_path, monkeypatch):
    original = Path.write_bytes

    def fail(path, raw):
        if path.name == "summary.pb":
            raise OSError("SECRET_IO_ERROR")
        return original(path, raw)

    monkeypatch.setattr(Path, "write_bytes", fail)
    result = capture.capture(context, "before-native", tmp_path / "capture")
    assert not result["available"] and result["error_class"] == "OSError"
    assert "SECRET_IO_ERROR" not in json.dumps(result)
    assert not (tmp_path / "capture/before-native/facts.json").exists()


def test_selected_data_bytes_are_not_changed(context):
    paths = [p for p in profile(context).rglob("*") if p.is_file()]
    before = {p: p.read_bytes() for p in paths}
    facts, _ = capture.collect(context)
    assert all(v["available"] for v in facts["parts"].values())
    assert {p: p.read_bytes() for p in paths} == before


def test_controlled_writer_discrepancies_preserve_requested_raw_artifacts(context):
    controlled = b"CONTROLLED_OPAQUE_STATE"
    with sqlite3.connect(profile(context) / "conversations" / (SID + ".db")) as db:
        db.execute("INSERT INTO gen_metadata VALUES(0,?,?)", (controlled, len(controlled)))
    with sqlite3.connect(profile(context) / "conversation_summaries.db") as db:
        original = db.execute(
            "SELECT raw_summary FROM conversation_summaries WHERE conversation_id=?", (SID,)
        ).fetchone()[0]
        changed = original + wire.bytes_field(99, controlled)
        db.execute(
            "UPDATE conversation_summaries SET raw_summary=? WHERE conversation_id=?",
            (changed, SID),
        )
    (profile(context) / "jetbox_summaries_proto.pb").write_bytes(
        wire.bytes_field(1, wire.text_field(1, SID) + wire.bytes_field(2, changed))
    )
    facts, artifacts = capture.collect(context)
    assert not facts["snapshot_metadata"]["conversation"]["matches_existing_writer_backup"]
    assert not facts["snapshot_metadata"]["summary_wire"]["matches_existing_writer_wire"]
    assert not facts["snapshot_metadata"]["cache_selected_wire"]["matches_existing_writer_wire"]
    assert controlled in artifacts["conversation.db"]
    assert artifacts["summary.pb"] == changed and changed in artifacts["cache-entry.pb"]


@pytest.mark.parametrize("failure", ["invalid_frame", "write_failed"])
def test_frame_export_failure_is_unavailable_not_a_native_verdict(
    context, tmp_path, monkeypatch, failure
):
    target, env = setup_observer(context, tmp_path, monkeypatch)
    assert capture.before_native(
        target, env, Path(context["client"]), SID, Path(context["settings"])
    )["available"]
    rows = ["x" * 121] if failure == "invalid_frame" else ["controlled"]
    if failure == "write_failed":
        original = Path.write_text

        def fail(path, *args, **kwargs):
            if path.name == "frame.json":
                raise OSError("SECRET_FRAME_IO")
            return original(path, *args, **kwargs)

        monkeypatch.setattr(Path, "write_text", fail)
    case = SimpleNamespace(report={"phases": [{"phase": 4}]})
    with pytest.raises(capture.ObservationComplete):
        capture.frame_observed(case, "antigravity", "run awaits its verified native ID", rows)
    assert not case.report["task044_phase4_capture"]["init-unconfirmed"]["available"]
    assert "SECRET_FRAME_IO" not in json.dumps(case.report)


def test_registration_metadata_failure_retains_diagnostic_stop(context, tmp_path, monkeypatch):
    setup_observer(context, tmp_path, monkeypatch)
    case = SimpleNamespace(report={"phases": [{"phase": 4}]})
    with pytest.raises(capture.ObservationComplete):
        capture.registered(case, "antigravity", SimpleNamespace())
    assert not case.report["task044_registered_identity"]["available"]
    assert not case.report["task044_phase4_capture"]["registered"]["available"]


def test_cleanup_exports_only_fixed_controlled_paths_once(tmp_path, monkeypatch):
    output, source = tmp_path / "capture", tmp_path / "controlled"
    source.mkdir()
    monkeypatch.setattr(capture, "OUTPUT", output)
    (source / "controller.json").write_text('{"phases": []}')
    (source / "canonical-0.json").write_bytes(b"[]")
    (source / "unrelated-profile.json").write_bytes(b"SECRET_UNRELATED")
    case = SimpleNamespace(report={})
    status = capture.export_report(case, source)
    assert status["available"] and status["prefix"]["canonical-0.json"]["bytes"] == 2
    assert status["prefix"]["native-3.json"] == {"available": False}
    assert not (output / "prefix/unrelated-profile.json").exists()
    before = (output / "controller.json").read_bytes()
    assert not capture.export_report(case, source)["available"]
    assert (output / "controller.json").read_bytes() == before


@pytest.mark.parametrize("failure", ["missing_report", "oversize_report", "blocked_output"])
def test_cleanup_export_failures_are_retained_in_state(tmp_path, monkeypatch, failure):
    output, source = tmp_path / "capture", tmp_path / "controlled"
    source.mkdir()
    monkeypatch.setattr(capture, "OUTPUT", output)
    if failure == "oversize_report":
        (source / "controller.json").write_bytes(b"x" * 65537)
    elif failure == "blocked_output":
        output.write_bytes(b"unchanged")
    case = SimpleNamespace(report={})
    result = capture.export_report(case, source)
    assert not result["available"] and case.report["task044_cleanup_export"] == result


def test_observer_rejects_symlink_output_without_touching_destination(
    context, tmp_path, monkeypatch
):
    target, env = setup_observer(context, tmp_path, monkeypatch)
    destination = tmp_path / "foreign"
    destination.mkdir()
    capture.OUTPUT.symlink_to(destination, target_is_directory=True)
    result = capture.before_native(
        target, env, Path(context["client"]), SID, Path(context["settings"])
    )
    assert not result["available"] and not list(destination.iterdir())


def setup_observer(context, tmp_path, monkeypatch):
    scope = tmp_path / "scope.json"
    scope.write_text(json.dumps({k: v for k, v in context.items() if k != "sid"}))
    monkeypatch.setattr(capture, "SCOPE", scope)
    monkeypatch.setattr(capture, "OUTPUT", tmp_path / "capture")
    target = Target(Path(context["target"]), Path(context["cwd"]))
    env = {"HOME": context["home"], "TOKEN": "SECRET_ENV"}
    return target, env


def test_before_native_records_actual_route_without_mutating_input(context, tmp_path, monkeypatch):
    target, env = setup_observer(context, tmp_path, monkeypatch)
    result = capture.before_native(
        target, env, Path(context["client"]), SID, Path(context["settings"])
    )
    assert result["available"] and env == {"HOME": context["home"], "TOKEN": "SECRET_ENV"}
    launch = json.loads((capture.OUTPUT / "launch.json").read_text())
    assert launch["actual_sid"] == SID and launch["actual_home"] == context["home"]
    assert not launch["saved_origin"]["available"]  # This ordinary fixture has no Core mapping.
    assert "SECRET_ENV" not in json.dumps(launch)
    # Execute the actual injected constructor fragment with existing cycle types.
    source = Path(__file__).with_name("capture_entry.py").read_text()
    fragment = next(
        node.value
        for node in ast.walk(ast.parse(source))
        if isinstance(node, ast.Constant)
        and isinstance(node.value, str)
        and "_task044_scope = {" in node.value
    )
    fragment = textwrap.dedent(fragment).replace(
        "/tmp/task044-phase4-scope.json", str(capture.SCOPE)
    )
    namespace = {
        "self": SimpleNamespace(env=env, cwd=target.launch_directory, target=target),
        "root": Path(context["root"]),
        "manifest": {"clients": {"antigravity": {"executable": context["client"]}}},
        "pairs": pairs,
        "Path": Path,
        "json": json,
    }
    exec(fragment, namespace)
    actual_scope = json.loads(capture.SCOPE.read_text())
    assert actual_scope["expected"] == [[role, text] for role, text in pairs(3)]


@pytest.mark.parametrize("failure", ["missing_scope", "wrong_home", "blocked_export"])
def test_before_native_failure_is_unavailable_without_side_effect_contract(
    context, tmp_path, monkeypatch, failure
):
    target, env = setup_observer(context, tmp_path, monkeypatch)
    if failure == "missing_scope":
        capture.SCOPE.unlink()
    elif failure == "wrong_home":
        env["HOME"] = "/"
    else:
        capture.OUTPUT.write_bytes(b"existing")
    result = capture.before_native(
        target, env, Path(context["client"]), SID, Path(context["settings"])
    )
    assert not result["available"] and "error_class" in result
    if failure == "wrong_home":
        launch = json.loads((capture.OUTPUT / "launch.json").read_text())
        assert launch["actual_home"] == "/" and not launch["match_flags"]["home"]
        assert not (capture.OUTPUT / "before-native").exists()


def test_first_selected_warning_and_init_stop_have_no_tui_queries(context, tmp_path, monkeypatch):
    target, env = setup_observer(context, tmp_path, monkeypatch)
    assert capture.before_native(
        target, env, Path(context["client"]), SID, Path(context["settings"])
    )["available"]
    case = SimpleNamespace(report={"phases": [{"phase": 4}]})
    capture.frame_observed(case, "antigravity", 'conversation "unrelated" not found')
    assert not (capture.OUTPUT / "first-not-found").exists()
    frame = 'warning: conversation "' + SID + '" not found'
    capture.frame_observed(case, "antigravity", frame, [frame])
    capture.frame_observed(case, "antigravity", frame)
    assert case.report["task044_phase4_seen"] == ["first-not-found"]
    with pytest.raises(capture.ObservationComplete):
        capture.frame_observed(
            case,
            "antigravity",
            "run awaits its verified native ID",
            ["run awaits its verified native ID"],
        )
    assert case.report["task044_phase4_capture"]["init-unconfirmed"]["available"]
    assert case.report["task044_observation_stop"] == "init-unconfirmed"
    assert (capture.OUTPUT / "init-unconfirmed/frame.json").exists()
    assert capture.observed(case, "cleanup")["available"]


def test_missing_prelaunch_context_is_explicit_and_not_retried(context, tmp_path, monkeypatch):
    setup_observer(context, tmp_path, monkeypatch)
    case = SimpleNamespace(report={"phases": [{"phase": 4}]})
    frame = 'conversation "' + SID + '" not found'
    capture.frame_observed(case, "antigravity", frame)
    capture.frame_observed(case, "antigravity", frame)
    assert case.report["task044_phase4_seen"] == ["first-not-found-unavailable"]
    assert not case.report["task044_phase4_capture"]["first-not-found"]["available"]


def test_verified_registration_stops_before_new_user_turn(context, tmp_path, monkeypatch):
    target, env = setup_observer(context, tmp_path, monkeypatch)
    assert capture.before_native(
        target, env, Path(context["client"]), SID, Path(context["settings"])
    )["available"]
    native = SimpleNamespace(
        harness="antigravity",
        session_id=SID,
        launch_directory=Path(context["cwd"]),
        history_context=read_context.encode(
            NativeSession("antigravity", SID, Path(context["cwd"])), Path(context["home"])
        ),
        owner=SimpleNamespace(process=SimpleNamespace(pid=123, created_at=1)),
        enrollment=None,
    )
    case = SimpleNamespace(report={"phases": [{"phase": 4}]})
    with pytest.raises(capture.ObservationComplete):
        capture.registered(case, "antigravity", native)
    assert case.report["task044_observation_stop"] == "registered-before-user-turn"
    assert case.report["task044_registered_identity"]["sid"] == SID


@pytest.mark.parametrize("mismatch", [False, True])
def test_actual_saved_mapping_is_compared_not_rewritten(context, tmp_path, monkeypatch, mismatch):
    target, env = setup_observer(context, tmp_path, monkeypatch)
    decoded = history.decode((profile(context) / "conversations" / (SID + ".db")).read_bytes(), SID)
    home = tmp_path / "different-home" if mismatch else Path(context["home"])
    session = NativeSession("antigravity", SID, Path(context["cwd"]))
    saved = read_context.encode(session, home)
    store = HistoryStore(target)
    with store.writer(create=True, timeout=1) as writer:
        writer.checkpoint(
            SourceIdentity("antigravity", SID),
            decoded.events,
            decoded.cursor,
            initialize_source=True,
            history_context=saved,
        )
    before = store.snapshot()
    result = capture.before_native(
        target, env, Path(context["client"]), SID, Path(context["settings"])
    )
    assert result["available"] and store.snapshot() == before
    launch = json.loads((capture.OUTPUT / "launch.json").read_text())
    assert launch["saved_origin"]["available"]
    assert launch["saved_origin"]["matches_requested_origin"] is not mismatch


def test_existing_selected_error_facts_do_not_export_log_or_auth(context):
    (profile(context) / "cli.log").write_text(
        SID + " ConversationLoadError loader.js:12 conversation not found SECRET_LOG_AUTH\n"
        "unrelated UnrelatedError elsewhere.js:33 SECRET_OTHER_PROFILE\n"
    )
    facts, artifacts = capture.collect(context)
    selected = facts["parts"]["existing_errors"]
    assert selected["selected_not_found"] and selected["candidate_error_classes"] == [
        "ConversationLoadError"
    ]
    assert selected["candidate_internal_sites"] == ["loader.js:12"]
    assert not selected["raw_log_exported"]
    assert "SECRET_" not in json.dumps(facts) and all(
        b"SECRET_" not in v for v in artifacts.values()
    )


@pytest.mark.parametrize("disagree", [False, True])
def test_pending_candidate_origin_is_observed_and_conflict_not_resolved(
    context, tmp_path, monkeypatch, disagree
):
    target, env = setup_observer(context, tmp_path, monkeypatch)
    saved = read_context.encode(
        NativeSession("antigravity", SID, Path(context["cwd"])), Path(context["home"])
    )
    if disagree:
        decoded = history.decode(
            (profile(context) / "conversations" / (SID + ".db")).read_bytes(), SID
        )
        with HistoryStore(target).writer(create=True, timeout=1) as writer:
            writer.checkpoint(
                SourceIdentity("antigravity", SID),
                decoded.events,
                decoded.cursor,
                initialize_source=True,
                history_context=saved,
            )
        saved = read_context.encode(
            NativeSession("antigravity", SID, Path(context["cwd"])), tmp_path / "other-home"
        )
    pending = {
        "candidate": {
            "source": {"harness": "antigravity", "session_id": SID},
            "history_context": saved,
        }
    }
    monkeypatch.setattr(HistoryStore, "_pending", lambda self: pending)
    result = capture.before_native(
        target, env, Path(context["client"]), SID, Path(context["settings"])
    )
    assert result["available"]
    origin = json.loads((capture.OUTPUT / "launch.json").read_text())["saved_origin"]
    if disagree:
        assert not origin["available"] and origin["reason"] == "mapping_context_disagrees"
    else:
        assert origin["available"] and origin["pending_candidate_context_present"]


@pytest.mark.parametrize(
    "outcome", ["ok", "unavailable", "capture_exception", "cancel", "child_failure"]
)
def test_inserted_observer_keeps_original_child_arguments_or_real_cancel(
    context, monkeypatch, outcome
):
    source = Path(__file__).with_name("capture_entry.py").read_text()
    hook = next(
        ast.literal_eval(node.value)
        for node in ast.parse(source).body
        if isinstance(node, ast.Assign)
        and isinstance(node.targets[0], ast.Name)
        and node.targets[0].id == "hook"
    )

    def observer(*args):
        if outcome == "capture_exception":
            raise OSError("SECRET_ERROR")
        if outcome == "cancel":
            raise KeyboardInterrupt
        return {"available": outcome in {"ok", "child_failure"}}

    spec = SimpleNamespace(loader=SimpleNamespace(exec_module=lambda module: None))
    monkeypatch.setattr(importlib.util, "spec_from_file_location", lambda *args: spec)
    monkeypatch.setattr(
        importlib.util, "module_from_spec", lambda spec: SimpleNamespace(before_native=observer)
    )
    calls = []
    child_error = OSError("controlled child launch failure")

    def popen(arguments, **kwargs):
        calls.append((arguments, kwargs))
        if outcome == "child_failure":
            raise child_error
        return "same-child"

    namespace = {"subprocess": SimpleNamespace(Popen=popen), "sys": sys}
    exec(
        "def run(target, environment, client, sid, settings, arguments):\n"
        + hook
        + "    return subprocess.Popen(arguments, cwd=target.launch_directory, "
        "env=environment, close_fds=True)\n",
        namespace,
    )
    target = Target(Path(context["target"]), Path(context["cwd"]))
    env, arguments = {"HOME": context["home"]}, [context["client"], "--conversation", SID]
    if outcome == "cancel":
        with pytest.raises(KeyboardInterrupt):
            namespace["run"](
                target, env, Path(context["client"]), SID, Path(context["settings"]), arguments
            )
        assert not calls
    elif outcome == "child_failure":
        with pytest.raises(OSError) as caught:
            namespace["run"](
                target, env, Path(context["client"]), SID, Path(context["settings"]), arguments
            )
        assert caught.value is child_error and len(calls) == 1
    else:
        assert (
            namespace["run"](
                target, env, Path(context["client"]), SID, Path(context["settings"]), arguments
            )
            == "same-child"
        )
        assert calls == [
            (arguments, {"cwd": target.launch_directory, "env": env, "close_fds": True})
        ]
