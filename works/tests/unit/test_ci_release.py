import json
import subprocess
import sys
from pathlib import Path

import pytest

from scripts.report_ci import main as report_main
from scripts.report_ci import summarize, verify_requirement_map
from scripts.verify_release import release_identity, verify_owner_guards, verify_repository
from tests.support.acceptance import CASES, CLIENTS, acceptance_nodes, integration_nodes

pytestmark = pytest.mark.unit
PRODUCT = Path(__file__).resolve().parents[2]
WORKFLOWS = PRODUCT.parent / ".github/workflows"
SHA = "a" * 40


def test_manual_and_pr_builds_cannot_be_publications_even_for_tag_like_refs():
    for event in ("workflow_dispatch", "pull_request"):
        assert release_identity(event, "refs/tags/v1.0.0", SHA, "1.0.0") is False
    assert release_identity("push", "refs/tags/v1.0.1", SHA, "1.0.1") is True


def test_initial_version_cannot_enter_automatic_tag_publication():
    with pytest.raises(ValueError, match="initial 1.0.0 manually"):
        release_identity("push", "refs/tags/v1.0.0", SHA, "1.0.0")


def test_first_manual_build_never_reads_publishing_accounts(tmp_path, monkeypatch, capsys):
    from scripts import verify_release

    (tmp_path / "pyproject.toml").write_text('[project]\nname="git-harness"\nversion="1.0.0"\n')
    monkeypatch.chdir(tmp_path)
    for key, value in {
        "GITHUB_SHA": SHA,
        "GITHUB_EVENT_NAME": "workflow_dispatch",
        "GITHUB_REF": "refs/heads/main",
        "GITHUB_REPOSITORY": "neprel/git-harness",
        "DEFAULT_BRANCH": "main",
    }.items():
        monkeypatch.setenv(key, value)
    calls = []
    monkeypatch.setattr(verify_release, "verify_repository", lambda *a, **k: calls.append(k))
    monkeypatch.setattr(
        verify_release, "read_json", lambda *a: pytest.fail("publishing setup read")
    )
    assert verify_release.main() == 0
    assert calls == [{"tagged": False}]
    assert json.loads(capsys.readouterr().out)["mode"] == "build-only"


@pytest.mark.parametrize("already_published", [False, True])
def test_subsequent_release_preserves_identity_settings_and_existing_version_refusal(
    tmp_path, monkeypatch, capsys, already_published
):
    from urllib.error import HTTPError

    from scripts import verify_release

    (tmp_path / "pyproject.toml").write_text('[project]\nname="git-harness"\nversion="1.0.1"\n')
    monkeypatch.chdir(tmp_path)
    for key, value in {
        "GITHUB_SHA": SHA,
        "GITHUB_EVENT_NAME": "push",
        "GITHUB_REF": "refs/tags/v1.0.1",
        "GITHUB_REPOSITORY": "neprel/git-harness",
        "DEFAULT_BRANCH": "main",
    }.items():
        monkeypatch.setenv(key, value)
    calls, reads = [], []
    monkeypatch.setattr(verify_release, "verify_repository", lambda *a, **k: calls.append((a, k)))
    branch, environment, policies = guards()

    def read(url):
        reads.append(url)
        if url.endswith("/branches/main"):
            return branch
        if url.endswith("/environments/pypi"):
            return environment
        if url.endswith("/deployment-branch-policies"):
            return policies
        assert url == "https://pypi.org/pypi/git-harness/1.0.1/json"
        if already_published:
            return {"info": {"version": "1.0.1"}}
        raise HTTPError(url, 404, "fixture missing version", {}, None)

    monkeypatch.setattr(verify_release, "read_json", read)
    if already_published:
        with pytest.raises(ValueError, match="already exists"):
            verify_release.main()
    else:
        assert verify_release.main() == 0
        assert json.loads(capsys.readouterr().out)["mode"] == "tag-release"
    assert calls == [((SHA, "main"), {"tagged": True})]
    assert len(reads) == 4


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
            "protection_rules": [],
            "deployment_branch_policy": {"custom_branch_policies": True},
        },
        {"branch_policies": [{"type": "tag", "name": "v*"}]},
    )


def test_automatic_release_keeps_tag_restrictions_without_manual_review():
    branch, environment, policies = guards()
    verify_owner_guards(branch, environment, policies)
    for b, e, p in [
        ({}, environment, policies),
        (branch, {}, policies),
        (branch, {**environment, "can_admins_bypass": True}, policies),
        (
            branch,
            {
                **environment,
                "protection_rules": [
                    {"type": "required_reviewers", "reviewers": [{"reviewer": {"login": "neprel"}}]}
                ],
            },
            policies,
        ),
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
    }
    path.write_text(json.dumps({"schema_version": 1, "clients": {"codex": entry}}))
    (folder / "test_pinned_version.py").touch()
    with pytest.raises(ValueError, match="version gate"):
        acceptance_nodes("codex", root=tmp_path)
    (folder / "test_actual.py").write_text("def test_acceptance(): pass\n")
    entry["cases"] = dict.fromkeys(CASES, "tests/native/test_actual.py::test_acceptance")
    path.write_text(json.dumps({"schema_version": 1, "clients": {"codex": entry}}))
    assert acceptance_nodes("codex", root=tmp_path) == [
        "tests/native/test_actual.py::test_acceptance"
    ]


def test_lifecycle_cases_and_shared_integration_are_independent_gates():
    nodes = acceptance_nodes("opencode")
    assert set(nodes) == {
        "tests/native/test_opencode.py::test_root_family",
        "tests/native/test_opencode.py::test_launch_configuration_and_nested_targets",
        "tests/native/test_opencode.py::test_send_queue_and_retirement",
        "tests/native/test_opencode.py::test_cold_history_and_core_resume",
    }
    assert acceptance_nodes("codex") == ["tests/native/test_codex.py::test_owned_core_composition"]
    assert acceptance_nodes("pi") == ["tests/native/test_pi.py::test_owned_core_composition"]
    assert CLIENTS == ("codex", "claude", "opencode", "pi", "antigravity")
    assert integration_nodes() == [
        "tests/integration/test_cross_harness_routes.py::test_real_core_source_codec_to_destination_codec",
        "tests/native/test_cross_harness_cycle.py::test_one_core_cycle_loads_context_and_appends_at_each_switch",
    ]
    assert acceptance_nodes("claude") == [
        "tests/native/test_claude.py::test_owned_core_ordinary",
        "tests/native/test_claude.py::test_channels_existing_tui",
        "tests/native/test_claude.py::test_imported_core_context",
    ]
    assert acceptance_nodes("antigravity") == [
        "tests/native/test_antigravity.py::test_existing_tui_core_and_completed_turns",
        "tests/native/test_antigravity.py::test_existing_tui_native_delivery_and_triggers",
    ]
    shared = integration_nodes()[1]
    assert all(shared not in acceptance_nodes(client) for client in CLIENTS)


@pytest.mark.parametrize("change", ["missing", "version", "wrong_group", "outside"])
def test_integration_map_cannot_substitute_missing_or_unrelated_nodes(tmp_path, change):
    value = json.loads((PRODUCT / "tests/native/acceptance.json").read_text())
    for node in value["integration"].values():
        path = tmp_path / node.split("::")[0]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.touch()
    if change == "missing":
        value["integration"].pop("native_cycle")
    elif change == "version":
        node = "tests/native/test_pinned_version.py::test_version"
        (tmp_path / node.split("::")[0]).touch()
        value["integration"]["native_cycle"] = node
    elif change == "wrong_group":
        value["integration"]["native_cycle"] = value["integration"]["synthetic_routes"]
    else:
        outside = tmp_path / "elsewhere.py"
        outside.touch()
        value["integration"]["native_cycle"] = "tests/native/../../elsewhere.py::test_other"
    (tmp_path / "tests/native/acceptance.json").write_text(json.dumps(value))
    with pytest.raises(ValueError, match="native_cycle"):
        integration_nodes(root=tmp_path)


@pytest.mark.parametrize("client", ["codex", "claude", "opencode", "pi", "antigravity"])
@pytest.mark.parametrize("suite", ["foundation", "adapter", "acceptance", "cycle"])
@pytest.mark.parametrize("isolation", [False, True])
@pytest.mark.parametrize("os_name", ["linux", "darwin"])
def test_outer_native_runner_composes_only_selected_acceptance(
    monkeypatch, tmp_path, client, suite, isolation, os_name
):
    from types import SimpleNamespace

    from scripts import run_native

    calls, closed = [], []

    class Processes:
        def __init__(self, workspace):
            assert "PYTEST_ADDOPTS" not in workspace.environment

        def spawn(self, arguments):
            def communicate(timeout):
                calls.append(timeout)
                return b"", b""

            return SimpleNamespace(communicate=communicate, returncode=0)

        def close(self):
            closed.append(True)

        def capture(self, arguments, *, timeout):
            process = self.spawn(arguments)
            try:
                out, err = process.communicate(timeout=timeout)
            finally:
                self.close()
            return subprocess.CompletedProcess(arguments, process.returncode, out, err)

    monkeypatch.chdir(PRODUCT)
    monkeypatch.setenv("PYTEST_ADDOPTS", '-k "test_owned_core_ordinary"')
    monkeypatch.setattr(run_native.sys, "platform", os_name)
    monkeypatch.setattr(run_native, "Processes", Processes)
    monkeypatch.setattr(
        run_native, "confinement_command", lambda *args, **kwargs: ["never-executed"]
    )
    assert (
        run_native.main(
            [
                "--client",
                client,
                "--suite",
                suite,
                "--manifest",
                str(tmp_path / "manifest.json"),
                *(["--isolation-only"] if isolation else []),
            ]
        )
        == 0
    )
    assert calls == [
        763
        if not isolation and client == "antigravity" and suite in {"acceptance", "adapter"}
        else 415
        if not isolation and client == "opencode" and suite in {"acceptance", "adapter"}
        else 643
        if not isolation and client == "pi" and suite in {"acceptance", "adapter"}
        else 1134
        if not isolation and client == "codex" and suite in {"acceptance", "adapter"}
        else 1375
        if not isolation and client == "claude" and suite in {"acceptance", "adapter"}
        else 1542
        if not isolation and suite == "cycle"
        else 120
    ]
    assert closed == [True]


def test_native_release_report_checks_executable_map_without_claiming_execution():
    result = subprocess.run(
        [sys.executable, "scripts/check_native_acceptance.py"],
        cwd=PRODUCT,
        capture_output=True,
        text=True,
        timeout=10,
    )
    assert result.returncode == 0
    assert json.loads(result.stdout) == {"complete": True, "requirements": []}


@pytest.mark.parametrize("suite", ["adapter", "acceptance", "cycle"])
@pytest.mark.parametrize("os_name", ["linux", "darwin"])
def test_native_runner_keeps_shared_cycle_out_of_per_client_jobs(
    monkeypatch, tmp_path, suite, os_name
):
    from types import SimpleNamespace

    from scripts import run_native
    from tests.support import acceptance

    calls, selections = [], []
    monkeypatch.chdir(PRODUCT)
    monkeypatch.setattr(run_native, "enable_loopback", lambda: None)
    monkeypatch.setattr(run_native, "verify_isolation", lambda: {})
    monkeypatch.setattr(run_native.sys, "platform", os_name)
    monkeypatch.setitem(
        run_native.sys.modules, "pytest", SimpleNamespace(main=lambda args: calls.append(args) or 0)
    )

    def selected(client, **options):
        selections.append((client, options))
        return ["tests/native/test_opencode.py::test_root_family"]

    monkeypatch.setattr(acceptance, "acceptance_nodes", selected)
    monkeypatch.setattr(acceptance, "integration_nodes", lambda: ["synthetic-node", "native-cycle"])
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
    if suite == "cycle":
        assert not selections and calls[0][-1] == "native-cycle"
        assert "synthetic-node" not in calls[0]
    else:
        assert selections == [("opencode", {})]
        assert calls[0][-1] == "tests/native/test_opencode.py::test_root_family"


def test_workflow_permissions_matrix_and_artifact_handoff_are_enforced():
    workflows = {p.stem: json.loads(p.read_text()) for p in WORKFLOWS.glob("*.yml")}
    assert set(workflows) == {"ci", "release"}
    portable = workflows["ci"]["jobs"]["portable"]
    assert portable["strategy"]["matrix"] == {
        "os": ["ubuntu-latest", "macos-15-intel"],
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
    assert "github.ref != 'refs/tags/v1.0.0'" in publish["if"]
    assert {"build", "verify", "identity"} == set(publish["needs"])
    assert len(publish["steps"]) == 2
    assert all("run" not in s and "checkout" not in s["uses"] for s in publish["steps"])
    assert publish["steps"][0]["with"]["name"] == "distributions-${{ github.sha }}"
    assert publish["steps"][1]["with"] == {
        "packages-dir": "dist/",
        "attestations": True,
        "skip-existing": False,
    }
    assert set(release["on"]) == {"push", "workflow_dispatch"}
    assert release["jobs"]["verify"] == {"uses": "./.github/workflows/ci.yml"}
    assert set(release["jobs"]["build"]["needs"]) == {"verify", "identity"}
    assert "if" not in release["jobs"]["build"]
    ci = workflows["ci"]
    assert set(ci["on"]) == {"pull_request", "push", "workflow_dispatch", "workflow_call"}
    assert set(ci["jobs"]) == {
        "portable",
        "workflow-lint",
        "native-versions",
        "native-linux",
        "native-macos",
    }
    assert all("if" not in job and "uses" not in job for job in ci["jobs"].values())


def test_native_foundation_never_executes_clients_outside_offline_docker():
    workflow = json.loads((WORKFLOWS / "ci.yml").read_text())
    job = workflow["jobs"]["native-versions"]
    assert "if" not in job
    assert job["strategy"]["matrix"]["client"] == ["codex", "claude", "opencode", "pi"]
    steps = job["steps"]
    runs = [step["run"] for step in steps if "run" in step]
    assert len(runs) == 2
    build, execute = runs
    assert "docker build" in build and "NATIVE_CLIENT=$NATIVE_CLIENT" in build
    assert "scripts/run_native.py" not in build
    assert "docker create --network none" in execute
    assert "--cap-drop ALL --cap-add SYS_PTRACE" in execute
    assert "--security-opt no-new-privileges" in execute
    assert "--entrypoint /usr/local/bin/uv" in execute
    assert "--inside" in execute and "--suite foundation" in execute
    assert "docker start --attach" in execute and "trap finish EXIT" in execute
    assert "mkdir -p reports || harness_result=1" in execute
    assert "docker rm --force" in execute and "docker inspect" in execute
    assert "{{.State.ExitCode}}" in execute
    assert "--mount" not in execute and "--volume" not in execute
    dockerfile = (PRODUCT / "tests/native/Dockerfile.foundation").read_text()
    assert "scripts/provision_native.py" in dockerfile
    assert "scripts/run_native.py" not in dockerfile and "pytest" not in dockerfile


def test_both_native_jobs_keep_required_selection_and_finite_aggregate_budget():
    import math

    from tests.support.acceptance import (
        acceptance_nodes,
        antigravity_timing,
        claude_timing,
        codex_timing,
        cycle_timing,
        opencode_timing,
        pi_timing,
    )

    workflow = json.loads((WORKFLOWS / "ci.yml").read_text())
    assert "workflow_call" in workflow["on"]
    assert {"native-linux", "native-macos"} <= set(workflow["jobs"])
    assert all("if" not in job for job in workflow["jobs"].values())
    mac = workflow["jobs"]["native-macos"]
    assert mac["runs-on"] == "macos-15-intel"
    runs = [step["run"] for step in mac["steps"] if "run" in step]
    assert len(runs) == 2
    assert "scripts/provision_native.py" in runs[0] and "--client all" in runs[0]
    assert "uv build" in runs[0] and "--no-deps --reinstall dist/*.whl" in runs[0]
    assert "scripts/check_native_acceptance.py" in runs[0]
    assert all("env" not in step for step in mac["steps"])
    assert "--inside" not in runs[1]  # Runner applies macOS confinement first.
    assert len(acceptance_nodes("claude")) == 3
    assert 'test "$GITHUB_ACTIONS" = true' in runs[0]
    assert 'test "$RUNNER_OS" = macOS' in runs[0]
    assert "127.0.0.1 api.anthropic.com platform.claude.com" in runs[0]
    assert "sudo -n /usr/bin/tee -a /etc/hosts" in runs[0]
    assert "sudo" not in runs[1] and "sysctl" not in runs[0]
    assert mac["steps"][-1]["if"] == "always()"
    artifact = mac["steps"][-1]["with"]
    assert artifact["path"] == "works/reports/macos-native-acceptance-*.json"
    assert artifact["if-no-files-found"] == "error"
    outer = sum(
        timing()["runner"]
        for timing in (codex_timing, claude_timing, opencode_timing, pi_timing, cycle_timing)
    )
    outer += (
        sum(
            antigravity_timing(**{flag: True})["capsule"]
            for flag in ("checkpoint_only", "delivery_only")
        )
        + antigravity_timing()["default"]
    )
    # Each runner owns its internal controller/capsule/audit bounds already.
    assert math.ceil(outer / 60) + 12 <= mac["timeout-minutes"] == 110
    assert workflow["jobs"]["native-linux"]["timeout-minutes"] == 110


@pytest.mark.parametrize("failed_client", [None, "claude"])
def test_mac_serial_dispatch_runs_exact_six_cases_and_keeps_failure(tmp_path, failed_client):
    workflow = json.loads((WORKFLOWS / "ci.yml").read_text())
    script = workflow["jobs"]["native-macos"]["steps"][3]["run"]
    binary = tmp_path / "dispatch-tools"
    binary.mkdir()
    log = tmp_path / "calls.jsonl"
    uv = binary / "uv"
    uv.write_text(
        f"#!{sys.executable}\n"
        "import json,os,sys\n"
        "with open(os.environ['COMMAND_LOG'],'a') as stream: "
        "stream.write(json.dumps(sys.argv[1:])+'\\n')\n"
        "client=sys.argv[sys.argv.index('--client')+1]\n"
        "raise SystemExit(1 if client==os.environ.get('FAILED_CLIENT') else 0)\n"
    )
    uv.chmod(0o755)
    result = subprocess.run(
        ["/bin/bash", "-e", "-c", script],
        cwd=tmp_path,
        env={
            "PATH": str(binary),
            "RUNNER_TEMP": str(tmp_path / "runner space"),
            "COMMAND_LOG": str(log),
            "FAILED_CLIENT": failed_client or "",
        },
        capture_output=True,
        text=True,
    )
    assert result.returncode == (1 if failed_client else 0), result.stderr
    calls = [json.loads(line) for line in log.read_text().splitlines()]
    assert len(calls) == 6
    clients, suites, reports = [], [], []
    for call in calls:
        assert call[:6] == [
            "run",
            "--locked",
            "--no-sync",
            "python",
            "scripts/run_native.py",
            "--manifest",
        ]
        assert call[6] == str(tmp_path / "runner space/git-harness-native/manifest.json")
        assert "--inside" not in call
        clients.append(call[call.index("--client") + 1])
        suites.append(call[call.index("--suite") + 1])
        reports.append(call[call.index("--report") + 1])
    assert clients == ["codex", "claude", "opencode", "pi", "antigravity", "codex"]
    assert suites == ["acceptance"] * 5 + ["cycle"]
    assert reports == [
        f"reports/macos-native-acceptance-{case}.json"
        for case in ("codex", "claude", "opencode", "pi", "antigravity", "cycle")
    ]


@pytest.mark.parametrize("denied", [True, False])
def test_isolation_only_reports_actual_os_or_refuses_without_native_tests(
    tmp_path, monkeypatch, denied
):
    from types import SimpleNamespace

    from scripts import run_native
    from tests.support.native_isolation import IsolationUnavailable

    monkeypatch.chdir(PRODUCT)
    monkeypatch.setattr(run_native, "enable_loopback", lambda: None)
    monkeypatch.setattr(run_native.sys, "platform", "darwin")
    monkeypatch.setattr(run_native.platform, "machine", lambda: "x86_64")
    monkeypatch.setattr(run_native.platform, "release", lambda: "24.0.0")
    monkeypatch.setitem(
        run_native.sys.modules,
        "pytest",
        SimpleNamespace(main=lambda *a: pytest.fail("unexpected native tests")),
    )

    def isolation():
        if not denied:
            raise IsolationUnavailable("non-loopback egress was not demonstrably denied")
        return {"loopback": "connected", "child_denials": {"ipv4": 1, "ipv6": 1, "dns": 1}}

    monkeypatch.setattr(run_native, "verify_isolation", isolation)
    report = tmp_path / "reports/isolation.json"
    result = run_native.main(["--inside", "--isolation-only", "--report", str(report)])
    assert result == (0 if denied else 4)
    if denied:
        assert json.loads(report.read_text()) == {
            **isolation(),
            "platform": "darwin",
            "architecture": "x86_64",
            "os_release": "24.0.0",
        }
    else:
        failure = json.loads(report.read_text())
        assert failure["error_type"] == "IsolationUnavailable"
        assert failure["error_scope"] == "inner_entrypoint" and failure["exit"] == 4
        assert "tests" not in failure and "child_denials" not in failure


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


@pytest.mark.parametrize("failure_bytes", [None, 16384, 16385])
def test_native_failure_facts_are_exported_before_owned_pytest_directory_is_removed(
    monkeypatch, tmp_path, failure_bytes
):
    from types import SimpleNamespace

    from scripts import run_native
    from tests.support import acceptance, native_isolation

    monkeypatch.chdir(PRODUCT)
    monkeypatch.setattr(run_native, "enable_loopback", lambda: None)
    monkeypatch.setattr(run_native, "verify_isolation", lambda: {})
    monkeypatch.setattr(run_native.sys, "platform", "linux")
    monkeypatch.setattr(run_native.tempfile, "gettempdir", lambda: str(tmp_path))
    monkeypatch.setattr(acceptance, "acceptance_nodes", lambda client: ["fixture-node"])
    roots = []

    def pytest_main(arguments):
        root = Path(arguments[arguments.index("--basetemp") + 1])
        roots.append(root)
        output = root / "case" / "private"
        output.mkdir(parents=True)
        native_isolation.record_failure(
            output,
            "codex",
            {
                "result": "failed",
                "controller_exit": 1,
                "controller": {"error_type": "AssertionError", "error_line": 386},
            },
        )
        if failure_bytes is not None:
            path = output.parent / "native-failure.json"
            content = path.read_text()
            assert len(content.encode()) < failure_bytes
            path.write_text(content + " " * (failure_bytes - len(content.encode())))
        (output.parent / "native-observation.json").write_text(
            json.dumps(
                {"primary_native_canonical_events": 7, "displayed_trigger_events_not_persisted": 3}
            )
        )
        (root / "casecurrent").symlink_to(output.parent, target_is_directory=True)
        junit = Path(arguments[arguments.index("--junitxml") + 1])
        junit.write_text(
            '<testsuites><testsuite><testcase><failure message="PRIVATE" />'
            "</testcase></testsuite></testsuites>"
        )
        return 1

    monkeypatch.setitem(run_native.sys.modules, "pytest", SimpleNamespace(main=pytest_main))
    manifest = tmp_path / "manifest.json"
    manifest.write_text(
        json.dumps(
            {
                "node": {"version": "fixture", "sha256": "0" * 64, "archive_sha256": "0" * 64},
                "clients": {"codex": {"version": "fixture", "sha256": "0" * 64}},
            }
        )
    )
    output = tmp_path / "report.json"
    if failure_bytes is not None and failure_bytes > native_isolation.FAILURE_REPORT_LIMIT:
        assert (
            run_native.main(
                [
                    "--inside",
                    "--client",
                    "codex",
                    "--manifest",
                    str(manifest),
                    "--suite",
                    "acceptance",
                    "--report",
                    str(output),
                ]
            )
            == 4
        )
        assert not output.exists() and not roots[0].exists()
        return
    assert (
        run_native.main(
            [
                "--inside",
                "--client",
                "codex",
                "--manifest",
                str(manifest),
                "--suite",
                "acceptance",
                "--report",
                str(output),
            ]
        )
        == 1
    )
    report = json.loads(output.read_text())
    assert report["tests"] == report["failures"] == report["exit"] == 1
    assert len(report["failure_facts"]) == 1  # The pytest current alias is not another case.
    assert report["failure_facts"][0]["error_line"] == 386
    assert report["observations"] == [
        {"primary_native_canonical_events": 7, "displayed_trigger_events_not_persisted": 3}
    ]
    assert "PRIVATE" not in output.read_text()
    assert not roots[0].exists()


def test_opencode_watchdog_composes_actual_nodes_and_unchanged_controller_allowance():
    import ast

    from tests.support.acceptance import opencode_timing

    nodes = acceptance_nodes("opencode")
    assert len(nodes) == 4 and len(set(nodes)) == 4
    for node in nodes:
        filename, name = node.split("::")
        tree = ast.parse((PRODUCT / filename).read_text())
        assert any(isinstance(n, ast.FunctionDef) and n.name == name for n in tree.body)
    source = PRODUCT / "tests/native/test_opencode.py"
    calls = [
        n
        for n in ast.walk(ast.parse(source.read_text()))
        if isinstance(n, ast.Call)
        and isinstance(n.func, ast.Name)
        and n.func.id == "run_audited_client"
    ]
    assert len(calls) == 1
    timeout = next(keyword.value for keyword in calls[0].keywords if keyword.arg == "timeout")
    assert (
        eval(
            compile(ast.Expression(timeout), str(source), "eval"),
            {"opencode_timing": opencode_timing},
        )
        == 100
    )
    assert opencode_timing() == {"controller": 100, "runner": 415}


@pytest.mark.parametrize("os_name", ["linux", "darwin"])
@pytest.mark.parametrize("suite", ["adapter", "acceptance"])
@pytest.mark.parametrize("client, timeout", [("opencode", 415), ("pi", 643), ("codex", 1134)])
def test_selected_outer_expiry_closes_once_without_retry_or_deadline_reset(
    monkeypatch, tmp_path, capsys, os_name, suite, client, timeout
):
    from types import SimpleNamespace

    from scripts import run_native

    calls, closed, spawned = [], [], []

    class Processes:
        def __init__(self, workspace):
            pass

        def spawn(self, arguments):
            spawned.append(arguments)

            def communicate(timeout):
                calls.append(timeout)
                raise subprocess.TimeoutExpired(
                    arguments, timeout, output=b"PRIVATE_PARTIAL", stderr=b"PRIVATE_PARTIAL"
                )

            return SimpleNamespace(communicate=communicate)

        def close(self):
            closed.append(True)

        def capture(self, arguments, *, timeout):
            process = self.spawn(arguments)
            try:
                out, err = process.communicate(timeout=timeout)
            finally:
                self.close()
            return subprocess.CompletedProcess(arguments, process.returncode, out, err)

    monkeypatch.chdir(PRODUCT)
    monkeypatch.setattr(run_native.sys, "platform", os_name)
    monkeypatch.setattr(run_native, "Processes", Processes)
    monkeypatch.setattr(run_native, "confinement_command", lambda *args, **kwargs: ["unexecuted"])
    report = tmp_path / "report.json"
    assert (
        run_native.main(
            [
                "--client",
                client,
                "--suite",
                suite,
                "--manifest",
                str(tmp_path / "manifest.json"),
                "--report",
                str(report),
            ]
        )
        == 4
    )
    assert calls == [timeout] and closed == [True] and spawned == [["unexecuted"]]
    output = capsys.readouterr()
    assert f"timed out after {timeout}" in output.err
    assert "PRIVATE_PARTIAL" not in output.out + output.err
    if os_name == "darwin":
        facts = json.loads(report.read_text())
        assert facts == {
            "client": client,
            "suite": suite,
            "exit": 4,
            "platform": "darwin",
            "architecture": run_native.platform.machine(),
            "error_scope": "outer_runner",
            "error_type": "TimeoutExpired",
            "timeout_seconds": timeout,
        }
        assert "PRIVATE_PARTIAL" not in report.read_text()
    else:
        assert not report.exists()


def test_mac_report_write_failure_keeps_original_runner_error_exit(monkeypatch, tmp_path, capsys):
    from scripts import run_native

    class Processes:
        def __init__(self, workspace):
            pass

        def capture(self, arguments, *, timeout):
            raise subprocess.TimeoutExpired(arguments, timeout, output=b"PRIVATE_PARTIAL")

    monkeypatch.chdir(PRODUCT)
    monkeypatch.setattr(run_native.sys, "platform", "darwin")
    monkeypatch.setattr(run_native, "Processes", Processes)
    monkeypatch.setattr(run_native, "confinement_command", lambda *a, **k: ["never-executed"])
    blocked = tmp_path / "not-a-directory"
    blocked.touch()
    assert (
        run_native.main(
            [
                "--client",
                "codex",
                "--suite",
                "acceptance",
                "--manifest",
                str(tmp_path / "unused"),
                "--report",
                str(blocked / "report.json"),
            ]
        )
        == 4
    )
    output = capsys.readouterr()
    assert "native_runner_report_unavailable" in output.err
    assert "timed out after 1134" in output.err
    assert "PRIVATE_PARTIAL" not in output.out + output.err


def test_pi_watchdog_covers_single_existing_case_complete_positive_path():
    import ast

    from tests.support.acceptance import pi_timing

    nodes = acceptance_nodes("pi")
    assert nodes == ["tests/native/test_pi.py::test_owned_core_composition"]
    entry = ast.parse((PRODUCT / "tests/native/test_pi.py").read_text())
    assert any(
        isinstance(n, ast.FunctionDef) and n.name == "test_owned_core_composition"
        for n in entry.body
    )
    capsule = PRODUCT / "tests/native/pi/capsule.py"
    calls = [
        n
        for n in ast.walk(ast.parse(capsule.read_text()))
        if isinstance(n, ast.Call)
        and isinstance(n.func, ast.Name)
        and n.func.id == "run_audited_client"
    ]
    assert len(calls) == 1
    timeout = next(k.value for k in calls[0].keywords if k.arg == "timeout")
    assert (
        eval(compile(ast.Expression(timeout), str(capsule), "eval"), {"pi_timing": pi_timing})
        == 628
    )
    assert pi_timing() == {
        "default": 15,
        "command": 20,
        "controller": 603,
        "capsule": 628,
        "runner": 643,
        "provider_hold": 75,
    }
    controller = ast.parse((PRODUCT / "tests/native/pi/controller.py").read_text())
    deadline = next(
        n
        for n in controller.body
        if isinstance(n, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == "deadline" for t in n.targets)
    )
    assert isinstance(deadline.value, ast.BinOp) and isinstance(deadline.value.op, ast.Add)
    assert (
        eval(
            compile(ast.Expression(deadline.value.right), str(controller), "eval"),
            {"TIMING": pi_timing()},
        )
        == 603
    )
