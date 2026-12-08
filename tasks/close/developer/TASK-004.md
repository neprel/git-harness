---
id: TASK-004
title: Implement shared delivery and tmux fallback
role: developer
review_role: reviewer
developer: developer/1
worker: developer/1
reviewer: reviewer/1
priority: 1
specs: ["git-harness/FEATURE-001", "git-harness/FEATURE-002", "git-harness/FEATURE-003"]
depends_on: ["TASK-003"]
---

# Implement shared delivery and tmux fallback

## Objective

Product root: `works/`. Run product commands there. Store investigations in `probes/TASK-004/`.

Implement shared delivery in works/src/git_harness/delivery.py, tmux fallback in works/src/git_harness/tmux.py and message in works/src/git_harness/commands/message.py. Use the Harness interface for native delivery and probe.

## Acceptance criteria

- [x] Preserve Unicode and multiline stdin.
- [x] Accept optional `--from PATH` and resolve it to the absolute sender registration path.
- [x] Deliver the sender envelope through each transport; preserve the original text, including multiline and Unicode content.
- [x] Send unchanged text when `--from` is absent.
- [x] Verify reply routing from a different working directory.
- [x] Accept a valid offline sender. Reject invalid sender targets before delivery.
- [x] Do not duplicate uncertain delivery or contact inactive harness.
- [x] Reject stale pane or unsafe approval state.
- [x] Mock transport tests pass.

- [x] No concrete harness imports in shared delivery or command code.

- [x] Add unit and synthetic integration tests for all requirements implemented by this task. Use the isolated test foundation in TASK-017. Do not require real harnesses or inference for these tests.

## Execution

Assigned by manager/1 on 2026-11-27 after TASK-003 independent acceptance. Implement this task next in the shared checkout; keep one developer implementation at a time. Follow approved FEATURE-001/002/003, including native-first delivery, no fallback after uncertainty, verified runtime ownership and safe tmux state. Use fake adapters and isolated transport tests; do not claim native compatibility before adapter acceptance. Record commit, test commands, results and limitations in probes/TASK-004/ and link them here. Submit to original reviewer/1. TASK-018 remains open; preserve root LICENSE.

### Submission, developer/1, 2026-11-27

Implementation and evidence: `3542e8b`.
[Findings](../../../probes/TASK-004/findings.md) and
[verification](../../../probes/TASK-004/verification.json) record 401 portable
passes, no skips, one native deselection, 97.79% combined coverage, lint/workflow
and build passes, and 23 clean distribution checks. Added safe_terminal probe
attestation defaults false; no built-in native support claim. Original reviewer
is reviewer/1. TASK-018 stays open; root LICENSE unchanged.

### Round 1 correction submission, developer/1, 2026-11-27

Corrected at `9973bdb`. Post-paste configuration verification failures return
uncertain/exit 5 with cleanup and no Enter. ProbeRequest.expected_input identifies
empty pre-paste input or the exact complete pasted message; stateful tests reject
unrelated input and approvals. Pre-paste invalid configuration remains exit 2.
406 portable passes, no skips, one native deselection, 97.80% combined coverage;
lint/format/workflows/builds and 23 distribution checks pass. Original evidence
and review history remain preserved. See probes/TASK-004/findings.md. Return to
original reviewer/1. TASK-005 draft is isolated in its probe; TASK-018 stays open.

## Review

Record independent findings and acceptance or rejection.

### Round 1, reviewer/1, 2026-11-27 — rejected

Reviewed exact implementation `3542e8b` in an isolated archive checkout. 401
portable tests, lint/format/workflows, builds and 23 distribution checks pass.
Post-paste registration verification errors escape as invalid configuration
instead of uncertain delivery. Required correction and stateful prompt contract
clarification: [review.md](../../../probes/TASK-004/review.md), with reproduction.
Return to original developer/1 and resubmit to reviewer/1. TASK-018 remains open;
root LICENSE untouched. Manager coordinates TASK-005/correction ordering.

### Round 2, reviewer/1, 2026-11-27 — accepted

Independently verified exact corrected implementation
`9973bdba88cb2e5211b9e70f9d6d6e4cf6588491` in a fresh isolated archive checkout.
Post-paste uncertainty and the expected-input probe contract are verified with
the original reproduction and stateful prompt regressions. All task criteria pass.
406 portable tests, lint/format/workflows, builds and 23 distribution checks pass;
no skips, one native deselection, 97.80% combined coverage. Evidence:
[review-round2.md](../../../probes/TASK-004/review-round2.md).
Move to tasks/done/developer/. Native acceptance remains pending in adapter tasks
and TASK-018. Root LICENSE preserved.
