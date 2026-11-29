# TASK-014 exact missing-source restore

FEATURE-005 R4/R5 requires restoring a missing native transcript from canonical
history to a fresh SID. Source preparation found FileNotFound escaped Pi cold
reads, so actual Core synchronization could not perform that required restore.
Manager confirmed this minimal correction within existing scope.

Public Pi reads now report MissingHistory only for the exact validated captured
origin after positive end of its requested owner or approved captured backend.
Live/unresolved origins stay HistoryConflict. Former ownerless contexts may read
their exact unchanged full checkpoint using explicit cursor and positive backend
death; this supplies no current view, cleanup or replacement inactivity authority.
No common API, store, dependency, native process or inferred file-only backend.

The real-Core regression checkpoints A, ends its owned Python fixture process,
checks ownerless cold read, preserves A's original bytes at a fixture-only path,
then performs actual synchronize(harness="pi"). Core publishes fresh B through
the public registry adapter, validates prefix/context, and reuses B on repetition.
A bytes remain preserved, original path stays missing, and no SDK calls occur
during cold restore. Separate live/unknown missing-file cases remain conflicts.

From works/:

```sh
uv run --locked pytest -q --no-cov tests/unit/test_pi_managed.py tests/unit/test_pi_storage.py tests/unit/test_pi_native.py tests/unit/test_pi_read_context.py tests/unit/test_pi_registration.py tests/integration/test_pi_cold_checkpoint.py tests/integration/test_pi_import_selection.py tests/integration/test_pi_public.py tests/integration/test_probe_selection.py
```

Evidence: missing-source-focused.log. Ruff check passes. No native Pi/SDK/model
execution; final full/package cohort and finite native driver preflight remain.

## M1 correction

Reviewer reproduced socket ENOENT followed by owner death with the exact native
transcript still present. Original21a6c3b incorrectly returned MissingHistory.
Correction re-attests the validated captured transcript path with lstat before
classifying absence; an existing transcript after socket loss is HistoryConflict.
Regression includes an actual additional native user record as unsynced suffix,
preserves every byte, and simulates the live-to-ended transition during exchange.
113focused checks pass in missing-source-r1-suffix-focused.log. Genuine Core
restore/reuse and ownerless cold read still pass. Prior2567Mac/Linux full/package
cohort predates M1 correction and remains qualified, not current acceptance.
