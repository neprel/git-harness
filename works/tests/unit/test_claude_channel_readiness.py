"""Registration is not a continuing probe-readiness grant."""

import json
import subprocess
from types import SimpleNamespace
from unittest.mock import MagicMock, Mock

import pytest

from git_harness.harnesses.base import Activity, ProbeRequest
from git_harness.harnesses.claude import inbox as channel
from tests.native.claude import channel_controller as module
from tests.native.claude import failure_projection as projection
from tests.unit.test_claude_full_failure_content import both


def fixture(tmp_path, monkeypatch):
    case = module.Scenario(tmp_path, "unused")
    case.view = SimpleNamespace(status=None, pump=Mock())
    native = SimpleNamespace(harness="claude", session_id=module.SID, owner="original")
    descriptor = {"agent_id": "original-agent"}
    monkeypatch.setattr(module, "read_registration", lambda target: descriptor.copy())
    case.selected = Mock(return_value=native)
    case.report["original_descriptor"] = descriptor.copy()

    def result(available=True, status="idle", code=0, **updates):
        data = dict(
            target=str(case.target.path),
            agent_id="original-agent",
            harness="claude",
            session_id=module.SID,
            available=available,
            status=status,
        )
        data.update(updates)
        return subprocess.CompletedProcess([], code, json.dumps(data), "")

    return case, native, result


def test_timer_uses_fresh_private_existing_log_option_and_keeps_original_schedule(
    tmp_path, monkeypatch
):
    case, _, _ = fixture(tmp_path, monkeypatch)
    monkeypatch.setattr(module, "read_workers", lambda *args: [])

    class StopBeforeCLI(Exception):
        pass

    case.core = Mock(side_effect=StopBeforeCLI)
    with pytest.raises(StopBeforeCLI):
        case.start_timer()
    path = tmp_path / "timer-worker.log"
    assert path.is_file() and path.read_bytes() == b"" and path.stat().st_mode & 0o777 == 0o600
    assert case.core.call_args.args == (
        "timer",
        "--every",
        "1h",
        "--check-interval",
        "1h",
        "--background",
        "--name",
        "TASK027-never-fires",
        "--log-file",
        str(path),
    )


@pytest.mark.parametrize("kind", ["file", "symlink", "directory"])
def test_timer_log_never_reuses_or_follows_existing_file(tmp_path, monkeypatch, kind):
    case, _, _ = fixture(tmp_path, monkeypatch)
    monkeypatch.setattr(module, "read_workers", lambda *args: [])
    path = tmp_path / "timer-worker.log"
    if kind == "file":
        path.write_text("PRIVATE_PRIOR_LOG")
    elif kind == "symlink":
        private = tmp_path / "private"
        private.write_text("PRIVATE_PRIOR_LOG")
        path.symlink_to(private)
    else:
        path.mkdir()
    case.core = Mock(side_effect=AssertionError("no timer retry"))
    with pytest.raises(FileExistsError):
        case.start_timer()
    case.core.assert_not_called()
    if kind != "directory":
        assert path.read_text() == "PRIVATE_PRIOR_LOG"


def test_actual_timer_core_mismatch_saves_child_facts_before_private_cleanup(tmp_path, monkeypatch):
    from tests.native.claude import controller

    monkeypatch.setattr(module.sys, "platform", "darwin")
    monkeypatch.setattr(controller, "_with_pty_pump", lambda view, invoke: invoke())
    path = tmp_path / "timer-worker.log"
    path.write_text("worker_busy: equivalent worker is initializing\nPRIVATE_WORKER_BODY\n")
    case, _, _ = fixture(tmp_path, monkeypatch)
    seen = []

    def run(argv, **kwargs):
        seen.append(argv)
        os_error = b"worker_start_failed: worker exited before initialization\n"
        module.os.write(kwargs["stderr"].fileno(), os_error)
        return subprocess.CompletedProcess(argv, 5)

    monkeypatch.setattr(module.subprocess, "run", run)
    with pytest.raises(AssertionError, match="actual Core result differs"):
        case.core("timer", "--background")
    path.unlink()
    saved = json.loads((tmp_path / "controller.json").read_text())
    facts = saved["failure_observation"]
    assert facts["cli_expected_exit"] == 0 and facts["cli_actual_exit"] == 5
    assert facts["cli_error_code"] == "worker_start_failed"
    assert facts["timer_child_log_status"] == "error-found"
    assert facts["timer_child_error_code"] == "worker_busy"
    assert facts["timer_child_reason"] == "equivalent worker is initializing"
    assert seen[0][-2:] == ["--timeout", "15s"]
    for public in both(monkeypatch, tmp_path, saved):
        assert public["timer_child_error_code"] == "worker_busy"
        assert public["cli_actual_exit"] == 5


@pytest.mark.parametrize("phase,site", [(1, 1), (2, 4), (3, 5), (4, 8), (5, 9), (6, 10)])
def test_existing_wait_observes_complete_final_helper_tag_without_another_probe_or_input(
    tmp_path, monkeypatch, phase, site
):
    from tests.unit.test_claude_channel_failure_capture import VALUE, tag

    monkeypatch.setattr(module.sys, "platform", "darwin")
    case, native, _ = fixture(tmp_path, monkeypatch)
    case.report["failure_observation"] = {"channel_http_settings_absent": 2}
    (tmp_path / "mcp-helper.stderr").write_bytes(tag({**VALUE, "phase": phase, "site": site}))
    case.core = Mock(side_effect=AssertionError("no additional command"))
    with pytest.raises(RuntimeError, match="MCP helper reported a final failure"):
        case.wait_ready(native)
    facts = case.report["failure_observation"]
    assert facts["channel_capture_status"] == "tag-found"
    assert facts["channel_failure_phase"] == phase and facts["channel_failure_site"] == site
    assert facts["channel_http_settings_absent"] == 2
    case.core.assert_not_called()
    case.view.pump.assert_not_called()
    assert case.report["actions"] == []


@pytest.mark.parametrize(
    "kind",
    [
        "missing",
        "empty",
        "partial",
        "duplicate",
        "malformed",
        "unknown",
        "wrong-site",
        "warning",
        "symlink",
        "directory",
        "fifo",
        "oversize",
    ],
)
def test_unknown_capture_does_not_replace_legitimate_unknown_busy_idle(tmp_path, monkeypatch, kind):
    import os

    from tests.unit.test_claude_channel_failure_capture import VALUE, tag

    monkeypatch.setattr(module.sys, "platform", "darwin")
    path = tmp_path / "mcp-helper.stderr"
    if kind == "empty":
        path.write_bytes(b"")
    elif kind == "partial":
        path.write_bytes(tag()[:-1])
    elif kind == "duplicate":
        path.write_bytes(tag() + tag())
    elif kind == "malformed":
        path.write_text("git-harness: Claude channel failure {bad}\n")
    elif kind == "unknown":
        path.write_bytes(tag({**VALUE, "phase": None, "type": None}))
    elif kind == "wrong-site":
        path.write_bytes(tag({**VALUE, "phase": 4, "site": 9}))
    elif kind == "warning":
        path.write_text("git-harness: Claude channel parent/publication is unverified\n")
    elif kind == "symlink":
        source = tmp_path / "other"
        source.write_bytes(tag())
        path.symlink_to(source)
    elif kind == "directory":
        path.mkdir()
    elif kind == "fifo":
        os.mkfifo(path)
    elif kind == "oversize":
        path.write_bytes(b"x" * (1024 * 1024 + 1))
    case, native, result = fixture(tmp_path, monkeypatch)
    case.core = Mock(side_effect=[result(None, "unknown", 5), result(True, "busy"), result()])
    case.wait_ready(native)
    assert case.core.call_count == case.view.pump.call_count == 3
    assert "channel_capture_status" not in case.report.get("failure_observation", {})


def test_existing_mock_marker_has_precedence_over_helper_read(tmp_path, monkeypatch):
    monkeypatch.setattr(module.sys, "platform", "darwin")
    read = Mock(side_effect=AssertionError("must not read after mock rejection"))
    monkeypatch.setattr(module, "channel_failure_facts", read)
    case, native, _ = fixture(tmp_path, monkeypatch)
    (tmp_path / "unexpected-request").touch()
    with pytest.raises(RuntimeError, match="fixed fixture rejected unexpected request"):
        case.wait_ready(native)
    read.assert_not_called()
    case.view.pump.assert_not_called()


@pytest.mark.parametrize("error", [OSError("unreadable"), RecursionError("malformed")])
def test_unavailable_capture_read_does_not_mask_readiness_or_change_operation_maximum(
    tmp_path, monkeypatch, error
):
    monkeypatch.setattr(module.sys, "platform", "darwin")
    read = Mock(side_effect=error)
    monkeypatch.setattr(module, "channel_failure_facts", read)
    case, native, result = fixture(tmp_path, monkeypatch)
    assert case.remaining(7) == 7
    case.core = Mock(return_value=result())
    case.wait_ready(native)
    assert read.call_count == 2 and case.core.call_count == case.view.pump.call_count == 1


def test_no_linux_capture_or_new_reader_outside_mac_fixture(tmp_path, monkeypatch):
    monkeypatch.setattr(module.sys, "platform", "linux")
    read = Mock(side_effect=AssertionError("no Mac capture on Linux"))
    monkeypatch.setattr(module, "channel_failure_facts", read)
    case, _, _ = fixture(tmp_path, monkeypatch)
    assert case.remaining(3) == 3
    read.assert_not_called()


def test_actual_onboarding_terminal_event_runs_original_failure_save_and_cleanup(
    tmp_path, monkeypatch
):
    import git_harness
    from tests.unit.test_claude_channel_failure_capture import tag

    root = tmp_path / "native"
    work, output, package = (
        root / "work",
        tmp_path / "output",
        tmp_path / "site-packages/git_harness",
    )
    for path in (work, output, package, root / "home", root / "profile"):
        path.mkdir(parents=True)
    monkeypatch.chdir(work)
    monkeypatch.setattr(module, "ROOT", root)
    monkeypatch.setattr(module, "TARGET", work / "selected/channel.json")
    monkeypatch.setattr(module.sys, "platform", "darwin")
    monkeypatch.setattr(module.platform, "machine", lambda: "x86_64")
    monkeypatch.setattr(git_harness, "__file__", str(package / "__init__.py"))
    monkeypatch.setattr(module, "verify_client", Mock())
    monkeypatch.setattr(module, "metadata_facts", lambda *args: {})
    monkeypatch.setenv("HOME", str(root / "home"))
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(root / "profile"))
    for name in ("TMUX", "TMUX_PANE", "_GIT_HARNESS_CLAUDE_REGISTRATION"):
        monkeypatch.delenv(name, raising=False)
    client = tmp_path / "unused-client"
    (output / "current-runtime.json").write_text("{}")
    (output / "current-client.json").write_text(json.dumps({"executable": str(client)}))
    (output / "mcp-helper.stderr").write_bytes(tag())
    view = SimpleNamespace(
        status=None,
        pid=42,
        birth=1,
        output=b"",
        pump=Mock(),
        screen=lambda: "",
        close=Mock(return_value=True),
    )
    monkeypatch.setattr(module, "View", Mock(return_value=view))
    case = module.Scenario(output, str(client))
    observer_close = Mock()
    case.timer_exit = SimpleNamespace(close=observer_close)
    with pytest.raises(RuntimeError, match="MCP helper reported a final failure"):
        case.run()
    recorded = json.loads((output / "controller.json").read_text())
    assert recorded["result"] == "failed"
    assert recorded["error_type"] == "RuntimeError"
    assert recorded["failure_observation"]["channel_capture_status"] == "tag-found"
    assert recorded["failure_observation"]["channel_failure_phase"] == 4
    assert (output / "release-main").exists() and recorded["forced_fixture_cleanup"] is True
    assert (output / "terminal.bin").read_bytes() == b""
    observer_close.assert_called_once()
    view.close.assert_called_once()
    view.pump.assert_not_called()
    assert recorded["actions"] == []


def test_actual_inbox_probe_can_be_initially_unknown_then_idle(monkeypatch):
    native = SimpleNamespace(
        endpoints={"socket": "controlled"}, owner=SimpleNamespace(process=SimpleNamespace(pid=42))
    )
    state = SimpleNamespace(status="idle")
    verified = (("controlled", 1), state, None)
    verify = Mock(side_effect=[ValueError("not yet published"), verified, verified])
    monkeypatch.setattr(channel.socket, "socket", MagicMock())
    monkeypatch.setattr(channel, "peer_identity", lambda client: (42, channel.os.geteuid()))
    monkeypatch.setattr(channel, "verify", verify)
    request = ProbeRequest(native, 15)
    assert channel.probe(request) is None
    ready = channel.probe(request)
    assert ready.available is True and ready.status is Activity.IDLE
    assert verify.call_count == 3


@pytest.mark.parametrize("expected_status", ["idle", "busy"])
def test_old_first_check_oracle_rejects_legitimate_unknown(tmp_path, monkeypatch, expected_status):
    case, native, result = fixture(tmp_path, monkeypatch)
    values = [result(None, "unknown", 5), result(True, expected_status)]

    def run(*args, **kwargs):
        value = values.pop(0)
        module.os.write(kwargs["stdout"].fileno(), value.stdout.encode())
        return value

    from tests.native.claude import controller

    monkeypatch.setattr(controller, "_with_pty_pump", lambda view, invoke: invoke())
    monkeypatch.setattr(module.subprocess, "run", run)
    # The previous core default expected=0 failed before the second read-only
    # observation. This is a controlled case, not the historical hosted cause.
    with pytest.raises(AssertionError, match="actual Core result"):
        case.core("check", "--json")
    case.wait_ready(native, expected_status=expected_status)
    assert not values


def test_registered_unknown_then_busy_then_idle(tmp_path, monkeypatch):
    case, native, result = fixture(tmp_path, monkeypatch)
    case.core = Mock(side_effect=[result(None, "unknown", 5), result(True, "busy"), result()])
    case.wait_ready(native)
    assert case.core.call_count == 3
    assert all(
        call.args == ("check", "--json") and call.kwargs == {"expected": None}
        for call in case.core.call_args_list
    )
    assert case.view.pump.call_count == 3


@pytest.mark.parametrize(
    "available,status,code",
    [
        (False, "offline", 0),
        (True, "idle", 5),
        (None, "unknown", 3),
        (True, "unsupported-state", 0),
        (1, "idle", 0),
        (True, "idle", 1),
    ],
)
@pytest.mark.parametrize("expected_status", ["idle", "busy"])
def test_invalid_check_combinations_fail_immediately(
    tmp_path, monkeypatch, available, status, code, expected_status
):
    case, native, result = fixture(tmp_path, monkeypatch)
    case.core = Mock(
        side_effect=[result(available, status, code), AssertionError("unexpected second check")]
    )
    with pytest.raises((AssertionError, ValueError)):
        case.wait_ready(native, expected_status=expected_status)
    assert case.core.call_count == 1


@pytest.mark.parametrize("field", ["target", "agent_id", "harness", "session_id"])
@pytest.mark.parametrize("expected_status", ["idle", "busy"])
def test_changed_public_identity_fails(tmp_path, monkeypatch, field, expected_status):
    case, native, result = fixture(tmp_path, monkeypatch)
    case.core = Mock(return_value=result(**{field: "changed"}))
    with pytest.raises(AssertionError):
        case.wait_ready(native, expected_status=expected_status)
    assert case.core.call_count == 1


@pytest.mark.parametrize("output", ["not json", "[]", "null", "{}"])
@pytest.mark.parametrize("expected_status", ["idle", "busy"])
def test_malformed_check_fails(tmp_path, monkeypatch, output, expected_status):
    case, native, _ = fixture(tmp_path, monkeypatch)
    case.core = Mock(return_value=subprocess.CompletedProcess([], 5, output, ""))
    with pytest.raises((AssertionError, ValueError, KeyError)):
        case.wait_ready(native, expected_status=expected_status)
    assert case.core.call_count == 1


@pytest.mark.parametrize("when", ["before", "during"])
@pytest.mark.parametrize("expected_status", ["idle", "busy"])
def test_replacement_owner_never_adopted(tmp_path, monkeypatch, when, expected_status):
    case, native, result = fixture(tmp_path, monkeypatch)
    changed = SimpleNamespace(harness="claude", session_id=module.SID, owner="replacement")
    case.selected.side_effect = [changed] if when == "before" else [native, changed]
    case.core = Mock(return_value=result())
    with pytest.raises(AssertionError):
        case.wait_ready(native, expected_status=expected_status)
    assert case.core.call_count == (0 if when == "before" else 1)


@pytest.mark.parametrize("expected_status", ["idle", "busy"])
def test_native_exit_during_check_cannot_pass_ready(tmp_path, monkeypatch, expected_status):
    case, native, result = fixture(tmp_path, monkeypatch)

    def check(*args, **kwargs):
        case.view.status = 0
        return result()

    case.core = Mock(side_effect=check)
    with pytest.raises(RuntimeError, match="TUI ended"):
        case.wait_ready(native, expected_status=expected_status)


@pytest.mark.parametrize("expected_status", ["idle", "busy"])
def test_stderr_error_with_idle_json_is_not_retried(tmp_path, monkeypatch, expected_status):
    case, native, result = fixture(tmp_path, monkeypatch)
    value = result()
    value.stderr = "uncertain_snapshot: controlled error"
    case.core = Mock(return_value=value)
    with pytest.raises(AssertionError):
        case.wait_ready(native, expected_status=expected_status)
    assert case.core.call_count == 1


@pytest.mark.parametrize("expected_status", ["idle", "busy"])
def test_changed_descriptor_is_not_retried(tmp_path, monkeypatch, expected_status):
    case, native, result = fixture(tmp_path, monkeypatch)
    monkeypatch.setattr(module, "read_registration", lambda target: {"agent_id": "replacement"})
    case.core = Mock(return_value=result())
    with pytest.raises(AssertionError):
        case.wait_ready(native, expected_status=expected_status)
    case.core.assert_not_called()


def test_core_last_actual_check_and_error_survive_both_closed_reports(tmp_path, monkeypatch):
    case, _, result = fixture(tmp_path, monkeypatch)
    monkeypatch.setattr(projection.sys, "platform", "darwin")
    calls = [
        result(None, "unknown", 5),
        result(),
        subprocess.CompletedProcess([], 5, "", "uncertain_snapshot: PRIVATE"),
    ]

    def run(*args, **kwargs):
        value = calls.pop(0)
        kwargs["stdout"].write(value.stdout.encode())
        kwargs["stderr"].write(value.stderr.encode())
        kwargs["stdout"].flush()
        kwargs["stderr"].flush()
        return value

    monkeypatch.setattr(module.subprocess, "run", run)
    from tests.native.claude import controller

    monkeypatch.setattr(controller, "_with_pty_pump", lambda view, invoke: invoke())
    for expected_status, expected_available in [("unknown", "unknown"), ("idle", "true")]:
        case.core("check", "--json", expected=None)
        assert len(case.report["cli"]) == 1
        for observed in both(
            monkeypatch, tmp_path, json.loads((tmp_path / "controller.json").read_text())
        ):
            assert observed["cli_actual_exit"] == (5 if expected_status == "unknown" else 0)
            assert observed["cli_check_status"] == expected_status
            assert observed["cli_check_available"] == expected_available
    with pytest.raises(AssertionError):
        case.core("check", "--json")
    for observed in both(monkeypatch, tmp_path, case.report):
        assert observed["cli_actual_exit"] == 5
        assert observed["cli_error_code"] == "uncertain_snapshot"
        assert (
            observed.get("cli_check_status") is None and observed.get("cli_check_available") is None
        )
    assert len(case.report["cli"]) == 1


@pytest.mark.parametrize("available,status", [("PRIVATE", "PRIVATE"), (1, []), ({}, {})])
def test_bad_check_enums_never_project(tmp_path, monkeypatch, available, status):
    monkeypatch.setattr(projection.sys, "platform", "darwin")
    state = {}
    projection.observe_cli(
        state,
        [module.sys.executable, "-I", "-B", "-m", "git_harness", "check"],
        None,
        5,
        target="PRIVATE",
        result=subprocess.CompletedProcess(
            [], 5, json.dumps({"available": available, "status": status}), "PRIVATE"
        ),
    )
    for observed in both(monkeypatch, tmp_path, state):
        assert (
            observed.get("cli_check_status") is None and observed.get("cli_check_available") is None
        )


@pytest.mark.parametrize("expected_status,other", [("busy", "idle"), ("idle", "busy")])
def test_existing_wait_requires_exact_available_target_before_next_action(
    tmp_path, monkeypatch, expected_status, other
):
    case, native, result = fixture(tmp_path, monkeypatch)
    case.core = Mock(
        side_effect=[
            result(None, "unknown", 5),
            result(False, "offline", 3),
            result(True, "unknown", 0),
            result(True, other),
            result(True, "waiting"),
            result(True, expected_status),
        ]
    )
    actions = []
    case.wait_ready(native, expected_status=expected_status)
    actions.append("next original action")
    assert actions == ["next original action"] and case.core.call_count == 6
    assert all(
        call.args == ("check", "--json") and call.kwargs == {"expected": None}
        for call in case.core.call_args_list
    )
    assert case.view.pump.call_count == 6
    assert case.selected.call_count == 12
