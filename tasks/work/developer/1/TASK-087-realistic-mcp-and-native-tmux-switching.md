---
id: TASK-087
title: Realistic MCP-enabled switching and native tmux composition regressions
priority: 1
estimate_status: agreed
points: 8
worker: developer/1
reviewer: reviewer/1
change: CHANGE-018
specs: ["git-harness/FEATURE-003", "git-harness/FEATURE-005", "git-harness/FEATURE-006#R3", "git-harness/FEATURE-011#R7", "git-harness/FEATURE-011#R10", "git-harness/FEATURE-013"]
depends_on: ["TASK-080"]
---
# Objective
Close the two owner-approved native coverage gaps before release: normal generated-MCP-enabled managed switching and actual native-client execution/binding inside private real tmux.

## Scope
Owner explicitly approved these focused regressions on2026-12-23 after the bounded081audit. Use existing installedCLI, Native/mock-provider isolation, owned process/profile/tmux helpers and existing nativejobs/shared-cycle routing. Choose the smallest representative affected-client path justified by074/075pane failures and current disabled-MCP-cycle/default-startup gaps; name chosen transitions/rationale in Estimation before code. One composed scenario may prove both concerns if each has genuine independent assertions; otherwise keep two focused cases. No allpairs/five-by-ten/soak matrix, newjob, workflowinput, daemon, framework, dependency or realownerdata.

Use approved018 functional requirements; approved020 seven-job/four-cell policy overrides the old018matrix counts. Normal scoped fixture trust/model/provider setup stays disclosed, but do not disable the generated general MCP server or inject test-only required/readiness/exposure settings solely to hide default-workflow failures. Preserve product/native consent/network/input/identity/history/cleanup contracts. Existing required-server standalone control can remain honestly scoped; it does not satisfy this default-generated composition.

## Acceptance criteria
- [ ] At least one representative managed switch uses the installed publicCLI with the same selected target folder and generated generalMCP config enabled across actual Native transitions. A real exposed toolroundtrip/no-write preview is observed, not inferred from mcp-list/config or fabricated toolsearch/catalog. Fixture deviations/consent are explicit and justified; no test-only startup override substitutes for generated defaults.
- [ ] An affected real Native runs in an owned private realtmux pane across registration and a managed switch/reload. Reported pane/socket association and currentNativeowner/creation identity match the actual visibleTUI; successor reassociation and stale/predecessor non-reuse are asserted. No mocked discovery metadata/fakeharness substitutes. Keep safeinput/draft/permission and separateEnter refusals; pane metadata alone never grants safe_terminal.
- [ ] Known generated conversation content/history/provenance is preserved and actually consumable by receivingNative after the switch; normalexit/originalowner/worker cleanup remain. Include representative Unicode/multiline content using existing controls; no ownerprofile/transcript copying. Reuse20codec/richhistory and existingpreflight/deferred negatives rather than inventing a richNative matrix.
- [ ] Meaningful failure controls detect the covered property loss (for example missing/disabled tool exposure, incorrect/stale pane or lost receivingcontext), reusing adequate existing guards where applicable. A default-workflow failure is classified and causally corrected only within approved behavior, or escalated for scope/contract decision; no permissive fixture/oracle change to manufacturePASS.
- [ ] Execute the focused cases with latest actualclients/mocks on approvedLinux/macOS in existingnativejobs, preserving all existing functional/cycle cases and seven requiredjobs. Proportional owning/real-I/O checks and independent review pass; reports distinguish realNative/default composition from synthetic helper proofs and exclude rawprivatecontent.081 cannotpublish without087closure.

## Progress
**PLANNING intervention pending; blocked investigation stopped.** Current source `2c333e1208843dd6e580608cb1ae1c6d6c5073f8`,12 task-owned paths atop086cda/accepted0802a. Initial5/agreed8 preserved; no elapsed re-estimate. No branch/PR/push/protection mutation.083d392docs remain preserved; no new CI job/matrix/framework.

Three focused installed-wheel Linux attempts failed at the same Claude registration prerequisite: c94617.99s, df6478516.73s, corrected2c333e1216.68s; each1F, no timeout/OOM, currentCodex0.180/Claude2.1.357/Node22.19 under original networknone/resources/mock boundary. Latest closed receipt owner-publication FileNotFoundError2; actual Native child matches parent/home/cwd but publication is absent. Cached folder-trust dialog still selects No/exit after trust-select; completed trust is absent. Cause/key-consumption/current stack UNKNOWN, not a demonstrated product PID/MCP/metadata defect or historical owner cause. All three owned containers removed. [Exact source/results and original local report locators](../../../../probes/TASK-087-realistic-mcp-and-native-tmux-switching/FINDINGS.md).

Scoped positives remain: PRODUCT tmux query `-u` C-locale real-owner RED→GREEN; TEST logical-key mode encoding and current-call MCP result masking RED→GREEN.148affected portableP/1.93s,3real owned-Python pane controlsP/0.39s, Ruff3PASS; fresh wheel/sdist29P,118wheel runtime/resources byte-identical to2c. R1 affected discussion found no concrete objection to these narrow corrections, not task acceptance. Precleanup receipt/selected-owner/sanitized-frame collection reuses existing closed mechanisms and preserves primary failure; no raw private fields uploaded.

Native tool/switch/reassociation/history/normal-exit/worker gates remain UNQUALIFIED on Linux and macOS. Per PLANNING and assignment, no fourth Native or guessed code/timer/trust/default change on this blocker until manager disposition. Proposed different bounded approach: source/actual-input-lifecycle comparison of the private real pane and accepted direct-PTY path to locate key consumption/focus; no new collector/framework or scope permission is inferred.086external qualification/protection,083docs and081final gates remain separate and mandatory.

Mind(developer): reused native-oracle/binding/MCP lifetime notes; captured native-tmux-query-locale. Current failures add only scoped evidence/limits, not a reusable cause claim; no further capture or duplicate proof artifact needed.

## Review request
Initialreview normalinbox/R1, correctionsdirectsame. Exactsource, chosenrepresentative transitions/default-versus-fixture boundaries, actualbothOS evidence and meaningful negatives; reuse adequate source-scoped results. No newproofmanifest/fullNativepairmatrix or rawbuffers uploaded. Manager externalCI/protection/publication authority unchanged.

## Review
Pending.

## Estimation
Settled developer/R1 batch087+affected081 at4fea250d:0878/0815agreed. Initialmanager5; preserve081initial/prior5. Compare0755(actualbinding but Pythonmockedtmux),0808(five-client integration) and0798(ownedtmux/APIlifetime); judge realcomposition/context uncertainty, notLOC/elapsedtime. Select boundedclient path and any requiredfixture reuse before proposing points; materialarchitecture/scope questions go manager, no codingwhilepending.

## Decisions
Owner answeredyes to current-release inclusion of both focusedregressions. Existing functionalcontract applies; no newproductfeature/consent policy is authorized.087 owns newcase implementation;081 consumesacceptedresults with no double-counting and remainsfinalreleaseintegration. Runtimebug discovered by realisticcases may need bounded existing-contract repair; materialbehavior/scope/effort change escalates beforeimplementation. No realcredentials/ownerprofilemutation/paidinference/newPR/push/platform/protectionchange byworker. Commit taskhistory/local source beforehandoff; scope-estimate prerequisites apply.

## Developer estimate proposal (2026-12-23)
Developer/1 proposes **8 points**; initial manager **5** preserved. Named reviewer: reviewer/1. Choose ONE focused **Claude → Codex** managed switch in the same selected launch folder, through the installed public CLI in an owned private real tmux pane. Claude directly covers the currently MCP-disabled cycle gap; Codex covers the075 backend-versus-visible-remote-TUI association boundary and the standalone required-startup override gap. These two clients are the minimum representative composition, not an OpenCode/all-client qualification claim.

Keep generated `git-harness-tools` enabled and its startup/exposure defaults intact on both sides. Observe actual exposed tool/no-write preview results rather than config/list success. Normal isolated model/provider and explicit named fixture trust remain disclosed. The real native TUI's pane/socket and current creation identity must be checked before and after the switch, with predecessor non-reuse, Unicode/multiline context actually consumed by Codex, canonical prefix/provenance and normal original-owner/worker exits. Reuse existing profile/provider/onboarding/history, owned tmux/process and case/report mechanisms; no all-pairs matrix, new job, collector or framework. Reuse existing unsafe-input/preflight/deferred/rich-codec negatives and add only missing/disabled exposure, wrong/stale pane or lost-context controls required to detect this composition's property loss.

Eight reflects two coupled real-I/O boundaries not previously composed: managed native startup/tool exposure under generated defaults, and verified actual native tmux ownership across history conversion on both OSes. TASK-075 (5) only used real Python PTY plus mocked tmux discovery; TASK-079 (8) proved real tmux with fake adapters, while TASK-080 (8) qualified five standalone hosts without this managed switch. Existing helpers reduce breadth, but none removes this composition/normal-default uncertainty. A discovered runtime contract defect or materially different architecture still requires manager disposition; this estimate authorizes neither guessed fixes nor additional Native attempts.

Mind(developer estimation): recalled NORM001, `notes/native-oracle-contract.md`, `notes/native-binding-retention.md` and shared MCP CLI lifetime/startup note; capture none (scope sizing and existing evidence limits, no new runtime finding). No code or Native execution performed.

Reviewer/1 agrees **8 points**, revised from initial manager5 (preserved). The named Claude→Codex path is a bounded single composition: normal generated-MCP tool exposure plus real private-tmux native-owner reassociation across context conversion on both OSes. Claude exercises the disabled-MCP gap; Codex exercises the actual backend/visible-TUI and default-startup boundary. Existing helpers reduce breadth but neither TASK075 (5, PythonPTY/mocked tmux) nor TASK079 (8, realtmux/fake adapters) independently proves this composition; TASK080 (8, standalone host discovery) is a useful integration-uncertainty analogue. Eight reflects these coupled observable boundaries, not waiting time/capacity or permission for unbounded diagnosis. No OpenCode/all-pairs/long-history qualification claim or new framework/job is added. A concrete product defect/material scope change still needs the stated manager disposition. One composed outcome is preferable to artificial fixture/assertion subtasks. Estimation is not deliverable acceptance, code/Native activation or a waiver of existing gates.
Mind(reviewer/1 estimation): reused NORM001, task-estimate and the bounded081 coverage audit/MCP/tmux evidence limits; capture none (known scope sizing).

Manager activation (2026-12-23): all scopedestimates settled; ownerexplicitinclusion+chosenboundedpath verified. Assignmentauthorizes routine implementation/source-research/isolatedmockedtests/localtaskcommits/corrections without intermediategrants. No Native/scriptpolicy workaround that removes testeddefaultproperty, no product/API/consent/network/ownerhistory scopechange. Actualdefaultfailure muststayvisible untilsupportedrepair/disposition. Initialnormalreviewinbox/R1; manager ownsremoteCI/protection/qualification. StopatsufficientAC/realblocker; existinginterventiontriggersapply.
