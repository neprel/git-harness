"""Validate release identity and owner-controlled safeguards; never publishes."""

import json
import os
import re
import subprocess
import tomllib
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen

REQUIRED_CI_JOBS = {
    "Workflow lint",
    "Native Linux all five and one shared cycle",
    "Native macOS all five and one shared cycle",
    *(
        f"Portable {platform} Python {version}"
        for platform in ("ubuntu-latest", "macos-15-intel")
        for version in ("3.11", "3.12", "3.13")
    ),
    *(f"Native versions {client}" for client in ("codex", "claude", "opencode", "pi")),
}


def verify_ci(repository: str, branch: str, sha: str) -> dict:
    """Reuse the latest exact-commit CI result, including its current attempt."""
    api = f"https://api.github.com/repos/{repository}"
    workflow = read_json(f"{api}/actions/workflows/ci.yml")
    if workflow["path"] != ".github/workflows/ci.yml" or workflow["state"] != "active":
        raise ValueError("required CI workflow is not active")
    query = f"branch={quote(branch, safe='')}&head_sha={sha}&per_page=100"

    def latest():
        runs = []
        page = 1
        while True:
            result = read_json(f"{api}/actions/workflows/ci.yml/runs?{query}&page={page}")
            runs.extend(result["workflow_runs"])
            if len(runs) == result["total_count"]:
                break
            if not result["workflow_runs"] or len(runs) >= 1000:
                raise ValueError("CI run listing is incomplete")
            page += 1
        eligible = [
            run
            for run in runs
            if run["event"] in {"push", "workflow_dispatch"}
            and run["head_branch"] == branch
            and run["head_sha"] == sha
            and run["workflow_id"] == workflow["id"]
            and run["path"] == workflow["path"]
            and run["repository"]["full_name"] == repository
            and run["head_repository"]["full_name"] == repository
        ]
        if not eligible:
            raise ValueError("no trusted default-branch CI run for the release commit")
        run = max(eligible, key=lambda value: value["run_number"])
        if run["status"] != "completed" or run["conclusion"] != "success":
            raise ValueError("latest exact-commit CI run has not succeeded")
        return run

    run = latest()
    run_id, attempt = run["id"], run["run_attempt"]
    jobs, page, count = [], 1, None
    while True:
        result = read_json(f"{api}/actions/runs/{run_id}/jobs?filter=all&per_page=100&page={page}")
        if count is not None and count != result["total_count"]:
            raise ValueError("CI job listing changed during verification")
        count = result["total_count"]
        jobs.extend(result["jobs"])
        if len(jobs) == count:
            break
        if not result["jobs"] or len(jobs) > count:
            raise ValueError("CI job listing is incomplete")
        page += 1
    effective, executions = {}, set()
    for job in jobs:
        name, execution = job["name"], job["run_attempt"]
        if (
            job["run_id"] != run_id
            or job["head_sha"] != sha
            or name not in REQUIRED_CI_JOBS
            or type(execution) is not int
            or not 1 <= execution <= attempt
            or (name, execution) in executions
        ):
            raise ValueError("required CI job identity is foreign or ambiguous")
        executions.add((name, execution))
        if name not in effective or execution > effective[name]["run_attempt"]:
            effective[name] = job
    if set(effective) != REQUIRED_CI_JOBS or any(
        job["status"] != "completed" or job["conclusion"] != "success" for job in effective.values()
    ):
        raise ValueError("every required CI job's effective latest result must succeed")
    current = latest()
    if (current["id"], current["run_attempt"]) != (run_id, attempt):
        raise ValueError("CI run changed during verification")
    return {"ci_run_id": run_id, "ci_run_attempt": attempt, "commit": sha}


def release_identity(event: str, ref: str, sha: str, version: str) -> bool:
    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        raise ValueError("release commit must be a complete commit SHA")
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError("only stable X.Y.Z releases are configured")
    if event in {"workflow_dispatch", "pull_request"}:
        return False
    if event != "push" or ref != f"refs/tags/v{version}":
        raise ValueError("release tag must exactly match the package version")
    if version == "1.0.0":
        raise ValueError("the owner publishes initial 1.0.0 manually from build-only artifacts")
    return True


def read_json(url: str):
    request = Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "git-harness-release-check",
        },
    )
    with urlopen(request) as response:
        return json.load(response)


def verify_owner_guards(branch: dict, environment: dict, policies: dict) -> None:
    if not branch.get("protected"):
        raise ValueError("owner must protect the default branch before publication")
    if any(
        rule.get("type") == "required_reviewers" for rule in environment.get("protection_rules", [])
    ):
        raise ValueError("automatic pypi publication must not require environment review")
    if environment.get("can_admins_bypass") is not False:
        raise ValueError(
            "pypi environment must retain deployment restrictions without admin bypass"
        )
    restriction = environment.get("deployment_branch_policy") or {}
    entries = policies.get("branch_policies", [])
    if (
        not restriction.get("custom_branch_policies")
        or not entries
        or any(
            p.get("type") != "tag" or p.get("name") not in {"v*", "v[0-9]*.[0-9]*.[0-9]*"}
            for p in entries
        )
    ):
        raise ValueError("pypi environment must restrict deployment to version tags")


def verify_repository(sha: str, branch: str, *, tagged: bool) -> None:
    def git(*args):
        return subprocess.check_output(["git", *args], text=True).strip()

    if git("rev-parse", "HEAD") != sha:
        raise ValueError("checkout does not match the tested release commit")
    if tagged:
        git("check-ref-format", "--branch", branch)
        git("fetch", "--no-tags", "origin", f"+refs/heads/{branch}:refs/remotes/origin/{branch}")
        git("merge-base", "--is-ancestor", sha, f"refs/remotes/origin/{branch}")


def main():
    project = tomllib.loads(Path("pyproject.toml").read_text())["project"]
    version = project["version"]
    if project["name"] != "git-harness":
        raise ValueError("distribution name changed; owner review is required")
    sha = os.environ["GITHUB_SHA"]
    tagged = release_identity(
        os.environ["GITHUB_EVENT_NAME"], os.environ["GITHUB_REF"], sha, version
    )
    repository = os.environ["GITHUB_REPOSITORY"]
    if repository != "neprel/git-harness":
        raise ValueError("release repository does not match the owner configuration")
    branch = os.environ["DEFAULT_BRANCH"]
    verify_repository(sha, branch, tagged=tagged)
    ci = verify_ci(repository, branch, sha)
    if tagged:
        api = f"https://api.github.com/repos/{repository}"
        verify_owner_guards(
            read_json(f"{api}/branches/{quote(branch, safe='')}"),
            read_json(f"{api}/environments/pypi"),
            read_json(f"{api}/environments/pypi/deployment-branch-policies"),
        )
        try:
            read_json(f"https://pypi.org/pypi/git-harness/{version}/json")
        except HTTPError as exc:
            if exc.code != 404:
                raise
        else:
            raise ValueError("release version already exists on PyPI; refusing replacement")
    print(json.dumps({**ci, "version": version, "mode": "tag-release" if tagged else "build-only"}))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, KeyError, OSError, subprocess.SubprocessError) as exc:
        raise SystemExit(f"release_gate_failed: {exc}") from exc
