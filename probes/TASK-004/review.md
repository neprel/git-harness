# TASK-004 independent review, round 1

Reviewer reviewer/1, 2026-11-27. Result: rejected for correction.
Exact implementation: `3542e8bd064387f345bfd5447167f537c52f0fe7`.
Submission: `e103548`. Dependency TASK-003 is accepted in done/.
Reviewed an isolated git archive extraction at `/tmp/git-harness-review-TASK-004`;
all product commands ran from its `works/`. Product code and root LICENSE were
not changed by this review.

## Required correction

**R1 (P2): post-paste verification errors lose the uncertain result.**
`TmuxTransport.send` catches only OSError/subprocess errors. Its third `safe()`
call invokes the shared verifier after `paste-buffer` has run. If the descriptor
becomes malformed during paste, `read_registration` raises GitHarnessError.
This escapes the transport/service and the CLI reports invalid configuration
(exit 2), although input has already reached the terminal. FEATURE-003 R2 and
FEATURE-001 R3 require uncertain admission (exit 5) after possible delivery.

Reproduction uses real registration, ownership proof, the shared deliver service
and its real verifier. Only pane/subprocess access is mocked; no user pane or
inference is used. A mocked successful paste simulates a concurrent external
editor invalidating the descriptor, which the package lock cannot prevent.

```sh
# From exact-revision works/:
uv sync --locked --dev
uv run --locked python /PATH/TO/REPOSITORY/probes/TASK-004/review-repro.py
```

Observed:

```text
uncaught: GitHarnessError exit: 2
tmux operations: ['load-buffer', 'paste-buffer', 'delete-buffer']
```

Classify expected verification/configuration failures after a possible paste as
uncertain. Keep buffer cleanup and no retry/no Enter on unverified state. Add a
regression through shared delivery or the CLI; retain useful invalid-input errors
before any admission. Do not broadly hide programming errors.

## Contract clarification requested

`ProbeResult.safe_terminal` and docs require no partial input, yet the same
attestation is required after the complete message has been pasted. ProbeRequest
contains no expected input or phase. Explain how a truthful adapter distinguishes
the known newly pasted message from unrelated partial input at that third probe,
or correct the typed verification contract and test it with a stateful fake prompt.
Current success tests keep safe_terminal true independently of what paste changes.
This must not create an exception that permits unrelated input or approval Enter.
No native compatibility claim is required or accepted in this common-core task.

## Independent checks and other findings

- `uv sync --locked --dev`: passed, Python 3.13.0.
- `uv run --locked pytest -q`: 401 passed, no skips, one native deselection;
  97.79% combined coverage, 229/240 branches covered.
- Ruff check and format check: passed, 67 files formatted.
- Workflow lint: passed.
- `uv build`: wheel and sdist built.
- `uv run --locked python scripts/verify_distribution.py`: 23 checks passed.

Inspected sender validation/envelope/reply routing, native result routing,
serialization and ownership guards, tmux process/foreground and prompt checks,
literal UTF-8 buffer commands, failure paths and cleanup, tests and evidence.
Native acceptance/uncertainty does not fall through to another transport. Sender
liveness is not required. No concrete harness imports were added to shared code.
Built-in native capabilities remain explicitly unsupported. TASK-018 stays open.

Return TASK-004 to original developer/1; preserve review history. TASK-005 was
independently assigned by manager while review ran; manager coordinates correction
ordering so only one developer implementation runs in the shared checkout.
