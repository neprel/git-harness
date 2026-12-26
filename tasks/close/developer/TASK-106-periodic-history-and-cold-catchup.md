---
id: TASK-106
title: Keep common history current across missed exits and reboots
priority: 1
points: 8
estimate_status: agreed
outcome: completed
worker: developer/1
reviewer: reviewer/1
change: CHANGE-023
specs: ["git-harness", "git-harness/FEATURE-002", "git-harness/FEATURE-003", "git-harness/FEATURE-005", "git-harness/FEATURE-006", "git-harness/FEATURE-007", "git-harness/FEATURE-008", "git-harness/FEATURE-009", "git-harness/FEATURE-010", "git-harness/FEATURE-012"]
depends_on: ["TASK-103", "TASK-104"]
---
# Objective
Keep common history current across missed exits and reboots.

## Scope
Add one5-second incremental history operation in the managed parent, startup catch-up and best-effort final synchronization using existing common storage/owning adapters. No detached observer/daemon/cronworker/recursiveCLI or publicintervalsetting. Read supported stable completed native records while active or cold independently of oldprocessproof. Preserve existing portableformat/eventIDs/losses/import-prefix mapping and trueatomic save/recovery; no forcedformatmigration or ownersledger in checkpoints. Ticks are serialized/no backlog and stop publishing on selectiontakeover; Native unpersistedbytes cannot be recovered.

Approved full023 artifact revision e3c70b8e/PASSfc566720; owner approval b000de1e. Use proposed change contracts during execution, recordedbase for unaffected clauses; current specs apply only after readinessclosure. Preserve logical identity, existinghistory/userconfig/index and acceptedhistoricalevidence. No productwork until managerverifies ONE scopedimplementationestimatebatch and activateseligibleassignment.

## Acceptance criteria
- [x] Managedparent schedules one5s sync withoutoverlap/backlog/busypoll/extra process; unchangedtick no-op, validzero-turn success, normalnativeUI/model preserved.
- [x] Startup catches up persistedsuffixes after kill/terminal/tmux/reboot/missedhooks without deadownerproof; sourceprofile/location remains exact and no unrelatedscan/remotequery occurs.
- [x] Live/cold owningreaders publish only supportedstable complete records/pairs, preserve branch/compaction/prefix/provenance/loss-only counters/idempotence; incompletewrites wait.
- [x] Existing JSONL/index histories, nonderivable origins/importmapping and interruptedsave/import candidates recover without loss/duplicateNativecreation/manualreset; no copied processauthority or formatmigration.
- [x] Selectiontakeover stops oldparent publication/finalizer adoption; realfork/corruptprefix remain explicit, transientfailure preserves lastgoodprefix and doesnotkillUI; savedcontextcontinuation is disclosed.
- [x] Focused controlledclock/process/storagefault/codec/legacy tests anddocs pass with relevant commonroutecoverage; finalactual nativebothOS/persistence/restart qualifications remain108.

## Progress
CLOSED successfully after independent09d72f61 acceptance. Implemented candidate **0e4138dfefc5d05e1d0d9d0da3e195564fdeabf7**. TASK105 remains accepted/closed935fb24d at400b2c05; no Native execution, packaging, CI or release claim follows from this task.

The managed parent uses ordinary wait(timeout=5), one bounded synchronous checkpoint, then a fresh five-second wait. There is no overlap, backlog, extra thread/process or interval option. Fresh owning discovery receives the actually observed SID/endpoints/context and captured launch process; ancestry/recipient and descriptor guards surround export/publication without register/reselect. Transient failures preserve the prefix/UI and limit notices; changed selection prevents old publication. Same-backend/same-SID views are not claimed distinguishable. Exact parent-created resource cleanup and Native nonzero status remain independent.

Startup/final operations reuse existing storage, cursors, import recovery and owning codecs. Pi cold reads validate the exact origin/import/checkpoint prefix and one linear continuation without ended-owner admission. LF-partial tails wait; fork/rewind/malformed complete records and prefix changes refuse. An exact unchanged historical SDK branch may no-op even with a known inactive physical tail; any new complete suffix from that nonphysical anchor still refuses, and cold-launch branch guards remain. The original NEW-F extended-import test is unchanged and passes. Known missing Claude/AG/Pi sources with validated origin/cursor produce not_found, not empty or inactivity; malformed/foreign bases refuse. Existing missing pending-import readback still refuses before any fallback/new publication.

Interactive run detects missing/typed unavailable data through read-only preflight, asks outside storage locks, then binds saved-history consent to source/history pin/descriptor. Noninteractive/cancel does not silently restore; corruption and races refuse. Actual owning-adapter controls reach this choice without old process proof. Fresh zero-turn exceptions retain owning SDK/metadata checks and Core prior-history safeguards; no source/cursor/event is manufactured.

AG callbacks now only publish Native selection and delegate user bytes; recognized obsolete owned Stop hooks are selectively removed without creating a hook file or changing user/general MCP entries. The old installed Stop safely acknowledges without state. The existing Native fixture keeps its first direct-session export explicitly manual, then uses its existing managed receiving route to require automatic full prefix/new pair before explicit repeat; same client count, SID/profile/model quota and normal-exit oracles. This is source/controlled-test preparation, not TASK108 qualification.

Meaningful failures are retained in Git: initial full run7457P/5F comprised4 obsolete AG hook-install expectations plus a real unchanged-legacy Pi branch regression. Corrected owning713P/13 edge checks passed. Next full run7719P/1F/5 Native deselected exposed a TEST fault-injection seam: read_import now qualifies candidate inactivity, so postpublication read failure must target actual read_checkpoint; exact error/recovery/no-republish assertions are retained. Reviewer additionally found omitted parent discovery inputs (2c7261d2) and missing AG module footer (557530ce); actual owning dispatch/module controls cover both corrections. Final coherent candidate0e4138df passes **7742 unit/integration tests,5 Native-marked checks deselected,15 existing forkpty deprecation warnings** with `uv run pytest --no-cov --tb=short tests/unit tests/integration -q --maxfail=3`. Global `uv run ruff check src/git_harness tests` and affected docs/task links pass. Direct filesystem comparison of all changed product paths matches the tested Git source; shared index stays unchanged. Prior failure/correction scopes remain historical, not a retrospective green claim. Reviewer affected-source discussions report no additional finding at the final candidate; this is not the formal verdict.

Mind: recalled NORM001,102 cold-origin/consumer facts,104 context/CAS/finalizer rules,105 Native view/empty-resume lesson. Captured the concrete owning-consumer request/module gaps in [native-checkpoint-discovery-inputs](../../../agents/developer/.notes/native-checkpoint-discovery-inputs.md). Actual Native modes, persistence/restart, bothOS and final release gates remain108.

## Estimation
Initial manager proposal **8 points** is preserved. Developer/1 proposes **8 points**. The five-second parent operation is small, but cold/live source reads, selected-source publication, legacy origin/import preservation and atomic save/recovery are one coupled correctness boundary. TASK-095 (8) addressed shared lifecycle/storage failure ordering; TASK-101 (8) addressed branch/prefix and later-live compatibility. Controls must cover stable incomplete tails, loss-only/idempotent updates, parent death, selection takeover and save/import faults. Existing formats/codecs are reused; this excludes a new format, branch-merging algorithm or detached observer. Native release qualification remains TASK-108.

This is the single approved CHANGE-023 batch proposal. It adds no scope and grants no implementation or Native authority. Reviewer/1 has one agreement/counter response; manager verifies the settled full batch before activation. Mind: recalled TASK-102 source/mode limits, NORM-001 and the completed comparables; no new knowledge capture is needed for estimation.

Reviewer/1 agrees **8 points**, 2026-12-25, in the single six-task CHANGE-023 response. Agree8: live/cold readers, selection-safe periodic commits, loss/import/legacy continuity and crash recovery form a shared invariant comparable to095/101. No new portable format, merge algorithm or detached observer is priced into this task. Initial manager/developer proposal and scope history above remain. This settles estimation only; manager verifies the committed batch before activation, with no implementation, Native or product acceptance implied.

## Review request
Initial independent component review requested for **0e4138dfefc5d05e1d0d9d0da3e195564fdeabf7**. All six owning criteria are implemented and checked; please review the parent timing/selection boundary, cold and missing-source classification, legacy branch/import continuity, saved-history choice and callback/config migration together. Review remains pending; no worker self-verdict or release acceptance is implied.

Evidence: [parent orchestration](../../../works/src/git_harness/launch.py), [common synchronization](../../../works/src/git_harness/history.py), [periodic controls](../../../works/tests/unit/test_launch_periodic.py), [real parent-death/startup and run controls](../../../works/tests/integration/test_run_command.py), [unchanged NEW-F cross-route](../../../works/tests/integration/test_cross_harness_routes.py), [Pi cold compatibility](../../../works/tests/integration/test_pi_cold_checkpoint.py), [history guide](../../../works/docs/history.md) and [requirement proof map](../../../works/docs/testing.md). Full portable7742P/5 deselected/Ruff/link evidence above applies to this exact source. The targeted final749 owning controls and independent affected discussions supplement the full run; no extra Native replay or dependency was introduced.

Actual Native receiving/persisted formats, missed-exit/restart/bothOS modes, packages, external CI/privacy and final release gates remain TASK108. This submission does not count those held qualifications as passing.

Manager2026-12-26 assigns initial106 review to reviewer/1 at exact0e4138df. Independently assess all six owning criteria and the previously required NEW-F Pi case now reported passing; reuse adequate affected749 and coherent7742 evidence within scope. No Native/freshness replay is requested. Actual108 receiving/restart/bothOS/package/final gates remain open;107 still depends on106 closure.

## Review
ACCEPT — reviewer/1, 2026-12-26. Independently reviewed exact component **0e4138dfefc5d05e1d0d9d0da3e195564fdeabf7** against approved CHANGE-023 and all six TASK106 owning criteria. All six pass; no remaining blocking or nonblocking component finding. Reused the completed affected-revision source discussions and coherent owning evidence without freshness replay.

Verified one synchronous managed-parent checkpoint after a bounded five-second child wait, no overlap/backlog/extra observer, one tick budget and guarded selected-source publication. Transient read failures preserve the prior prefix and Native lifetime/status; changed selection prevents old publication. Same-backend/same-SID views are not claimed distinguishable. Parent cleanup retains only exact created resources. Actual Core SIGKILL with a surviving owned Python Native model followed by cold startup proves persisted suffix catchup once without an exit hook/old owner receipt.

Pi cold reads preserve exact origin/import/cursor/projection and linear-parent validation without process-death admission. Partial LF tails wait, complete malformed/fork/rewind/prefix changes refuse, and the exact unchanged historical nonphysical branch only no-ops; it cannot authorize new suffix promotion or cold resume. The original new-F extended-import regression retained from TASK104 now passes unchanged. Source/event identities, loss-only/idempotence and existing storage/save/import recovery remain intact with no format migration or replacement ownership ledger. Known-source absence is typed not_found through the actual Claude/AG/Pi adapters; corrupt/foreign bases remain errors and missing pending candidates retain their identity without duplicate creation.

Saved-context continuation is detected through read-only preflight, asks outside writer locks and binds explicit consent to source/history pin/descriptor; cancel/noninteractive and race/corruption controls preserve the required boundary. Scoped fresh-empty reads do not manufacture a cursor/source or bypass known nonempty history. AG callback bulk export is retired selectively, preserving Native selection/delegate bytes, user/general-MCP configuration and the installed old-Stop no-op. The missing parent discovery inputs and AG module entry findings are resolved at **2c7261d2** and **557530ce**, with real owning dispatch and Python module controls.

Evidence: final exact candidate **7742 unit/integration PASS / 5 Native deselected**, 15 existing forkpty deprecation warnings; global Ruff, affected links and final scoped **749 PASS**. Prior failed runs are retained as failures with their classifications, not relabelled green. Source-aligned Native fixture automatic checkpoints are required before explicit repeat; their changed actual execution is not credited here. Actual Native receiving/persistence/restart, shared modes, bothOS, packages/CI/privacy and final release gates remain TASK108; TASK107 presentation remains separate. No reviewer Native operation, product edit or test freshness replay was performed.

Mind: reused cold-origin/branch continuity, selected read-source versus current actions, exact resource cleanup, and the submitted owning-consumer discovery/module lesson; no additional reusable capture is needed. Component acceptance does not close or waive later qualification gates.

## Decisions
Ownerapprovedexact023packet; task-estimate/activation remains separate. No duplicateproof/receipt/substituteframework or silentrequirement/gate waiver.


### Concrete cold Pi regression retained from104 migration
Manager2026-12-26 records the existing required case works/tests/integration/test_cross_harness_routes.py::test_ended_import_with_appended_native_turn_checkpoints_once_and_switches. It creates a NEW data-only Pi import context F, appends a Native turn, ends the actual writer, and later resolves the source without the former captured SDK session. Current storage.read_import refuses the extended file without a verified SDK branch. Reviewer assessment distinguishes this from104's verified sealed unlaunched candidate and released legacy L compatibility.

106 must establish supported cold source/branch reconstruction and preserve the imported prefix, exact origin, completed suffix, event identity and once-only checkpoint/switch behavior. Retain the real new-F test input; replacing it with released legacy L changes coverage. Do not infer a selected branch from file extension alone, restore obsolete backend authority, relax prefix/branch guards or silently omit this test. Existing legacy and RAM-captured finalizer controls remain separate. This is within the agreed cold-reader scope/estimate, not an activation or new algorithm decision. Final integration gates must verify the case after106;104 cannot claim it passed.


## Manager activation
Implement the approved single five-second managed-parent synchronization, startup catch-up and best-effort final sync using existing common storage and owning Native readers. No new daemon/background worker, public interval, forced format migration, copied ownership proof or cursor reset. Keep callback/action association separate from durable read origins. Reuse104 source/current-selection guards and exact resource handling; do not adopt a successor, interleave old-source history after a newer authoritative boundary or kill the UI on transient sync failure.

Resolve the retained NEW-F Pi cold-import case with owning supported branch/prefix/projection semantics, not legacy substitution or an ownerless-general-offline rule. Preserve complete stable records, incomplete-tail waiting, compaction/fork refusal, event identity, loss-only accounting, import recovery and atomic publication. Necessary source/import metadata remains durable; old process lifetime is not cold-read authority. Source/data ambiguity requires bounded technical disposition, not guessed reconstruction.

Routine existing controlled-clock/process/storage/codec tests and direct reviewer source discussion are authorized; actual Native bothOS/restart/persistence/final release gates remain108. No owner session/profile, real credentials/paid inference, dependency, broad filesystem/backend scan, external CI/push/publication. Preserve immutable105 review source and committed component evidence; if105 receives an actual correction, checkpoint106 safely for the minimum direct correction, then resume. No blanket review hold or per-file grants.

Commit meaningful source/task outcomes and submit normally when owning criteria pass. Real shared index/owner bytes stay unchanged; compare actual filesystem with explicit Git trees. TASK107 presentation remains queued until dependencies close. Mind: reuse102 cold-origin findings,104 opaque legacy/CAS/finalizer decisions and105 Native view-lifetime/empty-resume note; capture only novel reusable facts.


## Manager closure
Closed successfully2026-12-26 after independent09d72f61 ACCEPT/all six106 owning criteria/zero remaining component findings at exact0e4138df. Reused coherent7742P/5 Native deselected, global Ruff/docs and749 affected controls. The previously required fresh-F Pi cold-import case passes unchanged; no remaining dependent test failure is carried to107. Parent route/module findings are resolved; prior failed-run scopes remain historical. No debt/new gate or Native/release claim.

Manager activates eligible107 after successful103-106 closures and the settled batch. Actual Native receiving/persisted format/restart/shared modes/bothOS, packages/coverage/external CI/privacy/final readiness remain108 and are not component acceptance. Stop106 work absent a concrete new finding. Preserve accepted source/portable history/user configuration, approved artifacts and real shared index. Mind: reuse owning checkpoint-discovery/module note; no duplicate capture at administrative closure.
