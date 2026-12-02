# TASK-018 corrected hosted7ad baseline and residual test corrections

Reviewed7ad1939c pushed to the canonical existing branch. Actual CI46744110206
and Release46744110241 statuses/logs are retained here; no blanket PASS claim.
All four Docker foundation jobs pass in both workflows. CI acceptance still
fails at the old incomplete mapper before any host Native; future17dee/0455
source is not in those runs. Linux3.11/3.12 portable pass; CI Linux3.13 passes,
but Release Linux3.13 has one fixture setup deadline error. macOS residuals below
retain exact failures; remaining queued jobs are not inferred successful.

## Observations and narrow test corrections

- Codex _stop(False) explicitly includes forced/not-yet-reaped exit at exhausted
  budget. macOS3.12 diagnostic shows kill issued0.216363s, first pollNone, next
  diagnostic poll-9 within0.218054s. Immediate poll assertion was stronger than
  this contract. Keep runtime call0.2s and original total1s test envelope; bounded
  wait uses only remaining part of that1s to verify actual death. No product edit.
- macOS3.12 manual-stop valid fixture and CI macOS3.11 callback-after-wait fixture
  snapshot a bare Python child before its framework launcher exec is complete.
  First callback verification count1 (expected2) is consistent with immutable
  argv mismatch before second check, not evidence of a weakened ownership guard.
  Both fixture children now emit ready before actual kernel argv capture, as in
  the independently accepted callback fixture correction. Preserve PID/birth,
  immutable proof, expected current/revoked/stale/unknown transitions and no-signal
  assertions. Actual hosted closure still requires rerun; no generalized cause.
- Release Linux3.13 fails the Channels fixture's binding.publish(...,2) setup
  after real file publication, at final remaining/revalidate; CI samecase passes.
  This fixture is not a2s performance/deadline test. Use existing public15s setup
  budget from DEFAULTS; dedicated timeout/refusal controls remain unchanged.
- macOS3.12 locked SQLite case: total1.284543s, fakeCLIversion0.068201/export
  0.067278, opaque metadata1.143450. macOS3.13 total0.907588, metadata0.771581.
  No full internal driver cause is claimed. Do not turn arbitrary0.85s assertion
  into a product requirement. Keep actual0.5s request and UNCERTAIN5; record actual
  sqlite connect timeout and metadata-entry remaining budget, assert
  0 < driver_timeout <= actual_remaining <0.5. This detects reset/default driver
  allowance and retains the real exclusive WAL lock. Outer test completion uses
  existing DEFAULTS.timeout15s, not a new subsecond platform guarantee. All product
  timeout/progress/ownership/failure code remains unchanged. No runtime increase.

Manager explicitly authorized adequate existing/default TEST setup budgets and
bounded actual-death observation; no blanket runtime increases or invented
performance requirement. These four test files are the sole residual corrections.

## Verification boundary

Earlier owning291PASS10.41s; after additional observed macOS3.11 ready fixture,
final owning291PASS10.20s (owning-final.log). Ruff/format299 PASS. A prior full
3387PASS102.69s/18Native deselected/51warnings precedes the final third ready-marker
fixture and event-only correction; final full exact-source/report/package checks
are recorded separately, not inferred from that run. Build/distribution logs and
package.json identify the current artifacts and111runtime byte parity. No Native,
model, tag, upload/account change, rootLICENSE modification or timeout waiver.
Original source review and actual corrected hosted execution remain necessary.

Final exact-source default suite3387PASS102.34s/18Native deselected/0skip/51old
warnings, truebranch4551/5348=85.09723261032161%, combined90.52%; existingreport0
(portable-final.json, coverage-totals-final.json, full-final.log). Ruffformat299
PASS; uvbuild and existing clean distribution29checks PASS;111runtimefiles exact
source/wheel/sdist. Wheel237d698b and sdist3bf34ad7 full hashes package.json.
Release macOS3.11 also records only SQLite1.089460s/metadata0.986255s vs old0.85
assertion (release-mac311.log); no additional failure category.

## Independent residual test component accepted — reviewer/1

Qualified exact `9ace66d862691b9b12869176fedc0bd222692438` component ACCEPTED.
Inspected exact archive `/tmp/task018-review-residual-9ace66d8/works`, four test
file changes, actual hosted timing diagnostics and current timeout/cleanup code.
No runtime/config/dependency/pin change. Whole TASK-018 remains open.

Ready markers precede kernel argv capture in the two worker fixtures; immutable
ownership proof and positive/refusal/worker-change assertions remain intact.
Channels publication fixture uses existing15s public operation budget; dedicated
deadline/refusal controls are unchanged. Codex `_stop(False)` includes forced or
not-yet-reaped termination, so bounded actual-death observation within the original
one-second total is valid; the0.2s runtime call and final total assertion remain.
Hosted diagnostics record kill then eventual-9, not a new runtime guarantee.

The SQLite test keeps a real exclusive WAL lock,0.5s request and UNCERTAIN5.
It now asserts the actual driver timeout is positive and no greater than the
metadata-entry remaining budget, below0.5s. Its old0.85s wall-time test threshold
is replaced with existing15s outer completion bound; this tests allowance
propagation rather than claiming a strict subsecond platform-driver guarantee.
No product timeout was increased. Independent in-memory mutation of metadata's
SQLite allowance to1s is rejected at the new assertion:1.0<=0.418731 fails
([expected refusal](review-reset-allowance.log), [reproducer](review_reset_allowance.py)).
The mutation ran after the unmodified full suite; no product files were changed.
Run reproducer through locked Python from isolated works/; expected pytest failure
is the control's successful outcome. Hosted driver/activation causes and actual
corrected hosted closure remain unproved.

Independent locked default suite3387PASS106.81s,18Native deselected/51existing
warnings, no failures/errors/skips ([full result](review-full.log)). Existing
report_ci exits0 ([report](review-report.json)); truebranches4551/5348
=85.09723261032161%, combined90.52 separately; per-file sums/denominator/excluded47
checked ([totals](review-coverage-totals.json)). Ruff check/format299 PASS.
uv build and29 clean distribution checks PASS ([distribution](review-distribution.log));
all111 runtime files match exact source/wheel/sdist and both rebuilt artifact
hashes match submitted package.json ([independent package](review-package.json)).
Reproduce from works/: locked pytest --junitxml=/tmp/task018-review-residual.xml
--cov-report=json:/tmp/task018-review-residual-coverage.json, existing report_ci
with those paths, uv build and locked python scripts/verify_distribution.py.

No source blocker for the corrected ordinary push with accepted finite event
preflight270c7996/d189e08e. No new Native/model/replay/push/tag/publication/account
action by reviewer. Original failed hosted logs and prior source verdicts remain;
actual hosted matrix/native acceptance and whole018 remain open. Owner LICENSE/
AGENTS and peer changes untouched. Commit only explicit reviewer record paths.
