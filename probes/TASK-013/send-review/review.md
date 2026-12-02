# TASK-013 native SEND component assessment

Reviewer/1, 2026-11-28. Exact product
`b4a45d715ba03c03c0bfb839f87ada48b6197832`, documentation `db2d6cf3`.
**Qualified SEND/lifecycle observations independently verified; no correction
requested for this scope. TASK-013 remains incomplete.**

## Source and required behavior

Inspected complete sender, API queue receipt validation, captured backend client/
probe change, public adapter flags, helper environment snapshot, serialized
retirement cleanup and receipt-bound callback retention. Existing common delivery
holds target lock; sender requires exact expected owner/session/native launch,
fresh CURRENT proof, one queue request, then fresh same CURRENT/backend identity
within its budget. Ambiguous receipt or changed/unknown proof returns uncertain,
with no retry. Native API validates exact SID/text/delivery/message ID/time and
backend PID/version/location. No Core label or authentication broker is added to
native wire. Probe's safe_queue is supported by actual busy queue admission.

Native route retirement never reactivates a retired token; new route activation
gets a fresh token. Source plus controlled actual retirement provides the stated
pre/post observation behavior. This is not a claim of reload or broader native
transition/race acceptance outside the recorded scope.

Cleanup is captured when the actual enrolled receipt arrives, not by resolving
current at delayed shutdown. Retirement queues that activation's cleanup before
successor init; failed cleanup cannot bypass unchanged Core old-worker barriers.
Owned helper environment is frozen at startup. Independent actual-TS/Bun1.4.4
fixtures pass current, home-retired automatic/captured cleanup, missing/replaced
endpoint unknown/refusal and environment freeze. [Callback](callback.log),
[endpoint regression](endpoint-loss.log). Synthetic scheduler/helper fixtures are
local logic evidence, not native process provenance.

## One unchanged installed native replay

From works/:

```
uv run --locked python ../probes/TASK-013/run-native-probe.py native-send.py send-review/native
```

Exact script281450c7.../unchanged driver/image51c96ebc...; documented provisioning
base23e4660 plus committedb4a45d7 source/wheel overlay. Embedded archive equals
git archive; all55 packaged Python/TS files match commit. Native-tested wheel
SHA60f8bde50eccf637c29da8f9321909d2385df13154c2edfbc4259cf18b364743 is kept
separate from docs-only wheel metadata. [Source/wheel verification](source-verification.json).
Actual pinned OpenCode2.0.23/LinuxARM/binary371820cf.../unchanged lock pass.
Installed-I controller/config/plugin/helper use actual product resources.

Observed:

- Public idle CLI message with valid offline FROM succeeds0; official export
  preserves exact sender envelope, Unicode, multiline/quoted text.
- Busy public CLI queue succeeds0 in **0.285s**;
  held fixed-provider request count remains1→1 before release.
- A real installed background1h timer publishes its verified owned record.
- Controlled fixture wraps only the native queue return boundary after the REAL
  receipt, drives official native home route and observes REVOKED. Product
  post-check/message command returns5 with exactly one actual API attempt.
- Retirement cleanup removes only its own timer. After release, official export
  contains all THREE inputs exactly once, including the uncertain admission.
  Registration/proof bytes stay unchanged and history remains disabled.
- TUI0/backend still alive/server EOF0, no forced cleanup. Three fixed-provider
  requests, no rejection or paid/model inference. Continuous PTY draining is
  fixture-only and does not change product timeouts or receipt logic.

[Native report](native/report.json), [controller](native/controller.json),
[driver](native/driver.json), [commands](native/commands.json). Mandatory child
positive syscall control, actual IPv4/IPv6/DNS denials, full destination audit and
backend-port observation pass. No host mounts/network; finite resources;
container removed. Native slot is released to developer/1.

## Portable checks and qualifications

Exact git archive `/tmp/git-harness-review-TASK-013-send`, macOS CPython3.13:
**1471 pass**, one deliberate native deselection,8 warnings, actual branch
**85.36759458%**. [Full log](full-portable.log), [coverage](coverage.json).
Ruff/format pass (128 files). Both Bun regressions above pass independently.
Executor Linux1471/build/29 distribution/sdist results were inspected as executor
evidence, not called independent repetitions; actual installed native Linux
and55 exact wheel file comparisons were independently replayed.

First native timer-fixture timeout stays failed and qualified; bounded PTY-drainer
change is not a product fix. Earlier Linux manual-stop failure remains unconfirmed,
with executor6 isolated passes/final full pass preserved and no behavior/timeout
relaxation. Current independent full suite passes; no root-cause claim is made.

Receipt means admission, not a general wake/processing guarantee. Controlled
receipt-boundary transition is not an uninstrumented race claim. Child-view policy,
run/history/live writer/reload/macOS/all routes/full TASK-013/018 and reliable
native quit-await remain outside acceptance. Prior qualified evidence remains.
No new constraint, native wire field or owner decision is imposed here.

No product/spec edit or task move. All review checks/container ended;
AGENTS.md/LICENSE and peer work preserved. [Summary](verification.json).
