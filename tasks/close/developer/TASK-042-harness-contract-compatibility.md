---
id: TASK-042
title: Remove release and build restrictions from the remaining adapters
priority: 2
points: 13
worker: developer/1
reviewer: reviewer/1
change: CHANGE-012
specs: ["git-harness/FEATURE-003#R6", "git-harness/FEATURE-008", "git-harness/FEATURE-009", "git-harness/FEATURE-010", "git-harness/FEATURE-012"]
depends_on: ["TASK-012", "TASK-013", "TASK-014", "TASK-026", "TASK-027", "TASK-028"]
---

# Objective

Allow compatible Claude, OpenCode, Pi and Antigravity updates without application
release, CPU, native binary or distribution-module allowlists.

## Scope

Runtime adapters, managed native hooks/plugins/extensions, history/context and
affected tests for these four harnesses under CHANGE-012. Preserve their actual
delivery/lifecycle/history contracts. No new provider, transport or framework.

## Acceptance criteria

- [x] Remove application release vetoes, CI CPU tuples, preselected binary
  hashes/sizes and distribution-module hashes/counts across all four adapters,
  including native resources, cold operations and history/context paths.
- [x] Preserve actual executable/package/entry/resource routing, original process
  identity, peer/session/cwd/home/profile and required schema/API/SDK validation.
  Pi must identify its actual installed entry/extension; Antigravity must identify
  the actual captured native ancestor, not trust an arbitrary first ancestor.
- [x] Retain internal format versions, prefix/cursor integrity, callback/owner
  checks, unsupported/unknown outcomes and no uncertain retry/fallback. Observe
  real release metadata when available; do not fabricate old native release data
  or introduce migration/new public interfaces.
- [x] Per adapter, verify changed-release/build positives with the same required
  contract and meaningful malformed-contract/wrong-owner/stale-callback negatives.
  Record exact source/evidence and limitations; TASK-044 covers latest native use.

## Execution

Claimed developer/1 after TASK-043 submission and verified closed dependencies
TASK-012/013/014/026/027/028. CHANGE-012 approved revision6180aaa7 remains the
requirement source. Start with actual entry/ancestor identity and adapter contract
audit; no native owner-host execution. Evidence:
probes/TASK-042-harness-contract-compatibility/. Keep owner configuration and
historical evidence unchanged. No native owner-host tests, push or publication.

Implementation checkpoint (uncommitted, not submitted): OpenCode focused401P;
Pi focused508P. OpenCode no longer selects API/history/service/plugin contracts
by app release; PID/endpoint/origin/required payload/prefix/uncertainty checks
remain. Pi binds actual package-declared bin (including bundle layouts) to the
captured entry and compares extension-reported process.execPath with the actual
OS parent executable, including titled argv. No Node/entry/module hashes/counts
or CPU tuple. Native context uses one added private executable observation;
existing public interfaces/dependencies remain unchanged. Actual released SDK
version is observational or null; fresh import context no longer fabricates an
old release. Required schema3, managed resource bytes and backend receipts remain.
Claude and Antigravity work is incomplete; no task criterion or review claimed.
TASK-043 is independently accepted/closed and its product files remain untouched.
No native client or hosted CI execution. Focused logs retained in task probes.

Four-adapter checkpoint: Claude focused1318P, Antigravity + new Claude entry
regressions558P; full portable running. Private installed wheel configuration
passes all4adapters on Darwin ARM: dry-run/idempotence/user settings/AGENTS and
own installed invocation, zero native invocations; every packaged runtime/resource
byte matches current source (wheel-source.json). No latest native claim.
Claude checks actual executable against its own argv/PATH and keeps observed
fingerprint/birth metadata without build allowlists. Antigravity selects a real
agy/antigravity entry or installed agy alias in the process's own PATH, traversing
past unrelated helper ancestors. Its existing owner receipt now captures the
actual instance executable/path/fingerprint instead of a preselected build hash;
original binding must remain unchanged on recheck. This private receipt has two
new required observations; old incomplete runtime proofs remain unknown, with no
migration. Pi's private SDK observation similarly includes actual execPath. No
public interface/version/dependency changes. Immutable validated existing history
contexts are retained rather than rewritten to update release observations.
TASK-043 files remain frozen. No index/native/CI/publication operation.

Scope correction before freeze: manager/1 and reviewer/1 identified the newly
captured Antigravity binary SHA comparison as an unauthorized replacement byte
pin. The previous checkpoint and interim wheel/full5105P prove only that discarded
candidate, not final approval. Removed executable_sha256 from runtime, views and
owner receipt; no native executable-byte digest veto remains. Actual executable
path/entry/own-PATH alias/PID/birth/callback/owner/API checks remain. The new path
observation is optional in v1 owner receipts; valid prior v1 receipts/views remain
readable and are rechecked against their already captured owner facts, without
fabricating path authority or migrating history. Compatible in-place byte changes
are now positive tests. Original PID/birth changes still refuse. Budget regression
now measures real current-check boundary cost, preserving its original3s budget,
pending-state and no-partial-checkpoint assertions. No digest cost/requirement.
No source commit yet. Corrected targeted and full verification follow. Prior raw
outputs are preserved as interim-* / first-* evidence, explicitly superseded.

Corrected scope checkpoint: Antigravity and real Core cross-harness route
regressions555P. Compatible in-place byte change now completes the same callback
checkpoint; wrong existing executable/entry refuses before sync, and prior v1
owner/view data without the optional path remains readable without mutation.
Original birth changes still refuse. No file_digest/executable_sha256 code remains
anywhere in the Antigravity adapter. Corrected full portable and installed-wheel
verification are running; source freeze pending their final results. The previous
mandatory digest observations are superseded and were never committed or applied
to an owner instance. Normal native identity/protocol/history guards stay intact.

Final worker submission: source `2055dd671f7a3208a48da54f4e32bdd2a4d6e2dd`, exact61paths
(28adapter files/33tests); all111wheel runtime/resource bytes match that revision.
Final portable5107P/18native deselected/61warnings; combined90.93%, actual branch
85.6214% against85%floor. Ruff/native-selection/CI summary pass. Corrected wheel
all4installed config on Darwin ARM passes dry-run/idempotence/user preservation/
own invocation with zero native client invocations. Final Agy/Core focused555P.
See [final evidence](../../../probes/TASK-042-harness-contract-compatibility/README.md)
and [verification](../../../probes/TASK-042-harness-contract-compatibility/verification.json).
No Agy byte-hash veto, full-file binary hashing or mandatory new v1 context key;
valid old v1 receipt/view remains readable without mutation, and compatible
in-place bytes complete the callback. Wrong owner/entry/birth and stale callbacks
retain refusal. Private Pi SDK execPath observation verifies the actual parent;
internal history formats/prefix/cursor/opaque receipt contracts remain.
No common runtime,043product files, dependencies/workflows/historical fixtures or
owner LICENSE change. No native/hosted/latest compatibility claim;044 remains.
Superseded first-/interim- evidence is identified explicitly and not acceptance.

R1/R2 correction in progress after independent round1 return. Preserve all prior
source/evidence and reviewer files unchanged. R1 retains the legacy optional-path
shape in the same verified Antigravity generation, so actual same-native callback
keeps original serialized owner authority; no descriptor adoption or Core change.
R2 excludes Claude's release observation from Binding equality and validates the
existing live context's actual origin before retaining its exact bytes. New
repeated-registration, release-only refresh and wrong-origin controls are being
verified; no corrected submission or acceptance claimed yet. No native/CI/push.

Correction checkpoint: original reviewer repro_receipts.py is unchanged and all
three controls pass (run with the existing tests.conftest plugin through python
-m pytest; initial external-fixture setup errors are recorded separately).
Affected worker tests179P, including two repeated legacy callbacks through real
Core registration, release-only refresh and wrong/malformed origin refusal with
unchanged descriptor bytes. Only two runtime files/two test files changed;
Core/source formats/pins/owner authority remain unchanged. Corrected full suite
and rebuilt private installed configuration are running. No corrected acceptance
or latest native claim; reviewer evidence remains untouched.

Corrected worker submission R1/R2: source `f29c136ee31273016f0be6361f0eae16721a7c85`, exact4files
(two runtime/two tests), no common Core changes. Original reviewer reproducer
unchanged3P. Final portable5113P/18native deselected/61warnings, combined90.93%,
actual branch85.6318% (85%floor); Ruff/CI-summary passed. Rebuilt private wheel
all111runtime/resource bytes match corrected source; all4 installed config checks
pass on Darwin ARM with zero native client calls. R1 preserves old v1 serialized
authority across repeated same-native callback/real Core registration. R2 keeps
release observational while validating actual origin and retaining the exact
existing opaque context. Wrong/malformed origin and original ownership negatives
remain. No migration, guessed authority, new pin/framework, native/CI/push.
[Corrected evidence](../../../probes/TASK-042-harness-contract-compatibility/correction-round1/README.md).
Original review and all prior evidence preserved unchanged; latest native remains044.

## Review request

Re-review R1/R2 against corrected source `f29c136ee31273016f0be6361f0eae16721a7c85` and the original
round1 findings/unchanged reproducer. Verify repeat legacy Antigravity registration,
Claude release-only revalidation/refresh, exact old receipt retention and retained
actual identity/origin/malformed/stale-owner negatives. Source correction is only
the four files in correction-round1/source-receipt.json; prior all-adapter scope
and native-integration limits remain. No owner-host native/CI/push/publication.

## Review

## Decisions

Initial estimate13: coordinated removal across existing four adapter contracts;
ancestry and package-entry identity are the main uncertainty. Report material
effort/scope deviation rather than adding speculative abstraction or requirements.

Manager/1 routes source2055dd67/submission09ad8223 to original reviewer/1.
Verify all four adapter criteria, changed release/build positives and retained
actual executable/entry/ancestor/peer/session/context/history protections.
Specifically verify no replacement Agy per-session binary SHA veto and valid old
v1 proof/view readability without guessed authority or migration. Inspect final,
not explicitly superseded interim evidence. Native latest remains TASK-044.

### Independent review, reviewer/1, round 1

Returned exact source `2055dd671f7a3208a48da54f4e32bdd2a4d6e2dd` /
submission `09ad8223cd99b16890271e0f37d7ad047e6fdf2f` for two P2 findings.
R1: valid old Antigravity v1 owner/view is readable, but the next unchanged native
callback serializes the optional executable path into a different runtime ID;
real Core then refuses repeated registration as another live owner. Preserve
original authority without schema migration, guessed path data or Core weakening.
R2: Claude Binding equality includes diagnostic client_version; revalidate and
live channel refresh reject release-only observation changes, with refresh also
comparing a freshly encoded context against the immutable old receipt. Preserve
actual identity/origin and the existing context while keeping release diagnostic.
Independent2915 affected adapter/integration tests pass; three extra compatibility
controls fail. All61source hashes/Git bytes and111wheel-proof source entries match.
The removed Antigravity SHA veto is absent; prior read-only assessment is preserved
with qualification in the review report. Superseded interim outputs not accepted.
[Findings, reproducer and exact evidence](../../../probes/TASK-042-harness-contract-compatibility/review-round1/review.md).
Correct within existing approved contracts; no new framework, migration, binary
pin or broader security scope. Return corrected work to global review inbox for
manager routing to reviewer/1. Latest native acceptance remains TASK-044.
No shared product/configuration/native/Git staging or commit change by reviewer.

Manager/1 routes corrected source f29c136ee31273016f0be6361f0eae16721a7c85 / submission01cdf0ec to original reviewer/1 for round2. Recheck R1/R2 with original independent controls and retained owner/origin negatives; prior four-adapter review scope remains. TASK-044 remains blocked until independent acceptance and manager closure.

### Independent acceptance, reviewer/1, round 2

Accepted exact source `f29c136ee31273016f0be6361f0eae16721a7c85` /
submission `01cdf0ec0dcfd11adcabd2680f24fea518889a32` against approved
CHANGE-012 `6180aaa78cae2ad2b0135ff204ce4529492b7a07`. R1/R2 closed.
Old valid Antigravity v1 authority shape survives repeated same-native callbacks
and real Core registration; no current descriptor adoption, migration or guessed
path authority. Claude release observation is excluded from identity equality;
refresh validates actual owner/origin and retains opaque context bytes, with
wrong/malformed-origin and stale-owner refusals intact. All four assigned
criteria verified; no blocking findings. Independent929 tests pass, including
the original unchanged three controls. Rebuilt identical corrected wheel has111
source/resource byte matches; all four private ARM config/idempotence/user-content/
installed-invocation checks pass with zero native calls. Prior all-adapter review,
R1/R2 evidence and qualified read-only SHA assessment remain preserved.
[Acceptance and exact evidence](../../../probes/TASK-042-harness-contract-compatibility/review-round2/review.md).
Worker5113 full portable results inspected, not reviewer-replayed. Latest native
and integrated/fleet proof remains TASK-044. Moved to done/developer for manager
final closure. No shared product/configuration/native/Git staging/commit changes
by reviewer.

Manager/1 final closure: accepted corrected source f29c136e/submission01cdf0ec after independent round2 acceptance and original R1/R2 closure. All four criteria and closed dependencies verified; executor5113portable and reviewer929focused plus identical installed-wheel checks recorded with their distinct scopes. Historical reviews retained. Latest native/integrated behavior is not claimed and remains TASK-044.
