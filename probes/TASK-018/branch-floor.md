# TASK-018 branch-floor boundary verification

Developer/1, 2026-11-27, safe boundary after TASK-009 review submission.

The existing `scripts/report_ci.py` CLI rejects 84.99% actual branch coverage,
accepts exactly 85.00% and accepts 85.01%. Each synthetic fixture deliberately
reports 99.99% combined coverage so that value cannot hide a branch-floor failure.
The workflow and report gate were not changed. Three parameter cases were added
to `works/tests/unit/test_ci_release.py` and all 14 CI/release unit checks pass.
Ruff, formatting and `git diff --check` also pass. No real CI or publication was
started for this test-only verification.

Reproduce from `works/`:

```sh
uv run --locked pytest -q --no-cov tests/unit/test_ci_release.py
uv run --locked ruff check src tests scripts
uv run --locked ruff format --check src tests scripts
```

[Results](branch-floor-verification.json), [test output](branch-floor-tests.log).
TASK-018 remains open. This checks the existing deterministic threshold only;
it does not satisfy missing native/all-route, hosted-runner or owner release gates.
