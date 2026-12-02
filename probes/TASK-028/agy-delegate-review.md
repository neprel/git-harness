# TASK-028 Darwin delegate and passive source consultation

Reviewer: reviewer/1. Date: 2026-12-02.
Exact source: `f53cf02f93c2e8dbb7386c04540f52c61bc2f3f3`.
Baseline: `f4218e03b48e3c33eafc496faa2c6cf4e71d052b`.

Qualified SOURCE/CONTROLS PASS. The definite Darwin memfd omission is corrected.
No concrete source blocker found to manager's next bounded two-case hosted run.
This is partial consultation, not whole TASK-028 or macOS native acceptance.

## Independent verification

An isolated archive of the exact source passed **267 controls in8.17s**. From works/:

```
uv run --locked pytest -o addopts= -q tests/unit/test_antigravity_integration.py tests/unit/test_antigravity_native.py tests/unit/test_antigravity_acceptance_protocol.py tests/unit/test_antigravity_registration.py tests/unit/test_antigravity_delivery.py tests/unit/test_native_isolation.py
```

[Raw controls](agy-delegate-review-controls.log), [scope and export facts](agy-delegate-review.json).
Six-file Ruff check/format passed. The actual local Darwin Python/shell subprocess
uses the unmodified product delegate without injecting memfd APIs. It preserves
exact binary stdin including NUL, stdout, sentinel environment and PID across
exec; the dedicated private TMPDIR is empty afterwards. This is Python/shell
OS evidence, not a coding client or hosted Intel native result.

Darwin TemporaryFile writes and rewinds the input, dup2s its descriptor onto stdin,
then closes the original unlinked temporary descriptor before the unchanged shell
exec. Empty command behavior stays unchanged. Independent whole registration.py
AST comparison equals baseline after removing only the Darwin branch/import and
restoring its description; the Linux memfd body is identical.

Pre-send observations contain only fixed stage/error integers and a snapshot of
the existing budget's expiry. They add no selected-model read, process lookup,
catalog/SEND request or retry. Existing ConfiguredSend started/confirmed values,
catch conditions and all admission/uncertainty decisions are preserved. Whole
native.py AST reversal of these passive additions equals baseline. Controls cover
catalog/selection/owner/input failures, existing error/budget categories, silent
success, silence after possible admission and diagnostic write failure preserving
the original result. Private models/messages/credentials/addresses/error text
are not printed or exported by these facts.

The controller reads those fixed categories from the already captured stderr,
then parses the final public reason line. It summarizes only existing callback
facts from status.stderr. Counts plus the last failed callback (or last callback
if none failed) are cached evidence, not current-state or fresh admission proof.
Unknown classes/sites map fixed fallback codes. Budget-expired indicates the
snapshot at refusal; it does not locate which earlier operation consumed time.

An independent replay through record_failure of the prior actual delivery
observation plus all new scalar fields encoded1654 bytes, below the unchanged
2048-byte limit. No raw callback symbols, buffers, model IDs or addresses export.
Main assertions, if/while predicates and existing functional calls/arguments are
AST-identical; workflows are byte-identical. All2/5/45/60 bounds, owner/hash/cwd,
busy/Stop/context/history/loss, request limits and normal cleanup remain intact.

## Qualifications

Run46874694907 remains FAILED2/2: guard9 establishes its first-response barrier
expiry, while unavailable/current-model-unverified still collapsed multiple
pre-SEND paths. Checkpoint lacked registration/probe at failure. The memfd defect
occurs during delegation after the observation/registration attempt, so fixing it
alone does not prove that missing-registration cause or full old timing chain.
These controls do not establish any new native delivery/checkpoint success.

Earlier failures, artifact identity and source consultations remain historical.
Reviewer made no product edit, local native/client/version/help invocation,
user-profile access, paid inference, hosted dispatch, push, release build,
publication or account action. No framework, new requirement or standalone
preflight gate introduced. TASK-028 stays in work with developer/1 pending actual
all-five/shared-cycle evidence and whole-task review-queue submission;016 held.
