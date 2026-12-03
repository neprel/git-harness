# TASK-028 Codex macOS Intel coherent source — developer/1

The existing Codex runtime and mapped four-view case are prepared for original
review on macOS Intel. This is source/ordinary-process verification, not actual
macOS Codex acceptance. TASK-028 stays WORK; Pi2567ca8d, Agy90245489 and
OC11878ce1 acceptance remains qualified and unchanged. Claude/shared cycle are
pending; TASK-016 stays held.

## Runtime and pin

The public and private platform selectors now permit only Linux/aarch64 and
Darwin/x86_64. Unsupported combinations still refuse. The existing Linux native
SHA remains b32ece31af06440da980b733fb8fefdd1f193439595fda84096f1caaceec543f.
The Darwin selector uses the previously integrity-verified pinned 0.165.0 Intel
Mach-O SHA f8096ee535ca7af9c57e315e5680f58457ff49dcc5fc619e5ba5eca24293ffe2.
Registration, owned server and private visible-pane checks share that selector.
No dependency, public interface, subprocess mode, configuration default or
existing owner/SID/history/endpoint/handoff condition changes.

The [writer helper](codex-darwin-writer-implementation.md) has partial source
acceptance0d991542. It remains conditional on an exact verified pinned server
and its no-unlock/open-FD invariant, not a generic sticky-flag proof. Its comment
now explicitly distinguishes normal coordinated close from error-Drop field
close. Fresh [Rust metadata](codex-macos-rust-source-facts.json) also verifies
File(FileDesc) → FileDesc(OwnedFd) → OwnedFd::drop close, and O_CLOEXEC in file
open. No explicit unlock is introduced in this chain. New upstream contents
remain private outside Git as `.data`; only URL/blob/size/SHA metadata is stored.
Existing UDS canonicalization already matches pinned Codex; no path change.

## Existing actual case, OS controls and selector

The same one mapped node retains four views, six MAIN, at most six title/twelve
HTTP requests and exits[0,5,0,0]. It still tests initial owned registration/root,
idle delivery, held busy queue, response-loss uncertainty/exact-once, canonical
history, normal owner/timer finalization, failed-sync isolation, stale receipt
refusal, same-SID resume and imported context/new turn with preserved prefixes.
All prior functional assertions remain, except necessary OS/pin/path expressions.

The capsule accepts explicit Mac Intel or private Linux ARM Docker before client
lookup. Mac must pass existing inherited sandbox confinement before any lookup
or native launch; Linux retains the actual strace positive control and trace
assertion. The controller verifies confinement again on Mac. No Linux trace is
fabricated. Exact Mac Node22.19 bytes use the already accepted Node pin.

Darwin failure cleanup signals only captured PID/birth identities through
psutil, retaining TERM1 then KILL1 and recording forced cleanup as a failure.
Normal success still requires no forced cleanup, no remaining known native and
normal foreground exits. Linux pidfd cleanup remains. The import-config fixture
checks the canonical `/tmp` root and fixed private prefix instead of a Linux
literal spelling. This matches the existing product's already-resolved path.

The existing direct-only Intel workflow job selects Codex instead of Pi. It
uses the same free macos-15-intel runner, current wheel, private foundation and
existing mapped case, with approved30min job bound. Reused Linux job and dispatch
schema are JSON-identical. CI/release workflow files are untouched. No dispatch,
push, retry, local native client, new agent/thread, package publish or release.

## Selected timing

Manager selected the [source ledger](codex-macos-timing-proposal.md), including
the reviewer8239e827 busy-trigger CLI tail correction. Existing defaults15/stop5
stay fixed. Fixture CLI20/startup45/positive15/wait20/normal close35 compose to
controller1089, audited capsule1097, outer1134 including the separate config20
plus existing17 reserve. Busy hold79 overlaps already-counted work. All unchanged
negative4/2/1, absent-B5, cleanup1+1, product/helper/native deadlines, timer1h,
quotas and response-loss mechanism remain. Other120/Pi643/OC415/Agy763 selectors
are unchanged. These are finite fixture allowances, not an SLA or guarantee.

## Verification

From `works/`, on macOS ARM64 with ordinary Python processes only:

```sh
uv run --locked pytest -q
uv run --locked ruff check src/git_harness/harnesses/codex tests/native/codex tests/support/acceptance.py scripts/run_native.py tests/unit/test_codex* tests/unit/test_ci_release.py tests/unit/test_claude_channel_native_proof.py
uv run --locked ruff format --check src/git_harness/harnesses/codex tests/native/codex tests/support/acceptance.py scripts/run_native.py tests/unit/test_codex* tests/unit/test_ci_release.py tests/unit/test_claude_channel_native_proof.py
uv run --locked python scripts/lint_workflows.py
uv build
```

4008 PASS/18 native deselected/90.64% coverage with branch measurement/116.60s;
60 warnings.
Ruff/format37 files and workflow lint PASS. Build PASS; all111 runtime files are
byte-identical in current source/wheel/sdist. The existing29 distribution checks
PASS against private copies of the current-version artifacts. Only the verifier's
two artifact-directory expressions were redirected in memory; all checks and
product files remained unchanged. Old0.1.0 and current1.0.0 shared artifacts were
preserved; an initial unselected verifier attempt refused multiple versions.
Reproduce the selected-artifact check from `works/` with `uv run --locked python
../probes/TASK-028/check_codex_macos_distribution.py` after `uv build`.

Portable additions cover exact platform/pin selection, failure of Mac confinement
before lookup, captured-identity cleanup/timeout/reused PID, finite source call
counts, config CLI outside the audited controller, unchanged negative windows,
coupled hold and actual selected outer expiry/cleanup once on both OS aliases.
[Source controls](codex-macos-port-controls.json) retain every other fixture
assertion test AST, all pre-existing timing helpers and the rest of runner AST.
The real ordinary Darwin writer control remains in the full passing set.

Initial related check had775 PASS/5 FAIL: four old runner expectations and a
test-extraction Path dependency were updated for the approved source change.
The first full run had4007 PASS/1 FAIL because an older Pi AST extraction test
lacked the report used by already-accepted diagnostics. Adding only its empty
failure_observation test report preserves the strict changed-descriptor retry
oracle. No Pi product or native fixture changed and no replay is required.
The final full run above passed all checks; no incomplete native result is
reclassified. Original review of this coherent source precedes manager-selected
actual Intel execution. No actual Codex/macOS behavior is claimed here.
