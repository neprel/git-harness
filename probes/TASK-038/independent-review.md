# TASK-038 independent acceptance

Reviewer/1. Accepted exact source c83e7c57, submission173759df; all four criteria
verified. Dependency TASK-031 is accepted. No product code edits during review.

The actual existing OriginalTimerExit helper publishes decoded signed status
only after existing event length, original PID/filter, EV_ERROR, NOTE_EXIT and
NOTE_EXITSTATUS checks and os.waitstatus_to_exitcode. It uses the controller's
existing report and observe helper before the unchanged status==0 assertion.
The controller still calls it after normal native exit0 and before history or
fixture cleanup. Its existing failure catch saves the observation on failure.
No new raw log, path, output or collection route.

Independent tests from works/:

```
uv run --locked pytest --no-cov -q tests/unit/test_claude_darwin_native_fixture.py tests/unit/test_claude_failure_stdout.py tests/unit/test_claude_full_failure_content.py tests/unit/test_native_isolation.py
```

143 passed in1.81s, exit0, no skipped tests; [raw output](reviewer-focused.log).
This includes real Darwin-kernel helper tests with ordinary Python children:
stdin-held until the observer arms, parent returncode independently confirms
0,7 and SIGTERM(-15). Nonzero/signal still raise the original zero-status assertion.
Helper status survives actual record_failure JSON persistence and existing closed
stdout projection. Invalid/missing event, wrong PID/filter/flags, malformed or
undecodable wait data never obtains a fabricated status. Existing PID/birth and
lifecycle refusal controls remain.

Both numeric report boundaries retain only exact int[-255,255] or explicitNone
for this field. Missing stays absent, None stays unknown; bool, float, out-of-range,
text/structured/private sentinels are rejected without raw payload exposure.
Other report fields preserve their previous behavior.

Independent Ruff check and format --check on all five source files pass; source
git diff --check passes. [Source proof](reviewer-source-check.json) verifies all
submitted bytes and strips only the new observation to recover original helper
and controller byte-for-byte. Stripping only the signed field and its type/range
guards recovers original stdout/artifact AST. Event waitcontrol(None,1,None),
exact captured worker identity, zero-exit assertion, before-cleanup evidence,
normal native/history order and all success assertions remain unchanged.
No runtime/public interface/workflow/pin/dependency/deadline or retry changes.

Executor README143/1280 results and their qualifications inspected; broader1280
is executor-reported, not independently replayed or backed by an original raw log
in this probe directory. The reviewer independently executed the relevant143;
no full-suite or coverage claim is made. All ordinary child tests completed.
No reviewer native harness, paid inference, Docker, hostedCI/push or source edit.
Owner LICENSE SHA256 remains fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341.

Historical CI47830425859 status/cause remains unknown; this observation does not
reconstruct it or fix timer behavior. Its actual prior Claude testcase failure
and distinct manager cancellation remain preserved. TASK-033 three-success goal
remains incomplete. No successful new CI/stability or native acceptance claim.
