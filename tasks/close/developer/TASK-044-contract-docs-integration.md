---
id: TASK-044
title: Verify latest contracts and update current user documentation
priority: 1
points: 13
worker: developer/1
reviewer: reviewer/1
change: CHANGE-012
specs: ["git-harness/FEATURE-003#R6", "git-harness/FEATURE-006", "git-harness/FEATURE-011", "git-harness/FEATURE-007", "git-harness/FEATURE-008", "git-harness/FEATURE-009", "git-harness/FEATURE-010", "git-harness/FEATURE-012"]
depends_on: ["TASK-041", "TASK-042", "TASK-043"]
---

# Objective

Demonstrate current all-five contract behavior with latest clients and publishable
documentation that does not claim a fixed harness release allowlist.

## Scope

Root/works README, current works/docs and maintained specification references,
installed-package/portable/native integration and documented actual limitations.
CHANGE-012 contract application/archive remains manager authority after closure.

## Acceptance criteria

- [x] Remove concrete harness release support tables and obsolete pinned-build/CPU
  claims from README/current user documentation, including setup, CLI guidance,
  sources/testing references. Explain actual functions/interfaces/limitations.
  Exact observed client versions remain in technical reports/manifests; retain
  Python requirements, internal schema names and historical task/archive/upstream
  evidence without rewriting them as new acceptance.
- [x] Verify installed-package config, ownership, check/message, lifecycle,
  watcher/timer/stop and portable/native history against the approved existing
  contracts. Use the latest resolved clients in isolated Linux Docker/hosted
  macOS with private state/local mocks; no paid inference or owner configuration.
  Same per-adapter native selection and one shared cycle, no universal pair replay.
- [x] Real latest-contract changes produce concrete findings and required adapter
  corrections, not skipped gates, old-version fallback or weakened assertions.
  Coordinate substantial public-interface/scope changes before implementation.
  Verify affected approvals/coverage for the final exact source.
- [x] Record exact tested artifacts/results and material limits. Prepare reviewable
  patch release/install guidance for owner-started supervisor bootstrap; do not
  publish/tag, replace native sessions or install triggers without authorization.

## Execution

TASK-041/042/043 are closed. Manager assigns developer/1 the eligible integration work. Evidence:
probes/TASK-044-contract-docs-integration/. Manager coordinates hosted CI and
release selection after independent review; no independent push or dispatch.

Initial preparation: removed application release labels/build-policy text from
current READMEs/docs and native configuration guidance; raw historical evidence,
Python/internal format and Git Harness own installation pins remain. Acquisition
supports the existing GitHub job token only at the official latest API boundary;
Linux uses an ephemeral BuildKit secret and macOS a preparation-step-only env.
No token is in npm/native process environments or reports. Provisioning/CI182P;
Ruff/import formatting corrected. Existing Docker is Linux/aarch64; checked only
uv0.13.0 in its old image, zero native clients. Next build is a new latest image,
not reuse of those old clients. See probes/TASK-044-contract-docs-integration/PLAN.md.
No push/dispatch/publication or owner-native execution. Exact candidate and hosted
plan will go to manager before any such coordinated external execution.

Linux r1 acquisition complete in a new snapshot/image: actual Codex0.174.0,
Claude2.1.337, OpenCode2.4.6, Pi1.8.0, Antigravity1.5.26. Exact source hashes,
image ID and actual install manifest are in linux-r1-*.json. All5artifact integrity
and installed origin checked; job token absent from final image env/files.
The four existing offline version foundation gates all pass with actual child
network denials, fresh private state and container removal; no model inference.
Existing per-adapter acceptance then one cycle is now running serially in separate
offline containers, stopping at the first concrete failure. No owner-host native
execution or old-client fallback. Snapshot is a local preflight, not final hosted
exact-source acceptance. Current docs/CI label cleanup continues independently.
Portable first run had only one old Pi warning-text assertion; worker updated it
to required entry/uncertainty wording, preserving idempotence/user resource guards.

First concrete latest functional failure: Codex0.174.0 existing acceptance
failed in4.30s with HistoryConflict at codex/storage.py:_locate, after _index
returned no usable exact-session rollout. Current reader names state_5.sqlite;
actual missing-path cause is not yet confirmed. Sanitized failure frames/report,
actual artifact hashes, exact image/source and container removal are retained in
linux-r1-acceptance-codex.* and linux-r1-acceptance-results.json. Serial loop stopped;
no remaining adapter or cycle is claimed. Investigate actual latest storage/API
contract before any broad change; preserve original assertions and no old fallback.

Codex diagnosis and correction checkpoint: see
probes/TASK-044-contract-docs-integration/CODEX-DIAGNOSIS.md. Diagnostic-only replay
preserved the failure and found an exact matching index row only after the first
lookup; filename/schema selection was not the cause. Manager confirmed narrow
live owned-peer path capture is in scope. Correction uses existing thread/read,
original owner/peer/root validation and shared budget, then unchanged storage
checks. Cold authority unchanged. Targeted runtime/API/storage188P and Ruff pass;
native replay remains required. Prior preparation portable5116P, coverage90.93%.

Corrected portable regression:5130P/18native deselected/61warnings,90.94% total
coverage. Runtime/API/storage192P includes wrong native SID/cwd and shared budget.
The r2 unchanged Codex case passes initial queue/uncertainty/live/cold portions,
then fails resume before registration. Two diagnostic-only captures pass; no
cause is confirmed and neither erases the original failure. A small failure-only
closed exit/known-warning projection was added to the existing fixture.

Independent Claude r2: ordinary positive message after the unsent negative and
C-c clear returns deferred3/none, "session cannot safely accept input". Closed
projection saved; safe refusal is retained. Channels controller866 fails its
obsolete literal client SHA before functional assertions; corrected only to the
parent's actual verified acquisition record plus same executable/verify_client.
Remaining active fixture literal hashes are Node prerequisites or mock prompts.
Imported case submits but fixed mock rejects a request; the wait for FIXED omits
its existing unexpected-request guard and does not finish. Closed flags/routes
were captured, then only the owned container stopped/removed. This case is
aborted/incomplete, not a timed failure or pass. The route already matches the
fixture's beta=true route; request-shape cause remains unconfirmed. Existing
remaining(1) guard is now called in that loop, preserving FIXED/history checks.
Existing closed CLI diagnostics are enabled on Linux too; imported first rejected
classification exports only whitelisted reason/shape facts. Fixture224P; Ruff and
native selection completeness pass.

R3 exact product snapshot and installed source-matched wheel are recorded in
linux-r3-source.json/linux-r2-wheel.json. It derives offline from the same newly
resolved latest r1 acquisition; no older client is substituted. Codex, Claude and
OpenCode existing selections now run independently in private unmounted containers
with original confinement/resource limits. R3 results remain pending. No staging,
push, hosted dispatch, publication or owner-native execution. Root LICENSE hash
still fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341.

## Review request

Checkpoint only, not a completed submission. Source commit:
`f093d42b711200fe34f1ebd3d15f17c0765f3c8b`, exact49 paths. The task stays
`work/developer/1`. Manager granted the shared-index checkpoint window and will
route independent candidate/failure assessment before hosted execution.

Current source/artifacts/results/limits:
[RESULTS.md](../../../probes/TASK-044-contract-docs-integration/RESULTS.md).
Proposed existing hosted execution:
[HOSTED-PLAN.md](../../../probes/TASK-044-contract-docs-integration/HOSTED-PLAN.md).
R7 wheel SHA256 `be236afb09ce2f91551db072716758ab7544f43cc257335392b7229d19e6da48`;
111 installed source files match the recorded435-file product snapshot.

Current regression:5174portable passed/18native deselected/61warnings,90.95% total
coverage; Ruff/formatter/source whitespace pass. All5 private installed macOS ARM
configuration/invocation/idempotence/user preservation checks pass,0native calls.
Original Linux R7 selections pass Codex1, Pi1, OpenCode4, Claude Channels/import2,
and the shared five-switch cycle1. Ordinary Claude original case exits nonzero
at controller971; a single diagnostic case passes fresh/resume native0 with clean
original finalization, so the original cause remains unconfirmed. Antigravity
completed-turn case passes; delivery's current watcher reply lacks leading
characters in the actual output-only renderer. It remains incomplete after
diagnostic owned-process termination; timer had not started. No stale frame,
transport acceptance or interrupted exit substitutes for required proof.

Concrete source corrections and native-contract provenance are in RESULTS.md.
Pi native SystemMessage context now has explicit existing loss accounting with
prefix/cursor validation; no common SYSTEM schema or runtime config transfer.
Pi restored physical-origin and stable-live checks exclude only observational
client_version while retaining exact captured opaque context and actual owner.
Claude resumed supervisor preserves validated exact origin rather than refreshing
its diagnostic release. The final source includes only specific observed native
mock reminder/registry updates, not catch-all acceptance. Earlier failures,
diagnostic setup failures and interrupted runs are retained separately.

Unresolved original native gates prevent completion/queue submission. No further
repeats-to-green, push, hosted dispatch, release/tag/publication or owner bootstrap
has been performed. Root LICENSE remains byte-identical at recorded hash.

## Review

## Decisions

Initial estimate13: integrated latest-client contracts and native mock behavior
are the uncertainty; documentation should remain short and engineering-focused.

Manager integration note: TASK-043 is closed for its provisioning deliverable,
not native acceptance. Its technical report records the official Antigravity
metadata403; resolve actual latest acquisition in this integration context or
report the concrete blocker. Never substitute the old pinned release or treat
mocked metadata success as a native pass. TASK-042 remains a required dependency.

Manager metadata-only follow-up: the same official Antigravity latest endpoint
succeeds using existing authenticated gh; the original public response is in
probes/TASK-044-contract-docs-integration/antigravity-latest-release.json. Required
Linux/macOS artifacts publish SHA256 digests. No archive or native client was
downloaded/executed. This is an observation, not a release pin. If the hosted
installer encounters anonymous API rate limits, investigate normal existing
GitHub job authentication in the provisioning boundary; no old-release fallback
or new authentication service, and no real tokens passed to native test clients.

Manager/1 activation: dependencies041/042/043 independently accepted and closed. Start documentation cleanup and existing isolated latest integration preparation. Coordinate the exact source and hosted execution plan with manager before push/dispatch; no native owner-host execution, paid inference, publication, session replacement or trigger installation. Report concrete latest-contract drift; no older-client fallback or additional framework.

Manager/1 requests independent in-work candidate/failure assessment by reviewer/1: exact source f093d42b711200fe34f1ebd3d15f17c0765f3c8b and checkpoint f5edd63e0bf0950ae44c2935528a92ac03425417. This is not a complete submission, acceptance or task transition. Check approved CHANGE-012 scope, current docs, actual client metadata/identity separation, narrow fixture changes and unchanged protections. Independently inspect original ordinary-Claude exit and Antigravity current-render evidence, identify concrete defects/next minimal diagnosis and assess HOSTED-PLAN.md. Preserve all failures/limits; no green-seeking reruns, source edits, owner-native execution, push or dispatch. Record assessment under existing task probes and notify manager. Task remains work/developer/1.

### Independent in-work assessment, reviewer/1

Assessed candidate `f093d42b711200fe34f1ebd3d15f17c0765f3c8b` /
checkpoint `f5edd63e0bf0950ae44c2935528a92ac03425417`; no final acceptance or
lifecycle transition. All49 candidate hashes and435 product-manifest hashes match.
A1 (P1): Codex live-path repair rebuilds ReadHistoryRequest without cursor/dry_run.
Independent ordinary-data regression confirms direct storage rejects a changed
sealed prefix while the live-path route accepts it after dropping the cursor.
Preserve request fields/budget and verify affected prefix/delta cases before any
hosted candidate acceptance. No codec/Core weakening.
Original Claude exit971 lacks numeric pane/native exit and finalizer phase in
retained original evidence; later instrumented success does not diagnose it.
Original Agy watcher transport succeeded but exact current reply prefix is absent;
timer not started and interrupted exit is not normal cleanup. Passing agy-render
diagnostic uses R3 image, not R7. Native output versus renderer/DSR ordering remains
unproved. Assessment proposes only narrow closed-fact exit and bounded raw-output/
current-render diagnosis, not repeats-to-green or weaker oracles.
[Full assessment, source scope, hosted-plan disposition and reproducer](../../../probes/TASK-044-contract-docs-integration/reviewer-assessment/ASSESSMENT.md).
Task stays work/developer/1. No shared product/source edits, native execution,
installation, Git staging/commit, push or hosted dispatch by reviewer.

Manager/1 coordination decision: read correction-A1/CAPTURE-PLAN.md and one-line A1 request-preservation diff. Proceed with its exact-source Codex/cycle verification and one scoped original-selection Claude/Agy diagnostic capture plus data-only renderer replay, after recording script/source/wheel hashes. This remains TASK-044 investigation, not native acceptance or requirement change. Existing waits/assertions/budgets/owner controls remain; capture outcomes and missing evidence truthfully, stop after concrete finding or explicit limitation. No new product logging API/framework, owner-native execution, push/hosted dispatch or publication.

Developer/1 A1 verification and scoped diagnosis: preserve original Codex request
cursor/dry_run when replacing session/path/remaining budget. Unchanged reviewer
reproducer fails before and passes after;194 focused and5176 portable tests pass,
18native deselected,61warnings,90.95% coverage. Corrected installed source-matched
wheel aa71ea035be1bbb0175deebbff1c36642852ea747aa50ba2d04a5b2d9696e239
passes original Codex1 and shared cycle1. The single coordinated Claude capture
has ordinary/Channels2P and imported1F at inherited exit-zero assertion; imported
numeric outer pane capture is missing; retained imported native0/helper0/cleantrue
was initially overlooked and corrected after independent assessment. Ordinary clean0 does not
diagnose R7. Single Agy capture checkpointP/delivery incomplete watcher; verified
owned interruption only, timer not started. Complete bounded raw stream replay
matches original failed current frame exactly; DSR-race cause is not proved.
No repeats or guessed source changes; manager notified, native work stopped.
Detailed evidence/limits and immutable provenance:
[correction-A1/RESULTS.md](../../../probes/TASK-044-contract-docs-integration/correction-A1/RESULTS.md).
Task remains work/incomplete, no hosted/push/publication; root LICENSE unchanged.

A1 exact source checkpoint: `91474956e5d0251140aa53219c52715d885be015` (two product paths).

Manager/1 requests follow-up independent assessment, task still work: source91474956e5d0251140aa53219c52715d885be015 / checkpoint8df695f0d97834d5ebe83d3d6a3be43769afa3cf, correction-A1/RESULTS.md. Verify A1 with unchanged original control and request-field/prefix preservation. Inspect captured Claude exit evidence and actual Agy ordered terminal stream/replay for the smallest demonstrated next correction or precise missing capture boundary. No additional native runs, speculative frameworks, source/oracle/status changes or acceptance of incomplete gates. Preserve historical evidence and distinguish original candidate gates from instrumented diagnosis. Notify manager with concrete findings.

### Independent follow-up in-work assessment, reviewer/1

Source `91474956e5d0251140aa53219c52715d885be015` / checkpoint
`8df695f0d97834d5ebe83d3d6a3be43769afa3cf`: A1 closed with independent141
ordinary checks including unchanged original control, cursor/dry_run and prefix.
Task remains work, no final acceptance. Raw Claude events contain three helpers,
including629/native640 with distinct source hash and native0/helper0/clean=true;
RESULTS assertion onlytwo helper invocations is incorrect. Outer Core/pane
status/signal is still missing; recorded int(status) can swallow an empty-status
capture before writing. Narrow diagnostic boundary correction identified.
Agy exact raw stream/chunk hashes verified; no DSR reply precedes watcher predicate.
Existing renderer data-only control reproduces failed frame exactly with OPOST/
ONLCR, while disabling only output post-processing yields one exact full watch
reply row from the same saved prefix. Narrow output-relay fixture correction
justified, no runtime/oracle/status relaxation. This is not a native pass; timer
not started and fresh affected native gates still required after correction.
[Detailed assessment, raw-data controls and exact evidence](../../../probes/TASK-044-contract-docs-integration/reviewer-assessment-A1/ASSESSMENT.md).
No native harness, product source edit, task transition, owner state, Git staging/
commit, push or hosted dispatch by reviewer. Original evidence preserved.

Manager/1 disposition after reviewer-assessment-A1/ASSESSMENT.md: A1 independently closed at91474956 (141tests). Proceed only with demonstrated shared Renderer output-relay fidelity fix at existing termios setup (disable OPOST, preserve echo/ownership/geometry/current-frame oracle), data-only regression and affected-use audit. Correct Claude summary provenance; repair diagnostic-only outer Core/pane status record to always emit numeric/blank/unavailable branches and existing process correlation, validate with ordinary data first. No product Claude/Agy patch, new framework or assertion relaxation is justified. Before fresh affected native operations, provide exact candidate/script hashes, focused results and minimal affected-selection plan for coordination. Task stays work; no hosted/push/release.

Developer/1 scoped preparation complete, unstaged: existing renderer termios OPOST
disabled; LF/cursor/incremental-prefix and echo/ownership controls preserved.
Focused323P/shared-user165P/real-tmux ordinary data2P; saved original stream now
renders exact watcher row under unchanged oracle, not a fresh native pass.
Diagnostic-only Claude outer Core/pane branch ordinary controls17P; original
assertions/status/raises unchanged. Candidate prepare435source/111installed
matches, zero coding-client calls. Exact source manifest97783ba9, scriptsac7c3330,
Claude entry2881342f; installed wheel remainsaa71ea03. Full hashes/provenance,
shared-user audit and proposed once-only affected Agy2/Claude3/cycle1 plan:
[correction-render-exit/PLAN.md](../../../probes/TASK-044-contract-docs-integration/correction-render-exit/PLAN.md).
Manager notified before any native operation; awaiting coordination, no index use.

Developer/1 coordinated native outcome on source97783ba9/scriptsac7c3330:
original uninstrumented Agy2 passes35.15s including watcher/timer/normal exit/history.
Full Claude diagnostic ends2P/1F74.49s; ordinary resume fails unchanged exit-zero
assertion (original1086/instrumented1158). All3native/helper/Core correlations
retained: failing resume native0/helper0/cleantrue/Core SystemExit0 precedes blank
pane status by280833722ns; outer kernel/tmux wait status/signal remains missing.
Signal field unavailable after trailing-empty trim, raw query stdout not retained;
exact image tmux3.3a-3 binary contains pane_dead/status/signal format names.
No product or signal/race cause inferred. Native work stopped, cycle held/not run,
all task containers removed; no index use. Detailed records and limits:
[correction-render-exit/RESULTS.md](../../../probes/TASK-044-contract-docs-integration/correction-render-exit/RESULTS.md).

Developer/1 exit-readiness correction prepared, no native/index use: ordinary and
inherited import now preserve trailing query fields/named signal and require
explicit final normal0; dead/blank remains pending, nonzero/signal/malformed fails.
Manager clarified there is no existing total case deadline: preserve unbounded
semantics and actual remaining/error/cancellation guards, no new cutoff. Focused60P
(38new readiness/query/exit controls), shared184P, task-only capture18P; candidate
prepare436source/111installed matches0native. Exact source3b905b14, scripts08eb4222,
entry3846583b/image dcad5a3f/wheel aa71ea03 unchanged. Proposed original Claude3
then held cycle1, no repeat of unchanged Agy2. Full hashes, scope and budget
clarification: [correction-exit-readiness/PLAN.md](../../../probes/TASK-044-contract-docs-integration/correction-exit-readiness/PLAN.md).
Awaiting manager coordination before fresh native verification; no index use.

Developer/1 coordinated readiness verification stops incomplete in first ordinary
fresh case: raw trailing fields preserve dead1/statusblank/signalblank, correctly
pending. Correlated Core35 is subsequently verified zombie/kernel exitword0 with
parent tmux34 traced by existing audit27; final tmux wait status remains absent.
Existing filtered audit does not retain wait/ptrace syscall phases. Bounded
/proc/tracer facts and unchanged64KiB audit tail preserved. Manager confirms
missing boundary; verified controller30/runner10 SIGINT prevents later cases,
explicit diagnostic interruption (exit2/no completed cases), not timeout/pass.
Cycle not run; all owned containers removed, no further native/source/index work.
Minimal in-work package: [correction-exit-readiness/REVIEW.md](../../../probes/TASK-044-contract-docs-integration/correction-exit-readiness/REVIEW.md);
precise evidence/limits: [RESULTS.md](../../../probes/TASK-044-contract-docs-integration/correction-exit-readiness/RESULTS.md).
Task remains work/incomplete pending independent audit/reap assessment.

Developer/1 manager-directed tmux package investigation complete, metadata/archive
only: official signed bookworm-backports tmux3.5a-2~bpo12+1 arm64 deb verified.
Source lacks fa5f3cef two-line fix, but Debian build does not enable utempter and
actual ELF has no libutempter dependency/symbol. Minimal separate Docker diff
selects tmux/bookworm-backports on unchanged base. One additional runtime package
libjemalloc2 5.3.0-1 (Bookworm,632KiB) required; its closure and other dependencies
already satisfy current image versions, no inspected libc/base upgrade/build deps.
No installation/source edit/native/ordinary-control/index action. Exact proposal,
signatures/hash chain, linkage/source/dependency evidence:
[tmux-backports-investigation/REPORT.md](../../../probes/TASK-044-contract-docs-integration/tmux-backports-investigation/REPORT.md).
Manager disposition required before package/Docker changes; task remains work.

Developer/1 owner approval4e41671b executed: exact Docker diff439f287e applied,
actual solver/download hashes/install change only tmux+libjemalloc2,0remove,
libc unchanged. Actual ELF matches reviewed39de92fa, no libutempter linkage.
One ordinary private Python child under unchanged run_audited_client/audit/deny
checks passes explicit final tmux0;436source/111installed match,0coding clients.
New source04e33dfa/scripts eb07d1ec/image94b263de, wheel aa71ea03 unchanged.
All acquisition/ordinary resources removed, no index use. Exact evidence and
proposed once-serial original Claude3+heldcycle1 plan:
[tmux-backports-install/REPORT.md](../../../probes/TASK-044-contract-docs-integration/tmux-backports-install/REPORT.md).
Native verification awaits manager exact-artifact coordination; task stays work.

Developer/1 coordinated source04e33dfa/scriptseb07d1ec native outcome: full original
Claude3P76.50s, explicit fresh/resume/import final tmux0/signalblank and correlated
native/helper0/cleantrue retained. One original shared cycle closes phases0..3
Codex/Claude/OpenCode/Pi with prefix/no-op/foreground0, then stays starting at
Antigravity phase4. Existing frame says requested conversation not found/init not
confirmed; registration remains Pi, NativeAgy alive, phase4/5provider requests0.
Exact SID/home/cwd/DB+sidecar hashes and controlled report retained; no structured
phase4 native error class/site or raw DB/home-config contents retained. No cause
guessed. Verified owned diagnostic interruption exports original report, then
collector resumes; cycle-2/aggregate1F is incomplete cleanup artifact, not timeout
or pass. No final Codex or repeat; all containers removed, no index use.
Minimal current in-work package: [tmux-backports-install/REVIEW.md](../../../probes/TASK-044-contract-docs-integration/tmux-backports-install/REVIEW.md);
[precise outcomes/limits](../../../probes/TASK-044-contract-docs-integration/tmux-backports-install/RESULTS.md).
Await independent startup/import assessment; task stays work/incomplete.

Developer/1 prepared phase4 capture plan/scripts only, product/source/index held.
Existing SQLite/wire/read_context selection snapshots before Native Popen and
first requested-SID not-found/init frame, actual origin/pending context and
selected configuration/receipt facts; selected artifacts export before deletion,
no raw profile/auth/env/Native log. Original prefix0..3 retained for actual handoff,
then stop at phase4 init failure or verified registration BEFORE user turn/final
Codex; diagnostic only, no cycle verdict. Ordinary capture/export/error controls43P;
0Native prepare436source/111installed matches and private transforms compile.
Exact source04e33dfa/scripts70d53c9b/entry1e203bd1/reader d137a158, image94b263de.
Detailed bounded plan and limitations:
[phase4-capture/PLAN.md](../../../probes/TASK-044-contract-docs-integration/phase4-capture/PLAN.md).
No Native observation executed; manager coordination required before the one
proposed observation, no new framework/dependency/timeout/source fix.

Developer/1 phase4 preflight precision applied only to prepared probe/affected
existing controls: requested-SID DB backup (or explicit physical-main fallback)
and selected summary/cache raw bytes retained despite writer/decode discrepancy,
with labels; no auth/env/settings/whole-profile export. Bounded actual launch
inputs/match flags persist BEFORE mismatch refusal, no foreign-profile reads.
Same43 ordinary tests pass; refreshed0Native prepare436source/111installed matches.
Source04e33dfa/image94b263de unchanged; scripts2f26b3de, reader9e6eb30c, entry1e203bd1.
Superseded filter plan/prepare preserved; updated [phase4 plan](../../../probes/TASK-044-contract-docs-integration/phase4-capture/PLAN.md).
No Native observation/product/source/index action; awaits manager coordination.

Manager/1 coordination: reviewed correction-render-exit/PLAN.md and exact three-test-path diff. Proceed once serially with its original Agy two-case candidate gate, full Claude three-case diagnostic and original shared-cycle candidate gate. Inputs are source manifest97783ba956b7bf3d03995ce97484d1e73322f4e1869da61018a3d62491fa6720, scripts manifestac7c333045be3ab8d88ccc065c68fef0a55f4b8f2d33ee08645112cf478ae8a4, unchanged product wheelaa71ea03. Original assertions/waits/budgets/confinement remain; diagnostics do not clear historical failures by success. Stop on concrete failure or explicit missing boundary, report before any new source/run. No shared-index use, hosted/push/publication or owner-native clients.

Manager/1 follow-up review request: correction-render-exit/RESULTS.md, source97783ba9/scriptsac7c3330. Independently verify narrow OPOST fixture correction and original Agy2 pass. For Claude, inspect exact raw process correlation and existing tmux pane_dead/status query semantics, including whether pane-dead observation establishes final wait status; use actual implementation/docs or ordinary-data controls as needed. Identify smallest demonstrated fixture/product correction or exact remaining missing fact, without accepting blank as0, changing normal-exit requirement, adding new timing limits/framework, or running native clients. Task remains work, cycle held. Preserve original evidence and notify manager.

### Independent relay/final-status assessment, reviewer/1

Assessed source97783ba9/scriptsac7c3330; all435 source hashes and raw correlation
hashes verified. Narrow OPOST relay correction retains output-only/echo/geometry
and exact oracle; executor original Agy2P receipt verified, no old evidence erased.
Task still work/cycle held. Exact tmux3.3a/Debian3.3a-3 source package demonstrates
pane_dead checks closed descriptor, while final numeric status or named signal
requires a separate reaped wait result. Debian patches do not alter those paths.
The immediate dead->status0 fixture assumption is incorrect. Minimal correction:
wait for explicit final status/signal under existing budget, then require normal0;
blank remains pending/unavailable, nonzero/named signal fails immediately. Preserve
raw query/trailing fields; signal is symbolic, not numeric-only. No new timeout,
status allowance, runtime change or wait framework. Correlated SystemExit0 is not
kernel wait proof; historical failing final statuses still unavailable.
[Full source-backed assessment and provenance](../../../probes/TASK-044-contract-docs-integration/reviewer-tmux-assessment/ASSESSMENT.md).
No native coding client run or product/source/oracle edit by reviewer. Host ordinary
control setup attempts yielded no accepted evidence; all owned resources cleaned.
No task transition, index/Git commit, push or hosted dispatch.

Manager/1 disposition: reviewer-tmux-assessment/ASSESSMENT.md demonstrates existing fixture confuses pane descriptor closure with final wait-status readiness. Correct only existing exit predicate/query parsing: retain trailing fields, wait under unchanged case budget for explicit final status or named signal, require normal0; nonzero/signal/malformed or exhausted existing budget fails. Blank is pending/unavailable, never success; do not use helper0 as shortcut. Add ordinary-data boundary controls, no new polling framework/sleep/timeout. Apply to both ordinary paths and inherited imported path. Before affected native verification provide exact source/script hashes and focused results; no product runtime changes or claim of historical successful exit.

Manager/1 correction to prior tmux disposition: developer verified Scenario.remaining has no case deadline and exit loops were already unbounded. Prior references to an existing case-budget exhaustion were an incorrect assumption, not authorization for a new cutoff. Preserve existing remaining/error/cancellation guards only; add no deadline/default/timeout. Proceed pure final-status readiness and query parsing correction, preserving normal0/nonzero/named-signal/malformed behavior. Test actual existing error/cancellation behavior, not fabricated deadline exhaustion. No owner clarification is needed to preserve the explicitly requested no-new-timeout behavior.

Reviewer/1 precision to tmux assessment: previous existing-budget/exhaustion wording
was incorrect. Scenario.remaining only checks unexpected-request and returns its
argument; run_audited_client defaults timeout=None, and exit loops are unbounded.
Appended explicit superseding limitation to reviewer-tmux-assessment/ASSESSMENT.md
and JSON. Per owner/manager scope, pure readiness/query correction preserves real
errors/cancellation and adds no timeout/default/exhaustion test/framework. Normal0
still required, blanks remain pending; source-backed readiness finding unchanged.
Task remains work; no source/native/index/dispatch action by reviewer.

Manager/1 coordination: reviewed correction-exit-readiness/PLAN.md. Proceed once serially with original full Claude3 diagnostic selection and held original cycle1 candidate gate on source manifest3b905b1495fea9bcb0788559469698a422c6974c2ec2f2b7a0cb1c9142d337ff / scripts08eb4222e71ff8741da9d7862b094c6a44b2e877d2a07aaa39ff8bd375c156b7. Product wheelaa71ea03 and prior relay/Agy files unchanged; no repeat Agy. Explicit final0 proof required, blank never success; no deadline or new waits. Stop/report concrete failure or missing boundary, preserve original failures and scoped diagnostic provenance. No index/push/hosted/publication.

Manager/1 independent follow-up request: correction-exit-readiness/REVIEW.md and RESULTS.md, manifests3b905b14/08eb4222. Inspect exact tmux/strace parent-reap evidence and existing audit wrapper for smallest demonstrated cause/correction. Ordinary-program private isolated control with existing tools is allowed if needed; zero native harness clients, no new dependency/monitor/framework or source edits. Preserve no-paid-network isolation and actual normal-exit requirement; do not infer pass from kernel0 alone. Report any redundant/invented audit constraint as a material conflict rather than adding tracing infrastructure. Task stays work; native/cycle remain stopped, no hosted/push.

### Independent audit/reap assessment, reviewer/1

Source3b905b14/scripts08eb4222 remains incomplete/work. Ordinary isolated Python
control reproduced dead/blank without strace; unchanged existing audit obtained
explicit normal0. No demonstrated audit-wrapper defect or pipe deadlock. Exact
image tmux3.3a-3 links libutempter1.2.1-3; primary upstream issue4559 and two-line
fix fa5f3cef3d match lost SIGCHLD during utempter cleanup. Minimal correction
target is existing tmux prerequisite containing that fix, coordinated before
further native verification; no product/status/audit redesign. Historical window
not directly captured. One ordinary followup returned0 before intervention, so no
signal was sent; no causal-intervention claim. Preserve deny verification and
external-attempt audit under FEATURE-011 R7, explicit final0, existing unbounded
semantics. Zero native clients/dependency/source/index/dispatch actions; owned
containers removed, LICENSE unchanged. No task transition; native/cycle held.
[Evidence, exact tool linkage, primary patch and limitations](../../../probes/TASK-044-contract-docs-integration/reviewer-audit-assessment/ASSESSMENT.md).

### Independent tmux prerequisite proposal review, reviewer/1

Reviewed exact proposed-docker.patch439f287e and backports investigation evidence.
Independent38-file hash/signature/Release->index->tmux binary+source checks,
retained source comparison and actual ELF inspection support absence of affected
utempter path (not presence of later fa5f3cef fix). Narrow samebase apt diff
verified. Stopped exact pinned-base metadata independently confirms systemd and
jemalloc closure already present; one new libjemalloc2 runtime package632KiB
is supported by current metadata, with apt solver/install still unexecuted.
Suitable concrete proposal for owner dependency decision via manager; no install
authorization or task acceptance. Existing-audit ordinary child plan is appropriate
with unchanged deny verification, explicit tmux0 and real cancellation semantics;
historical causal proof/native gates remain absent. No install/source/native/index
actions. [Full independent checks and limitations](../../../probes/TASK-044-contract-docs-integration/reviewer-backports-assessment/ASSESSMENT.md).

Owner approval, 2026-12-08: owner replied «разрешаю» to the independently reviewed Docker-only tmux update and added libjemalloc2 (~632KiB). Apply exact proposed-docker.patch439f287efb68169c37247df994a31539852b2e07f79fbcec4ce656663c1946e3 on unchanged base, no product dependency/base/libc/source-build changes. Record actual apt solver/install/linkage; report any dependency scope difference before proceeding. First verify ordinary private child explicit tmux0 under unchanged audit/confinement and deny checks; then coordinate exact-source original Claude selection and held cycle. No new deadlines/status shortcuts, paid inference, owner-native clients, hosted push/dispatch or publication authorized.

Manager/1 coordination after owner-approved tmux install: read tmux-backports-install/REPORT.md, actual solver/install matches approved two-package scope and ordinary audited child reaches explicit final tmux0 with deny checks intact. Proceed once serial original full Claude3 scoped diagnostic then held original cycle1 gate if no concrete failure/missing boundary. Exact source04e33dfa352ea8a6bbfb1eb9c88cdc3271f99f57330f1981e611435642b8af3e / scriptseb07d1ec8492774dad768fd660b028b8fb4e25833a788e562e9b581a951c122a, image94b263de/wheelaa71ea03. Prior Agy2P unchanged; no repeat. Preserve normal0/error/cancellation/audit/isolation; no new deadlines/status shortcuts. Reviewer independently checks actual install/control evidence. Task stays work, no index/push/hosted/publication.

### Independent installed prerequisite/control review, reviewer/1

Verified source04e33dfa/scripts eb07d1ec/image94b263de receipts:23 evidence hashes,
436 current source files,3 scripts; only approved Dockerfile changes vs prior,
111 installed product hashes unchanged. Independent never-started parent/new
image dpkg copies establish exactly tmux upgrade + libjemalloc2 addition, no
removal/libc change; actual installed tmux ELF equals reviewed39de92fa. Ordinary
executor receipt child21 dead1/status0/signalblank and unchanged audit/confinement
checked; existing audit parser accepts retained trace, child denials101. No
reviewer ordinary/native run or installation; metadata containers removed. Scoped
prerequisite evidence accepted, task remains work/incomplete; separate coordinated
Claude/cycle gates not accepted here. No historical causal/fresh/latest/hosted
claim. [Independent evidence and limitations](../../../probes/TASK-044-contract-docs-integration/reviewer-backports-install-assessment/ASSESSMENT.md).

Manager/1 independent startup/import review request: tmux-backports-install/REVIEW.md and RESULTS.md, source04e33dfa/scriptseb07d1ec. Verify new Claude3 result scope; inspect existing Antigravity import publication/startup SID/home/cwd/path contract and retained phase4 frame/artifact metadata for smallest demonstrated correction or precise missing fact. Four completed phases are not full cycle acceptance; original DB/sidecar bytes were not exported and hashes alone prove no native-load reason. Read-only source/ordinary-data existing fixture controls allowed, zero native clients; no new reverse-engineering/dependency/framework or source edits. Preserve canonical data, actual identity, no-op/prefix and init refusal. Native/cycle stay stopped pending concrete review outcome.

### Independent Claude/cycle startup-import assessment, reviewer/1

Source04e33dfa/scriptseb07d1ec:58 evidence hashes/436source verified. Claude3
executor passes independently correlated to actual fresh/resume/import tmux0,
original native/helper/Core0 and identities; scoped acceptance only. Cycle0..3
canonical prefixes/counts2/4/6/8 checked; phase4 remains starting/notfound and
final Codex absent. Existing import publishes DB+summary row+cache and restores
saved HOME/cwd/SID; no routing defect/source correction demonstrated. DB/sidecar
hashes alone do not prove Native admission; exact phase4 summary/cache selection,
decode/profile/effective config reason is missing after cleanup. Project-only
statusLine and untagged cached registration error do not diagnose cause. Existing
49 selection/write/foreground unit assertions pass; pytest exit1 solely global
coverage21.23%<85% on targeted subset, no fullsuite claim. Zero reviewer native/
source/index action. Preserve refusal/prefix/context; no uncertain retry. Taskwork/
cycleincomplete. [Exact missing fact, minimum next action and limitations](../../../probes/TASK-044-contract-docs-integration/reviewer-startup-import-assessment/ASSESSMENT.md).

Manager/1 next investigation scope after reviewer-startup-import-assessment: existing operation raw selection/load contents are unrecoverable; do not guess a source fix. Prepare smallest existing-cycle phase4 capture plan using existing SQLite/wire/read-context helpers: controlled conversation/summary/cache/receipt association before launch and at first not-found/init failure, actual selected SID/profile/settings/cwd, bounded relevant existing native error facts. Retain controlled import artifacts in cleanup before deletion, excluding auth/environment/unrelated profile contents. Validate capture export/error branches with ordinary fixture data first, no new framework/dependency/reverse engineering. Provide exact script/source hashes and plan before one separately coordinated native observation; no native run yet. No change to history format, registration refusal, prefix checks or exit requirement.

Reviewer/1 phase4 read-only preflight: known writer-equality export suppression
is already under manager-directed correction. Related material boundary: persist
bounded actual prelaunch inputs/match flags before admission comparison, so an
actual HOME/cwd/path mismatch is not lost as generic unavailable; still refuse
out-of-scope profile reads. No new generic machinery/test expansion requested.
Await refreshed hashes/ordinary validation; no final script/native approval.
[Preflight snapshot](../../../probes/TASK-044-contract-docs-integration/reviewer-phase4-preflight/PREFLIGHT.md).

Manager/1 coordination after phase4 preflight corrections: same43 ordinary controls and zero-Native prepare pass; actual bounded controlled DB/selected summary/cache retained before writer/decode comparisons, actual launch inputs before scope guard, no out-of-scope profile reads. Proceed ONE faithful original prefix0..3 then phase4-only diagnostic observation under existing confinement/audit/mocks, source04e33dfa/image94b263de/wheelaa71ea03; scripts2f26b3ded832992d1038abafcd63338748161e372f4869e62f7e2103c0f031e6 / reader9e6eb30c099c09143e7763033c1cae06b97d74663d738141081524eec9b79a98 / unchanged entry1e203bd1. Stop on existing init-failure frame or verified Agy registration before user turn/phase5, export before cleanup. Always diagnostic/incomplete, not full-cycle acceptance. Preserve actual differences and missing facts; no automatic repeat/new source change until findings. No index/push/hosted/publication.

Owner direction, 2026-12-08: harness formats evolve; unknown or missing native fields should receive best-effort handling and a visible warning rather than rigid whole-contract rejection. Manager is clarifying behavior when a field is indispensable to the particular operation (for example destination SID), then will reconcile approved contract wording before implementation. Do not broadly disable identity/history checks or silently skip conversation data. Existing coordinated phase4 observation continues unchanged because it supplies needed factual diagnosis. No new dependency/configuration/logging framework is requested.

Owner correction, 2026-12-08: replaces prior warning-only skip for impossible operations. Unknown additional/missing nonessential native fields warn and continue; missing indispensable data ends ONLY the requested command with a clear error. Manager drafted CHANGE-012 amendment in FEATURE-003R6/FEATURE-011R7 for independent review and final owner approval; no broad schema bypass or new implementation assignment yet. Existing coordinated phase4 diagnosis remains unchanged.

### Independent native-field amendment verification, reviewer/1

Exact200f9b8b10ca34cb05fca487a56d088f13472127 verified against amendmentbase
4e41671b and confirmed owner boundary. No material findings; ready for owner
final amendment approval, not implementation authorization. Only FEATURE003R6/
FEATURE011R7 + CHANGE lifecycle record changed; seven replacements unchanged.
Optional/additional native fields warn+continue; indispensable data errors only
requested command; recipient/history/prefix/admission/internal formats preserved.
Original approved6180aaa7 exactscope retained, draft not applied/current. No new
framework/dependency/transport or reviewer product/spec/native/index actions.
Taskwork; existing phase4 observation unaffected. [Verdict, CHANGE link and exact
hashes](../../../probes/TASK-044-contract-docs-integration/reviewer-native-field-amendment/ASSESSMENT.md).


### Developer phase4 diagnostic capture outcome, 2026-12-08

Setup0 failed before any coding client because the private observer constructor
used role.value for string roles; preserved separately, corrected role extraction,
existing actual-fragment control43P and zero-Native prepare436source/111installed.
One authorized actual observation then reached verified requested Antigravity SID
8809b8ba-a47e-40ac-a5b5-0cbd2f820561/PID774/birth1796738900.84, stopped deliberately
before its user turn/phase5. Original runner1F/36.92s is ObservationComplete,
diagnostic/incomplete, never gate acceptance. Original phases0..3 closed with
prefix/no-op/foreground0/owner-gone checks. Before/registered/cleanup selected raw
DB+summary/cache+receipt exported; conversation8events and all table rows unchanged.
Native rewrote preview to first line and title/time fields; exact-preview probe
comparison fails but raw artifacts remain. Frame shows Invalid Project despite
verified registration; no continuation/model request or normal Agy exit tested.
Prior not-found cause unproved; no product correction inferred. Source04e33dfa /
image94b263de / wheelaa71ea03 unchanged; scriptseefb77e6 (corrected entrye54a35e2).
All planned exports succeeded and container removed. No source/index/native repeat
or amendment implementation. Taskwork/incomplete. Evidence:
[phase4 RESULTS](../../../probes/TASK-044-contract-docs-integration/phase4-capture/RESULTS.md),
selection-analysis.json and observation-evidence-manifest.json in that directory.

Manager/1 phase4 result review request: phase4-capture/RESULTS.md, selection-analysis.json and retained selected artifacts, source04e33dfa/scriptseefb77e6. Independently verify eight-event DB/receipt continuity and actual selected routing/registration; inspect concrete Invalid Project warning against existing project/workspace publication/configuration contract. Distinguish native summary metadata normalization and probe exact-preview comparison from required conversation data. No source correction or previous notfound cause is yet proved. Use retained data and existing source/helpers only, zero native clients; no fork/new backend/config mutation/reverse engineering. Propose smallest demonstrated correction or exact missing fact, preserve required continuation/exit/full-cycle gates. Native-field amendment remains draft pending final owner approval.

### Independent phase4 observation assessment, reviewer/1

Exact04e33dfa/eefb77e6:86 evidence hashes/sizes verified. Requested SID routing/
registered identity agrees; all8 PortableEvents and every ordered row of7tables
identical before/registered/cleanup. Summary/cache selected SID and workspace
match; Native normalizes optional preview/title/times, exposing task-reader
exactpreview limitation, not product loss/refusal. Original notfound unreproduced,
causeunknown. Actual InvalidProject frame is separate unresolved continuation
boundary: default-cli-project is copied consistently but no current Native valid
project association is established. No phase4turn/phase5; deliberate observation
stop is notgatepass. No product fix/fork/configmutation/retry justified; minimum
missingfact is actual Native project validity for selected SID/profile/cwd.
Amendmentpending; no reviewer native/source/index. Taskwork. [Assessment and
independent offline checks](../../../probes/TASK-044-contract-docs-integration/reviewer-phase4-observation/ASSESSMENT.md).

Manager/1 investigation assignment after reviewer-phase4-observation: eight-event/all-table continuity and actual routing independently confirmed. Investigate exact Native Invalid Project condition using existing retained controlled data, existing adapter/native reference and official documented/project-selection code or strings already available; identify which project association Native expects and how ordinary existing import/run supplies it. Current literal default-cli-project is unproved, not authority to invent another ID. No new native observation, generic instrumentation, assembly/disassembly storage, backend, fork or config mutation. Report concrete condition/provenance and minimal adapter/fixture correction or material scope conflict; do not simply repeat missing-fact capture without a specific hypothesis. Existing FEATURE-012 R4 requires continuation/new turn, so registration alone cannot close the cycle.


### Developer narrow InvalidProject investigation, 2026-12-08

Read-only retained-data/source/official-doc/static-string investigation finds
concrete fixture gap: cycle_profiles.prepare synthesizes Antigravity selection
files/settings but never native project store before first --conversation launch.
Historical Native1.5.20 trace/log proves separate creation/read of default project
JSON under HOME/.gemini/config/projects; official Projects docs confirm default ID
and resume uses conversation project. Exact1.5.26 accepted binary static strings
confirm warning and local project/default/read/resolve mechanisms, not controlflow.
Never-started metadata container removed; zero Native executions/modelcalls.
Postlaunch project JSON not retained, so sole warning cause/exact ReadProject
branch not claimed. Smallest proposed fixture correction: use existing actual
Native-initialized inactive private profile before import; preserve Native-created
project, no guessed config/ID/fork/backend. Requires manager source/native scope;
not implemented. Metadata-preview probe error remains separate. No source/index
change; taskwork/incomplete. [Report/provenance/limits](../../../probes/TASK-044-contract-docs-integration/project-validity/REPORT.md).

Manager/1 disposition after project-validity/REPORT.md/source inspection: cycle_profiles.prepare synthesizes an initialized profile but omits native project initialization. Prepare minimal fixture correction reusing existing ordinary Native startup/profile preparation before import, preserving actual Native-created default project. No hand-written project JSON/ID, new backend/fork/public product operation, model turn or dependency. Test setup only; keep source/profile/ownership/provider-count effects explicit and isolated. Before any native execution provide exact correction/affected ordinary checks, artifact hashes and smallest native-init plus original-cycle plan. Missing postlaunch project state means this is a demonstrated preparation gap/candidate explanation, not proved sole cause or a historical pass.

Manager/1 test-oracle scope precision: current retained Agy frame changed model caption punctuation, so old MODEL substring veto is an incidental fixture assumption, not input authority. In the fixture proposal, remove caption-as-readiness veto if actual selected model remains checked by existing CLI/provider-wire assertions; record the observed caption difference via existing test diagnostics. Keep exact prompt text/cursor/borders/bracketed-paste/permission-state/foreground controls unchanged. Do not grow an allowlist of decorative caption variants or add a parser/framework. This is test preparation/readiness only, not unapproved runtime native-field amendment implementation. Ordinary checks then exact diff/artifact plan before native.

Manager/1 correction: developer validated the complete retained frame with actual renderer/cursor/bracketed-paste facts; original input_equals returns true because the accepted footer is present. Earlier caption-blocker inference used an incomplete fake View and is invalid. Withdraw speculative caption/oracle change scope; keep original oracle unchanged. Only demonstrated native-profile preparation correction remains in the current fixture proposal. No caption change was implemented or justified.


### Developer native project fixture correction prepared, 2026-12-08

Manager-authorized test-only preparation implemented in exact3paths
cycle_controller.py/cycle_profiles.py/test_cycle_controller.py. Remove fabricated
initialized selection; before canonical seeding reuse ordinary direct Native
startup/onboarding/settings/modelselector and normalexit, separate initialize.json
child registration namespace, same HOME/cwd. Require Native-created project JSON/
summaryDB, actual PID/birth/exe/cwd and ownergone; zero model/discovery/Main/aux,
no cycle registration/canonical history. No synthetic fallback. Then original
cycle unchanged. 66 ordinary controls pass, Ruffcheck/format3P; no Native executed.
Source63f000c171ce4a584bcccd9ff1119e678b61c81645d42204bb524ff5ebca005d,
patchb41d77cf0e3154548d5106abbe6bf0b048b7563f158b7c76ea193d5cd69248a2;
436source differs parent04e33dfa in exactly3tests, installed111/wheelaa71 unchanged.
Parentimage94b263de not yet updated. Existingoracle retainedframe ordinaryreplay
passes with controlledcursor/mode; earlier incomplete mock was incorrectly called
captionblocker and immediately corrected to manager. No oracle/productpolicy fix.
[Exact plan/checks/diff](../../../probes/TASK-044-contract-docs-integration/project-preparation/PLAN.md).
Await exact-image/preflight/native scope; no index/native run, taskwork/incomplete.

Manager/1 candidate review/preparation scope: project-preparation/PLAN.md/source.patch, source63f000c171ce4a584bcccd9ff1119e678b61c81645d42204bb524ff5ebca005d / patchb41d77cf0e3154548d5106abbe6bf0b048b7563f158b7c76ea193d5cd69248a2. Three test paths only, original input oracle unchanged. Developer may prepare derivative image/compile+source436/installed111 preflight with zero native clients; record exact image ID. Reviewer independently checks concrete preparation/cancellation/namespace/zero-turn/current ownership and unchanged cycle requirements. No native execution until review and exact image receipt; task remains work, no index/push/hosted/publication.

Developer zero-Native derivative preflight complete: image8c606df10b2c4e135171ea554a43a47be8903b0b050ad1817d6937a199c45543, exact3test copies only on94b263de; source63f000c1/patchb41d77cf unchanged. prepare.py 525c1967ea3f041b78a33bcf2b7461b849c2941718c98f1b987d07273ef7c999 verifies436source/111installed, compiles3/imports cycle; exit0/export/removed. Initial import-only setup failure preserved (cwd omitted from /tmp script search path), corrected task script only,0Native. prepared-evidence-manifest.json freezes updated plan/build/preflight; original proposal manifest retained. Native HOLD pending independent review/manager coordination; no index.

### Independent native profile preparation review, reviewer/1

Source63f000c1/patchb41d77cf/image8c606df1 narrow fixture+zero-client preflight
verified, no material findings; ready for manager exact-artifact coordination,
not Native/taskacceptance. Latest preparedmanifest/436source/exact3path delta
checked;111installed unchanged. Setup childinitialize.json/noSID/zero-modelturn/
canonical effects, exactprocess/normalexit/ownedcancel guards preserved; original
oracle/provider/fullcycle guards unchanged. Independent66ordinaryP0.47s, tests.xml.
Executor image preflight436/111+compile3/import/0Native/cleanup receipts verified.
Native-created prerequisites/actual continuation unproved; no historicalsolecause
claim. Amendmentseparatepending;0reviewer native/source/index. [Review/evidence](../../../probes/TASK-044-contract-docs-integration/reviewer-project-preparation/ASSESSMENT.md).

Manager/1 native coordination after reviewer-project-preparation verification: proceed ONE original full shared-cycle gate on prepared image8c606df10b2c4e135171ea554a43a47be8903b0b050ad1817d6937a199c45543, source63f000c171ce4a584bcccd9ff1119e678b61c81645d42204bb524ff5ebca005d / patchb41d77cf. Include reviewed zero-turn native project startup/normal exit, then all six original phases under unchanged audit/deny/mock quotas and prefix/no-op/owner/normal-exit requirements. Stop/report first concrete failure or missing setup prerequisite, no fabricated project/index/model turn/retry. No optional-field policy implementation, index/push/hosted/publication. Exact success would be local controlled candidate evidence, not retrospective proof or fresh hosted/latest resolution.


### Developer one coordinated original-cycle result, 2026-12-08

Exactimage8c606df1/source63f000c1/patchb41d77cf completed original fullcycle:
1P/49.89s,0F/error/skip,exit0. Pre-client436source/111installed validation passed;
original audit/deny/mock/fullphase assertions unchanged. All3 planned top-level
exports copied and container removed. MATERIAL evidence limitation: task-only
exporter raised AssertionError before retaining detailed controlled controller/
setup/phase artifacts; only export-error.json/class remains. No detailed per-phase
or setup receipt is independently available. Ordinary symlink control reproduces
len(glob roots)>1 guard for pytest current-symlink alias of same real directory;
actual failure site was not retained, so cause is qualified. Original runner
native-acceptance counts/log intact; no retry/productfix/acceptance inferred.
Will supply minimal final reviewpackage including limitation; taskwork/incomplete.

Minimal exact-candidate reviewpackage prepared at project-preparation/REVIEW.md +RESULTS.md/cycle-evidence-manifest.json. Rechecked436 current source hashes unchanged, rootLICENSE preserved. Original1P count/log/source assertions distinguished from lost detailed setup/controller/phase receipts; no actualproject warning-disappearance/historicalsolecause/latest/hosted claim. Native stopped, no replay/index. Taskwork pending independent evidence verdict/manager decision.

Manager boundary recorded: no native rerun solely for missing copies; functionalpass not automatically invalidated by task-only export error. RawJUnit also unavailable after removal; original JUnit-derived gateJSON/pytestlog retained, no reconstruction. RESULTS/REVIEW appended this explicit limit; final-review-manifest.json freezes final package while prior manifest remains historical. Exact wrapper return/error controls retained. Taskwork pendingreview/hosted; no index/source change.

Manager/1 final local-cycle evidence review request: project-preparation/REVIEW.md/RESULTS.md and cycle-evidence-manifest, source63f000c1/patchb41d77cf/image8c606df1. Verify original1P/exit0/no skip, exact script/wrapper unchanged-return and candidate hashes, all six executed source assertion coverage. Explicitly assess missing detailed exporter files without inventing runtime receipts; no native replay solely for extra copies. Prior candidate fixture/preflight review remains applicable. Task stays work for final exact-source checks/hosted obligations and pending native-field amendment; no full task acceptance, native/new-code/index/hosted actions requested from reviewer.

### Independent final local-cycle evidence assessment, reviewer/1

Exactsource63f000c1/image8c606df1: latestfinalmanifest/436source and actualscript
hashes verified. Original runner JUnit-derivedJSON1P/0F/E/skip/exit0 +pytestlog
49.89s/actualDockerexit0 supports scoped LOCAL originalfullcycle functionalpass.
Wrapper retains original pytest return/exception; frozen test/controller enforce
zero-turnsetup+all6phase context/prefix/noop/normalexit/ownergone/provider guards.
RawJUnit/setup/controller/perphase runtimecopies unavailable due exportererror;
no fabricatedreceipts or actualtraceback/solehistoricalcause claim. Sufficient
localgate evidence with limitation; no Native replay merely for reportcopies.
Finalchecks/hosted/amendment remain separate; taskwork,0reviewer source/native/index.
[Assessment and exact verification](../../../probes/TASK-044-contract-docs-integration/reviewer-project-cycle-result/ASSESSMENT.md).

Manager/1 accepts reviewer-project-cycle-result scoped verdict: original local full-cycle functional pass sufficiently evidenced on image8c606df1/source63f000c1, no replay solely for missing diagnostic copies. Raw JUnit/detailed phase/setup facts remain unavailable; do not manufacture or extend claims beyond passing original assertions. Final exact-source checks/hosted verification and owner-pending native-field amendment remain separate; task stays work, no closure or publication.


### Developer final exact-source local regression, 2026-12-08

Current436-source63f000c1 rechecked unchanged after ONE full portable run:
5219P/18native deselected/61warnings/120.73s,exit0,totalcoverage90.95%. RuffcheckP,
format342P, requirementmapP, nativecollect18/5219deselected0Native, existingCI-summary
5219tests/0F/E/skip/branch85.66810344827586%/exit0. Raw portableJUnit/coverage/log/
summary retained. WhitespaceP, indexempty, rootLICENSE preserved. No matrix/repeat/
native/dependency/hosted action. final-regression/RESULTS.md/evidence-manifest.json
freeze checks; CANDIDATE.md and HOSTED-PLAN-CURRENT.md give coherent final source/
docs status; PENDING-FIELD-SCOPE.md is read-only optional/essential Native boundary
planning, no unapproved policy code. Request manager exact9source-path indexwindow
per final-regression/source-freeze-paths.json before source freeze; no staging yet.
Taskwork pendingreview/freeze/hosted, no closure or publish authority inferred.

Developer exact9source-path window completed: source commit 70b6c1df65713230e84943736ad4b8aa6c4a88f5, parent4065e587bad4f394290eddaa288b943733bb4991, exact inventoryfc356604 paths/hashverified beforestage and aftercommit. All436 committed productbytes match tested source63f000c1; indexempty/released. Sourceonly9tests/Dockerpaths, excluded owneroverlays/rootLICENSE/specs/task/probes; rootLICENSE preserved. Full pathreceipt final-regression/source-commit.json. No sourceedit/test/native/push/hosted. Metadata inventory will be proposed separately, no staging.

Manager/1 final in-work candidate review assignment: exact source70b6c1df65713230e84943736ad4b8aa6c4a88f5 (source63f000c1,436 matches), final-regression/source-commit.json, RESULTS/CANDIDATE/HOSTED-PLAN-CURRENT and linked independent reviews. Verify final current code/docs/provisioning scope under original approved CHANGE-0126180aaa7, all task criteria locally supported, final5219 portable/branch85.668/check receipts and qualified native evidence; identify only concrete remaining source/evidence blocker before hosted CI. Pending200f9b8b native-field amendment is separate/unimplemented, not this candidate claim. Reuse accepted scoped review evidence; no broad/native reruns without demonstrated concern. Task remains work because fresh hosted verification is still required; no source/index/push/dispatch/publication authority for reviewer.

Developer bounded metadata/evidence proposal prepared in final-regression/metadata-inventory.json and metadata-inventory-summary.json: explicit321paths (~3.37MB), majority actualfinal portablecoverage/JUnit. Include selected controlledraw DB/protobuf, exact reports/manifests/scripts and independent verdicts; exclude all expanded upstream/source trees, archives/packages/nativebinaries/.bin/cache and duplicated image-context sources. All excluded upstream/raw retained unchanged locally. Source commit70b6c1df65713230e84943736ad4b8aa6c4a88f5, indexfree. No staging; manager selects scoped metadata window after finalreview.

### Final exact-current LOCAL candidate review, reviewer/1

SOURCE70b6c1df65713230e84943736ad4b8aa6c4a88f5 all436files match tested63f000c1
against Git+disk;9freeze and rootREADME/CIhashes verified. Parsed original final
JUnit5219P/0F/E/skip; totalcoverage90.9455/branch85.6681 recomputed,15evidencehashes
verified. Lightweight reqmap/native-selectionmap/workflowlint independently pass.
Reuse accepted A1/prerequisite/Claude3/Agy2/cycle1 scoped reviews, including explicit
cycle rawJUnit/detail loss and no historicalcause/freshlatest claim. Original
approvedCHANGE0126180aaa7 scope covered locally; draft200f9b8b excluded/unimplemented.
NO BLOCKING LOCAL FINDING: ready for manager exactrevision HOSTED COORDINATION,
not taskacceptance/closure/freshhosted/release/fleetreadiness. Taskwork; required
CI/LinuxARM64/macOSIntel freshlatest checks pending. No reviewer source/native/
index/push/dispatch. [Final assessment and independent recomputation](../../../probes/TASK-044-contract-docs-integration/reviewer-final-current/ASSESSMENT.md).

Developer metadata inventory refreshed after reviewer-final-current assessment/taskappend: add final reviewer ASSESSMENT.md/checks.json plus manager-requested4exactlink targets. All selectedfiles hashes refreshed, source70b6c1df65713230e84943736ad4b8aa6c4a88f5 unchanged/indexfree. Independent local finalreview readyfor manager hostedcoordination; taskwork/hostedpending, no staging or external/native actions. Exact currentmetadata proposal final-regression/metadata-inventory.json/summary; await separate scopedwindow.

Manager/1 hosted coordination: independent final-current review accepted local readiness at70b6c1df; exact327-path metadata checkpoint3a9de296 preserves product/source bytes. Remote maincae85889 verified ancestor; authorize normal fast-forward push of reviewed candidate plus this task decision to existing main CI trigger, no duplicate dispatch or Release/tag/publication. Existing CI must resolve latest clients afresh on required hosted platforms. Reviewer/1 is sole standard run watcher after exact run assignment, retain reports and notify first actual failure without retry; developer holds source and uses shared evidence. No owner overlay/root LICENSE changes staged. Pending native-field amendment is excluded/unimplemented, not advertised by this CI candidate.

Manager/1 actual hosted execution: normal push succeeded maincae85889→e97752b20db9ff1bb9bed0c0b7f6f0aa3b7125b7; API independently confirmed exact remote SHA. Existing CI push run48086070902 is in_progress: https://github.com/neprel/git-harness/actions/runs/48086070902 . No workflow_dispatch duplicate or Release/tag/publication. Product bytes unchanged from reviewed70b6/source63f000c1. Reviewer/1 sole standard watcher: retain actual job/step/artifact evidence, report first failure promptly, remain active on bounded waits; do not assume a detached watcher will wake an idle turn. Developer holds source; manager owns failure disposition/retries.


## Final execution and criterion evidence — developer/1, 2026-12-08

Work for the ORIGINAL owner-approved CHANGE-012 revision6180aaa7 is complete and
submitted for independent final task review. This supersedes earlier checkpoint/
incomplete/hosted-pending descriptions as current status, preserving all historical
results and their limitations. No reviewer acceptance, closure or release decision
is made by the worker. The pending native-field amendment200f9b8b is separate and
unimplemented; none of its new policy is claimed by this submission.

Exact product source commit70b6c1df65713230e84943736ad4b8aa6c4a88f5 matches all436
files in tested manifest63f000c171ce4a584bcccd9ff1119e678b61c81645d42204bb524ff5ebca005d.
Source/evidence metadata commit3a9de2969e279ba0b99f4ae5c0ea78418b9b085e preserves
327 reviewed paths. Manager-hosted HEAD e97752b20db9ff1bb9bed0c0b7f6f0aa3b7125b7
has identical product bytes. Root LICENSE SHA256 remains
fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341.

Criterion1: concrete native-release/CPU support tables and obsolete build-policy
claims were removed from current README/setup/configuration/CLI/source/testing
references; functions/interfaces/limitations remain explicit. Technical reports,
Python requirements, internal schema identifiers and historical/upstream evidence
were preserved. [Current source/docs composition](../../../probes/TASK-044-contract-docs-integration/final-regression/CANDIDATE.md),
[exact source freeze](../../../probes/TASK-044-contract-docs-integration/final-regression/FREEZE.md),
and [independent final current review](../../../probes/TASK-044-contract-docs-integration/reviewer-final-current/ASSESSMENT.md).

Criterion2: installed config/origin/invocation/user-content preservation evidence,
portable checks and unchanged existing per-adapter native selections cover the
approved ownership/check/message/lifecycle/watch/timer/stop/history contracts.
Final actual local macOSARM portable5219P,18native deselected,61warnings,
90.95%total/85.668%branch; Ruff/format/requirement map/native collection/CI-summaryP.
Fresh hosted Linux Python3.11/12/13 each5207P and macOSIntel each5219P,0F/E/skip.
On BOTH LinuxARM64 and macOSIntel: Codex1P/Claude3P/OpenCode4P/Pi1P/Antigravity2P,
plus one original shared fullcycle1P per OS, each0F/E/skip/exit0. No paid inference,
owner state or universal pair replay. [Final local regression](../../../probes/TASK-044-contract-docs-integration/final-regression/RESULTS.md),
[hosted independent assessment](../../../probes/TASK-044-contract-docs-integration/hosted-review-48086070902/ASSESSMENT.md).

Criterion3: observed latest native/storage/context/renderer/exit/project preparation
changes produced specific reviewed adapter/fixture corrections. No skipped native
gate, old-client fallback, weakened ownership/prefix/normal-exit assertion or
unapproved interface expansion is used. All affected final436 source bytes were
checked independently and in fresh hosted CI. [Accepted scoped local cycle](../../../probes/TASK-044-contract-docs-integration/reviewer-project-cycle-result/ASSESSMENT.md),
[final current review](../../../probes/TASK-044-contract-docs-integration/reviewer-final-current/ASSESSMENT.md),
and prior exact reviews already linked above preserve correction/provenance history.

Criterion4: exact commits/artifact hashes/versions/counts/provenance and limitations
are retained. Owner-started supervisor installation/bootstrap guidance is reviewable
in works/docs/configuration.md; no release/tag/publication, owner install, session
replacement or trigger provisioning was performed by this developer. Manager alone
performed authorized normal CI push/coordination. [Hosted original report index](../../../probes/TASK-044-contract-docs-integration/hosted-review-48086070902/final-evidence.json),
[final existing hosted plan](../../../probes/TASK-044-contract-docs-integration/final-regression/HOSTED-PLAN-CURRENT.md).

Hosted run [48086070902](https://github.com/neprel/git-harness/actions/runs/48086070902)
completed all13jobs SUCCESS at exacte97752b2. Reviewer independently verified22
original downloaded JSON reports across12artifacts, actual fresh versions/hashes/
source URLs, both OS/CPU identities and all436 product hashes. Workflow lint,
version jobs and build/clean-install steps also succeeded. Actual fresh versions
are observations, not runtime allowlists. Manager accepted required hosted proof
for original6180aaa7 scope and directed formal submission without replay.

Material limitations remain explicit: the earlier LOCAL cycle task-only exporter
lost rawJUnit/detailed setup/controller/phase copies; original local count/log/
assertion evidence was independently accepted with that limit. Fresh hosted
sanitized reports neither recover those copies nor prove sole causes of historical
not-found/InvalidProject/native-exit failures. Historical failures/diagnostics and
upstream/raw local data remain unchanged. No native replay merely for copies.
Windows/unrelated modes, release/install/fleet readiness and the pending field
amendment are not claimed. Existing hosted evidence completes the previously
pending platform obligation, not these unrelated authorities.

## Final formal review request

Developer/1 submits this single TASK-044 record from work/developer/1 to
review/.unassigned, preserving worker/reviewer identities, points, requirements,
decisions and all prior reviews. Manager should route to original reviewer/1 for
final task verdict using existing accepted exact-source/local/hosted evidence;
no implementation edit or native/portable replay is requested. Manager retains
CHANGE-012 application/archive, task closure and all release decisions.

Manager/1 final review routing: submitted original CHANGE-0126180aaa7 scope to reviewer/1, source70b6c1df65713230e84943736ad4b8aa6c4a88f5 / tested63f000c1 / hosted48086070902 exacte97752b2. Reuse independent final-current, hosted and scoped cycle/adapter approvals; verify all four task criteria, closed dependencies and preserved evidence/limits. Native-field amendment200f9b8b remains draft/unimplemented/excluded. No new tests/native runs needed absent concrete finding. Accept to done/developer or return actual blocker; manager alone closes.

## Final formal acceptance — reviewer/1, 2026-12-08T15:25:46.765210+00:00

Verdict: ACCEPT for ORIGINAL approved CHANGE-0126180aaa7 scope. Exactsource
70b6c1df65713230e84943736ad4b8aa6c4a88f5 /tested436-file63f000c1 /hostedrun
48086070902 exacte97752b20db9ff1bb9bed0c0b7f6f0aa3b7125b7 verified. Allfour
criteria satisfied using accepted independent final-current/hosted/scopedreviews;
TASK041/042/043 are closed dependencies. Freshhosted13jobsSUCCESS,22original
reports/12artifacts; allfive adapterselections +one fullcycle on each requiredOS
and6portablejobs0F/E/skip. Exactsource/provenance and preserved priorfindings/
localexportloss explicitly reviewed; no historicalsolecause reconstruction.
Draft200f9b8b fieldamendment excluded/unimplemented. Points/identities/history
retained. No reruns/product/index/push/dispatch/nativeownerhost actions.
Accept review/reviewer/1 -> done/developer; MANAGER CLOSURE remains separate.
Navigation links adjusted only for one-level shallower done/developer path.
[Final criterion verdict and evidence](../../../probes/TASK-044-contract-docs-integration/reviewer-final-task/ASSESSMENT.md).

Manager/1 final closure: all four original6180aaa7 criteria independently accepted; exactsource70b6/source63f000c1 and hosted48086070902/e97752b2 all13jobs verified. Closed041/042/043 dependencies, approvals and material historical/export limitations preserved. TASK-044 closes only its original approved scope; draft200f9b8b native-field policy remains pending owner approval and implementation, with no release/fleet/bootstrap authorization. No reruns needed.
