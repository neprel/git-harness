"""Opt-in one-cycle acceptance against five latest clients and the installed wheel."""

import hashlib
import json
import platform
import shutil
import sys
import tempfile
from contextlib import suppress
from pathlib import Path

import pytest

from tests.native.antigravity.capsule import current_runtime
from tests.support.native_isolation import (
    enable_loopback,
    record_failure,
    run_audited_client,
    verify_isolation,
)
from tests.support.provisioning import verify_client, verify_node

pytestmark = pytest.mark.native
CLIENT_NAMES = ("codex", "claude", "opencode", "pi", "antigravity")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def record_cycle_failure(out, report, state):
    """Project only bounded primary failure facts, never the private child report."""
    phases = state.get("phases", [])
    report["controller"] = {
        key: state.get(key) for key in ("error_type", "error_file", "error_line")
    }
    report["controller"].update(
        stage=state.get("stage") or (phases[-1].get("stage") if phases else "startup"),
        failure_observation={
            "cycle_phases": len(phases),
            "wait_call_line": state.get("wait_call_line"),
            "provider_rejections": len(state.get("provider_rejections", [])),
            "forced_cleanup": state.get("forced_cleanup"),
            "provider_main": sum(state.get("main", [])),
            "provider_aux": sum(state.get("aux", [])),
        },
    )
    report["controller"].update(
        {
            key: state.get(key)
            for key in (
                "last_frame",
                "claude_empty_input",
                "last_current_error",
                "last_current_code",
                "last_probe",
                "closing_foreground",
                "premature_foreground_exit",
            )
        }
    )
    report["failure_facts"] = record_failure(out, "shared-cycle", report)


def exercise(
    request, tmp_path, *, observe_startup=False, observe_opencode=False, observe_codex=False
):
    from scripts.run_native import write_incomplete_report

    progress = getattr(getattr(request.config, "option", None), "native_progress_report", None)

    def checkpoint(phase):
        write_incomplete_report(progress, "shared-cycle", phase)

    checkpoint("entry")
    assert sum((observe_startup, observe_opencode, observe_codex)) <= 1
    mac = sys.platform == "darwin" and platform.machine() in {"arm64", "x86_64"}
    assert (
        sys.platform == "linux" and platform.machine() == "aarch64" and Path("/.dockerenv").exists()
    ) or mac, "private Linux ARM Docker or macOS required before any native lookup"
    manifest_path = request.config.getoption("--native-manifest")
    assert manifest_path, "explicit combined five-client manifest required"
    if mac:
        manifest_path, tmp_path = manifest_path.resolve(), tmp_path.resolve()
    manifest = json.loads(manifest_path.read_text())
    assert manifest["schema_version"] == 1 and set(manifest["clients"]) == set(CLIENT_NAMES)
    source = Path(__file__).resolve().parents[2]
    for record in manifest["clients"].values():
        verify_client(record)
    assert manifest["node"]["version"] == "22.19.0"
    verify_node(manifest["node"], sys.platform, platform.machine())
    before = current_runtime()
    enable_loopback()
    isolation = verify_isolation()
    out = tmp_path / "cycle-evidence"
    out.mkdir()
    report = {
        "scope": "Final Codex completion observation only"
        if observe_codex
        else "OpenCode startup observation only"
        if observe_opencode
        else "Claude startup observation only"
        if observe_startup
        else "one five-switch Core cycle",
        "current_runtime": before,
        "isolation": isolation,
        "versions": {name: record["version"] for name, record in manifest["clients"].items()},
        "result": "incomplete",
    }
    if mac:
        report["network_observation"] = (
            "inherited Darwin sandbox; actual child external denials verified; no syscall trace"
        )
    with tempfile.TemporaryDirectory(prefix="gh-cycle-", dir="/tmp") as directory:
        private = Path(directory).resolve() if mac else Path(directory)
        root = private / "native"
        evidence = private / "controlled"
        bootstrap = (
            "import runpy,sys;sys.path.insert(0,sys.argv[1]);"
            "sys.argv=sys.argv[2:];runpy.run_path(sys.argv[0],run_name='__main__')"
        )
        try:
            checkpoint("controller-wait")
            result = run_audited_client(
                [
                    sys.executable,
                    "-I",
                    "-B",
                    "-c",
                    bootstrap,
                    str(source),
                    str(source / "tests/native/cycle_controller.py"),
                    str(root),
                    str(evidence),
                    str(manifest_path),
                    *(["--progress-report", str(progress)] if progress else []),
                    *(
                        ["--observe-codex-completion"]
                        if observe_codex
                        else ["--observe-opencode-startup"]
                        if observe_opencode
                        else ["--observe-claude-startup"]
                        if observe_startup
                        else []
                    ),
                ],
                environment={
                    "HOME": str(private),
                    "TMPDIR": str(private),
                    "PATH": f"{Path(sys.executable).parent}:/usr/bin:/bin",
                },
                cwd=private,
            )
            checkpoint("controller-return")
            report["controller_exit"] = result.returncode
            checkpoint("oracles")
            state = json.loads((evidence / "controller.json").read_text())
            if result.returncode != 0:
                record_cycle_failure(out, report, state)
            assert result.returncode == 0
            if observe_codex:
                assert state["result"] == "observed" and not state["phases"]
                assert not any(state["main"][:5]) and state["main"][5] <= 1
                assert not any(state["aux"][:5]) and state["aux"][5] <= 1
                assert state["model_discovery"] == 0
                assert state.get("protocol_refusals") or (
                    state.get("completion_checkpointed")
                    and state.get("normal_close")
                    and state.get("known_original_owner_gone")
                    and not state["provider_rejections"]
                )
                report["result"] = "observed"
            elif observe_opencode:
                assert state["result"] == "observed" and not state["phases"]
                assert state["main"] == state["aux"] == [0] * 6
                assert state["model_discovery"] == 0 and not state["provider_rejections"]
                assert state["observation_service_stop"] == 0
                report["result"] = "observed"
            elif observe_startup:
                assert state["result"] == "observed" and not state["phases"]
                assert state["main"] == state["aux"] == [0] * 6
                assert state["model_discovery"] == 0 and not state["provider_rejections"]
                assert state["mcp_before"] and state["mcp_after"]
                report["result"] = "observed"
            else:
                assert state["result"] == "passed" and len(state["phases"]) == 6
                assert state["main"] == [1] * 6
                handoff = state["git_handoff"]
                assert handoff["source_commit"] == handoff["receiving_commit"]
                assert all(
                    handoff[key] is True
                    for key in (
                        "independent_roots",
                        "source_archived_paths_absent",
                        "shared_bytes_preserved",
                        "receiving_runtime_absent",
                        "origin_free_index",
                        "receiving_new_sid",
                        "receiving_prior_context_verified",
                        "receiving_native_prefix_preserved",
                        "receiving_new_turn_reexported",
                        "receiving_provenance_verified",
                        "canonical_prior_events_preserved",
                    )
                )
                report["git_handoff"] = handoff
                assert state["initial_history_disabled"]
                assert state["default_profile_selectors_unset"]
                assert all(row["lifecycle_history_before_explicit_sync"] for row in state["phases"])
                assert all(row["prior_events_preserved"] is True for row in state["phases"])
                assert all(
                    row["foreground_exit"] == 0 and row["known_original_owner_gone"]
                    for row in state["phases"]
                )
                assert [row["canonical_events"] for row in state["phases"]] == [2, 4, 6, 8, 10, 12]
                assert not state["provider_rejections"] and not state.get("forced_cleanup")
                report["result"] = "passed"
        finally:
            primary = sys.exception()
            try:
                checkpoint("workspace-teardown")
                if evidence.exists():
                    shutil.copytree(evidence, out / "observations")
                    if report["result"] not in {"passed", "observed"}:
                        retained = out / "observations/controller.json"
                        if retained.is_file():
                            if retained.stat().st_size > 2 * 1024**2:
                                raise ValueError("bounded private cycle report exceeded")
                            retained_state = json.loads(retained.read_bytes())
                            record_cycle_failure(out, report, retained_state)
                            checkpoint(retained_state.get("stage"))
                report["runtime_unchanged"] = current_runtime() == before
                (out / "report.json").write_text(json.dumps(report, indent=2))
            except BaseException as error:
                report.update(result="failed", cleanup_error=type(error).__name__)
                with suppress(Exception):
                    (out / "report.json").write_text(json.dumps(report, indent=2))
                if primary is None:
                    raise
        assert report["runtime_unchanged"]


def test_one_core_cycle_loads_context_and_appends_at_each_switch(request, tmp_path):
    exercise(request, tmp_path)


def test_claude_startup_menu_observation(request, tmp_path):
    exercise(request, tmp_path, observe_startup=True)


def test_opencode_startup_observation(request, tmp_path):
    exercise(request, tmp_path, observe_opencode=True)


def test_codex_completion_observation(request, tmp_path):
    exercise(request, tmp_path, observe_codex=True)
