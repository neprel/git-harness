import json
import subprocess
from pathlib import Path

import pytest

from scripts.report_ci import main as report_main
from scripts.report_ci import summarize, verify_requirement_map
from scripts.verify_release import release_identity, verify_owner_guards, verify_repository
from tests.support.acceptance import CASES, CLIENTS, acceptance_nodes

pytestmark = pytest.mark.unit
PRODUCT = Path(__file__).resolve().parents[2]
WORKFLOWS = PRODUCT.parent / ".github/workflows"
SHA = "a" * 40


def test_manual_and_pr_builds_cannot_be_publications_even_for_tag_like_refs():
    for event in ("workflow_dispatch", "pull_request"):
        assert release_identity(event, "refs/tags/v0.1.0", SHA, "0.1.0") is False
    assert release_identity("push", "refs/tags/v0.1.0", SHA, "0.1.0") is True


@pytest.mark.parametrize(
    "event,ref,sha,version",
    [
        ("push", "refs/heads/main", SHA, "0.1.0"),
        ("push", "refs/tags/v0.2.0", SHA, "0.1.0"),
        ("push", "refs/tags/v0.1.0", "abc", "0.1.0"),
        ("push", "refs/tags/v0.1.0rc1", SHA, "0.1.0rc1"),
        ("workflow_run", "refs/tags/v0.1.0", SHA, "0.1.0"),
    ],
)
def test_forged_release_identity_is_rejected(event, ref, sha, version):
    with pytest.raises(ValueError):
        release_identity(event, ref, sha, version)


def guards():
    return (
        {"protected": True},
        {
            "can_admins_bypass": False,
            "protection_rules": [
                {"type": "required_reviewers", "reviewers": [{"reviewer": {"login": "neprel"}}]}
            ],
            "deployment_branch_policy": {"custom_branch_policies": True},
        },
        {"branch_policies": [{"type": "tag", "name": "v*"}]},
    )


def test_owner_approval_and_tag_restriction_are_required_not_created_implicitly():
    branch, environment, policies = guards()
    verify_owner_guards(branch, environment, policies)
    for b, e, p in [
        ({}, environment, policies),
        (branch, {}, policies),
        (branch, {**environment, "can_admins_bypass": True}, policies),
        (branch, environment, {"branch_policies": [{"type": "branch", "name": "*"}]}),
        (branch, environment, {"branch_policies": []}),
    ]:
        with pytest.raises(ValueError):
            verify_owner_guards(b, e, p)


def test_exact_checkout_and_default_branch_ancestry_checks_use_argument_arrays(monkeypatch):
    calls = []

    def git(argv, **kwargs):
        calls.append(argv)
        assert kwargs["timeout"] == 30
        return SHA + "\n" if argv[1:3] == ["rev-parse", "HEAD"] else ""

    monkeypatch.setattr(subprocess, "check_output", git)
    verify_repository(SHA, "main", tagged=True)
    assert ["git", "merge-base", "--is-ancestor", SHA, "refs/remotes/origin/main"] in calls
    with pytest.raises(ValueError, match="checkout"):
        verify_repository("b" * 40, "main", tagged=True)


def test_public_reports_do_not_contain_failure_text_transcripts_or_stdout(tmp_path):
    xml = tmp_path / "report.xml"
    xml.write_text(
        '<testsuites><testsuite><testcase><failure message="SYNTHETIC_SECRET">'
        "SYNTHETIC_TRANSCRIPT</failure><system-out>SYNTHETIC_PROMPT</system-out>"
        "</testcase><testcase><skipped/></testcase></testsuite></testsuites>"
    )
    coverage = tmp_path / "coverage.json"
    coverage.write_text(json.dumps({"totals": {"num_branches": 20, "covered_branches": 17}}))
    result = summarize(xml, coverage)
    assert result == {"tests": 2, "failures": 1, "errors": 0, "skipped": 1, "branch_coverage": 85}
    assert "SYNTHETIC" not in json.dumps(result)
    verify_requirement_map(PRODUCT)


def test_incomplete_native_cases_cannot_be_replaced_with_version_only_tests(tmp_path):
    folder = tmp_path / "tests/native"
    folder.mkdir(parents=True)
    path = folder / "acceptance.json"
    path.write_text(json.dumps({"schema_version": 1, "clients": {}}))
    with pytest.raises(ValueError, match="incomplete"):
        acceptance_nodes("codex", root=tmp_path)
    entry = {
        "cases": dict.fromkeys(CASES, "tests/native/test_pinned_version.py::test_version"),
        "routes": {
            name: "tests/native/test_pinned_version.py::test_version"
            for name in CLIENTS
            if name != "codex"
        },
    }
    path.write_text(json.dumps({"schema_version": 1, "clients": {"codex": entry}}))
    (folder / "test_pinned_version.py").touch()
    with pytest.raises(ValueError, match="version gate"):
        acceptance_nodes("codex", root=tmp_path)
    (folder / "test_actual.py").write_text("def test_acceptance(): pass\n")
    entry["cases"] = dict.fromkeys(CASES, "tests/native/test_actual.py::test_acceptance")
    entry["routes"] = dict.fromkeys(entry["routes"], "tests/native/test_actual.py::test_acceptance")
    path.write_text(json.dumps({"schema_version": 1, "clients": {"codex": entry}}))
    assert acceptance_nodes("codex", root=tmp_path) == [
        "tests/native/test_actual.py::test_acceptance"
    ]


def test_adapter_nodes_do_not_satisfy_cross_harness_release_acceptance():
    nodes = acceptance_nodes("opencode", include_routes=False)
    assert set(nodes) == {
        "tests/native/test_opencode.py::test_root_family",
        "tests/native/test_opencode.py::test_launch_configuration_and_nested_targets",
        "tests/native/test_opencode.py::test_send_queue_and_retirement",
        "tests/native/test_opencode.py::test_cold_history_and_core_resume",
    }
    with pytest.raises(ValueError, match="route:codex->opencode"):
        acceptance_nodes("opencode")
    assert acceptance_nodes("codex", include_routes=False) == [
        "tests/native/test_codex.py::test_owned_core_composition"
    ]
    with pytest.raises(ValueError, match="route:claude->codex"):
        acceptance_nodes("codex")
    assert acceptance_nodes("pi", include_routes=False) == [
        "tests/native/test_pi.py::test_owned_core_composition"
    ]
    with pytest.raises(ValueError, match="route:codex->pi"):
        acceptance_nodes("pi")
    for client in ("claude",):
        with pytest.raises(ValueError, match="incomplete"):
            acceptance_nodes(client, include_routes=False)


@pytest.mark.parametrize("suite,include_routes", [("adapter", False), ("acceptance", True)])
def test_native_runner_dispatch_preserves_explicit_route_gate(
    monkeypatch, tmp_path, suite, include_routes
):
    from types import SimpleNamespace

    from scripts import run_native
    from tests.support import acceptance

    calls, selections = [], []
    monkeypatch.chdir(PRODUCT)
    monkeypatch.setattr(run_native, "enable_loopback", lambda: None)
    monkeypatch.setattr(run_native, "verify_isolation", lambda: {})
    monkeypatch.setattr(run_native.sys, "platform", "linux")
    monkeypatch.setitem(
        run_native.sys.modules, "pytest", SimpleNamespace(main=lambda args: calls.append(args) or 0)
    )

    def selected(client, **options):
        selections.append((client, options))
        return ["tests/native/test_opencode.py::test_root_family"]

    monkeypatch.setattr(acceptance, "acceptance_nodes", selected)
    assert (
        run_native.main(
            [
                "--inside",
                "--suite",
                suite,
                "--manifest",
                str(tmp_path / "manifest.json"),
                "--client",
                "opencode",
            ]
        )
        == 0
    )
    assert selections == [("opencode", {"include_routes": include_routes})]
    assert calls[0][-1] == "tests/native/test_opencode.py::test_root_family"


def test_workflow_permissions_matrix_and_artifact_handoff_are_enforced():
    workflows = {p.stem: json.loads(p.read_text()) for p in WORKFLOWS.glob("*.yml")}
    portable = workflows["_portable"]["jobs"]["portable"]
    assert portable["strategy"]["matrix"] == {
        "os": ["ubuntu-latest", "macos-latest"],
        "python": ["3.11", "3.12", "3.13"],
    }
    for name, workflow in workflows.items():
        assert "pull_request_target" not in workflow["on"]
        assert workflow["permissions"] == {"contents": "read"}
        for job_name, job in workflow["jobs"].items():
            if "uses" in job:
                continue
            assert job["timeout-minutes"] > 0
            for step in job["steps"]:
                if "uses" in step:
                    _, _, sha = step["uses"].partition("@")
                    assert len(sha) == 40 and all(c in "0123456789abcdef" for c in sha)
            if "permissions" in job:
                assert name == "release" and job_name == "publish"
    release = workflows["release"]
    publish = release["jobs"]["publish"]
    assert publish["permissions"] == {"id-token": "write"}
    assert publish["environment"]["name"] == "pypi"
    assert "github.event_name == 'push'" in publish["if"]
    assert {"build", "native-acceptance", "portable", "native-foundation", "identity"} == set(
        publish["needs"]
    )
    assert len(publish["steps"]) == 2
    assert all("run" not in s and "checkout" not in s["uses"] for s in publish["steps"])
    assert publish["steps"][0]["with"]["name"] == "distributions-${{ github.sha }}"
    assert publish["steps"][1]["with"] == {
        "packages-dir": "dist/",
        "attestations": True,
        "skip-existing": False,
    }
    assert "workflow_dispatch" in release["on"]
    assert "native-acceptance" not in release["jobs"]["build"]["needs"]


@pytest.mark.parametrize("covered,expected", [(8499, 1), (8500, 0), (8501, 0)])
def test_report_cli_enforces_actual_branch_floor_at_boundary(
    tmp_path, monkeypatch, covered, expected
):
    junit = tmp_path / "junit.xml"
    junit.write_text("<testsuites><testsuite><testcase/></testsuite></testsuites>")
    coverage = tmp_path / "coverage.json"
    coverage.write_text(
        json.dumps(
            {
                "totals": {
                    "num_branches": 10000,
                    "covered_branches": covered,
                    # A high combined percentage must not conceal a failed branch floor.
                    "percent_covered": 99.99,
                }
            }
        )
    )
    output = tmp_path / "summary.json"
    monkeypatch.setattr(
        "sys.argv",
        [
            "report_ci.py",
            "--junit",
            str(junit),
            "--coverage",
            str(coverage),
            "--output",
            str(output),
        ],
    )
    assert report_main() == expected
    report = json.loads(output.read_text())
    assert report["branch_coverage"] == covered / 100
    assert report["tests"] == 1 and report["failures"] == report["errors"] == report["skipped"] == 0
