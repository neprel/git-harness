# TASK-023 independent review, round 1

Reviewer reviewer/1, 2026-11-28. Producta07b4e109293552b6cb6ccfa63842d2ae56b3f75
(seriesc397a3d/76e82d0), evidencebb9ee93, submission6c19f36.
Verdict: **correction required**. Return to original developer/1; reviewer/1
retained. Approved CHANGE-004 remains unchanged; no owner decision is needed
for the routine correction. No native adapter support is accepted.

## R1 — P2: nonregular ownership metadata can block beyond total budget

`activation.py:265` opens a private path with blocking O_RDONLY before checking
fstat for a regular file. A FIFO at activation-intent.json with no writer blocks
inside open, so recovery never reaches its type rejection or Budget checks.
`session.py:253` also reads owners.json with the unbounded/general `_read_json`
BEFORE the private descriptor reader/type validation; a FIFO there blocks
read-only check indefinitely before any later uncertainty handling.

This violates the approved bounded intent/proof handling and one-budget read-only
check. It can also hold the target mutation lock indefinitely during recovery.
Both are new-foundation metadata paths, not native client behavior.

[Reproduction](reproduce-fifo-timeout.py) uses only private generated targets,
0700 runtime directories,0600 FIFOs and isolated Python children. Against the
exact product, recover(timeout0.05) with intent FIFO and check(timeout0.05) with
owner FIFO each exceed the external1s guard and require child.kill. Verified on
CPython3.13.0 and3.12.13:
[3.13 results](review-fifo-timeout.log), [3.12 results](review-fifo-timeout-python312.log).
Every blocked test child is killed/reaped; no native client or descendant runs.
The script also checks a small overdeep malformed owner document; that control
returns safely on both interpreters and is not a second finding.

Required correction: reject nonregular metadata without a blocking open/read
window, use descriptor-bound bounded reads before parsing for the versioned
ownership path, and remove the preliminary unsafe owners.json read. On POSIX,
nonblocking open plus fstat can reject a FIFO before reading; a pre-open path
check alone leaves a substitution window. Preserve fail-closed/unknown semantics,
legacy supported behavior and files unchanged; do not unlink or repair malformed
metadata. Add meaningful real-private-FIFO regressions for intent recovery and
read-only check with a bounded external test guard and complete child cleanup.

Reproduce from the exact snapshot's works/:

```
uv run --locked python /ABS/REPOSITORY/probes/TASK-023/reproduce-fifo-timeout.py
uv run --isolated --python 3.12 --locked python /ABS/REPOSITORY/probes/TASK-023/reproduce-fifo-timeout.py
```

## Independent checks and scope

Read task, owner-approved CHANGE-004 and relevant FEATURE-002/003/004/005/006;
verified dependencies003/004/005/009/022 in done. Inspected all changed common
modules, neutral stateful adapter/tests, product documentation, source manifest
and final executor Linux metadata. R1 is the concrete defect found in this round.

Exported exacta07b4e1 with git archive into `/tmp/git-harness-review-TASK-023`.
Independent macOS CPython3.13.0 full locked suite passes1378 tests, one deliberate
native deselection,8 warnings. Actual branch85.63038371182459%, distinct from
combined coverage. Ruff check passes. [Full log](review-full-portable.log),
[coverage](review-coverage.json), [lint](review-lint.log),
[source/verification summary](review-verification.json). All15 submitted
source/document/test hashes and uv.lock match immutable product. Existing suite
passes but misses the blocking-file cases.

Inspected final LinuxARM1378/85.8262% source/image/archive/driver evidence at its
exact revision; that is executor evidence, not an independent Linux reproduction
here. Independent Linux/build/distribution checks are deferred until correction,
so the known-broken checkpoint is not promoted by broader passing checks.

The reviewed design paths retain exact challenged invocation/enrollment binding,
Core-minted labels/runtime IDs, durable intent CAS and staged entry recovery,
snapshot registration/check, monotonic retained inventory, same-process/old
trigger gates, manual-stop split, captured callback/worker binding and separate
logical backend launch probes. The included stateful tests exercise substantive
crash/transition/callback races. These remain neutral tests; no built-in native
capability is enabled and no origin/installed-responder/admission/native proof
is inferred from them. No common client-specific protocol/path logic or new
dependency/pin/current-spec change was introduced by this submission.

No product code was modified by review. Owner LICENSE and original evidence
remain untouched. Return a separate exact correction to original reviewer/1
with focused/full/platform verification and retained previous history. TASK-023
and native/release tasks remain unaccepted until their required work is verified.
