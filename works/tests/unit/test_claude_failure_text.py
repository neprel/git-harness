"""Existing result/menu/helper text survives only the shared privacy contract."""

import json
import os
import subprocess
import sys
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from tests.native.claude import controller, import_controller
from tests.native.claude import failure_projection as projection
from tests.support.native_isolation import record_failure
from tests.unit.test_claude_channel_failure_capture import PREFIX, VALUE, tag
from tests.unit.test_claude_channel_native_proof import managed_dialog
from tests.unit.test_claude_failure_stdout import emit, fact


def public(monkeypatch, tmp_path, observation):
    saved = record_failure(
        tmp_path / "case",
        "claude-ordinary",
        {"result": "failed", "controller": {"failure_observation": observation}},
    )
    row = fact()
    row["observation"].update(saved["observation"])
    value = json.loads(emit(monkeypatch, [row]))["native_failure_facts"][0]["observation"]
    assert "PRIVATE" not in json.dumps(saved) and str(tmp_path) not in json.dumps(value)
    return saved["observation"], value


@pytest.mark.parametrize(
    "branch,code", [("timeout", "worker_start_timeout"), ("child5", "worker_start_failed")]
)
def test_actual_parent_start_failure_branches_preserve_typed_five_and_closed_reason(
    tmp_path, monkeypatch, branch, code
):
    from git_harness import processes
    from git_harness.errors import GitHarnessError

    clock = [0.0]

    class Child:
        pid = 42
        status = 5 if branch == "child5" else None
        terminated = False

        def poll(self):
            return self.status

        def terminate(self):
            self.terminated, self.status = True, -15

        def wait(self, timeout=None):
            return self.status

    child = Child()

    def popen(*args, **kwargs):
        assert kwargs["stdout"] == kwargs["stderr"] == subprocess.DEVNULL
        return child

    with monkeypatch.context() as patch:
        patch.setattr(processes, "_fingerprint", lambda spec: "controlled")
        patch.setattr(processes.subprocess, "Popen", popen)
        patch.setattr(processes.time, "monotonic", lambda: clock[0])
        patch.setattr(processes.time, "sleep", lambda value: clock.__setitem__(0, clock[0] + value))
        with pytest.raises(GitHarnessError) as failure:
            processes.start_background(
                SimpleNamespace(target=SimpleNamespace(launch_directory=tmp_path)),
                ("-c", "pass"),
                0.01,
            )
    assert failure.value.code == code and failure.value.exit_code == 5
    assert child.terminated is (branch == "timeout")
    monkeypatch.setattr(projection.sys, "platform", "darwin")
    state = {}
    projection.observe_cli(
        state,
        [sys.executable, "-I", "-B", "-m", "git_harness", "timer"],
        0,
        5,
        target="PRIVATE_TARGET",
        result=subprocess.CompletedProcess([], 5, "", f"{code}: {failure.value}\n"),
    )
    for value in public(monkeypatch, tmp_path, state["failure_observation"]):
        assert value["cli_error_code"] == code and value["cli_reason"] == str(failure.value)
        assert value["cli_expected_exit"] == 0 and value["cli_actual_exit"] == 5


def test_real_ordinary_child_error_log_survives_parent_failure_and_private_log_removal(
    tmp_path, monkeypatch
):
    from git_harness import processes
    from git_harness.errors import GitHarnessError

    log = tmp_path / "timer-worker.log"
    log.touch(mode=0o600, exist_ok=False)
    script = (
        "import sys;sys.stderr.write('uncertain_owner: "
        "exact activation is not verified current\\n');"
        "print('PRIVATE_CHILD_BODY_PATH_PID');raise SystemExit(5)"
    )
    with monkeypatch.context() as patch:
        patch.setattr(processes, "_fingerprint", lambda spec: "controlled")
        with pytest.raises(GitHarnessError) as failure:
            processes.start_background(
                SimpleNamespace(target=SimpleNamespace(launch_directory=tmp_path)),
                ("-I", "-B", "-c", script),
                15,
                log_file=log,
            )
    assert failure.value.code == "worker_start_failed" and failure.value.exit_code == 5
    assert "PRIVATE_CHILD_BODY_PATH_PID" in log.read_text()
    assert log.stat().st_mode & 0o777 == 0o600
    child = projection.timer_failure_facts(log)
    assert child == {
        "timer_child_log_status": "error-found",
        "timer_child_error_code": "uncertain_owner",
        "timer_child_reason": "exact activation is not verified current",
    }
    log.unlink()
    monkeypatch.setattr(projection.sys, "platform", "darwin")
    state = {}
    projection.observe_cli(
        state,
        [sys.executable, "-I", "-B", "-m", "git_harness", "timer"],
        0,
        5,
        target="PRIVATE_TARGET",
        result=subprocess.CompletedProcess([], 5, "", f"{failure.value.code}: {failure.value}\n"),
    )
    state["failure_observation"].update(child)
    for value in public(monkeypatch, tmp_path, state["failure_observation"]):
        assert value["cli_error_code"] == "worker_start_failed"
        assert value["timer_child_error_code"] == "uncertain_owner"
        assert value["timer_child_reason"] == "exact activation is not verified current"


@pytest.mark.parametrize(
    "kind,status",
    [
        ("missing", "missing"),
        ("empty", "empty"),
        ("unknown", "unknown"),
        ("duplicate", "unknown"),
        ("bad-utf8", "unavailable"),
        ("symlink", "unavailable"),
        ("directory", "invalid"),
        ("fifo", "invalid"),
        ("oversize", "oversize"),
    ],
)
def test_timer_child_log_unknown_is_never_nonadmission_or_raw_text(
    tmp_path, monkeypatch, kind, status
):
    path = tmp_path / "timer-worker.log"
    error = b"worker_busy: equivalent worker is initializing\n"
    if kind == "empty":
        path.write_bytes(b"")
    elif kind == "unknown":
        path.write_text("timers: PRIVATE_ID name PID123 started\nPRIVATE_BODY\n")
    elif kind == "duplicate":
        path.write_bytes(error + error)
    elif kind == "bad-utf8":
        path.write_bytes(b"\xffPRIVATE")
    elif kind == "symlink":
        other = tmp_path / "private"
        other.write_bytes(error)
        path.symlink_to(other)
    elif kind == "directory":
        path.mkdir()
    elif kind == "fifo":
        os.mkfifo(path)
    elif kind == "oversize":
        path.write_bytes(b"x" * 65537)
    facts = projection.timer_failure_facts(path)
    assert facts == {
        "timer_child_log_status": status,
        "timer_child_error_code": None,
        "timer_child_reason": None,
    }
    for value in public(monkeypatch, tmp_path, facts):
        assert value["timer_child_log_status"] == status
        assert value.get("timer_child_error_code") is None
        assert value.get("timer_child_reason") is None


def test_timer_child_exact_bound_and_unknown_reason_preserve_only_fixed_code(tmp_path, monkeypatch):
    path = tmp_path / "timer-worker.log"
    error = b"worker_busy: equivalent worker is initializing\n"
    path.write_bytes(b"x" * (65536 - len(error) - 1) + b"\n" + error)
    assert (
        projection.timer_failure_facts(path)["timer_child_reason"]
        == "equivalent worker is initializing"
    )
    path.write_text("uncertain_owner: PRIVATE_PATH_TOKEN\n")
    facts = projection.timer_failure_facts(path)
    assert (
        facts["timer_child_error_code"] == "uncertain_owner" and facts["timer_child_reason"] is None
    )
    for value in public(monkeypatch, tmp_path, facts):
        assert value["timer_child_error_code"] == "uncertain_owner"
        assert value.get("timer_child_reason") is None


@pytest.mark.parametrize("kind", [controller.Scenario, import_controller.ImportedScenario])
@pytest.mark.parametrize(
    "status,transport,reason,actual",
    [
        ("uncertain", "none", "session availability is unknown", 5),
        ("uncertain", "tmux", "text pasted; submission unverified", 5),
        ("uncertain", "tmux", "text may be pasted; ownership verification failed", 5),
        ("deferred", "tmux", "safe foreground pane is unverified", 3),
        ("accepted", "tmux", "terminal input submitted; processing unverified", 0),
    ],
)
def test_actual_cli_mismatch_retains_exact_existing_reason_but_not_target_payload_or_other_output(
    monkeypatch, tmp_path, kind, status, transport, reason, actual
):
    monkeypatch.setattr(projection.sys, "platform", "darwin")
    case = kind.__new__(kind)
    case.state, case.started, case.deadline = {"cli": []}, 0, 380
    case.output, case.target = tmp_path, SimpleNamespace(path=tmp_path / "PRIVATE_TARGET")
    case.remaining = lambda value: value
    expected = 3 if actual == 0 else 0
    message = (
        f"{case.target.path}: {transport} accepted: {reason}\n"
        if status == "accepted"
        else f"{status}: {case.target.path} via {transport}: {reason}\n"
    )

    def run(argv, **kwargs):
        stdout = "PRIVATE unrelated\n" + (message if actual == 0 else "")
        stderr = "PRIVATE unrelated\n" + (message if actual else "")
        if "stdout" in kwargs:
            os.write(kwargs["stdout"].fileno(), stdout.encode())
            os.write(kwargs["stderr"].fileno(), stderr.encode())
        return subprocess.CompletedProcess(argv, actual, stdout, stderr)

    monkeypatch.setattr(controller.subprocess, "run", run)
    with pytest.raises(RuntimeError, match="actual common CLI result differs"):
        case.cli("message", "PRIVATE_PAYLOAD", expected=expected)
    observation = case.state["failure_observation"]
    for key, value in {
        "cli_status": status,
        "cli_transport": transport,
        "cli_reason": reason,
    }.items():
        assert observation[key] == value
    saved, projected = public(monkeypatch, tmp_path, observation)
    assert saved["cli_reason"] == projected["cli_reason"] == reason


@pytest.mark.parametrize(
    "text,expected",
    [
        (
            "uncertain_owner: activation operation exceeded its total time budget\n",
            {
                "cli_error_code": "uncertain_owner",
                "cli_reason": "activation operation exceeded its total time budget",
            },
        ),
        ("uncertain_owner: PRIVATE_PATH\n", {"cli_error_code": "uncertain_owner"}),
        ("PRIVATE_CODE: PRIVATE_PATH\n", {}),
    ],
)
def test_already_printed_fixed_error_code_and_reason_without_dynamic_error_text(text, expected):
    assert (
        projection._cli_text(SimpleNamespace(stdout="", stderr=text), "/PRIVATE_TARGET") == expected
    )


@pytest.mark.parametrize(
    "variant", ["unknown_reason", "foreign_target", "duplicate", "unknown_transport"]
)
def test_unverifiable_cli_text_does_not_export_a_guessed_result(variant):
    text = "uncertain: /selected via none: session availability is unknown\n"
    if variant == "unknown_reason":
        text = text.replace("session availability is unknown", "PRIVATE")
    if variant == "foreign_target":
        text = text.replace("/selected", "/PRIVATE_OTHER")
    if variant == "duplicate":
        text += text
    if variant == "unknown_transport":
        text = text.replace("via none", "via PRIVATE")
    assert projection._cli_text(SimpleNamespace(stdout="", stderr=text), "/selected") == {}


def test_same_failing_consent_region_keeps_actual_nbsp_prefix_without_accepting_it(
    monkeypatch, tmp_path
):
    monkeypatch.setattr(projection.sys, "platform", "darwin")
    frame = "PRIVATE chat\n" + managed_dialog().replace("❯ ", "❯\u00a0")
    frame += (
        "\nEnter to confirm · Esc to cancel"
        "\nPRIVATE /config/command --token PRIVATE\nPRIVATE chat\nserver"
    )
    state, actions = {}, []
    with pytest.raises(RuntimeError, match="unexpected MCP consent options"):
        controller.decline_managed_mcp(frame, state, lambda *args: actions.append(args))
    assert actions == [] and state["failure_observation"]["mcp_option_three_count"] == 0
    region = state["failure_observation"]["mcp_consent_region"]
    assert region == [
        projection._MCP_HEADER,
        "Use this MCP server",
        "Use this and all future MCP servers in this project",
        "❯\u00a0Continue without using this MCP server",
        "Enter to confirm · Esc to cancel",
    ]
    saved, value = public(monkeypatch, tmp_path, state["failure_observation"])
    assert saved["mcp_consent_region"] == value["mcp_consent_region"] == region


def test_region_is_bounded_and_foreign_or_unsafe_lines_are_not_copied():
    assert projection._consent_region(["New MCP server found in this project: PRIVATE"]) == []
    lines = [projection._MCP_HEADER, *(["Continue without using this MCP server"] * 40)]
    region = projection._consent_region(lines)
    assert region == []  # No footer: never retain a truncated region.
    assert projection._consent_line("Unrecognized generated option")
    assert projection._consent_line("123456: Use this MCP server")
    assert not projection._consent_line("\ud800")


@pytest.mark.parametrize(
    "raw,status,lines",
    [
        (b"", "empty", []),
        (b"PRIVATE unknown\n", "invalid", []),
        (
            b"git-harness: Claude channel parent/publication is unverified\n",
            "invalid",
            ["git-harness: Claude channel parent/publication is unverified"],
        ),
        (tag(), "tag-found", [tag().decode().rstrip("\n")]),
        (tag() + tag(), "duplicate", [tag().decode().rstrip("\n")] * 2),
        (
            tag() + tag({**VALUE, "type": 1}),
            "duplicate",
            [tag().decode().rstrip("\n"), tag({**VALUE, "type": 1}).decode().rstrip("\n")],
        ),
        (PREFIX + b'{"PRIVATE":"PRIVATE"}\n', "invalid", []),
    ],
)
def test_known_file_status_and_actual_safe_warning_tag_lines_survive_end_to_end(
    monkeypatch, tmp_path, raw, status, lines
):
    path = tmp_path / "mcp-helper.stderr"
    path.write_bytes(raw)
    observation = projection.channel_failure_facts(path)
    assert observation["channel_capture_status"] == status
    assert observation["channel_helper_lines"] == lines
    if status != "tag-found":
        assert all(
            value is None
            for key, value in observation.items()
            if key.startswith("channel_failure_")
        )
    saved, projected = public(monkeypatch, tmp_path, observation)
    assert saved["channel_capture_status"] == projected["channel_capture_status"] == status
    assert projected["channel_helper_lines"] == lines


def test_known_file_permission_error_is_unavailable_not_missing(monkeypatch, tmp_path):
    monkeypatch.setattr(projection.os, "open", Mock(side_effect=PermissionError("PRIVATE")))
    value = projection.channel_failure_facts(tmp_path / "known")
    assert value["channel_capture_status"] == "unavailable" and value["channel_helper_lines"] == []


@pytest.mark.parametrize(
    "observation",
    [
        {"cli_reason": "PRIVATE"},
        {"cli_status": "PRIVATE"},
        {"cli_transport": "PRIVATE"},
        {"cli_error_code": "PRIVATE"},
        {"channel_capture_status": "PRIVATE"},
        {"mcp_consent_region": [projection._MCP_HEADER, "PRIVATE chat"]},
        {"mcp_consent_region": ["PRIVATE server", "Use this MCP server"]},
        {"channel_helper_lines": ["PRIVATE STDERR"]},
        {"channel_helper_lines": [PREFIX.decode() + '{"pid":424242,"message":"PRIVATE"}']},
        {
            "channel_helper_lines": [
                "git-harness: Claude channel parent/publication is unverified PRIVATE"
            ]
        },
        {"channel_helper_lines": [tag().decode().rstrip("\n")] * 5},
    ],
)
def test_both_artifact_and_stdout_reject_untrusted_text_not_just_the_producer(
    monkeypatch, tmp_path, observation
):
    assert projection.closed_text_facts(observation) == {}
    saved, value = public(monkeypatch, tmp_path, observation)
    assert not any(key in saved or key in value for key in observation)


def test_optional_text_projection_failure_keeps_cli_outcome_and_numeric_facts(
    monkeypatch, tmp_path
):
    monkeypatch.setattr(projection.sys, "platform", "darwin")
    monkeypatch.setattr(projection, "_cli_text", Mock(side_effect=OSError("PRIVATE")))
    state = {}
    projection.observe_cli(
        state,
        [sys.executable, "-I", "-B", "-m", "git_harness", "message"],
        0,
        5,
        target=tmp_path,
        result=SimpleNamespace(stdout="", stderr=""),
    )
    assert state["failure_observation"]["cli_actual_exit"] == 5


@pytest.mark.parametrize("first", ["", "123", "PRIVATE_PID"])
def test_pane_query_survives_closed_artifact_and_stdout_without_private_text(
    monkeypatch, tmp_path, first
):
    fields = [first, "0", "", "2", "37", "120", "40", "456", ""]
    observation = {
        "pane_query": {
            "fields": fields,
            "query_stdout": "\t".join(fields) + "\n",
            "caller_file": "controller.py",
            "caller_line": 846,
            "argv": "PRIVATE_ARGV",
            "text": "PRIVATE_PROMPT",
        }
    }
    for value in public(monkeypatch, tmp_path, observation):
        pane = value["pane_query"]
        assert pane["fields"] == [None if item.startswith("PRIVATE") else item for item in fields]
        assert pane["query_stdout"] == (
            None if first.startswith("PRIVATE") else "\t".join(fields) + "\n"
        )
        assert pane["caller_file"] == "controller.py" and pane["caller_line"] == 846
        assert set(pane) == {"fields", "query_stdout", "caller_file", "caller_line"}


@pytest.mark.parametrize("value", [None, {}, {"fields": []}, {"fields": [""] * 10}])
def test_incomplete_pane_query_is_not_exported(monkeypatch, tmp_path, value):
    for row in public(monkeypatch, tmp_path, {"pane_query": value}):
        assert "pane_query" not in row or row["pane_query"] is None


def test_pane_query_rejects_unbounded_numbers_signal_and_private_caller(monkeypatch, tmp_path):
    observation = {
        "pane_query": {
            "fields": ["9" * 21, "0", "", "2", "37", "120", "40", "456", "PRIVATE_SIGNAL"],
            "query_stdout": "PRIVATE_BODY",
            "caller_file": "/PRIVATE/profile.py",
            "caller_line": True,
        }
    }
    for row in public(monkeypatch, tmp_path, observation):
        pane = row["pane_query"]
        assert pane["fields"][0] is pane["fields"][8] is None
        assert pane["query_stdout"] is pane["caller_file"] is pane["caller_line"] is None
