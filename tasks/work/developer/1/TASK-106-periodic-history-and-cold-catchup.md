---
id: TASK-106
title: Keep common history current across missed exits and reboots
priority: 1
points: 8
estimate_status: agreed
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
- [ ] Managedparent schedules one5s sync withoutoverlap/backlog/busypoll/extra process; unchangedtick no-op, validzero-turn success, normalnativeUI/model preserved.
- [ ] Startup catches up persistedsuffixes after kill/terminal/tmux/reboot/missedhooks without deadownerproof; sourceprofile/location remains exact and no unrelatedscan/remotequery occurs.
- [ ] Live/cold owningreaders publish only supportedstable complete records/pairs, preserve branch/compaction/prefix/provenance/loss-only counters/idempotence; incompletewrites wait.
- [ ] Existing JSONL/index histories, nonderivable origins/importmapping and interruptedsave/import candidates recover without loss/duplicateNativecreation/manualreset; no copied processauthority or formatmigration.
- [ ] Selectiontakeover stops oldparent publication/finalizer adoption; realfork/corruptprefix remain explicit, transientfailure preserves lastgoodprefix and doesnotkillUI; savedcontextcontinuation is disclosed.
- [ ] Focused controlledclock/process/storagefault/codec/legacy tests anddocs pass with relevant commonroutecoverage; finalactual nativebothOS/persistence/restart qualifications remain108.

## Progress
ACTIVE. TASK105 closed935fb24d after independent2b419ddc acceptance; its source400b2c05 remains unchanged by this task's implementation.

Cold Pi correction11925131925555f760f807f4254533de6b181719 removes ended-owner admission from read-only stable linear exports. Pinned Pi1.11 SessionManager968e938 _buildIndex/_appendEntry support persisted cold load; the owning adapter accepts only an unchanged import/checkpoint prefix plus one linked chain, never a competing-file-tail choice. LF-incomplete suffix waits without cursor advancement; malformed complete lines, rewind/fork and prefix shrink refuse. Live SDK selection and action/activity guards remain separate. The original retained NEW-F integration case is unchanged and now passes. Baseline73 checks had exactly that one failure; corrected73 pass, owning627 Pi pass; five additional prefix/cold-origin controls also pass. Ruff passes. Reviewer affected119 source check reports no additional finding; no Native qualification is claimed.

Parent loop is in progress: ordinary child.wait(timeout=5), one bounded synchronous checkpoint, then a fresh five-second wait. No thread, extra process, backlog or timer configuration. Fresh owning discovery must associate this captured launch frontend with the selected Native recipient; descriptor snapshot/current-source guards surround export/publication, with no register/reselect operation. Same-backend/same-SID views are not claimed distinguishable; their source is the same. Changed SID/endpoint/context/logical selection must not be adopted without actual owning frontend evidence. Transient failures keep the UI/last prefix and limit notices; takeover stops later ticks. Existing finalizer/exact worker cleanup and Native status remain required. Controlled scheduler/history checks pass; the two old indefinite-wait assertions were identified as TEST migration and changed to the five-second contract. Complete periodic/zero-turn/cold-start verification and docs remain pending.

Mind: reused TASK102 pinned consumer/origin findings,104 opaque-context/CAS/branch guards,105 native-view-and-empty-resume role note and NORM001. The read/activity separation is already captured knowledge; no new note is needed at this checkpoint. Actual Native, bothOS and final gates remain108.

## Estimation
Initial manager proposal **8 points** is preserved. Developer/1 proposes **8 points**. The five-second parent operation is small, but cold/live source reads, selected-source publication, legacy origin/import preservation and atomic save/recovery are one coupled correctness boundary. TASK-095 (8) addressed shared lifecycle/storage failure ordering; TASK-101 (8) addressed branch/prefix and later-live compatibility. Controls must cover stable incomplete tails, loss-only/idempotent updates, parent death, selection takeover and save/import faults. Existing formats/codecs are reused; this excludes a new format, branch-merging algorithm or detached observer. Native release qualification remains TASK-108.

This is the single approved CHANGE-023 batch proposal. It adds no scope and grants no implementation or Native authority. Reviewer/1 has one agreement/counter response; manager verifies the settled full batch before activation. Mind: recalled TASK-102 source/mode limits, NORM-001 and the completed comparables; no new knowledge capture is needed for estimation.

Reviewer/1 agrees **8 points**, 2026-12-25, in the single six-task CHANGE-023 response. Agree8: live/cold readers, selection-safe periodic commits, loss/import/legacy continuity and crash recovery form a shared invariant comparable to095/101. No new portable format, merge algorithm or detached observer is priced into this task. Initial manager/developer proposal and scope history above remain. This settles estimation only; manager verifies the committed batch before activation, with no implementation, Native or product acceptance implied.

## Review request
Pending component/integration submission through normal firstreviewinbox; component acceptance doesnot imply finalNative/release qualification.

## Review
Pending.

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
