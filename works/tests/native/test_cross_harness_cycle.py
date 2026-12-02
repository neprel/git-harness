"""Opt-in one-cycle acceptance against five pinned clients and the installed wheel."""

import hashlib
import json
import platform
import shutil
import sys
import tempfile
from pathlib import Path

import pytest

from tests.native.antigravity.capsule import current_runtime
from tests.support.native_isolation import (
    enable_loopback,
    record_failure,
    run_audited_client,
    verify_isolation,
)

pytestmark = pytest.mark.native
VERSIONS = {
    "codex": "0.165.0",
    "claude": "2.1.295",
    "opencode": "2.0.23",
    "pi": "0.80.6",
    "antigravity": "1.5.20",
}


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
        stage=phases[-1].get("stage") if phases else "startup",
        failure_observation={
            "cycle_phases": len(phases),
            "wait_call_line": state.get("wait_call_line"),
            "provider_rejections": len(state.get("provider_rejections", [])),
            "forced_cleanup": state.get("forced_cleanup"),
            "provider_main": sum(state.get("main", [])),
            "provider_aux": sum(state.get("aux", [])),
        },
    )
    report["failure_facts"] = record_failure(out, "shared-cycle", report)


def exercise(
    request, tmp_path, *, observe_startup=False, observe_opencode=False, observe_codex=False
):
    assert sum((observe_startup, observe_opencode, observe_codex)) <= 1
    assert (
        sys.platform == "linux" and platform.machine() == "aarch64" and Path("/.dockerenv").exists()
    ), "private Linux ARM Docker required before any native lookup"
    manifest_path = request.config.getoption("--native-manifest")
    assert manifest_path, "explicit combined five-client manifest required"
    manifest = json.loads(manifest_path.read_text())
    assert manifest["schema_version"] == 1 and set(manifest["clients"]) == set(VERSIONS)
    source = Path(__file__).resolve().parents[2]
    for name, version in VERSIONS.items():
        record = manifest["clients"][name]
        assert (
            record["version"] == version and digest(Path(record["executable"])) == record["sha256"]
        )
        if name != "antigravity":
            assert digest(source / f"tests/native/locks/{name}.json") == record["lock_sha256"]
        else:
            pin = json.loads((source / "tests/native/antigravity/pin.json").read_text())
            assert all(record[key] == value for key, value in pin.items())
            assert digest(source / "tests/native/antigravity/pin.json") == record["pin_sha256"]
    assert (
        manifest["clients"]["codex"]["sha256"]
        == "b32ece31af06440da980b733fb8fefdd1f193439595fda84096f1caaceec543f"
    )
    assert (
        manifest["clients"]["claude"]["sha256"]
        == "cfb9dc1332fb6f92a683f835823e91b3179a803398ca7852cd2381a3cb1dea3b"
    )
    node = Path(manifest["node"]["directory"]) / "bin/node"
    assert manifest["node"]["version"] == "22.19.0"
    assert (
        digest(node)
        == manifest["node"]["sha256"]
        == "79e8b4bcffeb26e6062a162c80125ea725ad1500f72c97f134a453ec557be32f"
    )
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
        "versions": VERSIONS,
        "result": "incomplete",
    }
    with tempfile.TemporaryDirectory(prefix="gh-cycle-", dir="/tmp") as directory:
        root = Path(directory) / "native"
        evidence = Path(directory) / "controlled"
        bootstrap = (
            "import runpy,sys;sys.path.insert(0,sys.argv[1]);"
            "sys.argv=sys.argv[2:];runpy.run_path(sys.argv[0],run_name='__main__')"
        )
        try:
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
                    "HOME": directory,
                    "TMPDIR": directory,
                    "PATH": f"{Path(sys.executable).parent}:/usr/bin:/bin",
                },
                cwd=Path(directory),
                trace=out / "network.trace",
                strace="/usr/bin/strace",
                timeout=420,
            )
            report["controller_exit"] = result.returncode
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
                assert state["main"] == [0, 1, 1, 1, 1, 1]
                assert all(
                    row["foreground_exit"] == 0 and row["known_original_owner_gone"]
                    for row in state["phases"]
                )
                assert [row["canonical_events"] for row in state["phases"]] == [2, 4, 6, 8, 10, 12]
                assert not state["provider_rejections"] and not state.get("forced_cleanup")
                report["result"] = "passed"
        finally:
            if evidence.exists():
                shutil.copytree(evidence, out / "observations")
            report["runtime_unchanged"] = current_runtime() == before
            report["audit_bytes"] = (
                (out / "network.trace").stat().st_size if (out / "network.trace").exists() else 0
            )
            (out / "report.json").write_text(json.dumps(report, indent=2))
        assert report["runtime_unchanged"]


def test_one_core_cycle_loads_context_and_appends_at_each_switch(request, tmp_path):
    exercise(request, tmp_path)


def test_claude_startup_menu_observation(request, tmp_path):
    exercise(request, tmp_path, observe_startup=True)


def test_opencode_startup_observation(request, tmp_path):
    exercise(request, tmp_path, observe_opencode=True)


def test_codex_completion_observation(request, tmp_path):
    exercise(request, tmp_path, observe_codex=True)
