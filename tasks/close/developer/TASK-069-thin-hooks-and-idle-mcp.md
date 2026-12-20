---
id: TASK-069
title: Make lifecycle callbacks thin and ordinary Claude MCP inert
priority: 1
points: 3
worker: developer/1
reviewer: reviewer/2
change: CHANGE-017
specs: ["git-harness/FEATURE-003#R6", "git-harness/FEATURE-006#R3", "git-harness/FEATURE-008#R1", "git-harness/FEATURE-008#R2", "git-harness/FEATURE-012#R2"]
depends_on: ["TASK-062", "TASK-067"]
---

# Objective

Make lifecycle callbacks thin and ordinary Claude MCP inert. Implement only the exact owner-approved CHANGE-017 contract and this deliverable.

## Scope

Direct module callbacks remain short and preserve native consent/stdout. Startup
registers actual identity without model prompts; native End does no bulk sync.
Foreground exit sync/cleanup retains the original label; stale callback cannot
stop a successor. Ordinary Claude MCP without Channels completes valid stdio
handshake/standard-discovery/EOF with no experimental claude/channel capability,
no ingress or notifications, while explicit Channels retains actual native
behavior and no automatic opt-in. Test unambiguous known leading native options
(e.g. model selection) and option-value/prompt ambiguity; do not silently downgrade
a real selected channel because of the old prefix-only parser. Document actual
verified ordering limits without a new general native CLI parser.

Implement content-free native-field warning deduplication scoped to each command
or long-lived helper (harness/operation/field), with no persisted registry and no
normal-output warning lines. Verify repeated fields log once in the same scope,
separate scopes remain observable, read-only commands create no log, and essential
missing data still yields its command error. Native UI and signals stay intact;
no new daemon, background history timer or registration receipt machinery.

## Acceptance criteria
- [x] Direct module callbacks preserve native stdout/consent, register actual identity without model prompts and stop only captured original workers; native SessionStart/SessionEnd do no bulk history operations.
- [x] Managed finalization checkpoints after native exit and still attempts original worker cleanup on sync error; stale callbacks, MCP EOF and turn-end Stop cannot act as successor/actual-exit authority.
- [x] Without Channels opt-in, Claude MCP initialize/standard discovery/EOF succeed with no experimental claude/channel capability, ingress, notifications or ownership side effects. Explicit selected mode remains native; known leading options do not silently erase a real opt-in, and ambiguous value/prompt forms are tested/documented.
- [x] Content-free native-field warnings deduplicate per command/helper and harness/operation/field without a persisted registry; separate scopes remain visible, normal output stays quiet, read-only commands create no log and missing essential data still errors clearly.
- [x] Reuse existing interfaces/dependencies; no background history process or automatic native trust. Scoped portable/native MCP/lifecycle regressions and exact implementation are independently accepted.

## Execution

2026-12-18 manager created this canonical queued task after direct owner approval of independently PASSed CHANGE-017 R1 packet85c52ffabbfef69ee6296a075fbbc877a5698f00af13d787cbec9f4659b7dfde. This task is not claimed or started.


### Developer/1 final implementation submission — 2026-12-19

Exact32-file packet `fcde49be28b9b545ffa4aa44ff29d9cf30fc9efac58133c9206a0981732d907a`:20 runtime,9 tests,3 docs,no removals,113 runtime hashes. Frozen source and evidence: [packet](../../../probes/TASK-069-thin-hooks-and-idle-mcp/packet/packet.json), [submission](../../../probes/TASK-069-thin-hooks-and-idle-mcp/SUBMISSION.md), [verification](../../../probes/TASK-069-thin-hooks-and-idle-mcp/verification.json), [requirement evidence map](../../../probes/TASK-069-thin-hooks-and-idle-mcp/EVIDENCE-MAP.md), [callback/mode boundary](../../../probes/TASK-069-thin-hooks-and-idle-mcp/CALLBACK-LIMIT.md). Original3points and all prior failed evidence retained; no invented hours.

Ordinary MCP is valid inert stdio with empty standard discovery and no capability/ingress/notification/ownership work. Actual direct startup registration is separate, bounded and uses existing actual PID/SID/profile/cwd/source checks. Explicit selected behavior, known leading model options, ambiguity refusal, damaged-output/no-retry semantics and existing Native consent retained. Existing source locators only veto ambiguous same-process different-label End pairing; corrected ABA/reload leaves disposable successor workers untouched, captured originals remain guarded, missing/malformed sources do not authorize cleanup. No new receipt/state schema.

Native-field warning scopes cover CLI/direct helpers and all five codecs, with existing-thread context, harness/operation/field keys, independent lifetimes, no values/registry/read-only logs and unchanged essential errors/setup stdout. Existing067 post-exit sync/final cleanup, Antigravity completed-turn/exit distinctions and Native fd2/signals remain under full regression.

Final full portable stage11:6048PASS,20Native default deselections,no failures/errors/skips or extra exclusions. Combined90.753885%,branch85.239408%. Ruff allsrc/tests/scripts,format29 changed Python,report_ci requirements/summary PASS.481 focused Claude cases,43 startup/probe/ABA/warning/End and90 callback-upgrade/startup/End PASS. First full6047P/1F retained: obsolete Claude no-Native startup no-op expectation now requires the same explicit identity error before/after compatible package upgrade, with generated command/config unchanged.81 existing SQLite ResourceWarnings remain unsuppressed.

Root LICENSE SHA256 fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341 and protected059 source8 unchanged. No Native/provider/inference/profile/trust/dependency/newCLI/env/transport/daemon/registry/receiptstore/build/release/productGit mutation. Actual Native origin/publication/single-root End ordering and direct-versus-owned SID/event behavior remain068/070; no owned clear/fork protocol or universal pre-entry replay qualification claimed. Manager dispositions remain preserved below and in linked boundary evidence.

Checkboxes indicate developer implementation/evidence only. Independent exact review is pending; no self-review or closure. Atomically submit to global review inbox for manager routing to reviewer/2.

## Review request

Reviewer/2 independently reviews the submitted exact source revision, affected requirements and appropriate functional evidence. Do not implement or perform redundant native runs merely to duplicate accepted evidence. Changes invalidate affected prior approvals.

## Review

### Reviewer/2 independent review (ACCEPT)

- **Verdict**: `ACCEPT` for exact 32-file packet `fcde49be28b9b545ffa4aa44ff29d9cf30fc9efac58133c9206a0981732d907a` ([packet.json](../../../probes/TASK-069-thin-hooks-and-idle-mcp/packet/packet.json), [SUBMISSION.md](../../../probes/TASK-069-thin-hooks-and-idle-mcp/SUBMISSION.md), [EVIDENCE-MAP.md](../../../probes/TASK-069-thin-hooks-and-idle-mcp/EVIDENCE-MAP.md), [CALLBACK-LIMIT.md](../../../probes/TASK-069-thin-hooks-and-idle-mcp/CALLBACK-LIMIT.md), [reviewer-2/verification.json](../../../probes/TASK-069-thin-hooks-and-idle-mcp/reviewer-2/verification.json)).
- **Integrity**: Recomputed `packet_sha256` exact match (`fcde49be28b9b545ffa4aa44ff29d9cf30fc9efac58133c9206a0981732d907a`); 32/32 live files match frozen `packet/sources/` and `source-hashes.json`, 113/113 runtime files match `runtime-source-hashes.json`, 48/48 developer evidence artifacts match `evidence-hashes.json`, 6/6 approved requirement files match `requirement-hashes.json`, and root `LICENSE` SHA-256 (`fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341`) is unchanged.
- **Criteria & Code Audit (`CHANGE-017` `FEATURE-003#R6`, `FEATURE-006#R3`, `FEATURE-008#R1`, `FEATURE-008#R2`, `FEATURE-012#R2`)**:
  - **Inert MCP vs Explicit Opt-In**: `channel_wire.Wire` defaults to `channel_enabled=False` (empty `capabilities`, empty `tools/list`, `resources/list`, `resources/templates/list`, `prompts/list`, `ping`, and refuses `channel()`). `channel_server.main()` checks `channel_binding.parent_opted_in()` solely for mode selection and starts no ingress thread or capture/publish/register/sync/stop when unselected. `channel_binding.opted_in()` accepts bounded leading `--model VALUE`, `--model=VALUE`, and UUID `--session-id`/`--resume`/`-r` prefixes before `--dangerously-load-development-channels`, while refusing empty/flag/unknown/delimiter/prompt ambiguity.
  - **Thin Direct Lifecycle & Conservative Locator Veto**: Direct `SessionStart` (`hooks.py` -> `channel_binding.starting()`) observes actual native PID/birth/UID/cwd/profile/PID-shaped metadata once without model prompts, bulk history, or MCP handshake; same-SID reload retains owner label/endpoint; owned foreground `REGISTRATION` handoff stays with the foreground supervisor receipt. Direct `SessionEnd` (`channel_binding.ending()`) remains stop-only without bulk sync; existing `local_state.bindings()` act ONLY as a conservative negative veto against ambiguous same-process different-label pairing (ABA/reload leaves disposable successor workers running; missing/empty/malformed locators never grant authority; no new receipt/nonce/enrollment schema).
  - **Scoped Field Warning Deduplication**: `diagnostics.py` provides an in-memory `ContextVar` (`warning_scope`, `warn_native`, `native_fields`) keyed by `(harness, operation, field)` under a lock, copied to existing helper threads (`claude-channel-ingress`), reset on scope exit/exception, never persisting values/registries or creating logs on read-only paths, and never consuming keys before an active diagnostic `_Stream`. All five owning codecs (`claude`, `codex`, `opencode`, `pi`, `antigravity`) and CLI/helper entry points wire cleanly into it while keeping `TASK-065` setup stdout and essential errors intact.
- **Independent Verification**:
  - `ruff check src tests scripts`, `ruff format --check` (29 changed Python files), and `python scripts/report_ci.py --requirements`: **PASS**.
  - Independent Claude MCP / hooks / ABA / field-warning / invocation / interactive-diagnostics / run-setup replay: **304 passed, 0 failed, 0 errors, 0 skipped** (22.34s; `channel.py` 97%, `channel_wire.py` 95%, `channel_binding.py` 92%, `channel_server.py` 91%, `hooks.py` 90%).
  - Independent five-codec history / `managed.py` / `diagnostics.py` replay: **357 passed, 0 failed, 0 errors, 0 skipped** (1.72s; `diagnostics.py` 89%, `claude/history.py` 90%, `codex/history.py` 90%, `pi/history.py` 91%, `opencode/history.py` 86%, `antigravity/history.py` 72%).
  - Cross-checked developer full portable stage11 receipts on disk: 6,048 passed, 20 native-only deselections, 90.7539% combined / 92.8818% line / 85.2394% branch coverage (>=85%); initial RED counterexamples and pre-refusal ABA 2F preserved.
- **Bounded Claims & Carried Gates**: Existing locators are strictly a negative filter and NOT universal pre-entry replay proof. Actual live native Claude publication, single-root SessionEnd ordering, real UI/delivery, and owned in-process clear/fork SID-switch behavior remain explicitly unqualified here and carried to `TASK-068`/`TASK-070`. Zero native client calls, profile/trust mutations, or new dependencies/CLI/env/schema additions. Transitioning atomically to `tasks/done/developer/TASK-069-thin-hooks-and-idle-mcp.md` for manager closure.

## Decisions

Estimate and dependency definitions match the approved full-release plan. Only canonical close/ tasks satisfy dependencies; do not bypass blocked work. Use uv and existing approved test tooling. Native clients run only in isolated Linux Docker or hosted macOS with local mocks, never the owner's installed clients/profiles or paid inference. Preserve Git history, original failed evidence, licenses and unrelated owner files. No unapproved dependencies, transports, CLI options, new workflows or scope expansion. Report material gaps before changing the contract.


2026-12-18 manager assigns069 after both062/067 closed. Begin read-only native protocol/implementation design and scoped probe/test drafts while065 is under exact review; no edits to current runtime, submitted15files or default test collection until that boundary clears. Native clients/profiles remain prohibited here. After065 review is accepted/closed, proceed069 implementation under approved requirements without another generic approval hop. No fake065 dependency added.


### Developer/1 read-only preparation

Verified062/067 canonical close and sole069 assignment. Read approved017 FEATURE003R6,006R3,008R1/R2,012R2 and current Wire/server/opt-in/hooks/native-field warning boundaries. probes/TASK-069-thin-hooks-and-idle-mcp/DESIGN.md and TEST-DRAFT.md document inert/selected protocol split, bounded known leading options, separate actual hook startup registration and command/helper field-warning lifetime. No implementation or PASS claim. review-boundary.json anchors065 exact ee002cfe submitted15/full113 runtime/current default tests; no source/test/doc/profile/dependency/Native changes. Hold until065 exact review clears; original3points, no fabricated hours.


2026-12-18 manager closed065 after independent acceptance; exact source hold cleared. Resume069 implementation from persisted design/test draft without another generic approval hop. Current069 remains sole personal assignment. Preserve actual lightweight hook registration separately from inert MCP no-authority behavior, original worker cleanup and067 lazy history. Future069 edits receive their own evidence/review; earlier065 acceptance does not qualify them.


### Developer/1 implementation resumed

Verified persisted065 reviewer/2 ACCEPT for exact ee002cfe and done path; prior manager accepted/closed boundary instruction clears the hold without a generic ACK.062/067 dependencies remain canonically closed. Captured source/tests/docs byte baseline before069 edits under probes/TASK-069-thin-hooks-and-idle-mcp; original3points. Resume sole069 from DESIGN/TEST-DRAFT, preserving all accepted065/067 frozen packets. No new Native/provider/profile/dependency/fleet operation.


### Callback ordering boundary — 2026-12-18

Developer identified that raw SID-only End bytes have no generation information to distinguish a synthetic pre-entry same-PID A→B→A replay. Do not add enrollment/nonce/receipt machinery to infer missing facts. Approved003R5 still requires captured-original callbacks to guard against successors; a raw unpaired SID alone cannot authorize today's owner. Retain post-capture stale guards and managed original-owner finalization/manual stop/GC. If actual native event ordering supplies an unambiguous pairing, qualify that ordering in the later native gate; do not certify it from synthetic unit replay. If pairing is unknown, callback cleanup must remain no-op/diagnostic rather than resolving the latest descriptor as invented authority. Record the precise mode/order limitation and tests, not an unsupported general cleanup guarantee or a new hostile-replay requirement. This is an interpretation of approved local correctness bounds, not scope expansion or a new owner gate.


### Owned in-process SID switch boundary — 2026-12-19

Keep the existing owned-startup REGISTRATION handoff/supervisor receipt path in069; do not introduce a new owned clear/fork/re-enrollment protocol while completing inert MCP and thin callbacks. Ordinary direct startup registration remains separate from inert MCP authority. The common verified same-process SID/root transition behavior from066 remains intact, but a skipped owned SessionStart must not be advertised as implementing an actual owned in-process SID switch. Record the concrete mode boundary in submission/docs and preserve original finalizer/worker behavior. Actual native event/registration integration is explicitly carried to068/070; no blanket full-mode qualification or permanent support reduction is inferred here.


2026-12-19 manager routed exactfcde49be to original reviewer/2. Review inert MCP protocol/no authority vs explicit opt-in, thin actual registration/cleanup, per-scope warnings and callback-limit evidence. Existing locators are only a conservative veto; do not infer authority from absence or qualify raw pre-entry replay/actual native ordering. Owned in-process SID-mode gap is carried explicitly to068/070. Source32/full113runtime/defaulttests remain unchanged while reviewed;068 read-only feasibility preparation only.


### Manager closure — 2026-12-19

Close TASK-069 after independent reviewer/2 ACCEPTfcde49be. Inert MCP/explicit opt-in, ordinary thin startup, locator veto/no invented authority, scoped warnings and portable lifecycle regressions accepted. Original3points retained. Actual native ordering, raw pre-entry replay guarantees and owned clear/fork integration are not qualified;068/070 retain their explicit scope and owner mode-decision boundary. Release61total now43closed/18remaining;068 dependency069 and source hold are cleared.
