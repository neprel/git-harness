# TASK-011 Core-facing candidate review

Reviewer: reviewer/1. Product checkpoint3fb58ec. Source assessment finds no
additional product defect in the submitted adapter wiring, ended-boot handoff or
existing generic history-field preservation. The stale Linux test assertion is corrected and independently reverified at
dba5eaf. Scoped source/portable component accepted; this does not accept TASK-011.

Independent archived snapshot: /tmp/git-harness-review-TASK-011-3fb58ec/works.
Locked uv/Python3.13 macOS:393 focused tests pass16.34s; Ruff src/tests/scripts
passes. macos.txt and lint.txt retain output. The first macOS invocation finished
but its terminal result was lost during conversation compaction; the recorded
run repeats the same scope to obtain a verifiable result.

Independent offline Linux ARM/Python3.12.12:392 pass/1 fails13.53s. The sole
failure is test_codex_registration.py:100 asserting an empty capability set,
although approved Linux ARM CONFIGURE is now declared. This is a stale test
expectation, not evidence against the approved capability. Original linux/full.log,
report.json and commands.json are retained. Developer independently reported the
same failure and is correcting the assertion. linux-check.py reproduces the exact
archive run from works/ with revision argument3fb58ec. Its container has no mounts,
network none, a private HOME and is removed. No coverage or lint export is claimed
for this failed driver; targeted subset coverage is not a full-project gate.

Source assessment against current requirements and approved CHANGE-008:

- Public methods reuse reviewed private components only on Linux ARM. CONFIGURE
  alone is declared; runtime capability/version and optional activation claims
  remain absent. Unsupported platforms return before native/config operations.
  Discovery still requires the verified SessionStart/embedded parent context;
  CODEX_THREAD_ID alone grants no discovery authority. Identity cleaning names
  existing variables and does not replace the native home/configuration.
- Configuration wraps the existing selective Python hook edit and normal edit
  validation/application. Dry-run preserves bytes; apply/idempotence and unrelated
  user hooks/trust bytes are tested. Warnings state the verified native context,
  trust prerequisite, direct-session cleanup and pending run verification.
- discover_session preserves its two existing opaque history fields after the
  existing identity/cwd validation. It adds no native interpretation, interface
  or authority. Ordinary init/register tests verify the captured origin reaches
  the CURRENT descriptor-keyed proof without ambient-home recovery.
- An ended historical boot qualifies only through the exact CURRENT proof and
  selected validated slot. registered_owner remains(None,False), native.owner
  remainsNone, and historical PID/birth is never queried or revived. Valid boot
  must differ from local boot. Original owner/boot/slot are frozen and rechecked,
  including when descriptor and public owner result would otherwise stay equal.
- Same-boot dead-owner checks and incoming candidate exact source/home/cwd,
  known-PID exclusive native SID lock, process/peer/root/endpoint and real Core
  handoff/intent/CAS checks remain. Changed/missing historical proof or absent
  new writer refuses. Coincident raw historical/new PID values are not authority.
  Explicit stop/GC and generic runtime probes are unchanged.

Checks use fake private homes/configuration/UDS and literal Python children only;
Linux covers real known-child fdinfo. Native Codex/Claude/help/version invocations
are zero. Owner native state is untouched; no product code edited by reviewer.
Full candidate matrix/build/package acceptance and actual ordinary Core/native
composition, idle bootstrap, queue wake/busy, resume/context, native writer proof
and original-receipt drain/finalization remain separate gates. No native execution
or replay authorization is implied by this component assessment.

## Corrected fixture verification

Correction dba5eafb92bc84bfd4f5720e273ef29624301fca changes only the registration
fixture and task record. Independent git diff confirms product source, dependency
configuration and lockfile identical to3fb58ec. Fixture now requires EXACTLY
CONFIGURE on Linux ARM, empty elsewhere, no tested_versions and no activation.
The earlier failed run remains preserved above; this closes that test finding.

Exact corrected archive offline Linux ARM:393 focused checks and Ruff pass;
linux-corrected/ retains commands, source-archive SHA256, JUnit, raw coverage and
logs. Actual whole-project branch coverage26.2260% for this focused scope is
explicitly diagnostic, not a full coverage gate. Network none/no mounts/private
HOME/container removed/native0. linux-corrected-check.py records the reproducible
revision-driven runner. A fresh corrected macOS3.13 archive passes all61 affected
registration tests1.24s (macos-corrected.txt); previous393Mac scope remains exact
3fb product with the old fixture. No further full-matrix repetition is needed for
this test-only correction. No full matrix/build/installed-wheel verification is
claimed by this review.

Verdict: Core-facing candidate wiring, existing history-field preservation and
ended-boot registration branch accepted as a scoped source/portable component.
No additional product defect found. All native composition/release/task limits
above remain. The manager and original developer are notified through native
Codex TUI messaging after this record is committed.
