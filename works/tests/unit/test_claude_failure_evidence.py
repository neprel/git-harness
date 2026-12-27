"""Existing failure data only: no Native child, extra frame read or input."""

import ast
import inspect
import json
import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import psutil
import pytest

from tests.native.claude import channel_controller, import_capsule, import_controller
from tests.support.native_isolation import record_failure

OWNED_METADATA_WARNING = (
    "git-harness: Claude owned startup did not confirm init: "
    "Claude native metadata cannot be verified "
    "(metadata_site=_read_snapshot:212, metadata_fields=unknown, "
    "metadata_cause=FileNotFoundError, metadata_errno=2, "
    "metadata_entry=owner-publication) (init_stage=metadata)"
)


@pytest.mark.parametrize("imported", [False, True])
@pytest.mark.parametrize("published", [False, True])
@pytest.mark.parametrize("platform", ["linux", "darwin"])
@pytest.mark.parametrize("matching_executable", [False, True])
def test_owned_python_refusal_captures_association_before_cleanup_and_closed_export(
    tmp_path, monkeypatch, imported, published, platform, matching_executable
):
    from tests.native.claude import controller, failure_projection

    module = import_controller.base if imported else controller
    kind = import_controller.ImportedScenario if imported else controller.Scenario
    home = tmp_path / "PRIVATE_HOME"
    sessions = home / "sessions"
    sessions.mkdir(parents=True)
    runtime, output = tmp_path / "runtime", tmp_path / "output"
    runtime.mkdir()
    output.mkdir()
    (tmp_path / "diagnostics.log").write_text(OWNED_METADATA_WARNING + "\n")
    child = subprocess.Popen(
        [sys.executable, "-c", "import sys; print('ready', flush=True); sys.stdin.read()"],
        cwd=tmp_path,
        env={**os.environ, "HOME": str(home.parent), "CLAUDE_CONFIG_DIR": str(home)},
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
    )
    try:
        assert child.stdout.readline() == b"ready\n"
        process = psutil.Process(child.pid)
        birth = process.create_time()
        # Model the fixture's installed Native executable, not Python's launcher.
        # Those paths need not denote the same OS executable on every Python build.
        observed_executable = process.exe()
        assert observed_executable and Path(observed_executable).is_absolute()
        executable = Path(observed_executable).resolve(strict=True)
        assert executable.is_file()
        if not matching_executable:
            executable = tmp_path / "different-executable"
            executable.write_bytes(b"not the owned child's executable")
        publication = sessions / f"{child.pid}.json"
        if published:
            publication.write_text('{"PRIVATE": true}')
        monkeypatch.setattr(
            module,
            "captured_launch",
            lambda *args: module.ProcessIdentity(child.pid, birth),
        )
        monkeypatch.setattr(module.shutil, "which", lambda name: str(executable))
        case = kind.__new__(kind)
        case.target = SimpleNamespace(
            path=tmp_path / "target", runtime_directory=runtime, launch_directory=tmp_path
        )
        case.output, case.home, case.known = output, home, {child.pid: birth}
        case.pane, case.previous, case.import_sid = child.pid, None, "known-import-sid"
        case.state, case.started, case.phase = {}, module.time.monotonic(), "import"
        case.remaining = lambda maximum: maximum
        case.startup_pending = lambda observed=None: True
        case.screen = lambda: {"fields": ["0", "0", "", "0", "0", "120", "40", "0", ""], "text": ""}
        with pytest.raises(RuntimeError, match="permanently refused init"):
            case.wait_empty(startup=True)
        private = json.loads((output / "owned-metadata.jsonl").read_text())
        assert private["startup_association"]["child"] == {"pid": child.pid, "created_at": birth}
        actual = private["startup_association"]["native"]
        assert len(actual) == int(matching_executable), private["startup_association"]
        if matching_executable:
            assert actual[0]["pid"] == child.pid
            assert actual[0]["publication_present"] is published
            assert actual[0]["home"] == str(home) and actual[0]["cwd"] == str(tmp_path)
            assert actual[0]["profile_publication_present"] is published
        # Original cleanup can now remove live evidence; exports use the snapshot.
        child.terminate()
        child.wait()
        publication.unlink(missing_ok=True)
        monkeypatch.setattr(failure_projection, "sys", SimpleNamespace(platform=platform))
        case.state.update(error_type="RuntimeError", error_file="controller.py", error_line=914)
        facts = record_failure(
            output,
            "claude-imported" if imported else "claude-ordinary",
            {"result": "failed", "audited_exit": 1, "controller": case.state},
        )
        association = facts["observation"]["startup_association"]
        assert association == dict(
            complete=True,
            launch_present=True,
            native_count=int(matching_executable),
            child_match_count=int(matching_executable),
            parent_match_count=0,
            home_match_count=int(matching_executable),
            cwd_match_count=int(matching_executable),
            publication_present_count=int(published and matching_executable),
        )
        assert (
            failure_projection.closed_text_facts(facts["observation"])["startup_association"]
            == association
        )
        assert "PRIVATE" not in json.dumps(facts)
        assert str(child.pid) not in json.dumps(association)
    finally:
        if child.poll() is None:
            child.terminate()
            child.wait()
        child.stdin.close()
        child.stdout.close()


def test_startup_association_projection_rejects_private_and_invalid_values():
    from tests.native.claude.failure_projection import closed_text_facts

    assert (
        closed_text_facts(
            {
                "startup_association": {
                    "pid": 1234,
                    "path": "/PRIVATE",
                    "native_count": True,
                    "child_match_count": -1,
                    "home_match_count": 257,
                    "complete": "PRIVATE",
                    "launch_present": None,
                }
            }
        )
        == {}
    )


def test_association_capture_error_never_replaces_primary_refusal(tmp_path, monkeypatch):
    from tests.native.claude import controller

    runtime = tmp_path / "runtime"
    runtime.mkdir()
    (tmp_path / "diagnostics.log").write_text(OWNED_METADATA_WARNING + "\n")
    case = controller.Scenario.__new__(controller.Scenario)
    case.target = SimpleNamespace(path=tmp_path / "target", runtime_directory=runtime)
    case.state = {}
    case.remaining = lambda maximum: maximum
    case.startup_pending = lambda observed=None: True
    case.screen = lambda: {"fields": ["0", "0", "", "0", "0", "120", "40", "0", ""], "text": ""}

    def denied(*args, **kwargs):
        raise PermissionError("PRIVATE")

    monkeypatch.setattr(case, "capture_metadata", denied)
    with pytest.raises(RuntimeError, match="permanently refused init"):
        case.wait_empty(startup=True)
    assert case.state["owned_startup_failure"] == "claude"


@pytest.mark.parametrize("platform", ["linux", "darwin"])
def test_actual_owned_refusal_survives_existing_failure_export_without_private_log(
    tmp_path, monkeypatch, platform
):
    from tests.native.claude import controller, failure_projection

    monkeypatch.setattr(failure_projection, "sys", SimpleNamespace(platform=platform))
    runtime = tmp_path / "runtime"
    runtime.mkdir()
    path = tmp_path / "diagnostics.log"
    path.write_text("PRIVATE_NATIVE_TEXT\n" + OWNED_METADATA_WARNING + "\n")
    state = {"error_type": "RuntimeError", "error_file": "controller.py", "error_line": 904}
    assert controller.owned_startup_failed(
        SimpleNamespace(path=tmp_path / "target", runtime_directory=runtime),
        state,
    )
    # Publication uses the captured warning, not a later reread after cleanup.
    path.unlink()
    output = tmp_path / "evidence"
    output.mkdir()
    facts = record_failure(
        output, "claude-ordinary", {"result": "failed", "audited_exit": 1, "controller": state}
    )
    assert facts["error_type"] == "RuntimeError" and facts["error_line"] == 904
    assert facts["audited_exit"] == 1
    assert facts["observation"]["retained_owned_startup_warning"] == OWNED_METADATA_WARNING
    assert "PRIVATE" not in json.dumps(facts)
    assert failure_projection.closed_text_facts(facts["observation"]) == facts["observation"]


@pytest.mark.parametrize(
    "warning",
    [
        OWNED_METADATA_WARNING + " PRIVATE",
        OWNED_METADATA_WARNING.replace("_read_snapshot", "/PRIVATE/path"),
        OWNED_METADATA_WARNING.replace("metadata_fields=unknown", "metadata_fields=PRIVATE"),
        OWNED_METADATA_WARNING.replace(
            "metadata_cause=FileNotFoundError", "metadata_cause=PRIVATE"
        ),
        OWNED_METADATA_WARNING.replace("metadata_errno=2", "metadata_errno=4097"),
        OWNED_METADATA_WARNING.replace(":212,", ":1000001,"),
        OWNED_METADATA_WARNING.replace("owner-publication", "PRIVATE"),
        OWNED_METADATA_WARNING.replace("init_stage=metadata", "init_stage=PRIVATE"),
        OWNED_METADATA_WARNING.replace("metadata_fields=unknown", "metadata_fields=pid,pid"),
        OWNED_METADATA_WARNING.replace("metadata_fields=unknown", "metadata_fields=private_path"),
        "git-harness: Claude owned startup did not confirm init: PRIVATE",
        "PRIVATE" + OWNED_METADATA_WARNING,
        "\ud800",
        "x" * 1025,
    ],
)
def test_unrecognized_latest_owned_warning_stays_unknown_without_leaking_or_stale_details(
    tmp_path, warning
):
    from tests.native.claude import controller, failure_projection

    runtime = tmp_path / "runtime"
    runtime.mkdir()
    marker = "git-harness: Claude owned startup did not confirm init"
    latest = warning if marker in warning else marker + ": " + warning
    (tmp_path / "diagnostics.log").write_text(
        OWNED_METADATA_WARNING + "\n" + latest + "\n", errors="replace"
    )
    state = {"failure_observation": {"retained_owned_startup_warning": OWNED_METADATA_WARNING}}
    # The permanent marker remains a refusal even when its suffix is not known.
    assert controller.owned_startup_failed(
        SimpleNamespace(path=tmp_path / "target", runtime_directory=runtime),
        state,
    )
    assert "retained_owned_startup_warning" not in state["failure_observation"]
    assert failure_projection.closed_text_facts({"retained_owned_startup_warning": warning}) == {}


pytestmark = pytest.mark.unit


def child_result_block(output, returncode, report):
    """Execute the actual capsule's read/attach/nonzero assertion without setup or Native."""
    tree = ast.parse(inspect.getsource(import_capsule.exercise))
    candidates = []
    for node in ast.walk(tree):
        body = getattr(node, "body", [])
        if not isinstance(body, list):
            continue
        for index, statement in enumerate(body):
            if (
                isinstance(statement, ast.Assign)
                and isinstance(statement.value, ast.Call)
                and isinstance(statement.value.func, ast.Name)
                and statement.value.func.id == "controller_report"
            ):
                candidates.append(body[index : index + 3])
    assert len(candidates) == 1
    assert isinstance(candidates[0][-1], ast.Assert)
    scope = {
        "output": output,
        "result": subprocess.CompletedProcess(["ordinary"], returncode),
        "report": report,
        "controller_report": import_capsule.controller_report,
    }
    exec(
        compile(ast.Module(body=candidates[0], type_ignores=[]), import_capsule.__file__, "exec"),
        scope,
    )


@pytest.mark.parametrize("body", [None, "{", "[]", "null", "valid", "claims_pass"])
def test_nonzero_child_exit_remains_primary_with_optional_report(tmp_path, body):
    state = {
        "result": "failed",
        "error_type": "RuntimeError",
        "error_file": "controller.py",
        "error_line": 165,
        "private_frame": "PRIVATE_NATIVE_FRAME",
    }
    if body == "claims_pass":
        state["result"] = "passed"
    if body is not None:
        raw = json.dumps(state) if body in {"valid", "claims_pass"} else body
        (tmp_path / "owned-controller.json").write_text(raw)
    report = {"result": "failed", "audited_exit": 1}
    with pytest.raises(AssertionError):
        child_result_block(tmp_path, 1, report)
    assert ("controller" in report) is (body in {"valid", "claims_pass"})
    if body == "valid":
        output = tmp_path / "private"
        output.mkdir()
        facts = record_failure(output, "claude-imported", report)
        assert facts["case"] == "claude-imported" and facts["error_type"] == "RuntimeError"
        assert facts["error_file"] == "controller.py" and facts["error_line"] == 165
        assert "PRIVATE_NATIVE_FRAME" not in json.dumps(facts)


@pytest.mark.parametrize("body", [None, "{", "[]", "null"])
def test_zero_exit_still_requires_valid_controller_evidence(tmp_path, body):
    if body is not None:
        (tmp_path / "owned-controller.json").write_text(body)
    with pytest.raises((OSError, ValueError)):
        child_result_block(tmp_path, 0, {})


@pytest.mark.parametrize("returncode", [0, 1])
def test_report_read_error_cannot_mask_nonzero_exit(returncode):
    failure = OSError("private synthetic file error")

    class Unreadable:
        def read_text(self):
            raise failure

    if returncode:
        assert import_capsule.controller_report(Unreadable(), returncode) is None
    else:
        with pytest.raises(OSError) as caught:
            import_capsule.controller_report(Unreadable(), returncode)
        assert caught.value is failure


def test_import_main_captures_existing_exception_location_only(monkeypatch, capsys):
    instances = []

    class Scenario:
        def __init__(self):
            self.state = {}
            instances.append(self)

        def run(self):
            raise RuntimeError("PRIVATE_NATIVE_DETAIL")

        def cleanup(self):
            self.cleaned = True

    monkeypatch.setattr(import_controller, "ImportedScenario", Scenario)
    assert import_controller.main() == 1
    state = json.loads(capsys.readouterr().out)
    assert state["result"] == "failed" and state["error_type"] == "RuntimeError"
    assert state["error_file"] == Path(__file__).name and state["error_line"] > 0
    assert instances[0].cleaned


def test_onboarding_diagnostics_are_closed_predicates_not_consent_receipts(tmp_path):
    frame = "WARNING: Loading development channels\n? for shortcuts\nPRIVATE_NATIVE_DETAIL"
    facts = channel_controller.onboarding_observation(frame, {"dev", "mcp", "PRIVATE_VALUE"})
    assert facts["onboard_dev_warning_visible"] and facts["onboard_shortcuts_visible"]
    assert facts["controller_dev_step_done"] and facts["controller_mcp_step_done"]
    assert not facts["controller_trust_step_done"]
    assert len(facts) == 13 and all(type(value) is bool for value in facts.values())
    output = tmp_path / "private"
    output.mkdir()
    result = record_failure(
        output,
        "claude-channels",
        {
            "result": "failed",
            "controller": {"error_type": "TimeoutError", "failure_observation": facts},
        },
    )
    assert result["observation"] == facts
    assert "PRIVATE" not in json.dumps(result)
    assert all("receipt" not in key and "consent" not in key for key in facts)


def test_unknown_frame_has_no_inferred_menu_or_completed_controller_step():
    result = channel_controller.onboarding_observation("PRIVATE_UNKNOWN_FRAME", set())
    assert len(result) == 13 and not any(result.values())


@pytest.mark.parametrize("header", ["Trust this folder?", "Accessing workspace:"])
@pytest.mark.parametrize("platform", ["linux", "darwin"])
def test_both_native_trust_headers_are_closed_visibility_without_consent(
    monkeypatch, header, platform
):
    from tests.native.claude import failure_projection

    monkeypatch.setattr(failure_projection, "sys", SimpleNamespace(platform=platform))

    text = header + "\nPRIVATE_WORKSPACE\n❯ No, exit\nYes, I trust this folder"
    channels = channel_controller.onboarding_observation(text, set())
    assert channels["onboard_trust_visible"] and not channels["controller_trust_step_done"]
    projected = failure_projection.frame_facts(text)
    if platform == "darwin":
        assert projected["frame_trust_visible"] is True
    else:
        assert projected == {}
    assert "PRIVATE" not in json.dumps(channels) + json.dumps(projected)
