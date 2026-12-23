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


def test_initial_version_uses_the_same_exact_tag_identity_as_subsequent_releases():
    assert release_identity("push", "refs/tags/v1.0.0", SHA, "1.0.0") is True
    with pytest.raises(ValueError, match="exactly match"):
        release_identity("push", "refs/tags/v1.0.1", SHA, "1.0.0")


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
    monkeypatch.setattr(verify_release, "verify_ci", lambda *a: {"commit": SHA})
    monkeypatch.setattr(verify_release, "verify_repository", lambda *a, **k: calls.append(k))
    monkeypatch.setattr(
        verify_release, "read_json", lambda *a: pytest.fail("publishing setup read")
    )
    assert verify_release.main() == 0
    assert calls == [{"tagged": False}]
    assert json.loads(capsys.readouterr().out)["mode"] == "build-only"


@pytest.mark.parametrize("version", ["1.0.0", "1.0.1"])
@pytest.mark.parametrize("already_published", [False, True])
def test_release_preserves_identity_settings_and_existing_version_refusal(
    tmp_path, monkeypatch, capsys, already_published, version
):
    from urllib.error import HTTPError

    from scripts import verify_release

    (tmp_path / "pyproject.toml").write_text(
        f'[project]\nname="git-harness"\nversion="{version}"\n'
    )
    monkeypatch.chdir(tmp_path)
    for key, value in {
        "GITHUB_SHA": SHA,
        "GITHUB_EVENT_NAME": "push",
        "GITHUB_REF": f"refs/tags/v{version}",
        "GITHUB_REPOSITORY": "neprel/git-harness",
        "DEFAULT_BRANCH": "main",
    }.items():
        monkeypatch.setenv(key, value)
    calls, reads = [], []
    monkeypatch.setattr(verify_release, "verify_ci", lambda *a: {"commit": SHA})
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
        assert url == f"https://pypi.org/pypi/git-harness/{version}/json"
        if already_published:
            return {"info": {"version": version}}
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
        assert "timeout" not in kwargs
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
        "tests/native/test_mcp_tools.py::test_project_local_tools[opencode]",
    }
    assert acceptance_nodes("codex") == [
        "tests/native/test_codex.py::test_owned_core_composition",
        "tests/native/test_codex.py::test_ordinary_shared_daemon_gate",
        "tests/native/test_mcp_tools.py::test_project_local_tools[codex]",
    ]
    assert acceptance_nodes("pi") == [
        "tests/native/test_pi.py::test_owned_core_composition",
        "tests/native/test_mcp_tools.py::test_project_local_tools[pi]",
    ]
    assert CLIENTS == ("codex", "claude", "opencode", "pi", "antigravity")
    assert integration_nodes() == [
        "tests/integration/test_cross_harness_routes.py::test_real_core_source_codec_to_destination_codec",
        "tests/native/test_cross_harness_cycle.py::test_one_core_cycle_loads_context_and_appends_at_each_switch",
        "tests/native/test_mcp_switch.py::test_generated_mcp_and_native_tmux_survive_managed_switch",
        "tests/integration/test_mcp_stdio.py::test_explicit_run_owns_new_windows_and_continues_after_mcp_eof",
    ]
    assert acceptance_nodes("claude") == [
        "tests/native/test_claude.py::test_owned_core_ordinary",
        "tests/native/test_claude.py::test_channels_existing_tui",
        "tests/native/test_claude.py::test_imported_core_context",
        "tests/native/test_mcp_tools.py::test_project_local_tools[claude]",
    ]
    assert acceptance_nodes("antigravity") == [
        "tests/native/test_antigravity.py::test_existing_tui_core_and_completed_turns",
        "tests/native/test_antigravity.py::test_existing_tui_native_delivery_and_triggers",
        "tests/native/test_mcp_tools.py::test_project_local_tools[antigravity]",
    ]
    shared = integration_nodes()[1]
    assert all(shared not in acceptance_nodes(client) for client in CLIENTS)


@pytest.mark.parametrize("change", ["missing", "version", "wrong_group", "outside"])
@pytest.mark.parametrize(
    "case,group",
    [
        ("native_cycle", "native"),
        ("native_mcp_tmux", "native"),
        ("mcp_owned_windows", "integration"),
    ],
)
def test_integration_map_cannot_substitute_missing_or_unrelated_nodes(
    tmp_path, change, case, group
):
    value = json.loads((PRODUCT / "tests/native/acceptance.json").read_text())
    for node in value["integration"].values():
        path = tmp_path / node.split("::")[0]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.touch()
    if change == "missing":
        value["integration"].pop(case)
    elif change == "version":
        node = "tests/native/test_pinned_version.py::test_version"
        (tmp_path / node.split("::")[0]).touch()
        value["integration"][case] = node
    elif change == "wrong_group":
        value["integration"][case] = value["integration"][
            "synthetic_routes" if group == "native" else "native_cycle"
        ]
    else:
        outside = tmp_path / "elsewhere.py"
        outside.touch()
        value["integration"][case] = f"tests/{group}/../../elsewhere.py::test_other"
    (tmp_path / "tests/native/acceptance.json").write_text(json.dumps(value))
    with pytest.raises(ValueError, match=case):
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
            def communicate(timeout=None):
                calls.append(timeout)
                return b"", b""

            return SimpleNamespace(communicate=communicate, returncode=0)

        def close(self):
            closed.append(True)

        def capture(self, arguments, *, timeout=None):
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
    assert calls == [None]
    assert closed == [True]


def test_native_release_report_checks_executable_map_without_claiming_execution():
    result = subprocess.run(
        [sys.executable, "scripts/check_native_acceptance.py"],
        cwd=PRODUCT,
        capture_output=True,
        text=True,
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
    monkeypatch.setattr(
        acceptance,
        "integration_nodes",
        lambda: ["synthetic-node", "native-cycle", "native-mcp-tmux"],
    )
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
        assert not selections and calls[0][-2:] == ["native-cycle", "native-mcp-tmux"]
        assert "synthetic-node" not in calls[0]
    else:
        assert selections == [("opencode", {})]
        assert calls[0][-1] == "tests/native/test_opencode.py::test_root_family"


def test_workflow_permissions_matrix_and_artifact_handoff_are_enforced():
    workflows = {p.stem: json.loads(p.read_text()) for p in WORKFLOWS.glob("*.yml")}
    assert set(workflows) == {"ci", "release"}
    portable = workflows["ci"]["jobs"]["portable"]
    assert portable["strategy"]["matrix"] == {
        "include": [
            {"os": "ubuntu-latest", "python": "3.11"},
            {"os": "ubuntu-latest", "python": "3.12"},
            {"os": "ubuntu-latest", "python": "3.13"},
            {"os": "macos-15", "python": "3.12"},
        ],
    }
    for name, workflow in workflows.items():
        assert "pull_request_target" not in workflow["on"]
        assert workflow["permissions"] == {"contents": "read"}
        for job_name, job in workflow["jobs"].items():
            if "uses" in job:
                continue
            if name == "ci":
                assert type(job["timeout-minutes"]) is int and job["timeout-minutes"] >= 20
            else:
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
    assert publish["if"] == ("github.event_name == 'push' && startsWith(github.ref, 'refs/tags/v')")
    assert {"build", "identity"} == set(publish["needs"])
    assert len(publish["steps"]) == 2
    assert all("run" not in s and "checkout" not in s["uses"] for s in publish["steps"])
    assert publish["steps"][0]["with"]["name"] == "distributions-${{ github.sha }}"
    assert publish["steps"][1]["with"] == {
        "packages-dir": "dist/",
        "attestations": True,
        "skip-existing": False,
    }
    assert set(release["on"]) == {"push", "workflow_dispatch"}
    assert set(release["jobs"]) == {"identity", "build", "publish"}
    assert set(release["jobs"]["build"]["needs"]) == {"identity"}
    assert "if" not in release["jobs"]["build"]
    ci = workflows["ci"]
    assert set(ci["on"]) == {"pull_request", "push", "workflow_dispatch", "workflow_call"}
    assert set(ci["jobs"]) == {
        "portable",
        "workflow-lint",
        "native-linux",
        "native-macos",
    }
    assert all("if" not in job and "uses" not in job for job in ci["jobs"].values())


def test_native_foundation_never_executes_clients_outside_offline_docker():
    workflow = json.loads((WORKFLOWS / "ci.yml").read_text())
    job = workflow["jobs"]["native-linux"]
    assert "if" not in job
    assert "native-versions" not in workflow["jobs"]
    steps = job["steps"]
    runs = [step["run"] for step in steps if "run" in step]
    assert len(runs) == 2
    build, execute = runs
    assert "docker build --no-cache" in build and "NATIVE_CLIENT=all" in build
    assert "scripts/run_native.py" not in build
    assert "docker create --network none" in execute
    assert "--cap-drop ALL --cap-add SYS_PTRACE" in execute
    assert "--security-opt no-new-privileges" in execute
    assert "--entrypoint /usr/local/bin/uv" in execute
    assert "--inside" in execute and "harness_suite=foundation" in execute
    assert "codex-version claude-version opencode-version pi-version" in execute
    assert "harness_client=${harness_case%-version}" in execute
    assert "docker start --attach" in execute and "trap finish EXIT" in execute
    assert "mkdir -p reports || harness_result=1" in execute
    assert "docker rm --force" in execute and "docker inspect" in execute
    assert "{{.State.ExitCode}}" in execute
    assert "source=$PWD/reports,target=/reports" in execute and "--volume" not in execute
    dockerfile = (PRODUCT / "tests/native/Dockerfile.foundation").read_text()
    assert "scripts/provision_native.py" in dockerfile
    assert "scripts/run_native.py" not in dockerfile and "pytest" not in dockerfile


def test_seven_required_jobs_keep_four_coverage_cells_and_single_shared_checks():
    from scripts.verify_release import REQUIRED_CI_JOBS

    workflow = json.loads((WORKFLOWS / "ci.yml").read_text())
    jobs = workflow["jobs"]
    expected = {jobs[key]["name"] for key in ("workflow-lint", "native-linux", "native-macos")}
    expected |= {
        f"Portable {cell['os']} Python {cell['python']}"
        for cell in jobs["portable"]["strategy"]["matrix"]["include"]
    }
    assert len(expected) == 7 and expected == REQUIRED_CI_JOBS
    assert workflow["env"]["PYTHONFAULTHANDLER"] == "1"
    runs = [step.get("run", "") for job in jobs.values() for step in job["steps"]]
    for command in (
        "ruff check",
        "ruff format",
        "report_ci.py --requirements",
        "lint_workflows.py",
    ):
        assert sum(command in script for script in runs) == 1
        assert command in jobs["workflow-lint"]["steps"][-1]["run"]
    portable = jobs["portable"]["steps"]
    assert any("pytest -o faulthandler_timeout=120" in step.get("run", "") for step in portable)
    build = next(step for step in portable if "verify_distribution.py" in step.get("run", ""))
    assert build["if"] == "matrix.python == '3.12'"
    assert "verify_distribution.py --prepare-cache" in build["run"]
    assert "--offline --no-sync python scripts/verify_distribution.py" in build["run"]
    assert "platform.machine() == 'arm64'" in next(
        step["run"] for step in portable if step.get("name") == "Portable tests and branch coverage"
    )


def test_both_native_jobs_keep_required_selection_and_finite_aggregate_budget():
    from tests.support.acceptance import acceptance_nodes

    workflow = json.loads((WORKFLOWS / "ci.yml").read_text())
    assert "workflow_call" in workflow["on"]
    assert {"native-linux", "native-macos"} <= set(workflow["jobs"])
    assert all("if" not in job for job in workflow["jobs"].values())
    mac = workflow["jobs"]["native-macos"]
    assert mac["runs-on"] == "macos-15"
    runs = [step["run"] for step in mac["steps"] if "run" in step]
    assert len(runs) == 2
    assert "scripts/provision_native.py" in runs[0] and "--client all" in runs[0]
    assert "uv build" in runs[0] and "--no-deps --reinstall dist/*.whl" in runs[0]
    assert "scripts/check_native_acceptance.py" in runs[0]
    assert "platform.machine() == 'arm64'" in runs[0]
    prepare = next(
        step for step in mac["steps"] if "scripts/provision_native.py" in step.get("run", "")
    )
    assert prepare["env"] == {"GITHUB_TOKEN": "${{ github.token }}"}
    assert all("env" not in step for step in mac["steps"] if step is not prepare)
    assert "--inside" not in runs[1]  # Runner applies macOS confinement first.
    assert len(acceptance_nodes("claude")) == 4
    assert 'test "$GITHUB_ACTIONS" = true' in runs[0]
    assert 'test "$RUNNER_OS" = macOS' in runs[0]
    assert "127.0.0.1 api.anthropic.com platform.claude.com" in runs[0]
    assert "sudo -n /usr/bin/tee -a /etc/hosts" in runs[0]
    assert "sudo" not in runs[1] and "sysctl" not in runs[0]
    assert mac["steps"][-1]["if"] == "always()"
    artifact = mac["steps"][-1]["with"]
    assert artifact["path"] == "works/reports/macos-native-acceptance-*.json"
    assert artifact["if-no-files-found"] == "error"
    assert mac["timeout-minutes"] >= 6 * 15 + 30
    assert workflow["jobs"]["native-linux"]["timeout-minutes"] >= 10 * 15 + 30
    assert "--case-timeout 900" in runs[1]
    linux_build = [
        step["run"] for step in workflow["jobs"]["native-linux"]["steps"] if "run" in step
    ][0]
    assert "docker build --no-cache" in linux_build


@pytest.mark.parametrize(
    "condition",
    [
        "success",
        "download-fails",
        "checksum-fails",
        "extract-fails",
        "install-fails",
        "binary-fails",
        "closed-stderr",
    ],
)
def test_mac_preparation_installs_prebuilt_at_isolated_consumer_path_and_preserves_failure(
    tmp_path, condition
):
    workflow = json.loads((WORKFLOWS / "ci.yml").read_text())
    script = next(
        step["run"]
        for step in workflow["jobs"]["native-macos"]["steps"]
        if "scripts/provision_native.py" in step.get("run", "")
    )
    assert (
        'sudo -n /usr/bin/install -m 0755 "$harness_tmux_dir/tmux" "/usr/local/bin/tmux"' in script
    )
    assert '"/usr/local/bin/tmux" -V' in script
    assert "GITHUB_PATH" not in script and "export PATH=" not in script
    installed = tmp_path / "installed tools/tmux"
    # Execute the real shell pipeline against a disposable prefix, never the host.
    script = script.replace("/usr/local/bin/tmux", str(installed))
    binary = tmp_path / "tools"
    binary.mkdir()
    log = tmp_path / "calls.jsonl"
    runner = tmp_path / "runner temp"
    private = runner / "git-harness-tmux"
    github_path = tmp_path / "github-path"
    fake = (
        f"#!{sys.executable}\n"
        "import json,os,sys\nfrom pathlib import Path\n"
        "name=Path(sys.argv[0]).name; args=sys.argv[1:]\n"
        "root=Path(os.environ['RUNNER_TEMP'])/'git-harness-tmux'\n"
        "with open(os.environ['COMMAND_LOG'],'a') as f:\n"
        " f.write(json.dumps([name,args,os.environ['PATH']])+'\\n')\n"
        "condition=os.environ['CONDITION']\n"
        "if name=='mkdir':\n"
        " assert args==['-p',str(root)];root.mkdir(parents=True)\n"
        "if name=='curl':\n"
        " assert args==['--fail','--location','--silent','--show-error','--output',"
        "str(root/'tmux.tar.gz'),"
        "'https://github.com/tmux/tmux-builds/releases/download/v3.8/tmux-3.8-macos-arm64.tar.gz']\n"
        " if condition in ('download-fails','closed-stderr'):sys.exit(17)\n"
        " (root/'tmux.tar.gz').write_bytes(b'controlled archive')\n"
        "if name=='shasum':\n"
        " assert args==['-a','256','-c','-']\n"
        " expected='ec926bbf28ddf55d0dc7c9791d43e03e251ddab392d763f7fbb38d4b8408d051'\n"
        " assert sys.stdin.read()==expected+'  '+str(root/'tmux.tar.gz')+'\\n'\n"
        " if condition=='checksum-fails':sys.exit(17)\n"
        "if name=='tar':\n"
        " assert args==['-xzf',str(root/'tmux.tar.gz'),'-C',str(root),'tmux']\n"
        " if condition=='extract-fails':sys.exit(17)\n"
        " target=root/'tmux';target.write_text(Path(sys.argv[0]).read_text());target.chmod(0o755)\n"
        "if name=='tmux':\n"
        " assert Path(sys.argv[0])==Path(os.environ['INSTALLED_TMUX']) and args==['-V']\n"
        " if condition=='binary-fails':sys.exit(17)\n"
        " print('tmux 3.8')\n"
        "if name=='sudo':\n"
        " if args[1]=='/usr/bin/install':\n"
        "  assert args==['-n','/usr/bin/install','-m','0755',str(root/'tmux'),"
        "os.environ['INSTALLED_TMUX']]\n"
        "  if condition=='install-fails':sys.exit(17)\n"
        "  target=Path(args[-1]);target.parent.mkdir(parents=True)\n"
        "  target.write_bytes((root/'tmux').read_bytes());target.chmod(0o755)\n"
        " else:sys.stdin.read()\n"
    )
    for name in ("mkdir", "curl", "shasum", "tar", "uv", "sudo"):
        path = binary / name
        path.write_text(fake)
        path.chmod(0o755)
    if condition == "closed-stderr":
        script = "exec 2>&-\n" + script
    result = subprocess.run(
        ["/bin/bash", "-e", "-o", "pipefail", "-c", script],
        cwd=tmp_path,
        env={
            "PATH": str(binary),
            "COMMAND_LOG": str(log),
            "CONDITION": condition,
            "GITHUB_ACTIONS": "true",
            "GITHUB_PATH": str(github_path),
            "INSTALLED_TMUX": str(installed),
            "RUNNER_OS": "macOS",
            "RUNNER_TEMP": str(runner),
        },
        capture_output=True,
        text=True,
    )
    calls = [json.loads(line) for line in log.read_text().splitlines()]
    diagnostic = result.stdout + result.stderr
    if condition == "success":
        assert result.returncode == 0, result.stderr
        assert "native renderer: phase=complete" in diagnostic and "tmux 3.8" in result.stdout
        assert [row[0] for row in calls] == ["mkdir", "curl", "shasum", "tar", "sudo", "tmux"] + [
            "uv"
        ] * 6 + ["sudo"]
        assert calls[4][1] == [
            "-n",
            "/usr/bin/install",
            "-m",
            "0755",
            str(private / "tmux"),
            str(installed),
        ]
        assert installed.is_file() and installed.stat().st_mode & 0o111
        assert not github_path.exists()
        assert all(row[2] == str(binary) for row in calls)
        provision = next(row[1] for row in calls if "scripts/provision_native.py" in row[1])
        assert provision[-2:] == ["--client", "all"]
    else:
        assert result.returncode == 17
        last = {
            "download-fails": "curl",
            "closed-stderr": "curl",
            "checksum-fails": "shasum",
            "extract-fails": "tar",
            "install-fails": "sudo",
            "binary-fails": "tmux",
        }[condition]
        assert calls[-1][0] == last and not any(row[0] == "uv" for row in calls)
        assert not github_path.exists() and "phase=complete" not in diagnostic
        if condition != "closed-stderr":
            assert "phase=install failed returncode=17" in diagnostic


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
        "from pathlib import Path\n"
        "with open(os.environ['COMMAND_LOG'],'a') as stream: "
        "stream.write(json.dumps(sys.argv[1:])+'\\n')\n"
        "client=sys.argv[sys.argv.index('--client')+1]\n"
        "code=124 if client==os.environ.get('FAILED_CLIENT') else 0\n"
        "report=Path(sys.argv[sys.argv.index('--report')+1]); report.parent.mkdir(exist_ok=True)\n"
        "report.write_text(json.dumps({'exit':code}))\n"
        "raise SystemExit(code)\n"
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
        assert call[:8] == [
            "run",
            "--locked",
            "--no-sync",
            "python",
            "scripts/run_native.py",
            "--case-timeout",
            "900",
            "--manifest",
        ]
        assert call[8] == str(tmp_path / "runner space/git-harness-native/manifest.json")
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
    for client, report in zip(clients, reports, strict=True):
        assert json.loads((tmp_path / report).read_text())["exit"] == (
            124 if client == failed_client else 0
        )


def test_linux_loop_keeps_timeout_report_removes_each_container_and_continues(workspace):
    workflow = json.loads((WORKFLOWS / "ci.yml").read_text())
    script = workflow["jobs"]["native-linux"]["steps"][3]["run"]
    log = workspace.work / "calls.jsonl"
    workspace.executable(
        "docker",
        "\n".join(
            [
                "import json,os,sys",
                "from pathlib import Path",
                "case=os.environ['harness_case']; command=sys.argv[1]",
                "state=Path(case+'.container')",
                "if command=='create':",
                " assert '--case-timeout' in sys.argv and '900' in sys.argv",
                " suite=sys.argv[sys.argv.index('--suite')+1]",
                " assert suite==('foundation' if case.endswith('-version') else "
                "'cycle' if case=='cycle' else 'acceptance')",
                " state.write_text('124' if case=='claude' else '0'); print(case)",
                "elif command=='start':",
                " code=int(state.read_text())",
                " report=Path('reports', 'native-acceptance-'+case+'.json')",
                " report.write_text(json.dumps({'exit':code}))",
                "elif command=='inspect':",
                " if not state.exists(): raise SystemExit(1)",
                " print(state.read_text())",
                "elif command=='rm': state.unlink()",
                "with Path('calls.jsonl').open('a') as f:",
                " f.write(json.dumps([command,case])+'\\n')",
                "raise SystemExit(code if command=='start' else 0)",
            ]
        ),
    )
    result = subprocess.run(
        ["/bin/bash", "-e", "-c", script],
        cwd=workspace.work,
        env={**workspace.environment, "PATH": f"{workspace.bin}:/usr/bin:/bin"},
        capture_output=True,
        text=True,
    )
    assert result.returncode == 1, result.stderr
    calls = [json.loads(line) for line in log.read_text().splitlines()]
    expected = [
        "codex-version",
        "claude-version",
        "opencode-version",
        "pi-version",
        "codex",
        "claude",
        "opencode",
        "pi",
        "antigravity",
        "cycle",
    ]
    assert [case for action, case in calls if action == "start"] == expected
    assert [case for action, case in calls if action == "rm"] == expected
    assert not list(workspace.work.glob("*.container"))
    reports = list((workspace.work / "reports").glob("*.json"))
    assert len(reports) == 10
    assert (
        json.loads((workspace.work / "reports/native-acceptance-claude.json").read_text())["exit"]
        == 124
    )
    assert (
        json.loads((workspace.work / "reports/native-acceptance-cycle.json").read_text())["exit"]
        == 0
    )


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


@pytest.mark.parametrize("exit_code", [0, 1])
@pytest.mark.parametrize("log_kind", ["text", "empty", "missing", "unavailable", "overbound"])
@pytest.mark.parametrize("retention_error", [False, True])
@pytest.mark.parametrize("os_name", ["linux", "darwin"])
def test_cycle_log_survives_existing_wrapper_copy_and_runner_temp_cleanup(
    monkeypatch, tmp_path, capsys, exit_code, log_kind, retention_error, os_name
):
    import shutil
    from types import SimpleNamespace

    from git_harness.session import Target
    from scripts import run_native
    from tests.native.cycle_controller import export_diagnostics

    monkeypatch.chdir(PRODUCT)
    monkeypatch.setattr(run_native, "enable_loopback", lambda: None)
    monkeypatch.setattr(run_native, "verify_isolation", lambda: {})
    monkeypatch.setattr(run_native.sys, "platform", os_name)
    roots = []
    copies = []
    copytree = shutil.copytree

    def retain_copy(source, destination, *args, **kwargs):
        if roots and Path(source) == roots[0]:
            copies.append(Path(destination))
            if retention_error:
                raise PermissionError("controlled retention failure")
        return copytree(source, destination, *args, **kwargs)

    monkeypatch.setattr(shutil, "copytree", retain_copy)

    def pytest_main(arguments):
        assert [arg for arg in arguments if "::" in arg] == integration_nodes()[1:]
        root = Path(arguments[arguments.index("--basetemp") + 1])
        roots.append(root)
        # The existing wrapper copies controlled evidence before its private runtime ends.
        private = root / "private-runtime"
        target = Target(private / "custom/agent.json", private)
        target.runtime_directory.mkdir(parents=True)
        path = target.runtime_directory / "diagnostics.log"
        if log_kind in {"text", "empty"}:
            path.write_text("warning: Codex field Ω\n" if log_kind == "text" else "")
        elif log_kind == "unavailable":
            path.mkdir()
        elif log_kind == "overbound":
            path.write_bytes(b"x" * (2 * 1024 * 1024 + 1))
        controlled = private / "controlled"
        controlled.mkdir()
        export_diagnostics(
            SimpleNamespace(
                target=target, env={}, report={"result": "failed" if exit_code else "passed"}
            ),
            controlled,
        )
        (controlled / "private-controller.json").write_text('{"secret":"PRIVATE_BODY"}')
        evidence = root / "case/cycle-evidence/observations"
        shutil.copytree(controlled, evidence)
        shutil.rmtree(private)
        (root / "casecurrent").symlink_to(root / "case", target_is_directory=True)
        junit = Path(arguments[arguments.index("--junitxml") + 1])
        junit.write_text(
            "<testsuites><testsuite><testcase>"
            + ('<failure message="PRIVATE" />' if exit_code else "")
            + "</testcase></testsuite></testsuites>"
        )
        return exit_code

    monkeypatch.setitem(run_native.sys.modules, "pytest", SimpleNamespace(main=pytest_main))
    manifest = tmp_path / "manifest.json"
    manifest.write_text(
        json.dumps(
            {
                "clients": {"codex": {"version": "controlled", "private": "PRIVATE_CLIENT"}},
                "node": {"version": "controlled", "sha256": "0" * 64, "archive_sha256": "0" * 64},
            }
        )
    )
    output = tmp_path / "report.json"
    assert (
        run_native.main(
            [
                "--inside",
                "--client",
                "codex",
                "--suite",
                "cycle",
                "--manifest",
                str(manifest),
                "--report",
                str(output),
            ]
        )
        == exit_code
    )
    value = json.loads(output.read_text())
    assert value["exit"] == value["failures"] == exit_code
    assert value["failure_facts"] == value["observations"] == []
    diagnostic = value["diagnostics"]
    if log_kind in {"empty", "text"}:
        assert diagnostic["status"] == ("incomplete" if exit_code else "captured")
        assert diagnostic["text"] == ("warning: Codex field Ω\n" if log_kind == "text" else "")
    else:
        assert diagnostic == {"status": log_kind}
    assert "PRIVATE" not in output.read_text()
    assert not roots[0].exists()
    private = output.with_suffix(".private")
    assert copies == ([private] if exit_code else [])
    assert private.exists() is bool(exit_code and not retention_error)
    if private.exists():
        controller = private / "case/cycle-evidence/observations/private-controller.json"
        assert controller.read_text() == '{"secret":"PRIVATE_BODY"}'
    assert ("native evidence retention incomplete: PermissionError" in capsys.readouterr().err) is (
        bool(exit_code and retention_error)
    )


@pytest.mark.parametrize("kind", ["missing", "duplicate", "malformed", "extra", "hash", "oversize"])
def test_cycle_diagnostic_report_rejects_unavailable_or_private_payload(tmp_path, kind):
    from scripts.run_native import cycle_diagnostics

    out = tmp_path / "case/cycle-evidence/observations"
    out.mkdir(parents=True)
    path = out / "diagnostics.json"
    if kind == "missing":
        assert cycle_diagnostics(tmp_path) == {"status": "missing"}
        return
    if kind == "duplicate":
        second = tmp_path / "other/cycle-evidence/observations"
        second.mkdir(parents=True)
        (second / path.name).write_text('{"status":"missing"}')
    if kind == "malformed":
        path.write_text("PRIVATE_NOT_JSON")
    elif kind == "extra":
        path.write_text('{"status":"missing","private":"PRIVATE_BODY"}')
    elif kind == "oversize":
        path.write_bytes(b" " * (6 * 2 * 1024 * 1024 + 1025))
    elif kind == "hash":
        path.write_text(
            json.dumps(
                {
                    "status": "captured",
                    "text": "PRIVATE_BODY",
                    "bytes": 12,
                    "sha256": "0" * 64,
                    "text_sha256": "0" * 64,
                    "text_bytes": 12,
                    "redacted": False,
                }
            )
        )
    else:
        path.write_text('{"status":"missing"}')
    assert cycle_diagnostics(tmp_path) == {
        "status": "overbound" if kind == "oversize" else "unavailable"
    }


@pytest.mark.parametrize("redacted", [False, True])
def test_cycle_log_exact_bound_or_fixture_redaction_remains_reviewable(tmp_path, redacted):
    from types import SimpleNamespace

    from git_harness.session import Target
    from scripts.run_native import cycle_diagnostics
    from tests.native.cycle_controller import DIAGNOSTIC_LIMIT, export_diagnostics

    out = tmp_path / "case/cycle-evidence/observations"
    out.mkdir(parents=True)
    target = Target(tmp_path / "agent.json", tmp_path)
    target.runtime_directory.mkdir()
    text = "warning: FIXTURE_SECRET\n" if redacted else "\n" * DIAGNOSTIC_LIMIT
    (target.runtime_directory / "diagnostics.log").write_text(text)
    export_diagnostics(
        SimpleNamespace(
            target=target, env={"KEY_TOKEN": "FIXTURE_SECRET"}, report={"result": "passed"}
        ),
        out,
    )
    value = cycle_diagnostics(tmp_path)
    assert value["status"] == "captured" and value["redacted"] is redacted
    assert value["text"] == ("warning: [fixture credential]\n" if redacted else text)
    assert "FIXTURE_SECRET" not in json.dumps(value)


@pytest.mark.parametrize("kind", ["directory", "symlink", "fifo", "non-dict", "nested"])
def test_cycle_export_unreadable_payload_never_blocks_or_changes_result(tmp_path, kind):
    import os

    from scripts.run_native import cycle_diagnostics

    out = tmp_path / "case/cycle-evidence/observations"
    out.mkdir(parents=True)
    path = out / "diagnostics.json"
    if kind == "directory":
        path.mkdir()
    elif kind == "fifo":
        os.mkfifo(path)
    elif kind == "symlink":
        private = tmp_path / "private"
        private.write_text('{"status":"captured","text":"PRIVATE"}')
        path.symlink_to(private)
    elif kind == "nested":
        path.write_text("[" * 2000 + "]" * 2000)
    else:
        path.write_text("[]")
    assert cycle_diagnostics(tmp_path) == {"status": "unavailable"}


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
                "clients": {
                    "codex": {
                        "version": "9.4.0",
                        "sha256": "0" * 64,
                        "lock_sha256": "1" * 64,
                        "source": "https://registry.npmjs.org/@openai/codex",
                        "lock_file": "/private/do-not-report",
                    }
                },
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
    assert report["pin"] == {
        "version": "9.4.0",
        "sha256": "0" * 64,
        "lock_sha256": "1" * 64,
        "source": "https://registry.npmjs.org/@openai/codex",
    }
    assert "/private/do-not-report" not in output.read_text()
    assert report["tests"] == report["failures"] == report["exit"] == 1
    assert len(report["failure_facts"]) == 1  # The pytest current alias is not another case.
    assert report["failure_facts"][0]["error_line"] == 386
    assert report["observations"] == [
        {"primary_native_canonical_events": 7, "displayed_trigger_events_not_persisted": 3}
    ]
    assert "PRIVATE" not in output.read_text()
    assert not roots[0].exists()


def test_mac_report_write_failure_keeps_original_runner_error_exit(monkeypatch, tmp_path, capsys):
    from scripts import run_native

    class Processes:
        def __init__(self, workspace):
            pass

        def capture(self, arguments, *, timeout=None):
            raise subprocess.TimeoutExpired(arguments, 1134, output=b"PRIVATE_PARTIAL")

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


def test_latest_release_auth_is_confined_to_data_only_build_steps():
    workflow = json.loads((WORKFLOWS / "ci.yml").read_text())
    for name in ("native-linux", "native-macos"):
        job = workflow["jobs"][name]
        assert "GITHUB_TOKEN" not in job.get("env", {})
        steps = [step for step in job["steps"] if "run" in step]
        prepare, execute = steps
        assert prepare["env"] == {"GITHUB_TOKEN": "${{ github.token }}"}
        assert "env" not in execute and "GITHUB_TOKEN" not in execute["run"]
        if name == "native-linux":
            assert "--secret id=github_token,env=GITHUB_TOKEN" in prepare["run"]
            assert "--build-arg GITHUB_TOKEN" not in prepare["run"]
    dockerfile = (PRODUCT / "tests/native/Dockerfile.foundation").read_text()
    assert (
        "RUN --mount=type=secret,id=github_token .venv/bin/python scripts/provision_native.py"
        in dockerfile
    )
    assert "ENV GITHUB_TOKEN" not in dockerfile and "ARG GITHUB_TOKEN" not in dockerfile
