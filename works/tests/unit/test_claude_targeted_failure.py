"""Targeted projections preserve Native guards and never guess prepublication identity."""

import copy
import json
from types import MethodType, SimpleNamespace

import pytest

from git_harness.session import Target
from tests.native.claude import controller as ordinary
from tests.native.claude import failure_projection as projection


@pytest.fixture(autouse=True)
def darwin_projection(monkeypatch):
    monkeypatch.setattr(projection.sys, "platform", "darwin")


def metadata_record(cwd):
    return {
        "pid": 91,
        "sessionId": "10000000-0000-4000-8000-000000000001",
        "cwd": str(cwd),
        "version": "2.1.295",
        "kind": "interactive",
        "entrypoint": "cli",
        "status": "idle",
        "pidDomain": "darwin",
        "procStart": "Thu Dec  3 14:00:00 2026",
    }


@pytest.mark.parametrize("pid,sid", [(None, None), (None, "known-sid"), (91, None), (False, "sid")])
def test_unavailable_identity_never_touches_files_or_processes(monkeypatch, tmp_path, pid, sid):
    def forbidden(*args, **kwargs):
        pytest.fail("identity must not be discovered or guessed")

    monkeypatch.setattr(projection.os, "open", forbidden)
    monkeypatch.setattr(projection.metadata, "observe", forbidden)
    monkeypatch.setattr(projection.metadata, "_process", forbidden)
    facts = projection.metadata_facts(tmp_path, pid, sid, tmp_path)
    assert facts["native_metadata_read"] is False
    assert facts["native_metadata_present"] is None
    assert facts["native_metadata_start_grammar"] is None


def test_only_one_known_file_read_and_closed_fields_no_process_observation(monkeypatch, tmp_path):
    folder = tmp_path / "sessions"
    folder.mkdir()
    record = metadata_record(tmp_path)
    (folder / "91.json").write_text(json.dumps({**record, "private": "PRIVATE_TOKEN_CONTEXT"}))
    calls = []
    originals = {name: getattr(projection.os, name) for name in ["open", "read", "fstat", "close"]}
    with monkeypatch.context() as patch:
        for name, function in originals.items():

            def wrapped(*args, name=name, function=function):
                calls.append((name, args))
                return function(*args)

            patch.setattr(projection.os, name, wrapped)
        patch.setattr(projection.metadata, "_process", lambda *a: pytest.fail("new process query"))
        patch.setattr(
            projection.metadata, "observe", lambda *a: pytest.fail("new metadata observation")
        )
        facts = projection.metadata_facts(tmp_path, 91, record["sessionId"], tmp_path)
    assert [name for name, _ in calls] == ["open", "fstat", "read", "close"]
    assert calls[0][1][0] == folder / "91.json" and calls[2][1][1] == 65537
    for key in [
        "present",
        "regular",
        "size_ok",
        "object",
        "types_ok",
        "pid_match",
        "sid_match",
        "cwd_match",
        "version_match",
        "kind_match",
        "entrypoint_match",
        "domain_match",
    ]:
        assert facts["native_metadata_" + key] is True
    assert facts["native_metadata_start_grammar"] is None
    assert facts["native_metadata_status"] == 1
    assert all(value is None or type(value) in (bool, int) for value in facts.values())
    assert "PRIVATE" not in json.dumps(facts) and record["sessionId"] not in json.dumps(facts)
    assert str(tmp_path) not in json.dumps(facts)


@pytest.mark.parametrize(
    "kind",
    [
        "missing",
        "directory",
        "fifo",
        "symlink",
        "oversize",
        "invalid-json",
        "array",
        "duplicate-key",
    ],
)
def test_snapshot_errors_remain_unavailable_not_never_published(tmp_path, kind):
    folder = tmp_path / "sessions"
    folder.mkdir()
    path = folder / "91.json"
    if kind == "directory":
        path.mkdir()
    elif kind == "fifo":
        projection.os.mkfifo(path)
    elif kind == "symlink":
        path.symlink_to("/etc/passwd")
    elif kind == "oversize":
        path.write_text(" " * 65537)
    elif kind == "invalid-json":
        path.write_text("{PRIVATE")
    elif kind == "array":
        path.write_text("[]")
    elif kind == "duplicate-key":
        path.write_text('{"pid":91,"pid":92}')
    facts = projection.metadata_facts(tmp_path, 91, "known-sid", tmp_path)
    assert facts["native_metadata_read"]
    assert facts["native_metadata_sid_match"] is None
    if kind == "missing":
        assert (
            facts["native_metadata_present"] is False
            and facts["native_metadata_missing_cause"] is True
        )
    if kind in {"directory", "fifo"}:
        assert facts["native_metadata_regular"] is False
    if kind == "oversize":
        assert facts["native_metadata_size_ok"] is False
    if kind in {"invalid-json", "duplicate-key"}:
        assert facts["native_metadata_error_group"] == 2
    if kind == "array":
        assert facts["native_metadata_object"] is False


@pytest.mark.parametrize(
    "field,value,flag",
    [
        ("pid", 92, "pid_match"),
        ("pid", True, "pid_match"),
        ("sessionId", "foreign", "sid_match"),
        ("cwd", "/private-foreign", "cwd_match"),
        ("version", "other", "version_match"),
        ("kind", "headless", "kind_match"),
        ("entrypoint", "other", "entrypoint_match"),
        ("pidDomain", "linux::other", "domain_match"),
        ("procStart", "PRIVATE", "start_grammar"),
    ],
)
def test_literal_guard_mismatches_are_flags_not_values(tmp_path, field, value, flag):
    folder = tmp_path / "sessions"
    folder.mkdir()
    record = metadata_record(tmp_path)
    record[field] = value
    (folder / "91.json").write_text(json.dumps(record))
    facts = projection.metadata_facts(
        tmp_path, 91, metadata_record(tmp_path)["sessionId"], tmp_path
    )
    assert facts["native_metadata_" + flag] is (None if flag == "start_grammar" else False)
    assert "PRIVATE" not in json.dumps(facts) and "foreign" not in json.dumps(facts)


def test_phase_cache_does_not_use_helper_or_other_phase_identity(monkeypatch, tmp_path):
    case = SimpleNamespace(
        state={},
        home=tmp_path,
        target=Target(tmp_path / "target", tmp_path),
        phase="fresh",
        _failure_native=("other-phase", 91, "known-sid", tmp_path),
    )
    monkeypatch.setattr(projection.os, "open", lambda *a: pytest.fail("stale identity read"))
    ordinary.Scenario.project_failed_metadata(case)
    assert case.state["failure_observation"]["native_metadata_pid_known"] is False
    assert case.state["failure_observation"]["native_metadata_read"] is False


def test_same_phase_public_success_identity_is_the_only_owned_cached_read(monkeypatch, tmp_path):
    record = metadata_record(tmp_path)
    (tmp_path / "sessions").mkdir()
    (tmp_path / "sessions/91.json").write_text(json.dumps(record))
    case = SimpleNamespace(
        state={},
        home=tmp_path,
        target=Target(tmp_path / "target", tmp_path),
        phase="fresh",
        _failure_native=("fresh", 91, record["sessionId"], tmp_path),
    )
    ordinary.Scenario.project_failed_metadata(case)
    assert case.state["failure_observation"]["native_metadata_pid_match"] is True


def pending_case(tmp_path):
    case = SimpleNamespace(
        state={},
        target=Target(tmp_path / "target", tmp_path),
        pane=10,
        known={10: 1.0},
        previous=None,
        previous_owner=None,
        expected_launch_sid=lambda: None,
    )
    case.track = lambda *a: None
    case.pending_launch = MethodType(ordinary.Scenario.pending_launch, case)
    return case


def intent():
    return {
        "version": 1,
        "boot": "boot",
        "parent": {"pid": 10, "created_at": 1.0},
        "child": {"pid": 11, "created_at": 2.0},
        "previous": None,
        "harness": "claude",
        "session_id": None,
    }


@pytest.mark.parametrize(
    "mode,expected_calls",
    [
        ("success", ["alive", "ancestry"]),
        ("same-parent", []),
        ("not-alive", ["alive"]),
        ("not-descendant", ["alive", "ancestry"]),
        ("invalid-child", []),
        ("wrong-boot", []),
        ("wrong-parent", []),
        ("wrong-harness", []),
        ("wrong-sid", []),
        ("wrong-previous", []),
    ],
)
def test_existing_pending_guard_short_circuit_and_call_counts(
    monkeypatch, tmp_path, mode, expected_calls
):
    case = pending_case(tmp_path)
    data = intent()
    calls = []
    if mode == "same-parent":
        data["child"] = copy.deepcopy(data["parent"])
    if mode == "invalid-child":
        data["child"] = {"pid": 11}
    if mode == "wrong-boot":
        data["boot"] = "another-boot"
    if mode == "wrong-parent":
        data["parent"] = {"pid": 20, "created_at": 1.0}
    if mode == "wrong-harness":
        data["harness"] = "another-harness"
    if mode == "wrong-sid":
        data["session_id"] = "another-session"
    if mode == "wrong-previous":
        data["previous"] = {"another": "descriptor"}
    monkeypatch.setattr(ordinary, "launch_record", lambda _target: data)
    monkeypatch.setattr(ordinary, "local_boot", lambda: "boot")

    def alive(_identity):
        calls.append("alive")
        return mode != "not-alive"

    def descends(*args):
        calls.append("ancestry")
        return mode != "not-descendant"

    monkeypatch.setattr(ordinary, "process_alive", alive)
    monkeypatch.setattr(ordinary, "process_descends", descends)
    if mode == "success":
        assert case.pending_launch() is True
        assert case.state["failure_observation"]["owned_pending_validated"] is True
    else:
        with pytest.raises(RuntimeError):
            case.pending_launch()
        assert case.state["failure_observation"]["owned_pending_validated"] is False
    assert calls == expected_calls


@pytest.mark.parametrize("kind", [OSError, ValueError, KeyError, RuntimeError, AssertionError])
def test_pending_original_exception_identity_and_cause_preserved(monkeypatch, tmp_path, kind):
    case = pending_case(tmp_path)
    error = kind("ordinary original")
    error.__cause__ = ValueError("cause")

    def read(_path):
        raise error

    monkeypatch.setattr(ordinary, "launch_record", read)
    with pytest.raises(kind) as caught:
        case.pending_launch()
    assert caught.value is error and error.__cause__.args == ("cause",)


def test_startup_missing_registration_uses_same_pending_result_without_new_reads(
    monkeypatch, tmp_path
):
    from git_harness.errors import ExitCode, GitHarnessError

    case = pending_case(tmp_path)
    calls = []
    error = GitHarnessError("invalid", "ordinary missing", ExitCode.INVALID)
    error.__cause__ = FileNotFoundError("ordinary missing")

    def read(_target):
        calls.append("registration")
        raise error

    monkeypatch.setattr(ordinary, "read_registration", read)
    case.pending_launch = lambda: calls.append("pending") or True
    assert ordinary.Scenario.startup_pending(case) is True
    assert calls == ["registration", "pending"]
    facts = case.state["failure_observation"]
    assert facts["owned_registration_error_group"] == 4
    assert (
        facts["owned_registration_missing_cause"] is True and facts["owned_startup_pending"] is True
    )


@pytest.mark.parametrize(
    "prompt,expected", [("❯\u00a0", 1), ("❯ ", 2), ("❯", 3), ("", 4), ("PRIVATE", None)]
)
def test_frame_classes_do_not_export_text_or_authorize_input(prompt, expected):
    lines = [""] * 40
    lines[37] = prompt
    lines[38] = "─" * 120
    facts = projection.frame_facts("\n".join(lines) + "\n")
    assert facts["composer_prompt_form"] == expected and facts["composer_lower_form"] == 1
    assert "PRIVATE" not in json.dumps(facts)


def test_warning_and_menu_flags_only_from_existing_text_and_unknown_empty_frame():
    text = "git-harness: Claude owned startup did not confirm init\nChoose the text style"
    facts = projection.frame_facts(text)
    assert facts["frame_owned_warning"] is True and facts["frame_theme_visible"] is True
    assert facts["composer_prompt_form"] is None
    assert all(value is None for value in projection.frame_facts("").values())


def test_optional_observer_failure_preserves_pending_guard_and_no_extra_queries(
    monkeypatch, tmp_path
):
    class BrokenObservation(dict):
        def setdefault(self, *args, **kwargs):
            raise RuntimeError("ordinary observer failure")

    case = pending_case(tmp_path)
    case.state = BrokenObservation()
    monkeypatch.setattr(ordinary, "launch_record", lambda _target: intent())
    monkeypatch.setattr(ordinary, "local_boot", lambda: "boot")
    monkeypatch.setattr(ordinary, "process_alive", lambda _identity: True)
    monkeypatch.setattr(ordinary, "process_descends", lambda *args: True)
    assert case.pending_launch() is True


def test_new_closed_projection_survives_existing_stdout_without_raw_values(monkeypatch, tmp_path):
    from tests.unit.test_claude_failure_stdout import emit, fact

    row = fact()
    values = projection.metadata_facts(tmp_path, None, None, tmp_path)
    values.update(projection.frame_facts("\n".join([""] * 40) + "\n"))
    values.update(
        owned_startup_pending=True,
        owned_pending_stage=4,
        owned_pending_validated=True,
        owned_pending_error_group=None,
        owned_registration_error_group=4,
        owned_registration_missing_cause=True,
        owned_owner_present=None,
        owned_owner_alive=None,
        owned_pending_missing_cause=False,
    )
    row["observation"].update(values)
    projected = json.loads(emit(monkeypatch, [row]))["native_failure_facts"][0]["observation"]
    assert all(projected[key] == value for key, value in values.items())
    assert "PRIVATE" not in json.dumps(projected) and str(tmp_path) not in json.dumps(projected)


def test_linux_projection_does_not_add_observations_or_metadata_reads(monkeypatch, tmp_path):
    monkeypatch.setattr(projection.sys, "platform", "linux")
    state = {}
    projection.observe(state, owned_pending_stage=1)
    assert state == {} and projection.frame_facts("ordinary") == {}
    case = SimpleNamespace(state=state)
    ordinary.Scenario.project_failed_metadata(case)
    assert state == {}


def test_last_already_captured_frame_is_projected_without_new_screen_or_native_read(
    monkeypatch, tmp_path
):
    case = SimpleNamespace(
        state={},
        home=tmp_path,
        target=Target(tmp_path / "target", tmp_path),
        phase="fresh",
        _failure_native=None,
        _failure_frame={"frame_owned_warning": True, "composer_prompt_form": 3},
    )
    monkeypatch.setattr(projection.os, "open", lambda *args: pytest.fail("unknown Native PID"))
    ordinary.Scenario.project_failed_metadata(case)
    facts = case.state["failure_observation"]
    assert facts["frame_owned_warning"] is True and facts["composer_prompt_form"] == 3
    assert facts["native_metadata_read"] is False


@pytest.mark.parametrize("observer_fails", [False, True])
def test_imported_actual_main_projects_before_cleanup_preserving_primary_error_and_zero_reads(
    monkeypatch, tmp_path, capsys, observer_fails
):
    import sys

    from tests.native.claude import import_controller as imported

    original = RuntimeError("synthetic imported primary")
    original.__cause__ = ValueError("synthetic original cause")
    events, instances = [], []

    class Scenario:
        def __init__(self):
            self.state = {}
            self.phase = "import"
            self.home = tmp_path
            self.target = Target(tmp_path / "target", tmp_path)
            self._failure_native = None
            self._failure_frame = {"composer_prompt_form": 2, "composer_lower_form": 2}
            instances.append(self)

        def run(self):
            events.append("run")
            raise original

        def project_failed_metadata(self):
            events.append("project")
            assert sys.exception() is original
            if observer_fails:
                raise OSError("synthetic optional projection failure")
            imported.base.Scenario.project_failed_metadata(self)

        def cleanup(self):
            events.append("cleanup")
            assert self.state["result"] == "failed"

    monkeypatch.setattr(imported, "ImportedScenario", Scenario)
    monkeypatch.setattr(projection.os, "open", lambda *a: pytest.fail("prepublication Native read"))
    assert imported.main() == 1
    report = json.loads(capsys.readouterr().out)
    assert events == ["run", "project", "cleanup"]
    assert report["result"] == "failed" and report["error_type"] == "RuntimeError"
    assert report["error"] == repr(original)
    assert original.__cause__.args == ("synthetic original cause",)
    if not observer_fails:
        facts = report["failure_observation"]
        assert facts["composer_prompt_form"] == 2 and facts["composer_lower_form"] == 2
        assert facts["native_metadata_pid_known"] is False
        assert facts["native_metadata_read"] is False and facts["native_metadata_present"] is None
    else:
        assert "failure_observation" not in report
    assert instances[0].state == report


def test_imported_actual_success_keeps_projection_unexecuted(monkeypatch, capsys):
    from tests.native.claude import import_controller as imported

    events = []

    class Scenario:
        def __init__(self):
            self.state = {}

        def run(self):
            events.append("run")
            self.state["result"] = "passed"

        def project_failed_metadata(self):
            pytest.fail("success must not project failed metadata")

        def cleanup(self):
            events.append("cleanup")

    monkeypatch.setattr(imported, "ImportedScenario", Scenario)
    assert imported.main() == 0
    assert events == ["run", "cleanup"]
    assert json.loads(capsys.readouterr().out) == {"result": "passed"}
