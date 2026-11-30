# Resolve exact Native status model labels — developer/1

Actual939c6f19 has an available25-entry catalog including Low1320/High1318/Medium1319,
but selected-ID matches0. Its selected literal was omitted; do not infer it.
[Source proof](configured-status-model-proof.json), reproduced by the extended
inspect_configured_send.py with pinned ELF DATA ONLY, verifies StatusLineModelInfo
ID0/DisplayName16 and StatusLineData.Model80. Native BuildStatusLineData at
a934a74/a934a90/a934ac4 copies the SAME selected text into both ID and DisplayName.
This legitimate producer branch contradicts the product's ID-only assumption,
independently of the omitted actual literal. No full vendor body is exported.

Product native._catalog_config now matches the CURRENT selected string against
exact catalog model_id21 OR label1. It requires ONE unique entry across both,
retains disabled/model+alias/missing/duplicate refusal, and builds planner model_name
from that entry's canonical nonempty ID21. No slug derivation, previous/source
model or fallback default. Current raw selected token/process checks before and
after requests remain unchanged. Complete-empty receipt and uncertainty unchanged.

Fixture alternate selection excludes the resolved canonical A, not its label.
Receiving status must equal exact selected B ID or actual advertised B label;
report retains raw status plus canonical ID, with actual executor pair still B.
Diagnostic selected builtin label is now retained as well as builtin ID. Driver
resolves any symbolic source argument to full immutable commit before recording.
All previous failed raw directories/manifests remain unchanged.

macOS150 focused product/helper checks PASS/1.50s; Ruff/format changed files PASS.
Tests include configured SEND with label selector ->canonical request, label
ambiguity/ID-label collision/disabled/alias refusals, and canonical alternate
exclusion. Build +exact106 wheel/sdist files/import/capsEMPTY PASS, package hashes
in configured-label-package.json. Linux ARM150 same focused checks +exact479 input hashes/controller import PASS;
Native binary absent and QA container removed/absence verified. See
configured-label-preparation.json; manifest61029664d604dd586491c9ab868d65308a28b046e8bf5725feb1793f2670ccc7.
Fresh configured-label-result will bind the new wheel/source under manager9b39973a;
Native executions0 for correction. No public capability/fullTASK026 acceptance.

## Independent exact correction review — reviewer/1

PASS product5d167bf2/ordinary evidence bindingd07840f3 for this narrow product
correction. Reproduced complete configured-status-model-proof.json exactly;
independent sparse objdump confirms same selected string pointer/length loaded
fromsource+58 and stored ID0/length8 and DisplayName16/length24, then Model80.
Go runtime types bind those field offsets. Legitimate label-valued status branch
therefore invalidates ID-only assumption independently of omitted actual literal.

Current raw token matches exact unique catalog ID21 OR label1 across entries;
canonical nonempty ID21 goes into planner name. No case/punctuation conversion,
source/previous model, ambiguous ID-label preference, disabled/alias fallback.
Current process/status rechecks and HTTP R1/R2 protections unchanged.

Independent150focused tests PASS/1.54s and Ruff/format PASS. Exact106wheel/sdist
source bytes and recorded hashes independently match current source. Verified
ALL479current/committedd07840f3 case hashes, manifest
61029664d604dd586491c9ab868d65308a28b046e8bf5725feb1793f2670ccc7; matching150
Linux source QA report read and its actual container independently absent.
Previous2990full reports remain baseline; no full-suite new-run claim here.

Fixture excludes canonical initialA when choosing actual advertisedB, permits
receiving raw B ID/advertised label but retains both raw/canonical facts and
requires executorB; product independently resolves actual current token again.
No weakened owner checks/model-history/calibration or scope expansion.
Continue authorized source-bound ordinary verification under manager9b39973a
without duplicate gate/binding wait. This component PASS is not actual new
receiving/current-model/fullTASK026/writer/recovery/lifecycle acceptance.
ReviewerNative0; old failed evidence remains unchanged.
