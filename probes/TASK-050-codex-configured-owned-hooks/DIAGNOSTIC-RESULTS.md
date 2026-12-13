# TASK050 three-file diagnostic-only readiness

Developer/1. Manager approved the exact three paths proposed in HOSTED-FAILURE-DIAGNOSIS.md. Implemented against HEAD29aaaec546550c7c6e5b8a88d906d58d384a606f / source04431e37. New canonical440 manifest: **25f05cc907c267bad987fad652f043a00951ce17e85e7085605601287cf404c0**. No commit/index operation. Task WORK; this is a request for independent narrow review, not acceptance.

## Changes

- Existing Antigravity postspawn eight-fault unit test now records fixed cleanup-operation attempts before each real call and finite exception-class identifiers, re-raising the same caught error. Existing assertions attach those receipts. Wait attempt count is recorded before original_wait rather than after it. Expected diagnostic strings, actual process operations, injected faults, uncertainty translation, no-retry assertion and production deadlines are unchanged. Exception messages, argv, paths and payloads are not part of the new receipt.
- Existing Codex View.finish adds three fixed marker flags and observed/unknown sticky Start/End codes to existing report.failure_observation immediately before the unchanged three-marker rejection. Code values are strict integers0..255; missing/unreadable/malformed event data remains unknown, missing dictionary entries are seen=false/code=null, invalid types/codes are not promoted to success. Expected file/read/JSON errors do not replace the original marker failure. No additional hook invocation or callback instrumentation is introduced.
- Existing Codex progress unit home executes the actual finish method up to its unchanged hook predicate. Eight new cases cover the three rejected markers, missing/invalid/unexpected observer data, rejected Boolean/out-of-range codes, and the no-marker path. Facts pass through existing record_failure into existing native-failure.json with exact safe Boolean/integer/null values; private transcript/command/exception strings are absent. No shared schema/exporter or runtime artifact change was needed.

## Checks and exact scope

One authorized unit execution: **74 passed in0.93s**,8 existing Antigravity fault cases +66 Codex progress cases, zero failures/errors/skips. Ruff check, Ruff format check and git diff whitespace check pass on the three paths. See diagnostic-checks.json, diagnostic-unit.xml and four diagnostic logs.

diagnostic-source.json freezes all440 source hashes and the exact three changed paths; diagnostic-source.patch is the exact delta from HEAD. Other437 source files, all runtime package code, shared native isolation/projection, configuration/docs/version/dependencies/workflows are unchanged. Index is empty. Root LICENSE retains SHA256fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341; release workflow unchanged. Original23/R1seven/version11/hosted76 hash entries were all verified unchanged.

## Limits and next gate

No actual Native or CI execution, process observer, owner interaction, build, installation, publication or source commit was performed. Ordinary unit Python child processes remain exactly those in the pre-existing tests. No cause of the hosted Antigravity extra cleanup failure or macOS Codex hook marker is newly established. The failed hosted run remains blocked:10 success/2 failure/1 manager-cancelled. Linux Codex passed its original unconditional hooks/lifecycle oracles; Linux Antigravity controller-return checkpoint is incomplete and can outlive checkpoint-only observation into an uninstrumented delivery case. Linux cycle is absent. Cancellation does not prove a blocked operation or cause.

The previous actual Native/packaging proofs retain their exact earlier source scopes; these diagnostics do not qualify a corrected Native product. Request independent narrow review of only the three-file diagnostic delta and safe projection/behavior preservation. Manager decides the necessary actual macOS diagnostic run after that review. No automatic rerun or product correction is authorized by this packet.
