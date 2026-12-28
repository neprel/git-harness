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
    from contextlib import nullcontext, suppress

    tree = ast.parse(inspect.getsource(import_capsule.exercise))
    wrapper = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Try)
        and node.finalbody
        and "primary = sys.exception()" in ast.unparse(node.finalbody)
    )
    guard = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Assert) and ast.unparse(node.test) == "result.returncode == 0"
    )
    scope = {
        "output": output,
        "result": subprocess.CompletedProcess(["ordinary"], returncode),
        "report": report,
        "state": None,
        "sys": sys,
        "json": json,
        "suppress": suppress,
        "nullcontext": nullcontext,
        "provider": SimpleNamespace(requests=[], rejections=[], assert_clean=lambda: None),
        "classes": [],
        "request": SimpleNamespace(config=SimpleNamespace(getoption=lambda *args, **kwargs: None)),
        "controller_report": import_capsule.controller_report,
    }
    exec(
        compile(
            ast.Module(body=[*wrapper.finalbody, guard], type_ignores=[]),
            import_capsule.__file__,
            "exec",
        ),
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
def test_report_read_error_cannot_mask_nonzero_exit(returncode, tmp_path, monkeypatch):
    failure = OSError("private synthetic file error")

    def unreadable(*args):
        raise failure

    monkeypatch.setattr(import_capsule, "os", SimpleNamespace(**dict(vars(os), open=unreadable)))
    path = tmp_path / "owned-controller.json"

    if returncode:
        assert import_capsule.controller_report(path, returncode) is None
    else:
        with pytest.raises(OSError) as caught:
            import_capsule.controller_report(path, returncode)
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


@pytest.fixture
def imported_report_case(tmp_path, monkeypatch):
    home, output = tmp_path / "report-home", tmp_path / "output"
    (home / ".claude").mkdir(parents=True)
    output.mkdir()
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.delenv("CLAUDE_CONFIG_DIR", raising=False)
    monkeypatch.setattr(sys, "argv", ["import_controller.py", str(output)])
    return import_controller.ImportedScenario()


@pytest.mark.parametrize("write_error", [False, True])
def test_imported_atomic_state_keeps_last_valid_snapshot_at_bound_or_observer_error(
    imported_report_case, monkeypatch, write_error
):
    from git_harness.session import _bytes
    from tests.native.claude.failure_projection import IMPORTED_STATE_LIMIT

    case = imported_report_case
    path = case.output / "owned-controller.json"
    assert path.stat().st_mode & 0o777 == 0o600
    assert json.loads(path.read_bytes())["stage"] == "entry"
    case.state = {"stage": "native preparation", "text": ""}
    case.state["text"] = "x" * (IMPORTED_STATE_LIMIT - len(_bytes(case.state)))
    case.capture_report()
    before = path.read_bytes()
    assert len(before) == IMPORTED_STATE_LIMIT
    if write_error:

        def failed(*args):
            raise OSError("PRIVATE_OBSERVER")

        monkeypatch.setattr(import_controller, "atomic_json", failed)
        case.state["text"] = "PRIVATE_SMALL"
    else:
        case.state["text"] += "x"
    case.progress("native preparation")
    assert path.read_bytes() == before
    with pytest.raises(OSError if write_error else ValueError):
        case.capture_report()
    with pytest.raises(ValueError):
        case.progress("PRIVATE_UNKNOWN_STAGE")
    assert path.read_bytes() == before


@pytest.mark.parametrize("observer_type", [OSError, KeyboardInterrupt])
@pytest.mark.parametrize("cleanup_error", [False, True])
def test_imported_actual_primary_is_durable_before_observers_and_cleanup(
    imported_report_case, monkeypatch, capsys, observer_type, cleanup_error
):
    case = imported_report_case
    path = case.output / "owned-controller.json"
    original = ValueError("PRIVATE_ORIGINAL")

    def prepare(*args):
        raise original

    def observe(state, error):
        assert error is original
        retained = json.loads(path.read_bytes())
        assert retained["error"] == repr(original)
        assert retained["stage"] == "native preparation"
        raise observer_type("PRIVATE_OBSERVER")

    monkeypatch.setattr(import_controller.base, "prepare_native_project", prepare)
    monkeypatch.setattr(import_controller.base, "observe_timeout", observe)
    if cleanup_error:

        def cleanup(self):
            retained = json.loads(path.read_bytes())
            assert retained["cleanup_started"] is True and retained["error"] == repr(original)
            raise RuntimeError("PRIVATE_CLEANUP")

        monkeypatch.setattr(import_controller.ImportedScenario, "cleanup", cleanup)
    assert import_controller.main() == 1
    retained = json.loads(path.read_bytes())
    assert retained["error_type"] == "ValueError" and retained["error"] == repr(original)
    state = json.loads(capsys.readouterr().out)
    assert state["error"] == repr(original)
    assert any("Optional failure observation" in note for note in original.__notes__)
    facts = record_failure(case.output, "claude-imported", {"controller": retained})
    assert facts["error_type"] == "ValueError" and facts["stage"] == "native preparation"
    assert "PRIVATE" not in json.dumps(facts)


def test_imported_success_cannot_hide_required_cleanup_failure(imported_report_case, monkeypatch):
    failure = OSError("PRIVATE_REQUIRED_CLEANUP")
    monkeypatch.setattr(
        import_controller.ImportedScenario, "run", lambda self: self.state.update(result="passed")
    )

    def cleanup(self):
        raise failure

    monkeypatch.setattr(import_controller.ImportedScenario, "cleanup", cleanup)
    with pytest.raises(OSError) as caught:
        import_controller.main()
    assert caught.value is failure


@pytest.mark.parametrize("returncode", [0, 1])
@pytest.mark.parametrize("body", ["overbound", "array", "malformed"])
def test_imported_controller_reader_enforces_resource_and_shape(tmp_path, returncode, body):
    from tests.native.claude.failure_projection import IMPORTED_STATE_LIMIT

    path = tmp_path / "owned-controller.json"
    path.write_bytes(
        b"x" * (IMPORTED_STATE_LIMIT + 1)
        if body == "overbound"
        else b"[]"
        if body == "array"
        else b"{"
    )
    if returncode:
        assert import_capsule.controller_report(path, returncode) is None
    else:
        with pytest.raises(ValueError):
            import_capsule.controller_report(path, returncode)


@pytest.mark.parametrize("foreign", [None, "client", "suite", "case", "phase", "stage"])
def test_imported_closed_state_survives_outer_reader_with_exact_context(
    tmp_path, monkeypatch, foreign
):
    from scripts import run_native

    public = tmp_path / "report.json"
    observed = {
        "result": "incomplete",
        "case": "claude-imported",
        "phase": "call",
        "controller": {
            "stage": "native preparation",
            "cleanup_started": True,
            "error_type": "ValueError",
            "error_file": "import_controller.py",
            "error_line": 123,
            "PRIVATE_UNKNOWN": "PRIVATE_BODY",
        },
    }
    prior = {
        "client": "claude",
        "suite": "acceptance",
        "exit": 143,
        "error_type": "NativeInterrupted",
        "inner_progress": observed,
    }
    if foreign in {"client", "suite"}:
        prior[foreign] = "PRIVATE_FOREIGN"
    elif foreign in {"case", "phase"}:
        observed[foreign] = "PRIVATE_FOREIGN"
    elif foreign == "stage":
        observed["controller"]["stage"] = "PRIVATE_FOREIGN"

    class Processes:
        def __init__(self, workspace):
            pass

        def capture(self, *args, **kwargs):
            public.write_text(json.dumps(prior))
            raise run_native.NativeInterrupted(15)

    monkeypatch.chdir(run_native.ROOT)
    monkeypatch.setattr(run_native, "Processes", Processes)
    monkeypatch.setattr(run_native, "sys", SimpleNamespace(**dict(vars(sys), platform="darwin")))
    monkeypatch.setattr(run_native, "confinement_command", lambda *args, **kwargs: ["unexecuted"])
    assert (
        run_native.main(
            [
                "--client",
                "claude",
                "--suite",
                "acceptance",
                "--manifest",
                str(tmp_path / "unused"),
                "--report",
                str(public),
            ]
        )
        == 143
    )
    value = json.loads(public.read_bytes())
    assert value["exit"] == 143 and value["error_type"] == "NativeInterrupted"
    if foreign in {"client", "suite", "case", "phase"}:
        assert "inner_progress" not in value
    else:
        facts = value["inner_progress"]["controller"]
        assert facts["error_type"] == "ValueError"
        assert (facts.get("error_file") == "import_controller.py") == (foreign is None)
        assert (facts.get("stage") == "native preparation") == (foreign is None)
    assert "PRIVATE" not in public.read_text()


@pytest.mark.parametrize("foreign", [None, "client", "suite"])
def test_imported_teardown_preserves_only_matching_prior_controller(tmp_path, foreign):
    from scripts import run_native

    path = tmp_path / "report.json"
    prior = {
        "result": "incomplete",
        "case": "claude-imported",
        "phase": "call",
        "client": "claude",
        "suite": "acceptance",
        "controller": {
            "stage": "native preparation",
            "cleanup_started": True,
            "error_type": "ValueError",
            "PRIVATE": "PRIVATE_BODY",
        },
    }
    if foreign:
        prior[foreign] = "PRIVATE_FOREIGN"
    path.write_text(json.dumps(prior))
    run_native.write_incomplete_report(path, "claude-imported", "teardown")
    value = json.loads(path.read_bytes())
    if foreign:
        assert "controller" not in value
    else:
        assert value["controller"] == {
            "stage": "native preparation",
            "cleanup_started": True,
            "error_type": "ValueError",
        }
    assert "PRIVATE" not in path.read_text()


@pytest.mark.parametrize("boundary", ["strict exit", "required read"])
def test_actual_import_capsule_keeps_body_primary_when_provider_exit_also_fails(
    tmp_path, monkeypatch, boundary
):
    from contextlib import contextmanager

    from tests.support import native_isolation
    from tests.support.offline_provider import offline_provider

    original = (
        AssertionError("PRIVATE_STRICT_EXIT")
        if boundary == "strict exit"
        else ValueError("PRIVATE_REQUIRED_READ")
    )
    cause = LookupError("PRIVATE_ORIGINAL_CAUSE")
    original.__cause__ = cause
    cleanup = RuntimeError("PRIVATE_PROVIDER_EXIT")
    seen = []

    @contextmanager
    def provider(**kwargs):
        with offline_provider(**kwargs) as owned:
            try:
                yield owned
            except BaseException as error:
                seen.append(error)
                raise cleanup from error

    @contextmanager
    def startup(*args, **kwargs):
        yield

    class Exit(int):
        def __eq__(self, other):
            raise original

        def __ne__(self, other):
            return int(self) != other

    result = subprocess.CompletedProcess(
        ["controlled"], Exit(1) if boundary == "strict exit" else 0, b"", b""
    )

    def audited(*args, **kwargs):
        return result

    if boundary == "required read":

        def read(*args):
            raise original

        monkeypatch.setattr(import_capsule, "controller_report", read)
    monkeypatch.setattr(
        import_capsule, "sys", SimpleNamespace(**dict(vars(sys), platform="darwin"))
    )
    monkeypatch.setattr(import_capsule, "platform", SimpleNamespace(machine=lambda: "arm64"))
    monkeypatch.setattr(import_capsule, "verify_client", lambda *args: None)
    monkeypatch.setattr(import_capsule, "verify_node", lambda *args: None)
    monkeypatch.setattr(import_capsule, "startup", startup)
    monkeypatch.setattr(import_capsule, "offline_provider", provider, raising=False)
    # exercise imports the existing provider at its call boundary.
    monkeypatch.setattr(sys.modules[offline_provider.__module__], "offline_provider", provider)
    monkeypatch.setattr(native_isolation, "enable_loopback", lambda: None)
    monkeypatch.setattr(native_isolation, "verify_isolation", lambda: {})
    monkeypatch.setattr(native_isolation, "run_audited_client", audited)
    manifest = tmp_path / "manifest.json"
    manifest.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "clients": {
                    "claude": {
                        "executable": sys.executable,
                        "version": "controlled",
                        "sha256": "0" * 64,
                        "lock_sha256": "0" * 64,
                    }
                },
                "node": {
                    "version": "22.19.0",
                    "directory": str(tmp_path),
                    "sha256": "0" * 64,
                    "archive_sha256": "0" * 64,
                },
            }
        )
    )
    request = SimpleNamespace(
        config=SimpleNamespace(
            getoption=lambda key, default=None: {
                "--native-manifest": manifest,
                "--native-client": "claude",
            }.get(key, default)
        )
    )
    report = import_capsule.exercise(
        request, monkeypatch, tmp_path / "evidence", tmp_path / "native"
    )
    assert seen == [original]
    assert report["result"] == "failed" and report["error_type"] == type(original).__name__
    assert report["error"] == repr(original) and original.__cause__ is cause
    assert (tmp_path / "evidence/allow-response").exists()
    facts = json.loads((tmp_path / "native-failure.json").read_text())
    assert facts["error_type"] == type(original).__name__ and "PRIVATE" not in json.dumps(facts)


def test_imported_provider_cleanup_after_successful_body_is_still_failure():
    import copy
    import traceback
    from contextlib import contextmanager

    tree = ast.parse(inspect.getsource(import_capsule.exercise))
    outer = copy.deepcopy(next(node for node in tree.body[0].body if isinstance(node, ast.Try)))
    scope = next(
        node
        for node in outer.body
        if isinstance(node, ast.With) and "offline_provider(" in ast.unparse(node.items[0])
    )
    body = scope.body[0]
    assert isinstance(body, ast.Try) and body.handlers
    body.body = [ast.Pass()]
    scope.items = [
        ast.withitem(
            context_expr=ast.Call(
                func=ast.Name(id="provider", ctx=ast.Load()), args=[], keywords=[]
            )
        )
    ]
    passed = next(
        node
        for node in outer.body
        if isinstance(node, ast.Assign)
        and ast.unparse(node).startswith("report['result'] = 'passed'")
    )
    outer.body, outer.finalbody = [scope, passed], []
    failure = RuntimeError("PRIVATE_PROVIDER_CLEANUP")

    @contextmanager
    def provider():
        yield
        raise failure

    report = {}
    namespace = dict(primary=None, report=report, provider=provider, traceback=traceback, Path=Path)
    exec(
        compile(
            ast.fix_missing_locations(ast.Module(body=[outer], type_ignores=[])),
            import_capsule.__file__,
            "exec",
        ),
        namespace,
    )
    assert report["result"] == "failed" and report["error_type"] == "RuntimeError"
    assert report["error"] == repr(failure) and namespace["primary"] is failure


@pytest.mark.parametrize("known_primary", [False, True])
def test_actual_imported_snapshot_interrupt_guarantees_cleanup_and_preserves_primary(
    imported_report_case, monkeypatch, capsys, known_primary
):
    original = ValueError("PRIVATE_ORIGINAL")
    interruption = KeyboardInterrupt("PRIVATE_SNAPSHOT")
    called = []
    actual_write = import_controller.atomic_json
    actual_cleanup = import_controller.ImportedScenario.cleanup

    def write(path, data):
        if data.get("error_type") == "ValueError" or data.get("cleanup_started"):
            raise interruption
        return actual_write(path, data)

    def cleanup(self):
        called.append(True)
        return actual_cleanup(self)

    if known_primary:

        def prepare(*args):
            raise original

        monkeypatch.setattr(import_controller.base, "prepare_native_project", prepare)
        monkeypatch.setattr(import_controller.base, "observe_timeout", lambda *args: None)
        monkeypatch.setattr(
            import_controller.ImportedScenario, "project_failed_metadata", lambda self: None
        )
    else:
        monkeypatch.setattr(
            import_controller.ImportedScenario,
            "run",
            lambda self: self.state.update(result="passed"),
        )
    monkeypatch.setattr(import_controller, "atomic_json", write)
    monkeypatch.setattr(import_controller.ImportedScenario, "cleanup", cleanup)
    escaped = code = None
    try:
        code = import_controller.main()
    except BaseException as error:
        escaped = error
    assert called == [True]
    if known_primary:
        assert escaped is None and code == 1
        assert json.loads(capsys.readouterr().out)["error"] == repr(original)
        assert any("KeyboardInterrupt" in note for note in original.__notes__)
    else:
        assert escaped is interruption and code is None


@pytest.mark.parametrize("kind", ["missing", "symlink", "fifo"])
def test_imported_optional_reader_does_not_follow_or_block_unsafe_state(tmp_path, kind):
    import os

    path = tmp_path / "owned-controller.json"
    if kind == "symlink":
        target = tmp_path / "PRIVATE"
        target.write_text('{"stage":"entry"}')
        path.symlink_to(target)
    elif kind == "fifo":
        os.mkfifo(path)
    assert import_capsule.controller_report(path, None) is None
    with pytest.raises((OSError, ValueError)):
        import_capsule.controller_report(path, 0)
