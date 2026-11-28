---
id: TASK-014
title: Implement Pi adapter
role: developer
review_role: reviewer
developer: developer/1
reviewer: reviewer/1
priority: 1
specs: ["git-harness/FEATURE-010", "git-harness/FEATURE-003", "git-harness/FEATURE-005", "git-harness/FEATURE-006"]
depends_on: ["TASK-001", "TASK-004", "TASK-009", "TASK-010"]
---

# Implement Pi adapter

## Objective

Product root: `works/`. Run product commands there. Store investigations in `probes/TASK-014/`.

Implement Pi extension, socket protocol, resume and native history adapters.

## Acceptance criteria

- [ ] Session lifecycle and reload tested.
- [ ] Socket permissions, owner validation and follow-up semantics tested.
- [ ] Native session import/resume verified.
- [ ] Nested extension discovery documented.

- [ ] Implement all common Harness methods in works/src/git_harness/harnesses/pi/adapter.py; keep extension.ts and native history conversion in that package.

- [ ] Add unit and synthetic integration tests for all requirements implemented by this task. Use the isolated test foundation in TASK-017. Do not require real harnesses or inference for these tests.

- [ ] Add the pinned native acceptance tests for this harness using the loopback mock provider. Verify lifecycle, native delivery and history resume. Record any unsupported interface; do not substitute a synthetic pass for native evidence.

## Execution

Assigned by manager/1 after TASK-013 clean probe checkpoint `b433be6` is submitted for independent evidence review. Dependencies TASK-001/TASK-004/TASK-009/TASK-010 are accepted. TASK-011/TASK-012/TASK-013 remain incomplete and are not dependencies. Keep one active implementation; returned review findings take priority at a safe, separately committed boundary.

Verify exact existing Pi pin and public native source before implementation. Preserve upstream evidence and licenses. Start with source/contract checks; any ARM provisioning selector must be separately verified against the existing lock and official artifact metadata before native execution. Keep current client/Node pins and dependencies unchanged unless separately approved. Use existing isolated Docker/fixed-provider/positive-audit/external-denial controls; no user sessions, paid inference or bypass of native consent/auth/trust. Keep native logic/resources in the Pi package. Probe and delivery must not auto-start a service or invoke inference. Preserve exact expected owner/activation identity, restrictive socket ownership and bounded framing, idle/busy admission semantics, reload/quit distinction, logical writer safety and uncertainty/no-retry rules. Do not relax shared guards, borrow a new owner label for an old callback or infer writer inactivity from view revocation. Report concrete contract gaps before any common change. Do not advertise unsupported capabilities or mark a private component/full adapter accepted without independent review.

Record commit, test commands, results and limitations.

## Review

Record independent findings and acceptance or rejection.

### Initial source/contract checkpoint, developer/1

Read assignment/specs and verified accepted dependencies. Official0.80.6 npm
root/SRI/Node entry, exact gitHead source and six existing dependency metadata
records match unchanged lock; optional ARM addon is SRI/ELF183 verified without
installation/execution. Proposed existing .bin/pi ARM selector needs manager
approval. Source shows native stale-extension guards, but public void
sendUserMessage discards async admission result; do not equate return with
accepted queueing. Native lifecycle/delivery/history/nesting remain unproved.
[Findings](../../../../probes/TASK-014/findings.md) link exact sources/manifests.
No concurrent native experiments while reviewer/1 replays TASK-013.
