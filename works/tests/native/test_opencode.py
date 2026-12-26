"""Opt-in latest OpenCode adapter checks promoted from TASK-013 native oracles.

Controllers preserve the reviewed assertions; paths now belong to each test.
Only the existing fixed loopback provider is used. No frozen prior source or pass
report is executed. The current Python environment supplies Git Harness.
"""

import json
import os
import sys
import tempfile
import threading
import time
from contextlib import suppress
from pathlib import Path

import pytest

import git_harness
from scripts.run_native import write_incomplete_report
from tests.support.native_isolation import record_failure, run_audited_client, verify_isolation
from tests.support.offline_provider import Handler, Step, offline_provider
from tests.support.provisioning import NODE_VERSION, sha256, verify_client
from tests.support.workspace import Workspace

pytestmark = pytest.mark.native
ROOT = Path(__file__).resolve().parents[2]
SUPPORT = Path(__file__).with_name("opencode")


def _exercise(request, monkeypatch, scenario):
    progress = request.config.getoption("--native-progress-report", default=None)

    def checkpoint(phase):
        write_incomplete_report(progress, "opencode-" + scenario, phase)

    checkpoint("entry")
    # Assert confinement before looking up or invoking any native executable.
    verify_isolation()
    manifest_path = request.config.getoption("--native-manifest")
    assert request.config.getoption("--native-client") == "opencode"
    assert manifest_path, "an explicitly provisioned manifest is required"
    manifest = json.loads(manifest_path.read_text())
    assert manifest["schema_version"] == 1
    pin = manifest["clients"]["opencode"]
    client = Path(pin["executable"])
    verify_client(pin)
    node = Path(manifest["node"]["directory"])
    assert manifest["node"]["version"] == NODE_VERSION
    assert sha256(node / "bin/node") == manifest["node"]["sha256"]
    # Short private roots also keep native Unix socket paths within OS limits.
    with tempfile.TemporaryDirectory(prefix="gh-oc-", dir="/tmp") as directory:
        workspace = Workspace(Path(directory).resolve() / "native")
        out = request.getfixturevalue("tmp_path") / "opencode-evidence"
        out.mkdir()
        environment = {
            **workspace.environment,
            "PATH": f"{node / 'bin'}:/usr/local/bin:/usr/bin:/bin",
            "TERM": "xterm-256color",
            "COLORTERM": "truecolor",
            "OPENCODE_DISABLE_MODELS_FETCH": "1",
            "OPENCODE_DISABLE_AUTOUPDATE": "1",
            "TASK013_EVIDENCE": str(out),
            "TASK013_WORKSPACE": str(workspace.root),
            "TASK013_TEST_ROOT": str(ROOT),
            "TASK013_PACKAGE": str(Path(git_harness.__file__).resolve()),
            "TASK013_RELEASE": str(workspace.root / "release"),
            "TASK013_ROUTE_HOME": str(workspace.root / "route-home"),
            "TASK013_FAMILY_ROUTE": str(workspace.root / "family-route"),
        }
        original_chat = Handler._chat
        lock = threading.Lock()
        seen, turns = [], []

        def counted_chat(self, value, step, sequence):
            encoded = json.dumps(value)
            relevant = "COLD_SCOPE_NEW_TURN" in encoded
            with lock:
                seen.append(relevant and "COLD_SCOPE_OLD_CONTEXT" in encoded)
                turns.append(relevant)
                counter = {
                    "requests": len(turns),
                    "new_turn_requests": sum(turns),
                    "unrelated_requests": len(turns) - sum(turns),
                    "new_turn_has_imported_context": any(seen),
                }
                temporary = out / ".provider-count.json"
                temporary.write_text(json.dumps(counter))
                os.replace(temporary, out / "provider-count.json")
            if scenario == "cases" and "LIFECYCLE_PENDING_" in encoded:
                kind = "other" if "LIFECYCLE_PENDING_OTHER" in encoded else "original"
                (out / ("pending-" + kind)).write_text("fixed pending request held")
                while not Path(environment["TASK013_RELEASE"]).exists():
                    time.sleep(0.02)
            if (
                scenario == "send"
                and value.get("tools")
                and "SEND_IDLE" in encoded
                and not (out / "provider-held").exists()
            ):
                (out / "provider-held").write_text("fixed local response held")
                while not Path(environment["TASK013_RELEASE"]).exists():
                    time.sleep(0.02)
            return original_chat(self, value, step, sequence)

        monkeypatch.setattr(Handler, "_chat", counted_chat)
        reply = {
            "cases": "LAUNCH_CASE_FIXED_REPLY",
            "cold": "COLD_SCOPE_FIXED_REPLY",
            "send": "SEND_FIXED_REPLY",
            "family": "ROOT_FAMILY_FIXED_REPLY",
        }[scenario]
        maximum = 16 if scenario == "cases" else 8
        completed = False
        with offline_provider(steps=(Step(text=reply),) * maximum) as provider:
            try:
                config = workspace.work / "opencode.json"
                config.write_text(
                    json.dumps(
                        {
                            "model": "fixture/test",
                            "warming": False,
                            "disabled_providers": ["opencode"],
                            "providers": {
                                "fixture": {
                                    "package": "@opencode/ai/providers/openai-compatible",
                                    "settings": {
                                        "apiKey": "local-dummy",
                                        "baseURL": provider.url + "/v1",
                                    },
                                    "models": {
                                        "test": {"limit": {"context": 64000, "output": 4096}}
                                    },
                                }
                            },
                        }
                    )
                )
                environment["OPENCODE_CONFIG"] = str(config)
                checkpoint("controller-wait")
                result = run_audited_client(
                    [
                        sys.executable,
                        "-I",
                        str(SUPPORT / f"{scenario}_controller.py"),
                        str(client),
                        *(["--progress-report", str(progress)] if progress else []),
                    ],
                    environment=environment,
                    cwd=workspace.work,
                )
                checkpoint("controller-return")
                if result.returncode:
                    controller_path = out / "controller.json"
                    state = (
                        json.loads(controller_path.read_text()) if controller_path.is_file() else {}
                    )
                    facts = record_failure(
                        out,
                        "opencode-" + scenario,
                        {
                            "result": "failed",
                            "controller": state,
                            "controller_exit": result.returncode,
                        },
                        result.stderr,
                    )
                    pytest.fail(json.dumps(facts), pytrace=False)
                checkpoint("oracles")
                report = json.loads((out / "controller.json").read_text())
                assert report["result"] == "passed" and not report["forced_tui"]
                if scenario == "cases":
                    assert (
                        report["cases"][0][
                            "pending_quit_cancelled_selected_sid_and_preserved_other"
                        ]
                        is True
                    )
                if scenario in {"family", "send"}:
                    assert not report["forced_server"] and report["server_exit"] == 0
                else:
                    assert report["native_service_stop_exit"] == 0
                provider.assert_clean()
                assert (8 if scenario == "cases" else 1) <= len(provider.requests) <= maximum
                if scenario == "cold":
                    counter = json.loads((out / "provider-count.json").read_text())
                    assert counter["requests"] == len(provider.requests) == 3
                    assert counter["new_turn_requests"] == 1
                    assert counter["new_turn_has_imported_context"]
                    assert report["infrastructure_inference_delta"] == 0
                completed = True
            finally:
                if not completed:
                    from scripts.run_native import retain_private_evidence

                    # The short socket-safe root is outside pytest's basetemp.
                    # Retain it before provider and TemporaryDirectory cleanup;
                    # the existing outer failure archive then preserves it.
                    with suppress(Exception):
                        retain_private_evidence(workspace.root, out / "native-workspace.private")
                # This fixture's held handlers wait on the same file as the
                # controller, independently of the provider's release event.
                with suppress(Exception):
                    Path(environment["TASK013_RELEASE"]).write_text(
                        "release own fixed response before provider cleanup"
                    )
                checkpoint("provider-teardown")
        checkpoint("provider-closed")
        checkpoint("workspace-teardown")
        return report


def test_root_family(request, monkeypatch):
    report = _exercise(request, monkeypatch, "family")
    assert report["initial_viewed_grandchild_registered_root"]
    assert report["root_child_root_same_binding_trigger_endpoints"]
    assert report["unrelated_root_new_recipient_and_old_timer_clean"]
    assert report["retired_root_reentry_same_native_process"]


def test_launch_configuration_and_nested_targets(request, monkeypatch):
    report = _exercise(request, monkeypatch, "cases")
    assert len(report["cases"]) == 4
    assert all(case["result"] == "passed" for case in report["cases"])


def test_send_queue_and_retirement(request, monkeypatch):
    report = _exercise(request, monkeypatch, "send")
    assert report["idle_cli_admission_exit"] == report["busy_cli_admission"]["exit"] == 0
    assert report["transition_cli_exit"] == 0
    assert report["transition_native_api_attempts"] == 1
    assert report["retired_route_refused_without_queue"]
    assert report["external_timer_explicit_fixture_cleanup"]
    assert report["three_inputs_exactly_once"]


def test_cold_history_and_core_resume(request, monkeypatch):
    report = _exercise(request, monkeypatch, "cold")
    assert report["cold_preview_no_initialization_or_native_command"]
    assert report["official_cold_export_no_managed_service_or_helpers_left"]
    assert report["actual_cold_import_candidate_alias_recovery_once"]
    assert report["captured_source_read_under_receiving_profile_change"]
    assert report["profile_mismatch_refused_before_helper"]
    assert report["normal_native_foreground_started_replacement"]
    assert report["old_prefix_preserved_and_one_new_turn"]
