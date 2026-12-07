# TASK-030 initial independent review

Reviewer/1, 2026-12-07. Preliminary source/evidence review, **not task acceptance**.
Claude correction inspected at `a5bfaa7e`; Linux diagnosis remains in progress.

Verified all three saved original evidence files against original-evidence.json:
Linux log 54874 bytes/SHA439024dc…, Mac312 log 80235 bytes/SHA7128dc18…,
Linux artifact 2162 bytes/SHA4f9dd16a…. Original Mac log has 4824 passes and
the sole malformed-reply UNCERTAIN-versus-UNAVAILABLE failure. The historical
caught exception is unretained; no proven timeout or runner-load cause inferred.

Independently inspected the four ZIP reports: Codex1/Claude3/OpenCode4/Pi1
passed, no Antigravity/cycle report. Linux log ends normal progress after Pi,
then Antigravity isolation observation07:58:52.890Z; manager cancellation appears
08:56:06.286Z. This locates the uncompleted case, not its inner blocking call.
No original artifact was fetched again or changed.

Read current instructions, task, SPEC/TASK, FEATURE-008 and FEATURE-011 R6/R7,
plus Claude channel client/server/wire and complete fixture correction.
The shared functional ingress fixture controls activation budget time and real
HTTP socket/Timer deadlines without increasing any budget. Real HTTP framing,
ownership verification and wire output remain exercised. Invalid reply checks
one exact dispatch payload, actual invalid-status decoding, UNCERTAIN and no
native output. The new logical-expiry case expires the same1s budget after the
second actual verification following connect; no request/native write follows.
Existing partial-write/no-retry/no-fallback and dedicated deadline tests remain.
No source-level defect found in this coherent Claude correction.

Independent command from works/:

```sh
uv run --locked --no-sync pytest --no-cov -q \
  tests/unit/test_claude_channel.py \
  tests/unit/test_claude_ingress_binding.py \
  tests/unit/test_claude_channel_failure_capture.py \
  tests/unit/test_claude_core_stderr_capture.py \
  tests/unit/test_native_isolation.py \
  tests/unit/test_process_file_capture.py
```

**181 passed in5.07s**, exit0. Focused portable verification only; no native
execution, inference, full suite/coverage claim, CI retry or product edits.
Final review awaits the exact submitted coherent revision and Linux disposition.

## Antigravity known-exit reproduction

Independently ran the developer's six actual-main synthetic controls against
the original `1b425136` controller loaded into the imported module in a separate
Python process (Git source read + compile/exec; no repository/product edits or
native execution). Cases with native exit0/7 in both checkpoint/delivery modes
produce a second frame poll and the sentinel RuntimeError: **4 failed,2 passed**,
exit1,0.33s. Non-exit ValueError controls remain passing. Thus the old controller
continues polling a known terminal exit while waiting for an unmet checkpoint.
This is a reproduced latent defect, not attribution of the historical CI hang.

Read both ready-loop guards and their surrounding normal-close path. Actor.frame
pumps actual process state and returns empty after known exit; fail immediately
when a ready-loop observes that exit. Normal requested/confirmed close occurs
after loop criteria and has its separate exit0 assertion. No runtime deadline,
readiness condition, normal-close criterion, cleanup or product code changes.

Current provisional correction: **107 passed in4.32s**, exit0, using
`uv run --locked --no-sync pytest --no-cov -q tests/unit/test_antigravity_acceptance_protocol.py`.
The complete task still awaits final coherent submission and targeted native
evidence/disposition. No native client was executed by this reviewer.

## Coherent source and saved native evidence

Exact coherent source `63f5f5e6` independently rechecked: the seven-file union
of the earlier focused selections passes **294 tests in8.56s**, exit0; Ruff
check/format for all three changed test/controller files passes. No runtime,
workflow, dependency or public-interface diff versus1b425136.

Independently inspected the saved native report/JUnit, manifest and actual
385287-byte network trace. Re-ran the pure audit_network validator successfully;
all111 report hashes match current source and copied installed package bytes.
Both native exits0,4MAIN/2AUX/no rejected requests, intended checkpoint and
no-op conditions hold. Verified observer base/observed SHA256 binding and removed
exactly11 constant current-stage writes with AST transformation: all remaining
AST equals current controller. Container inspection confirms the named container
is absent. Details/hashes: [native-independent-check.json](native-independent-check.json).
No native repeat or other adapter/cycle was executed by this reviewer.

Developer full Mac log ends4836passed/18deselected/90.95%/117.46s. Initial Linux
portable log ends5failed/4825passed/24deselected/134.32s: all five failures are
test_ci_release missing `/workspace/.github/workflows/ci.yml` or empty workflow
set, demonstrating a verification snapshot omission. Developer/manager notified;
retain this result and reconcile preparation before final submission. This is
not a product regression finding or permission to alter workflow assertions.
