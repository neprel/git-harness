---
id: TASK-051
title: Diagnose Codex supervisor startup rejection and missing error reason
priority: 1
points: 3
worker: developer/1
reviewer: reviewer/1
change:
specs: ["git-harness/FEATURE-007#R1", "git-harness/FEATURE-003#R6"]
depends_on: ["TASK-050"]
---

# Objective

Diagnose the owner's failed supervisor launch on installed1.0.3, without replaying or changing the owner's Native session. Distinguish verified observations from missing cause evidence and propose the smallest correction within existing run/error contracts.

## Scope

Owner requested inspection of supervisor pane GIT-HARNESS:0.1 (%37). Installed1.0.3 is confirmed; configured hooks still bind1.0.2. Installed check exit3 reports offline/available false, old endpoint absent, no timers/watchers; previous owner processes are absent. Existing diagnostics show an ignored native config setting, three model-list refresh network timeouts and init-not-confirmed warning. The helper main catches several exception classes and discards the original reason behind one generic message. A15s startup budget exists, but no retained exception proves which branch caused this attempt. Do not assert stale hooks or network timeout as the exact causal refusal.

[Bounded read-only observations](../../../probes/TASK-051-codex-owned-startup-diagnostics/owner-observation.json). Do not read/export native auth, conversation bodies or unrelated sessions. Do not launch/replay/reconnect Codex, grant trust, configure/install, inject TUI input, mutate descriptor/proofs/locks/history or clear stale ownership. No host Native calls including version/help; no paid inference.

First perform source/retained analysis and controlled ordinary Python/stub proofs in existing test homes. Trace startup and swallowed exceptions, source/default budget behavior and stale configured-hook behavior; preserve paths/metadata without changing owner state. Present a concrete minimal correction proposal and source list to manager BEFORE implementation. No timeout/ownership/activation/lifecycle contract changes are authorized by diagnosis. Existing requirement is command-scoped understandable failure; no raw payload/credential error dumps. If a substantial contract change is needed, report it for owner decision rather than invent a workaround. No new dependency/workflow/process/subscriber/architecture/pin, broad test run or release/version change. Task050 remains closed and all prior release evidence immutable.

## Acceptance criteria
- [x] Establish bounded source/controlled evidence for the failed startup and error-information gap, explicitly identifying what cannot be recovered from existing logs.
- [x] Present and obtain manager authorization for a minimal current-contract correction, or report a concrete material-contract blocker for owner disposition before implementation.
- [x] For any authorized correction, verify meaningful focused controls and independent reviewer acceptance; preserve startup/ownership/stdio/cleanup/history and user state.
- [x] Record exact source, evidence, remaining limitations and practical owner guidance; do not claim a successful live recovery without observed proof.

## Execution

Developer/1 claimed eligible TASK-051 on2026-12-15 under task-solve. Launch directory agents/developer/1; native thread01a21d03-3f19-7911-80e5-44e8b2cc77cd verified. Dependency TASK-050 is closed. Initial scope is retained/source analysis and ordinary controlled Python diagnosis/proposal only, before manager implementation grant. No owner state or Native action. Baseline HEAD `7f34bbe3a577287cc72425e1553ad3b749108b4a`.

Developer/1 bounded diagnosis/proposal complete at HEAD7f34bbe3/canonical440b571d312, source/index unchanged. [Diagnosis/minimum two-path proposal](../../../probes/TASK-051-codex-owned-startup-diagnostics/PROPOSAL.md), [ordinary facts](../../../probes/TASK-051-codex-owned-startup-diagnostics/controlled-facts.json), source/audit/checks/eleven safe hashes retained. Eight distinct synthetic failures collapse to same helper5/generic text with no retained reason; signal130/143 and nonzero37 preserved. Shared15s budget/readiness-only retry and separate outer init warning distinguished; no retained owner exception/phase means stale-hook/network/budget causality UNKNOWN. Five synthetic guard cases distinguish old-binding/new-install refusal4 from still-matching old-install dispatch; retained1.0.2 mode rejects owned app-server/remote.19 selected existing controls PASS0.31s, no product/test edits. Propose only launch.py + existing owned-launch test home safe application reason/generic class at unchanged post-cleanup boundary; no timeout/ownership/stdio/lifecycle/recovery change. Manager must grant before implementation. New owner all-five simple-hook/no-version/fingerprint policy received during diagnosis; manager drafting separate approved change/tasks, so this proposal is retained baseline only and no obsolete guard work is implemented. Further source-impact inventory requested; owner/config/history/Native/CI/release untouched, LICENSE preserved.

Developer/1 manager-requested all-five source-impact input (separate from051 correction): [Inventory/minimum source groups](../../../probes/TASK-051-codex-owned-startup-diagnostics/ALL-HARNESS-HOOK-IMPACT.md), exact candidate/observed path hashes and separate two-file hash packet retained. Hidden Pi whole-render equality at both launch/callback; Claude current-version comparison reachable through channel publication; Codex private-helper argv recognition and current Native observer argv4 rewrite identified. Keep unrelated private GUARD startup behavior, actual identity/receipt/history protections and Native transport logic; no old-inline migration or new public framework. TASK052 queue file unclaimed/unedited while independent requirement review proceeds. No source/index/Native/CI/release/owner mutation.

Developer/1 manager-granted two-file correction ready: combined canonical440 `c9391b2fd83e65841a3962993233c995fc6c0da66cad87b913940ebcfc38d439`, base27436c12 plus TASK052 reviewedfc3d; only Codex launch.py/test_codex_owned_launch.py differ fromfc3d, all49TASK052 paths unchanged. Final catch prints existing app code/reason or fixed API reason, unexpected class only; no raw error/cause/payload/traceback. Code prefix before catch and finally unchanged.95 owned-launch controls PASS/XML0.807s, including10 new safe-reason/privacy/wrapper-close/signal/child-return controls; two-file lint/format/diff PASS. [Results](../../../probes/TASK-051-codex-owned-startup-diagnostics/IMPLEMENTATION-RESULTS.md), [source/delta](../../../probes/TASK-051-codex-owned-startup-diagnostics/implementation-source.json), [evidence](../../../probes/TASK-051-codex-owned-startup-diagnostics/implementation-evidence-hashes.json). Historical owner cause remains UNKNOWN/no live recovery claimed; LICENSE preserved/index empty. Request same reviewer independent local readiness; WORK/no formal transition. No broad suite/Native/model/CI/build/version/index/commit/push/pub/owner-state action. Manager sequences one combined portable suite after review.

Developer/1 formal submission: diagnosis and exact two-file correction are complete for independent whole-task acceptance under manager final-submission request. AC1 diagnosis established; AC2 two-file manager grant recorded; AC4 exact evidence/limitations and practical owner guidance retained in original PROPOSAL and implementation results. AC3 focused95P/lint/privacy/cleanup evidence complete; independent acceptance is pending reviewer and checkbox remains unchecked. Historical owner cause is UNKNOWN; stale hooks/network/budget remain unproved causal hypotheses and no live recovery is claimed. Approved callback manual reset guidance belongs to TASK052; this task does not replay owner Native or change timeout. Combined440c939 source remains frozen with all49TASK052 files unchanged. Submit this sole task atomically without overwrite to global review inbox; manager routes SAME reviewer one formal whole-task acceptance, with no duplicate local round.

## Review request

## Review

Reviewer/1 formal whole-task **ACCEPT** on2026-12-15 at exact combined canonical440 `c9391b2fd83e65841a3962993233c995fc6c0da66cad87b913940ebcfc38d439` (base27436c12; exactly two TASK051 paths beyond reviewed TASK052fc3d, all49TASK052 paths unchanged). All4AC met. Retained diagnosis supports an error-information defect; historical owner cause UNKNOWN/no live recovery. Safe existing app code/reason and fixed API reason now distinguish caught failures; unexpected errors expose class only. Launch prefix/finally unchanged, preserving statuses1/5/130/143/native37, diagnostic/cleanup/ownership/stdio/history/budgets. Independent440hash/patch/9implementation+11original evidence checks and95P report verified; ten focused privacy/reason/close/restoration controls independently PASS, no broad suite rerun. [Final independent acceptance](../../../probes/TASK-051-codex-owned-startup-diagnostics/reviewer-1/FORMAL-ACCEPTANCE.md), [verification](../../../probes/TASK-051-codex-owned-startup-diagnostics/reviewer-1/formal-verification.json), [focused JUnit](../../../probes/TASK-051-codex-owned-startup-diagnostics/reviewer-1/focused.xml). Root LICENSE/index/product source and owner state preserved. Accept to done/developer; manager alone closes and sequences combined portable/Native/release gates. Native outbound tools unavailable; actionable final uses existing manager-authorized developer relay.


## Decisions

Manager/1 allocated TASK-051 after owner reported the post-release supervisor failure. Scope begins with read-only diagnosis/proposal only; it is not permission to replay owner Native, change production timeout or publish another version. Previous permission to use existing Native agent coordination instead of Git Harness remains applicable while repairing the tool.


### Manager minimal error-explanation implementation grant

TASK052 ordinary correction is independently ready atfc3d. To run the combined
portable suite once, implement TASK051's already-reviewed manager proposal now,
before that broad run. Grant exactly Codex launch.py and existing
 test_codex_owned_launch.py as described in PROPOSAL.md: existing app-facing
GitHarnessError/APIError safe reason/code at the same post-cleanup boundary,
generic class only for unexpected errors, unchanged5/1/130/143/native return
behavior, signal restoration, guards/argv/stdio/registration/history/finalization.
No stage tracker, error registry, generic sanitizer, traceback/raw payload/cause
printing, timeout propagation/change, network retry or live owner recovery.
Meaningful existing helper controls for safe known reasons and secret-bearing
unexpected errors only; run focused tests/lint, freeze exact two-path delta and
submit for independent Task051 review before any combined broad/native run.
No TASK052 source/Native fixture changes during this step; its49-file readiness
remains separately source-qualified. Record combined source explicitly rather
than relabeling old canonical hashes. No Native/model/CI/build/index/commit/
push/version/publication or owner-state action yet. This existing-contract
failure-explanation correction needs no new product requirement or owner question.


### Manager final submission request

Two-file implementation at combined440c9391b2fd83e65841a3962993233c995fc6c0da66cad87b913940ebcfc38d439 is ready with95 meaningful focused tests and unchanged Task05249 files. Request worker final Task051 AC/evidence/limits reconciliation and prescribed atomic no-overwrite submission to review/.unassigned, rebasing links. Same reviewer will perform one formal whole-task acceptance covering diagnosis plus exact two-file correction; no duplicate local-readiness round. Native/full portable execution is not needed to prove this scoped error-presentation correction before independent review. It does not establish historical owner cause or live recovery and does not alter startup timeout. No source/index/commit/CI/publication or owner-state changes. Manager will route after submission and sequence one combined full portable suite after acceptance.


### Manager formal Task051 final review request

Route same reviewer/1 whole-task acceptance of bounded diagnosis and exact
Codex launch.py/owned-launch-unit correction at combined440c9391b2fd83e65841a3962993233c995fc6c0da66cad87b913940ebcfc38d439. Task05249 files remain separately acceptedfc3d/unchanged. Check IMPLEMENTATION-RESULTS/source/patch/checks/nine hashes and95 meaningful focused tests, safe app/API reason versus generic unexpected class, preserved post-cleanup boundary/statuses/signals/guard/argv/stdio and byte-identical unaffected prefix/finally. Review original source/controlled budget and stale-hook diagnosis with historical owner cause UNKNOWN; no live recovery or timeout change. Verify all4 AC and scope against current F007R1/F003R6. No duplicate broad suite/Native/source/index/publication; manager sequences one combined portable run afterward. On acceptance record final independent verdict/AC and prescribed atomic move done/developer with links; on concrete rejection return worker. Manager alone closes.


### Manager final closure

Manager accepts independent reviewer/1 FORMAL ACCEPT at combinedc9391b2f: all4 AC met,95 focused developer controls and10 independent controls accepted, Task050 closed. Bounded diagnosis and two-file safe error explanation are complete; historical supervisor failure cause remains unknown and no live recovery/timeout change is claimed. Task05249-file scope stays source-qualified unchanged. Close Task051 under protocol; next stage is one combined standard portable suite before Task052 Native/package/release verification. No owner state or product mutation by closure.
