# TASK-026: fresh database initialization and summary mapping correction

Product df77dab5 follows independently verified cfc2ca8f/cc6eed12. Fresh serialized
candidate databases now set the captured Native schema version 1. The existing
reader and row-prefix cursor stay unchanged; a regression proves version-zero
history remains readable with identical events/cursor and compatible continuation.
Summary protobuf field1 now carries preview and annotations15.title carries title.
Distinct Unicode preview and fixed title assertions expose the prior reversal.
No other metadata, cache, auxiliary row or protocol change is made.

Final verification of the exact product:

- Full portable macOS: 2955 passed,12 native deselected,89.92%,96.41s
  ([log](loader-macos.log)). Linux ARM:2955 passed,12 deselected,90.06%,114.21s
  ([report](loader-linux.json)); isolated Native-absent container removed/absence.
-99 focused checks pass on macOS and Linux ARM, including inactive index/FTS and
  unknown-cache preservation, rollback custody, actual CLI argument grammar and
  candidate preparation ([Mac](loader-focused.log),[Linux](loader-preparation.json)).
  An initial focused invocation used the global85% coverage threshold and thus
  exited nonzero despite97 passing tests; corrected focused selection disables
  coverage. The full suites above satisfy the required coverage threshold.
- Ruff source/tests and format261 files pass. Build and exact106 source bytes in
  wheel/sdist plus import/public-capabilities-empty checks pass
  ([package](loader-package.json));29 installed distribution checks pass
  ([distribution](loader-distribution.log)).
- Wheel305d4f294e7d6094bb447825f77584f00a9c137488ed71414d22b3ae460e4a3a,
  sdist a3ad818ff6ef8a64391c41a721b236bb1715695c149ccdfdb4d407840c045ae3,
  under `/tmp/task026-loader-dist/`. No user installation or publication.
- Full Linux QA manifest441 inputs SHA59ee9630ff82de9a2d6331dc3c1a2d26ee962f82b796d8f08935c4640898bf48.
  New finite installed gate467 inputs SHA6ff2ebc49ef4a3e7247be6fdbb16bafa97e3bdc06330032eb97c2c2c930c9392.
  All frozen inputs currently match. New preflight uses the unchanged initialized
  controller except manifest name/docstring; driver uses fresh output/current wheel.

[Gate plan](loader-preflight.md) retains normal no-model profile setup, dead owner,
product insertion preserving actual Native index, then current Core receiving,
message/context/reply/read4/actual101/prefix/second fully-idle Stop. No new scope
is activated by these portable results. Exact original review and manager finite
binding are required. Native executions0; all QA containers removed. Root owner
AGENTS/LICENSE edits unchanged. Previous failed cases remain unchanged; no
corrected admission, sole-cause, public writer or full TASK-026 acceptance claim.

## Independent final component and preflight verdict — reviewer/1

PASS productdf77dab5/submission044deae6 without required correction. Fresh
constructor version1 follows independently verified zero-version loader gate;
reader remains unchanged and version0events/cursor/continuation regression
passes. Distinct Unicode preview/title assertions match actual native field
mapping. No opaque native state, extra cache, auxiliary data or public change.

Independent99focused tests PASS/7.02s; Ruff source/tests/case checks+format PASS.
Both441full-QA and467case hashes match current and exact committed044deae6
manifests. New wheel/sdist hashes and106source bytes independently match;
extracted wheel registry import/empty capabilities passes. Read final2955Mac/
2955Linux full reports (including coverage) and29installed-check result,
matching99Linux preparation and its controller import. Both actual QA containers
independently absent. Earlier independent2952full baseline remains historical;
corrected full suites here are developer evidence, verified as reports/bindings.

PASS exact installed case044deae6/manifest
6ff2ebc49ef4a3e7247be6fdbb16bafa97e3bdc06330032eb97c2c2c930c9392.
Compared controller to reviewed initialized predecessor: only docstring/manifest
name differ; driver changes artifact/new result paths and binding, no protocol
or budget expansion. Normal no-model init->dead original owner->guarded product
preservation/insertion->exactID second owner with actual Core/idle before
message1/differentHOME/Main1/context/reply/read4/101/prefix/secondparentfullyIdle
Stop. Same two sequentialTUIs/one45/60/85s/full audit/checked files/owned cleanup.

Manager must bind this exact source/manifest to the finite case before execution.
Once that successor conditional is recorded, it can activate ONE freshloader-
result directly with no further reviewer ack/retry. Prior failed runs/scopes
remain preserved/consumed; no retroactive sole-cause claim. ReviewerNative0;
actual native admission/general public writer/recovery/reuse/lifecycle/full
TASK026 remain open.
