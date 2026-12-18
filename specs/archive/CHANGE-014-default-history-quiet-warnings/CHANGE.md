---
id: CHANGE-014
title: Enable managed-run history by default and keep warning output quiet
status: applied
approved_revision: 3399d8310ea1a730562bfcc90062ef6676fc72c6
base_revision: 576514f63160d3f0350cc4003dfa31dc41764a08
---

# Purpose

Owner manual feedback2026-12-17 confirms common history must work by default and nonfatal warning lines overwhelm command output. Enable normal managed-run continuity without a preceding manual sync; keep ordinary terminal output focused on results and actual failures.

## Confirmed discovery

Actors: terminal users and agent callers. Success: a normal run followed by a completed turn and exit stores portable context; repeated sync adds no duplicates; read-only inspection writes nothing; optional native field changes do not flood normal output, while missing essential data still fails that command clearly. Owner confirmed the proposed scope on2026-12-17. Manager is the single interviewer. No material product decision remains for this bounded draft. This confirmation authorizes specification planning, not implementation or final approval of these replacement files.

## Scope

Enable common history on normal managed run for fresh and existing configured targets without an index. Preserve native source, projection, ownership, append-only recovery and shutdown contracts, including the known inactive empty-Codex case. Explicit sync remains supported. Configuration, check and previews remain non-enabling; direct-native hooks do not acquire new opt-in authority.

Suppress nonfatal Git Harness warnings in normal command output, retain existing diagnostics where available, structured JSON result compatibility, optional existing verbose diagnostics and actual command errors/statuses. Read-only calls do not write logs. Do not filter native TUI output or introduce a new logger/service, option, environment variable, dependency, prompt, migration, timeout or transport change.

Claude failed switch/registration/exit is the separate existing-contract defect TASK-053; it is not authorized or explained by this change.

## Changes

Complete proposed files are under git-harness/. Preserve stable requirement IDs. All other requirements remain unchanged.

| Artifact | Operation | Base SHA256 or absence |
|---|---|---|
| specs/current/git-harness/FEATURE-001.md | modify | 7d5f01726fa69fa91ba19c42d1fc2a940c140825e4bf1cfb595da5251811392f |
| specs/current/git-harness/FEATURE-002.md | modify | 0c218c25642e34d71d1e27dfcc991e337f4c71eb82ec593a23488326a53957da |
| specs/current/git-harness/FEATURE-003.md | modify | 2d3019315e94f63e3a5d8c419bb9d6d64d16c6bdd53ce424ca475ea3ddaad9a9 |
| specs/current/git-harness/FEATURE-005.md | modify | 2f815005a3f56054208a369f1b9e7b6a2399919108d97351168801b409e0f13f |
| specs/current/git-harness/FEATURE-007.md | modify | 59de6dcb034b69cdea0af66746f6fb752f50f66b0a2ade038add56b8635b3883 |
| specs/current/git-harness/FEATURE-011.md | modify | 4164c2e1ecf4521dbd3e2440033577c7227c327b5510d0a983f55afc87dc3ff7 |
| specs/current/git-harness/scenarios/FEATURE-005-default-history-quiet-warnings.feature | add | absent |

## Design

Reuse common history orchestration and leases for the default. Keep adapter lifecycle and format logic inside adapters. Reuse existing diagnostic output boundaries; preserve error paths and machine fields. No diagram is needed for these default/output rules; the linked Gherkin examples cover observable behavior.

## Verification

Inspect exact default/output contract coverage and affected ordinary CLI, history, codec, configuration and installed-entry controls. Verify completed context on existing isolated latest-client Linux Docker/macOS native modes and the shared cycle where affected. Reuse valid unchanged evidence; no paid inference, owner profile manipulation, fragile elapsed-time assertions, repeated whole matrices without a concrete reason or new framework.

## Decisions and status

Owner scope confirmation is recorded above. Independent requirement review and owner approval of this exact draft are required before implementation. Current specs remain authoritative until lifecycle application preconditions, required task closure and integrated independent acceptance. Preserve archived changes and release records. No product code was changed by this draft.


## Independent requirement review request

Manager requests reviewer/1 review the six complete replacements and added Gherkin scenario against the confirmed discovery and recorded base. Check necessity/consistency and preservation of read-only behavior, no new warning logger/API, error and structured JSON contracts, direct-native hooks, actual source/history/owner guards and inactive empty-Codex behavior when the default is enabled. Identify technical feasibility gaps without inventing a new requirement. Source implementation is not authorized. Record exact replacement hashes and verdict/findings in a Review section of this CHANGE.md; do not edit replacement content or approved current files. No Native/test execution, owner profile/config changes or new artifacts/framework. Owner final draft approval follows requirement verification.

## Review

### Independent requirement review — 2026-12-17

Reviewer: reviewer/1 (native thread01a220e2-cf30-7a21-bd3d-cc2b16bdf087). Verdict: PASS for this exact seven-file draft; no blocking findings. This is requirement/design inspection, not owner approval, implementation authorization or implementation acceptance. Owner final approval of these exact replacements remains required. TASK-053 diagnosis is independent and no cause or repair is inferred here.

Exact reviewed content (paths relative to this change):

| Artifact | SHA256 |
|---|---|
| git-harness/FEATURE-001.md | f93c5fead92e85918280d681caa0483b0cafa1198ac864ec15dafd87772171ec |
| git-harness/FEATURE-002.md | e9fc150d858c08cd87333864a85954f36f6e51397df750d37ba7fa4e193f2cb9 |
| git-harness/FEATURE-003.md | 96e4564b16999385b795ac5d9b141a7010a1339ea78577cd95ee3fb8696b6a91 |
| git-harness/FEATURE-005.md | 421d2e24913bd207ae401246614bdfb03fc9d806ad6e784f1c03a7bbe96d37f9 |
| git-harness/FEATURE-007.md | ff7365c44733848884072e6072a7cd75298ee252baed2dc16a375e898f8c1cb0 |
| git-harness/FEATURE-011.md | 87ed15453f3bd51c09a73fc135fc8eab33ec004a8a4a7c562e7a648b1c434f00 |
| git-harness/scenarios/FEATURE-005-default-history-quiet-warnings.feature | 8cc4b56abadf0bd32e3176f6641de42fed517af61e2ec8b8764641590d708210 |

Scope and contract reconciliation:

- Confirmed discovery maps to FEATURE-001 R3/R6, FEATURE-002 R4, FEATURE-003 R6, FEATURE-005 R1/R5, FEATURE-007 R1 and FEATURE-011 R5. The six complete replacements preserve all stable R identifiers; only default-history/warning-related clauses change. Gherkin covers fresh/existing no-index targets, unchanged-sync no-duplication, read-only inspection, compatible optional fields and essential missing-data error. No new product requirement, dependency, public option, environment variable, background worker, logging service, protocol or timeout is introduced.
- Normal managed run and explicit sync enable history; config/check/run --print/sync --dry-run do not. Direct-native callbacks retain enabled-target-only behavior, consistent with unchanged FEATURE-006 R3 and Antigravity's turn-end limits. Fresh storage cannot invent source/conversation. Existing source, native transcript, cursor/projection, lease, transaction, writer and owner protections remain authoritative. This draft does not promise durability after unhandled kill.
- Normal nonfatal warning lines are suppressed while structured JSON warning/result fields, available diagnostics and optional existing verbose diagnostics remain. Command errors/statuses and native TUI/fd2 output remain visible/unchanged. Read-only paths cannot open a log just to retain a warning. Existing interactive append-only diagnostic capture and deferred diagnostic-I/O error policy remain intact. Transfer disclosure moves to documentation plus existing structured warnings/available diagnostics consistently with confirmed quiet-output scope.
- FEATURE-007 R1 explicitly preserves the inactive empty-Codex exception with a newly enabled empty store. Canonical conversation or previously verified/lost/corrupt/ambiguous native history excludes it; captured owner/native writer inactivity and positive absence proofs remain necessary. No generic missing-history recovery or owner repair is authorized.

Feasibility inspection: existing HistoryStore.writer(create=True), preview, synchronized guarded operations, first-source checkpoint and lifecycle finalization provide reusable boundaries; existing command warning callbacks and interactive diagnostic capture allow quiet ordinary output without creating read-only logs or a logger. Current launch.prepare passes enable=False and rejects missing-source/no-revision and fresh_session with enabled history; Codex _fresh_session currently rejects any existing snapshot. Implementation must reconcile these affected existing guards together with the newly enabled empty-store rule, preserving exact source/owner/provenance checks; merely flipping enable=True is insufficient. This is an identified implementation touchpoint, not an unresolved product decision or permission to loosen guards. No technical infeasibility was established by inspection; executable verification belongs to subsequent approved work. Existing FEATURE-011 R5/R7-R8 and FEATURE-005 R6 retain affected ordinary/installed/native acceptance requirements without a new framework or gratuitous matrix.

Base/current check: all six recorded base hashes match both Git576514f63160d3f0350cc4003dfa31dc41764a08 and current approved files; added scenario absent at base/current. No concurrent active change affecting these files was found. No diagram is needed for these default/output rules; Gherkin supplies observable examples. Root LICENSE unchanged. No tests, Native, installation, owner configuration, source edits or new artifacts were performed. Reviewer changed only this Review section; seven draft files and current contracts remain unchanged.


## Owner final approval

Owner approved the exact independently reviewed draft on2026-12-17 after the manager linked CHANGE014 and explicitly requested implementation approval. Approved content is recorded at3399d8310ea1a730562bfcc90062ef6676fc72c6. This authorizes the stated default/output implementation and related existing-home verification; it does not authorize new scope, owner-state repair, native consent bypass or publication. Current specification application still waits for required task closure and integrated acceptance.


## Manager application and archival — 2026-12-18

Applied exact independently verified owner-approved replacements after related TASK-053/054/057 closure and integrated requirement acceptance. Current source/format/history behavior is qualified by CI50148134761 attempt2 effective13 jobs, original per-OS native reports and formal final review; four final documentation corrections and final distribution receipts are independently accepted. Base/current and approved Git replacement bytes verified immediately before application; CHANGE-014 applied before its coordinated CHANGE-015 successor. No unresolved base conflict, requirement change or active affected norm was found. Preserve all approval/review history and archived predecessor content. Final reviewed metadata commit, repeated full CI and exact release publication checks remain separate gates; no release is claimed by archival.
