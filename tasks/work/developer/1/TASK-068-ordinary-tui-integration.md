---
id: TASK-068
title: Verify ordinary TUI integration and native message delivery
priority: 1
points: 8
worker: developer/1
reviewer: reviewer/2
change: CHANGE-017
specs: ["git-harness/FEATURE-002#R3", "git-harness/FEATURE-003#R2", "git-harness/FEATURE-003#R3", "git-harness/FEATURE-007#R1", "git-harness/FEATURE-008#R1", "git-harness/FEATURE-009#R1", "git-harness/FEATURE-010#R2", "git-harness/FEATURE-012#R3"]
depends_on: ["TASK-066", "TASK-069"]
---

# Objective

Verify ordinary TUI integration and native message delivery. Implement only the exact owner-approved CHANGE-017 contract and this deliverable.

## Progress

- Current: TASK-068 is assigned to developer/1; reviewer/2 is the final reviewer. All active roles reloaded the updated framework and are explicitly released. Eighteen release points remain open; TASK-070/071 retain their dependencies.
- Qualification: [CI50501971105](https://github.com/neprel/git-harness/actions/runs/50501971105) tests exact `b9f192ddf32957237f667addac21f8ce319380a9`. All six portable jobs, workflow lint and four version jobs passed; native Linux/macOS jobs remain in progress. Reviewer/1 observes this run only. No native or final-task pass is inferred.
- Implemented: owner-approved disposable macOS ps helper; reproduced timer/finalizer race fixed by locking before reading the history pin; OpenCode exit/checkpoint diagnostics retained. Full portable suite:6,487 PASS,85.25% branch coverage. All current changes have independent accepted reviews below.
- Remaining: actual ordinary-Codex macOS gate and coherent native results; the OpenCode cycle's prior checkpoint failure is not yet explained. Preserve scoped-run versus ordinary-TUI claims, source/mode/OS boundaries and actual cleanup outcomes in the [evidence map](../../../../probes/TASK-068-ordinary-tui-integration/REMAINING-068-AC-MODE-OS-MATRIX.md).
- Next: diagnose concrete new failures within this assignment; otherwise submit when applicable criteria/gates pass. Do not reopen accepted work for optional improvements. TASK-070 preparation is recorded in its existing task; implementation remains dependent on this closure.
- History: original failures, approvals and earlier reviews remain in Git `214a4020` and existing linked probes/CI artifacts. No retrospective cleanup or new manifests/snapshots are required.
- Mind(manager): recalled native-oracle-contract, native-result-retention and native-exit-diagnostic-attribution; capture:none beyond existing lessons. Other roles retain stage results in cited records.

## Scope

Retain the existing scoped app-server/remote-TUI route for Git Harness run in
this release, as explicitly approved by the owner (Option 1). Preserve canonical
custom-target binding, actual child/session association and captured-original
history/worker finalization. Ordinary user-launched Codex uses cwd-resolved
configured DIR/FILE registration and live native queue delivery, with direct
post-exit/writer/manual-sync/stop limits stated explicitly. A separate private
backend is not required for messaging.

Verify ordinary direct-TUI registration, queue admission/consumption,
first/later progress, history, normal exits and same-session zero-turn resume on
both Linux Docker and hosted macOS with isolated mocks. Do not claim these
results qualify ordinary Git Harness run or change the default. Retained shared
threads need not unload after TUI exit; actual child exit and truthful native
state remain distinct from writer inactivity. Preserve safe verified tmux only
after definite native non-delivery; otherwise unsupported/unknown, with no new
public selector, replacement conversation, attachment registry or process census.

Prove actual selected main association despite auxiliary title sessions. First/
later physical prompts show native progress with the mocked response held pending;
no timing threshold. Native queue addresses the current TUI and actual receiving
turn, not an offline resumed/new session. Retain current native delivery for
Claude/Pi/OpenCode/Antigravity, their truthful admission/uncertainty semantics and
verified fallback. Check registration harness after actual startup/switch and
normal relaunch. Report any mode gap for owner decision before a support reduction.

## Acceptance criteria
- [ ] Retain the scoped Codex app-server/remote launcher for Git Harness run in this release (owner-approved Option 1), preserving custom-target/session/child binding and original-owner exit history/worker cleanup; do not switch its default.
- [ ] Verify direct ordinary cwd-resolved configured DIR/FILE registration, live native queue admission/receiving turn, progress, history, normal exits and same-session zero-turn resume on both required OSes; document direct post-exit/writer/manual-sync/stop limits, without claiming ordinary Git Harness run qualification. Definite native non-delivery permits only verified safe tmux or truthful unsupported/unknown.
- [ ] Associate the actual selected main Codex conversation despite auxiliary title sessions; observe Working with the mock response pending without an elapsed-speed threshold; no offline resume/new-conversation substitute.
- [ ] Registration follows actual successful harness/SID startup and switching. Preserve existing native transports and truthful uncertain/busy outcomes for all five adapters, exact Unicode/multiline/from routing and separate verified tmux Enter.
- [ ] Current mode/profile/OS limits, true native exits and original-owner cleanup are scoped in evidence; no owner profiles, host native calls, paid inference or new transport/dependency; independent review accepts exact changes.

## Review request

Submit the completed task with its tested Git revision, applicable results and material limitations. Reviewer/2 uses adequate accepted evidence and reviews the remaining claims under [QUALITY.md](../../../../rules/tasks/QUALITY.md). Initial submission uses the normal review inbox; corrections return directly to the original reviewer. Do not require another manager permission or intermediate packet review.

## Review

Bounded runtime/exit-diagnostic corrections independently ACCEPTED: reviewer-2/bounded-runtime-corrections-review.json (6ec3e03d), exact ten paths vs4b,388 independent tests PASS, full6487P/85.25%branch receipt verified. Lock-before-pin preserves existing guards/order; closed exception/foreground retention preserves quiet output/exit/cleanup. Helper3c6cda02 and LICENSE unchanged. Current b9 hosted candidate all changes independently reviewed; no native/final068/cycle acceptance inferred.

Owner-approved pshelper independently ACCEPTED: reviewer-1/macos-ps-helper-subset-review.json (3c6cda02), exact three TEST paths/diff6b5b1cae vs56,40 independent PASS (--no-cov), existing483 affected and actual Darwin OS/control evidence reused. Initial independent test-only coverage invocation reported0 package coverage then corrected no-cov replay; no native/helper Intel qualification or fullps equivalence claim. Final reviewer/2 unchanged.

Cycle trust compatibility independently ACCEPTED: reviewer-2/cycle-claude-trust-compatibility-review.json (7855f71a), exact two TEST files vs1c4f3fe0,139 independent tests PASS, existing action/cwd/consent/visibility guards preserved. Local candidate56f9ee4be612b3a3187b07f22e98673e067aaf82 captures this delta; subsequently pushed and dispatched as CI50494473667; see current Progress. No runtime or full-cycle/TASK-070 acceptance claim.

Current hosted Linux per-adapter assessment: reviewer-1/hosted-50488786717/NATIVE-LINUX-ASSESSMENT.md, exact1c4f3fe0, Codex2/Claude3/OpenCode4/Pi1/Antigravity2 PASS. Shared cycle alone fails on the known TEST trust-header mismatch; TASK-070 unchanged. No retrospective explanation of prior exit5 or macOS/final-task claim.

Ordinary-startup diagnostic independently ACCEPTED: reviewer-2/codex-ordinary-startup-diagnostic-review.json (af422a9b), exact four-file incremental TEST/support change,443 independent tests PASS. Original error/readiness/cleanup and closed redaction limits preserved; no runtime, historical-cause or hosted/both-OS/final-task claim.

Codex diagnostic-input and focused managed-Linux result independently ACCEPTED: reviewer-2/codex-resumed-a-diagnostic-subset-review.json (57d5427c);394 independent tests PASS, real19887B A export handled, closed16KiB output preserved. Historical hosted resumed-A cause remains UNKNOWN; no runtime or final-task acceptance.

Portable two-file correction independently ACCEPTED: reviewer-2/portable-50471441598-two-file-review.json (550d96ed), exact cf3eeb7e delta,154 independent tests PASS; no runtime/native fixture changes or final/both-OS claim.

No formal final TASK-068 review has been submitted. Material independent subset reviews are linked from the remaining-work matrix:
- Codex local/hosted Linux positives and scoped macOS positive, with ordinary macOS connection gap retained.
- Claude retained-r4 Linux three-node acceptance: reviewer-2/retained-r4-claude-linux-result-review.json (cbdf5a04). Enabled ordinary idle-MCP explicit-project-approval correction and native result independently accepted: reviewer-2/claude-scoped-mcp-approval-subset-review.json (fff11610).
- Pi/Antigravity retained-r1 Linux acceptance: reviewer-2/retained-r1-pi-antigravity-actual-result-review.json (ad894b7d).
- OpenCode retained-r1 three passing nodes and historical cold-start failure: reviewer-2/retained-r1-claude-opencode-actual-result-review.json (54fd1bf3). Subsequent cold-fallback correction and focused Linux native result independently accepted: reviewer-2/opencode-cold-fallback-subset-review.json (87bc9725); no whole-suite/macOS/final-task claim.

## Decisions

- Owner approved CHANGE-017 R1 packet `85c52ffa`; the original approval snapshot remains preserved. This task implements that contract and its explicit owner clarifications, not new product scope.
- Owner-approved Codex Option1 retains scoped app-server/remote Git Harness run and its target/session/finalization behavior. Ordinary user-launched Codex registration/live queue is qualified separately, with direct post-exit/writer/manual-sync/stop limits. No ordinary-run default switch or attachment machinery is authorized.
- Owner explicitly approved “test-only ps helper using existing psutil”. It is limited to disposable ordinary-macOS test PATH, actual process data and verified native-consumed semantics; network isolation, owner profiles and product behavior remain unchanged. Actual Intel qualification is still required.
- The same-owner timer/finalizer pin race was reproduced and corrected without relaxing history guards. This does not establish the cause of historical cf3 failures, ordinary-macOS startup or the OpenCode cycle failure. Prior failures remain failed within their recorded scope.
- Native tests use approved isolated environments and mocked inference. Required criteria/gates are not debt or future scope. No obligation is deferred by the framework transition; no optional work is added to acceptance.
- Updated-framework supervision found no blocking queue/role/link issue. Historic probe size is not a cleanup/release gate. Existing [task](../../../../rules/tasks/PLAYBOOK.md) and [specification](../../../../rules/specs/PLAYBOOK.md) protocols now govern execution; old per-step grants and operational instructions are historical only.
- Manager preserves the original8point estimate and recorded effort drift. Full pre-simplification active records are recoverable in local Git `214a4020`; older pre-refresh history is already linked in probes. Current Progress is authoritative.
