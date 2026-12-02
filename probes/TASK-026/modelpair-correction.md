# TASK-026 pair-only receiver model transfer: source and installed preflight

Product5d934c81 implements the focused direction supported by6312ac9d/d38739a0.
Existing verified status observation records only Native model.id. The getter
reuses original process/context/view/generation/config checks and refuses an
ended/unknown owner, missing model or changed observation. No new registry or
public interface. Pure model_from_receiver validates complete native-ID-bound
snapshot and takes only the latest executor plan_model/model_name, requiring
exact selected-ID correlation. No fallback or slug-to-enum guess. Fresh candidate
optionally stores only that pair in ExecutorMetadata10/CascadeConfig1/planner1+28.
No execution identity, tools, permissions, prompt or opaque config is copied.

Regressions cover pair-only output, Unicode/native-ID/cursor behavior, wrong or
changed selected model, latest-null/no fallback, incomplete source, invalid pair,
missing/malformed Native status model, stale callback, changed conversation and
ended original owner. Existing reader/cursor and public capability behavior remain.

Exact verification:

-2967 macOS/89.94%/99.55s ([log](modelpair-macos.log)) and2967 Linux ARM/90.08%/
 114.86s ([report](modelpair-linux.json));12 native deselected/no skips.
-111 focused macOS+Linux PASS, including actual inactive-index model candidate
 preparation and installed CLI argv ([Mac](modelpair-focused.log),
 [Linux](modelpair-preparation.json)). Controller import/frozen source checks pass.
- Ruff and format261 source/test files pass. Build/exact106 wheel+sdist source
 files/import/public caps empty PASS ([package](modelpair-package.json));29 clean
 installed distribution checks PASS ([report](modelpair-distribution.log)).
- Wheel832dbad8f6aea86c7e6a237b190cd7fb1d21c8c1b3a067b7848a3db735275afa;
 sdist d4e87aacb7e259cabc86b6d3c7e0fae8b806009970f2a319ee37a5134fc06838,
 under `/tmp/task026-modelpair-dist/`. No user install/publication.
- Full QA441-input manifest99863569d4b6bd8044604abaf3f215b803e79586958f43568b02f24fade317c6.
 Final gate476-input manifestaae246ecbfe4267bce0a927160939f415b0ff63dbbbfa810cc99c2f2cfb781c0.
 All exact frozen inputs match. Preparation was repeated only after an editorial
 correction clarified that the current pair check uses executor metadata (not a
 new generator requirement). Both QA attempts were Native-absent and cleaned;
 final preparation report binds the final manifest.

[Gate](modelpair-preflight.md) uses one explicit fixed-local receiving reference
with actual current Core/model pair, then dead known owner, product import into
preserved existing index, and actual installed receiving/context/reply/read101/
prefix/second fully-idle Stop. Two synthetic Main calls total; unchanged strict
known title budget and45/60/85/audit/export/cleanup limits. Source sufficiency and
Native status-ID correlation remain unverified until the newly scoped actual run.

The explicit reference is TEST PREPARATION ONLY. It is not a product inference/
calibration prerequisite. A virgin configured receiver with no Native history/
executor metadata remains an unsupported full-writer gap reported to manager;
no workaround or default is introduced. Public writer/capabilities/recovery/reuse/
lifecycle/TASK-026 remain open. Native0, all QA containers removed. Exact original
component/preflight verdict and new manager finite binding required before ONE
new modelpair-result. Root owner AGENTS/LICENSE and past actual cases preserved.
