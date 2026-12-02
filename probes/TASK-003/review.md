# TASK-003 independent review, round 1

Reviewer: reviewer/1. Date: 2026-11-27. Result: rejected for correction.
Implementation: `d698f1a08e9484e72a6a8e82ae463ba2332ed961`.
Submission: `32fdce2`. Reviewed an isolated `git archive` extraction at
`/tmp/git-harness-review-TASK-003`; all product commands ran from its `works/`.
No product files or root LICENSE were changed by this review.

## Required corrections

1. **R1, target launch directory (P1).** In `session.py:resolve_target`, the
   directory branch always returns `Target(path, source)`. Passing
   `PROJECT/.harness` resolves the correct descriptor but sets the native launch
   directory to `PROJECT/.harness`; FEATURE-002 R1 requires the parent of the
   configured session directory for conventional registrations. Custom names
   have the same defect. This can reject valid discovery evidence and makes
   subsequent launch operations use the registration directory. Resolve these
   conventional directory targets to `PROJECT`, preserve the explicit-file
   rule, correct `docs/registration.md`, and test both default/custom directory
   target forms and their discovery launch directory.
2. **R2, malformed selected harness record (P2).** `read_registration` accepts
   `{"agent_id":"a","harness":"tmux","tmux":{"pane_id":"%1"}}`, although
   the selected harness must have a nonempty `session_id`. `check --json` then
   raises an uncaught `KeyError: 'session_id'` in `native_session`, rather than
   returning invalid configuration with the common stderr error. Validate the
   selected session ID independently of the tmux endpoint record; add a CLI
   regression check. This is invalid input, not an unsupported native adapter.
3. **Evidence metadata.** `verification.json` reports Python 3.9.6, while its
   referenced test log reports Python 3.12.13. Correct metadata to identify the
   actual test interpreter and explain the erroneous system-Python collection.
   Independent review used Python 3.13.0. Preserve prior review history.

Reproduce the product defects from an exact-revision `works/` directory:

```sh
uv sync --locked --dev
uv run --locked python /PATH/TO/REPOSITORY/probes/TASK-003/review-repro.py
```

Observed output:

```text
directory=.harness; expected launch=PROJECT; actual=.harness
directory=custom-state; expected launch=PROJECT; actual=custom-state
malformed selected harness: uncaught KeyError: 'session_id'
```

## Independent verification

- `uv sync --locked --dev`: passed, Python 3.13.0.
- `uv run --locked pytest -q`: 356 passed, 1 native deselected, no skips;
  98.97% combined coverage; 176/180 branches covered.
- `uv run --locked ruff check src tests scripts`: passed.
- `uv run --locked python scripts/lint_workflows.py`: passed.
- `uv build`: wheel and sdist built.
- `uv run --locked python scripts/verify_distribution.py`: 23 checks passed.
- Inspected target, descriptor, discovery, ownership, lock and atomic publication
  code, command boundaries, synthetic coverage and submitted probe evidence.
  Preservation of other native IDs, same-runtime labels, stale-process guards,
  and unknown/read-only check behavior have passing tests. The missing native
  adapters are explicitly scoped to subsequent tasks; TASK-018 remains open.

Return TASK-003 to developer/1. Acceptance remains pending.
