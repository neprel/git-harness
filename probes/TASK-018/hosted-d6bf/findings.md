# d6bf macOS3.12 portable failures

Head d6bf2240d1a327c791aba1f9d314ab2b3252b72b, CI46813008861 job143227670182.
3454tests:3452PASS/2FAIL/0ERROR/18Native deselected/5warnings/268.66s.
Private raw log73453bytes SHA256
d6b22a6de3cf27afdd43c5e531c9363f36375768d80c07d4dd56b241b15f5348.
Only bounded source/scalar facts exported. Other current jobs continue.

Antigravity excess-output test at197:invoke reports startedFalse/completeFalse,
error native client could not start. It still uses a2s total invoke budget and
requires a launched child; child-count assertion is not reached. Exact underlying
exception/cause remains unknown; do not claim confirmed deadline expiry/OSError.

Claude lost-response test at762:UNAVAILABLE/reason channel made no native write,
expectedUNCERTAIN. Test sets whole SendRequest budget0.05s including actual owner/
configuration verification, then only delays server response0.2s. It does not
establish request bytes were sent. channel.exchange explicitly distinguishes
connect/pre-request failures from attempted send; unavailable is valid before
request bytes. Request/dispatch counts and exact underlying path are unobserved.
Do not weaken production unavailability/uncertainty mapping or infer a send.

Both tests assert post-effect behavior without establishing the effect phase.
Candidate fixture correction: ordinary setup uses approved normal budget, while
real short I/O deadline/fault begins only after observed child start/request
bytes; retain single-child/reap/output>LIMIT/timeoutzero and one-request/no retry/
UNCERTAIN-after-write assertions. Use existing local budget/transport hooks, no
new framework or production changes. Audit only these observed phase-coupled
cases and existing dedicated total-budget controls; original source/contract
assessment before implementation. Larger magic numbers alone are not proof of
phase readiness. No cancel/retry/push/manual/localNative/image run now.

Old e4cb CI+PR success/manual oneportableFAIL/22NativePASS remain preserved;
current overall/native outcomes remain pending.018OPEN/016waits/LICENSE preserved.

## Finald6bf outcomes

CI FAILonlymacOS3.12(two assertions); NativeALL11PASS/0failure-error-skip.
Native artifact15572191284 ZIPd1a254fd0778f554eb34434a3edca9fa8b3213de02f7654ddcaafcb971b5f57b
digest/head verified/sixJSON. PRReleaseSUCCESS/approvedNative-build-publish skips.
Twelveportable3454each/twofailures total/0error-skip/branches>=85;8foundationPASS.
No d6bf manual was dispatched, no distributions, no cancelled/retried job.

## Two phase-local TEST corrections

Antigravity retains real invoke/ownership checks, one child/attempt/reap, actual
stream bytes>unchangedLIMIT for output and0for timeout. Private setup uses existing
normal15s Budget; only after children[] establishes real Popen does one actual
I/O Budget start (0.05s sleeper/normal15s output), not one per read. This is a
mocked fixture phase budget, not a changed production whole-operation budget.
Bounded failure diagnostics record stage/attempt count/exception class only.
No raw child output retained; no blind increase interpreted as readiness.

Claude real Handler reads/parses one actual request body then shuts down that
owned socket without a reply. Client setup uses normal15s; after-byte EOF must
yieldUNCERTAIN/no retry. One/send/message assertions prove phase entry; original
0.5s observation bounds return after the observed close point, excluding setup.
No sleep-derived readiness assumption. Existing 0.04s total-deadline and definite
non-send checks are unchanged, as are Agy0.08s unary-total controls.

Only the two affected test functions change; all other functions/callers/dedicated
controls AST unchanged (phase-fixture-audit.json).116 focused checks PASS3.41s/
Ruff; current full3454PASS108.03s/18Native deselected/52warnings/4551of5348true
branches85.097%. Production/runtime/Native/workflows/package unchanged; original
source/controls review before nextgenuineCI. No localNative/image/push/manual.
Old underlying hosted causes remain unknown, not proven latency or bad mapping.

## Phase review R1 refinement

Original71654c36 qualifies phase logic and116 independent controls, but rejects
the untraced extra0.5s host wall-time assertion. Manager likewise confirms no
500ms requirement. Updated EOF case reuses the SAME requested normal budget
(duration(DEFAULTS.timeout)=15s) for its finite post-close observation. Actual
one-body/EOF/UNCERTAIN/no-retry checks and dedicated short socket/total deadline
controls remain. No production budget/default or semantic change. Updated116
focused checksPASS3.44s/Ruff; new exactsource/full verification follows.
