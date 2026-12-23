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
Current source `b46f2373f69a20a573c43aeb90f1535105325eb1`, atop prototypec946 and086sourcecda (accepted080runtime2a +seven-job matrix). Eleven task-owned paths plus one existing failure-projector path; no new branch/PR/push/protection change.083d392docs13/13 preserved. One new composition maps beside the unchanged five-switch cycle in existing nativejobs/900s whole-case wrapper, without new framework/job/input.

PRODUCT red→green: real private tmux3.8/ownedPython/localeC query had independently valid foreground but sanitized output caused `_pane()` refusal. Shared `_run -u` fixes the query mode; same real1P checks wrong pane/birth/live predecessor, normal0/same-pane successor/dead predecessor. Parser/ownership/input guards unchanged; R1 affected discussion found no technical objection, not full task acceptance.228portable owningP/Ruff10/requirements/mapP; fresh coherentc946 wheel+sdist29/29PASS.

First actual selected Linux composition **1FAIL in17.99s**, Codex0.180/Claude2.1.357/Node22.19, original networknone/resources/mock isolation. Primary `Claude owning helper permanently refused init` before switch qualification; exact metadata reason UNKNOWN because the prototype omitted the existing closed warning from its failure export. Wrapper1/OOMfalse, exact container removed; no Native normal-exit/functional pass or historical cause claim. [Findings and actual report locator](../../../../probes/TASK-087-realistic-mcp-and-native-tmux-switching/FINDINGS.md).

TEST correctionb46 captures the existing closed helper receipt BEFORE cleanup and projects it through the existing allowlist, retaining original AssertionError and refusing raw/private content.125affected tests PASS/1.42s; Ruff3PASS. It changes only repository-test files; the fresh runtime package remains unchanged. Next ONE corrected focused Linux case to obtain real refusal reason or normal composition, no required/readiness/exposure override or changed runtime guard/timing. BothOS actual proof/review still mandatory;086qualification/protection/083docs/final081 stay separate.

Mind(developer): reused native-oracle-contract/native-binding-retention/MCP lifetime notes; captured [native-tmux-query-locale](../../../../agents/developer/.notes/native-tmux-query-locale.md). No new Native cause knowledge from missing retention.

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
