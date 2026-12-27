"""Opt-in installed-client default-MCP switch inside actual owned private tmux."""

import json
import platform
import shutil
import sys
import tempfile
import traceback
from contextlib import suppress
from pathlib import Path

import pytest

from tests.native.antigravity.capsule import current_runtime
from tests.support.native_isolation import record_failure, run_audited_client, verify_isolation
from tests.support.provisioning import verify_client, verify_node

pytestmark = pytest.mark.native


def test_generated_mcp_and_native_tmux_survive_managed_switch(request, tmp_path):
    from scripts.run_native import write_incomplete_report

    progress = getattr(getattr(request.config, "option", None), "native_progress_report", None)

    def checkpoint(phase, controller=None):
        with suppress(Exception):
            write_incomplete_report(progress, "native-mcp-tmux", phase, controller=controller)

    checkpoint("entry")
    assert (
        sys.platform == "linux" and platform.machine() == "aarch64" and Path("/.dockerenv").exists()
    ) or (sys.platform == "darwin" and platform.machine() in {"arm64", "x86_64"})
    isolation = verify_isolation()  # Before any client lookup/execution.
    manifest_path = request.config.getoption("--native-manifest").resolve()
    manifest = json.loads(manifest_path.read_text())
    for name in ("claude", "codex"):
        verify_client(manifest["clients"][name])
    verify_node(manifest["node"], sys.platform, platform.machine())
    before = current_runtime()
    source = Path(__file__).resolve().parents[2]
    out = tmp_path / "mcp-switch-evidence"
    out.mkdir()
    report = {
        "result": "incomplete",
        "scope": "Claude→Codex default MCP/actual native tmux",
        "isolation": isolation,
    }
    try:
        with tempfile.TemporaryDirectory(prefix="gh-mcp-switch-", dir="/tmp") as temporary:
            private = Path(temporary).resolve()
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
                        str(source / "tests/native/mcp_switch.py"),
                        str(private / "native"),
                        str(evidence),
                        str(manifest_path),
                    ],
                    environment={
                        "HOME": str(private),
                        "TMPDIR": str(private),
                        "PATH": f"{Path(sys.executable).parent}:/usr/bin:/bin",
                    },
                    cwd=private,
                )
                checkpoint("controller-return")
                (out / "stdout").write_bytes(result.stdout)
                (out / "stderr").write_bytes(result.stderr)
                report["audited_exit"] = result.returncode
                state = json.loads((evidence / "controller.json").read_text())
                report["controller"] = state
                checkpoint("oracles")
                assert result.returncode == 0
                assert state["result"] == "passed" and not state.get("cleanup_failed")
                assert state["native_search"] in ([False, False], [True, False])
                assert state["mock_main"] == [2 + int(state["native_search"][0]), 2]
                assert state["tool_exposed"] == state["actual_results"] == [True, True]
                assert state["generated_startup_defaults"] and state["real_native_tmux"]
                assert state["fixture_exact_project_trust"] is True
                assert state["saved_timer_restored"] is state["saved_timer_removed"] is True
                assert all(
                    state[key] is True
                    for key in (
                        "stable_logical_id",
                        "native_association_changed",
                        "stale_worker_cleanup_refused",
                    )
                )
                assert [row["harness"] for row in state["phases"]] == ["claude", "codex"]
                assert all(
                    row["foreground_exit"] == 0
                    and all(
                        row[key] is True
                        for key in (
                            "actual_visible_owner",
                            "predecessor_not_reused",
                            "native_owner_gone",
                            "visible_owner_gone",
                            "worker_gone",
                            "canonical_prefix_preserved",
                            "actual_tool_preview",
                        )
                    )
                    for row in state["phases"]
                )
                assert [row["worker_cleanup"] for row in state["phases"]] == [
                    "external_fixture",
                    "parent_restored",
                ]
                assert state["phases"][1]["backend_is_distinct"]
                assert current_runtime() == before
                report["result"] = "passed"
                # Only bounded synthetic booleans/counts cross the public boundary.
                (tmp_path / "native-observation.json").write_text(
                    json.dumps(
                        {
                            "case": "native-mcp-tmux",
                            "result": "passed",
                            "actual_native_tmux": True,
                            "managed_switch": ["claude", "codex"],
                            "generated_startup_defaults": True,
                            "real_tool_results": [True, True],
                            "native_and_worker_exits": [0, 0],
                            "canonical_prefix_preserved": True,
                            "fixture_named_tool_approval": True,
                            "fixture_exact_project_trust": True,
                            "saved_timer_restored": True,
                            "saved_timer_removed": True,
                            "stable_logical_id": True,
                            "native_association_changed": True,
                            "stale_worker_cleanup_refused": True,
                            "consent_menu_coverage": False,
                        }
                    )
                )
            finally:
                primary = sys.exception()
                checkpoint("workspace-teardown")
                try:
                    if evidence.exists():
                        shutil.copytree(evidence, out / "observations")
                except BaseException:
                    if primary is None:
                        raise
    except BaseException as error:
        report["error"] = type(error).__name__
        report["traceback"] = traceback.format_exc()
        with suppress(Exception):
            retained = out / "observations/controller.json"
            if retained.exists() and retained.stat().st_size <= 2 * 1024**2:
                report["controller"] = json.loads(retained.read_text())
        with suppress(Exception):
            facts = record_failure(out, "native-mcp-tmux", report)
            checkpoint("workspace-teardown", facts)
        raise
