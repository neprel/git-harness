# Pi former-origin source correction

The minimum Pi-only correction reconstructs the read locator for an ownerless,
endpoint-free, unenrolled, invocation-free and history-path-free NativeSession.
It extracts the canonical launch directory from unchanged captured context,
validates the complete context with unchanged strict decode, and passes the
locator through existing read logic. Missing context follows existing refusal;
malformed fields never use caller defaults. Owner/endpoint/enrollment/invocation/
explicit-path bindings retain strict mismatch rejection. No other operation calls
this helper. No common interface/schema/store/native JSON parsing is changed.

Requirement/reviewer mapping: FEATURE005R4/R5/R7 and
native-preflight-review/former-origin-assessment.md. Source proof before:
remaining-b-origin-repro.log; corrected driver regression after:
remaining-b-origin-after.log. These are source-only; no native calls.

135 focused checks pass (former-origin-focused.log), including reusable product
Core restore/registerB/newturn tests in works/tests/integration/test_pi_cold_checkpoint.py,
23 added context/locator checks, existing backend live/unknown/malformed tests,
prefix/cursor/absence checks, selection and driver tests. Both distinct-cwd
control and registered-B source cases pass. Ruff check/format pass.

Commands from works/:

```sh
uv run --locked pytest -q --no-cov tests/unit/test_pi_read_context.py tests/unit/test_pi_managed.py tests/unit/test_pi_storage.py tests/integration/test_pi_cold_checkpoint.py tests/integration/test_pi_import_selection.py ../probes/TASK-014/test_remaining_b_source.py
```

The source repro initially had additional synthetic SDK agent_directory and
assistant message completion metadata omissions beyond the first failing A
origin. These test-only omissions were corrected against the pinned codec's
required shape; no product checks were weakened. Product integration regressions
reuse these valid synthetic records without probe dependencies.

This is component source submission, not complete TASK014/capability acceptance.
No full cohort/package build or new native scope yet. Old wheel9f/product2eda79b
and failed bundle remain unchanged. Active source test changed, so old native
preflight hashes are historical and must be refrozen only after source review
and rebuilt artifacts. Native B prior-context/newturn evidence is accepted;
remaining canonical reconciliation/no-op/finalizer synchronization can use its
preserved bytes; no extra model reply is assumed necessary or authorized.
