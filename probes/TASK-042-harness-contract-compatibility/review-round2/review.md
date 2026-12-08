# TASK-042 independent acceptance, round 2

Reviewer/1, thread `01a220e2-cf30-7a21-bd3d-cc2b16bdf087`.
Corrected source `f29c136ee31273016f0be6361f0eae16721a7c85`;
submission `01cdf0ec0dcfd11adcabd2680f24fea518889a32`.
Approved CHANGE-012 `6180aaa78cae2ad2b0135ff204ce4529492b7a07`.

Verdict: **accept TASK-042; R1/R2 closed**. All four assigned criteria verified;
no remaining blocking findings in this adapter implementation scope. Manager
retains final task closure authority.

## Correction verification

Only four product paths differ from the reviewed first candidate: Antigravity
runtime, Claude channel binding and their two existing test modules. The prior
all-adapter source inspection and 2915 passing checks remain applicable to the
unchanged paths. The [original review](../review-round1/review.md), original
three-control reproducer and qualified pre-freeze hash assessment remain intact.

R1: the unchanged Antigravity native generation preserves the presence/absence
of its original optional executable observation in both view and serialized
runtime authority. It does not fetch a newer descriptor or fabricate missing
path authority. Original v1 runtime ID and agent label survive the next and
subsequent same-native callback registrations through real Core. Actual native
entry/path/PID-birth/cwd/home/target/generation and stale callback checks remain;
Core is unchanged and no receipt migration or binary hash veto is introduced.

R2: Claude excludes only diagnostic client_version from Binding equality.
Actual parent/child/process/domain/profile/session scope fields still compare.
Live channel refresh validates the existing exact owner/runtime/SID/cwd and
captured origin/home, then retains its opaque context verbatim. Changed or unknown
release observations no longer veto revalidation/refresh. Wrong cwd/home and
malformed origin refuse before descriptor mutation. Final owner/context readback
checks remain intact.

Independent **929 tests passed in 23.26s**, including the original three controls
copied unchanged, all Antigravity cases, Claude channel/binding/end cases and
cross-harness routes. This covers both corrections and retained owner/origin,
malformed/stale, changed-build, budget/pending checkpoint and no-retry outcomes.
The original three failures are now passes. No full portable replay was needed
after these targeted results; the worker's final 5113 portable results were
inspected as executor evidence, not claimed as reviewer runs.

## All four task criteria and packaging

- All four adapters retain removal of release/CPU/preselected native build and
  distribution-module vetoes. The correction adds no substitute byte pin.
- Actual executable/package/entry/resource, original owner/peer/session/cwd/home
  and API/SDK/schema contracts remain. Pi declared entry and SDK execPath binding,
  OpenCode endpoint/API/DTO checks and Claude executable/entry metadata checks
  are unchanged from the inspected first candidate.
- Internal formats, cursor/prefix, immutable context and callback authority remain.
  Observation metadata stays actual-or-unknown; valid old v1 authority remains
  usable without migration or guessed data. Required negatives remain passing.
- Corrected source hashes match the exact four Git paths. Independently rebuilt
  the wheel and verified all **111** listed runtime/resource files byte-for-byte
  against frozen source and wheel contents. Wheel SHA256 matches the submitted
  final wheel: `f58cc5ebd7f61cdda874e2d578508298bb27a726a461f02e5f24589cf7e92e04`.

The unchanged private installed-config probe independently passed on Darwin arm64
for Claude, OpenCode, Pi and Antigravity: dry-run unchanged, repeated installation
idempotent, user settings/hooks/MCP/AGENTS retained, private installed origin and
Git Harness invocation verified, **zero native client calls**.

[Verification manifest](verification.json), [929 testcase records](tests.xml),
[focused final output](focused-final-output.log), and
[independent installed-wheel receipt](installed-config.json).

No shared product code, owner configuration/history/session/trigger, dependency,
workflow, peer WIP, Git staging or commit was changed by reviewer. No native client,
paid inference, hosted CI, publication or push was performed. Actual latest native
compatibility, final integrated support claims and managed-fleet readiness remain
TASK-044; this acceptance does not substitute for those gates.
