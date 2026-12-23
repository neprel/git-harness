"""Release uses one trusted exact-commit result and never hides a newer failure."""

import copy

import pytest

from scripts import verify_release as gate

pytestmark = pytest.mark.unit
SHA = "a" * 40
REPO = "neprel/git-harness"


@pytest.fixture
def api(monkeypatch):
    run = dict(
        id=23,
        run_number=7,
        run_attempt=2,
        event="push",
        head_branch="main",
        head_sha=SHA,
        workflow_id=11,
        path=".github/workflows/ci.yml",
        repository={"full_name": REPO},
        head_repository={"full_name": REPO},
        status="completed",
        conclusion="success",
    )
    jobs = [
        dict(
            name=name,
            run_id=23,
            run_attempt=2,
            head_sha=SHA,
            status="completed",
            conclusion="success",
        )
        for name in sorted(gate.REQUIRED_CI_JOBS)
    ]
    state = dict(
        runs=[run],
        jobs=jobs,
        reads=[],
        mutate=None,
        workflow=dict(id=11, path=".github/workflows/ci.yml", state="active"),
    )

    def read(url):
        state["reads"].append(url)
        if url.endswith("/actions/workflows/ci.yml"):
            return copy.deepcopy(state["workflow"])
        if "/runs?" in url:
            return dict(total_count=len(state["runs"]), workflow_runs=copy.deepcopy(state["runs"]))
        assert "/actions/runs/23/jobs?filter=all&per_page=100&page=" in url
        page = int(url.rsplit("=", 1)[1])
        result = dict(
            total_count=len(state["jobs"]),
            jobs=copy.deepcopy(state["jobs"][(page - 1) * 100 : page * 100]),
        )
        if state["mutate"]:
            state["mutate"]()
        return result

    monkeypatch.setattr(gate, "read_json", read)
    return state


@pytest.mark.parametrize("event", ["push", "workflow_dispatch"])
def test_latest_current_attempt_with_every_required_job_is_reused(api, event):
    api["runs"][0]["event"] = event
    assert gate.verify_ci(REPO, "main", SHA) == {
        "ci_run_id": 23,
        "ci_run_attempt": 2,
        "commit": SHA,
    }
    assert len(api["reads"]) == 4
    assert all("status=" not in url for url in api["reads"])


@pytest.mark.parametrize(
    "status,conclusion",
    [
        ("queued", None),
        ("in_progress", None),
        ("completed", "failure"),
        ("completed", "skipped"),
        ("completed", "cancelled"),
    ],
)
def test_newer_manual_blocks_older_green_push(api, status, conclusion):
    newer = {
        **api["runs"][0],
        "id": 24,
        "run_number": 8,
        "event": "workflow_dispatch",
        "status": status,
        "conclusion": conclusion,
    }
    api["runs"].append(newer)
    with pytest.raises(ValueError, match="latest exact-commit"):
        gate.verify_ci(REPO, "main", SHA)
    assert len(api["reads"]) == 2


@pytest.mark.parametrize(
    "field,value",
    [
        ("event", "pull_request"),
        ("head_branch", "other"),
        ("head_sha", "b" * 40),
        ("workflow_id", 12),
        ("path", ".github/workflows/other.yml"),
        ("repository", {"full_name": "other/repo"}),
        ("head_repository", {"full_name": "foreign/fork"}),
    ],
)
def test_ineligible_sources_cannot_substitute_for_required_ci(api, field, value):
    api["runs"][0][field] = value
    with pytest.raises(ValueError, match="no trusted"):
        gate.verify_ci(REPO, "main", SHA)


def test_missing_ci_is_refused(api):
    api["runs"].clear()
    with pytest.raises(ValueError, match="no trusted"):
        gate.verify_ci(REPO, "main", SHA)


@pytest.mark.parametrize(
    "kind",
    ["missing", "duplicate", "skipped", "failed", "cancelled", "pending", "sha", "run", "retired"],
)
def test_successful_run_cannot_hide_missing_or_invalid_required_job(api, kind):
    if kind == "missing":
        api["jobs"].pop()
    elif kind == "duplicate":
        api["jobs"][0] = api["jobs"][1]
    else:
        field, value = {
            "skipped": ("conclusion", "skipped"),
            "failed": ("conclusion", "failure"),
            "cancelled": ("conclusion", "cancelled"),
            "retired": ("name", "Portable macos-15 Python 3.11"),
            "pending": ("status", "queued"),
            "sha": ("head_sha", "b" * 40),
            "run": ("run_id", 24),
        }[kind]
        api["jobs"][0][field] = value
    with pytest.raises(ValueError, match="required CI job"):
        gate.verify_ci(REPO, "main", SHA)


@pytest.mark.parametrize("change", ["attempt", "newer", "pending"])
def test_run_is_rechecked_after_jobs_to_refuse_rerun_or_newer_run_race(api, change):
    def mutate():
        if change == "attempt":
            api["runs"][0]["run_attempt"] += 1
        elif change == "newer":
            api["runs"].append({**api["runs"][0], "id": 24, "run_number": 8})
        else:
            api["runs"][0].update(status="queued", conclusion=None)

    api["mutate"] = mutate
    with pytest.raises(ValueError, match="changed|not succeeded"):
        gate.verify_ci(REPO, "main", SHA)


def test_manual_main_records_verified_ci_without_publishing_account_reads(
    api, tmp_path, monkeypatch, capsys
):
    (tmp_path / "pyproject.toml").write_text('[project]\nname="git-harness"\nversion="1.0.0"\n')
    monkeypatch.chdir(tmp_path)
    for key, value in dict(
        GITHUB_SHA=SHA,
        GITHUB_EVENT_NAME="workflow_dispatch",
        GITHUB_REF="refs/heads/main",
        GITHUB_REPOSITORY=REPO,
        DEFAULT_BRANCH="main",
    ).items():
        monkeypatch.setenv(key, value)
    monkeypatch.setattr(gate, "verify_repository", lambda *args, **kwargs: None)
    assert gate.main() == 0
    import json

    assert json.loads(capsys.readouterr().out) == {
        "ci_run_id": 23,
        "ci_run_attempt": 2,
        "commit": SHA,
        "version": "1.0.0",
        "mode": "build-only",
    }
    assert len(api["reads"]) == 4
    assert all("/actions/" in url for url in api["reads"])


def test_ci_run_pagination_cannot_hide_newest_failure(monkeypatch):
    reads = []

    def read(url):
        reads.append(url)
        if url.endswith("ci.yml"):
            return dict(id=11, path=".github/workflows/ci.yml", state="active")
        assert "/runs?" in url
        page = int(url.rsplit("=", 1)[1])
        run = dict(
            id=23,
            run_number=page,
            run_attempt=1,
            event="workflow_dispatch",
            head_branch="main",
            head_sha=SHA,
            workflow_id=11,
            path=".github/workflows/ci.yml",
            repository={"full_name": REPO},
            head_repository={"full_name": REPO},
            status="completed",
            conclusion="success" if page == 1 else "failure",
        )
        return dict(total_count=2, workflow_runs=[run])

    monkeypatch.setattr(gate, "read_json", read)
    with pytest.raises(ValueError, match="latest exact-commit"):
        gate.verify_ci(REPO, "main", SHA)
    assert len(reads) == 3


def test_partial_rerun_reuses_carried_successes_without_reexecuting_all_jobs(api):
    for job in api["jobs"][:-1]:
        job["run_attempt"] = 1
    api["jobs"].append({**api["jobs"][-1], "run_attempt": 1, "conclusion": "failure"})
    assert gate.verify_ci(REPO, "main", SHA)["ci_run_attempt"] == 2


@pytest.mark.parametrize(
    "status,conclusion",
    [
        ("completed", "failure"),
        ("completed", "skipped"),
        ("queued", None),
    ],
)
def test_newer_job_replacement_blocks_carried_green_even_if_run_summary_is_green(
    api, status, conclusion
):
    previous = {**api["jobs"][0], "run_attempt": 1}
    api["jobs"][0].update(status=status, conclusion=conclusion)
    api["jobs"].append(previous)
    with pytest.raises(ValueError, match="effective latest"):
        gate.verify_ci(REPO, "main", SHA)


@pytest.mark.parametrize("execution", [None, 0, 3, True])
def test_missing_or_foreign_job_attempt_is_not_accepted(api, execution):
    api["jobs"][0]["run_attempt"] = execution
    with pytest.raises(ValueError, match="foreign or ambiguous"):
        gate.verify_ci(REPO, "main", SHA)


@pytest.mark.parametrize("failed", [False, True])
def test_effective_job_selection_reads_all_pages_before_deciding(api, failed):
    original = api["jobs"]
    attempts = 100 // len(original) + 1
    api["runs"][0]["run_attempt"] = attempts
    api["jobs"] = [
        {**job, "run_attempt": attempt} for attempt in range(1, attempts + 1) for job in original
    ]
    if failed:
        api["jobs"][-1]["conclusion"] = "failure"
        with pytest.raises(ValueError, match="effective latest"):
            gate.verify_ci(REPO, "main", SHA)
    else:
        assert gate.verify_ci(REPO, "main", SHA)["ci_run_attempt"] == attempts
    assert any("jobs?filter=all&per_page=100&page=2" in url for url in api["reads"])


@pytest.mark.parametrize("workflow_state", ["disabled_manually", "disabled_inactivity"])
def test_disabling_workflow_after_success_does_not_add_a_release_gate(api, workflow_state):
    api["workflow"]["state"] = workflow_state
    assert gate.verify_ci(REPO, "main", SHA)["ci_run_id"] == 23


@pytest.mark.parametrize("field,value", [("id", 12), ("path", ".github/workflows/foreign.yml")])
def test_disabled_workflow_still_requires_exact_workflow_identity(api, field, value):
    api["workflow"].update(state="disabled_manually")
    api["workflow"][field] = value
    with pytest.raises(ValueError, match="identity|no trusted"):
        gate.verify_ci(REPO, "main", SHA)
