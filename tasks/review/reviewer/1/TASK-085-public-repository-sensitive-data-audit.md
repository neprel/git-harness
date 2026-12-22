---
id: TASK-085
title: Audit public repository for sensitive test and history data
priority: 1
estimate_status: agreed
points: 5
worker: developer/1
reviewer: reviewer/1
specs: []
depends_on: ["TASK-084"]
---
# Objective
Before release, check that public repository content and testing/history evidence do not expose the owner's sensitive data, and resolve confirmed findings without spreading them.

## Scope
Owner explicitly requests pre-release privacy review on2026-12-22. Inspect the intended publishable source/probes, actual public remote branches/tags and reachable Git history, published release distributions/assets and relevant publicly accessible CI logs/artifacts and repository/PR evidence from history testing. Distinguish public remote content from private local/untracked files and from synthetic fixtures. Look for real credentials/tokens/cookies, personal conversations/prompts/tool output/native history, private profile/configuration/environment material and sensitive personal/project information accidentally copied by tests. Public author identity and obvious synthetic examples are not automatically leaks; classify evidence, not filename matches alone.

Use existing approved local tools/Git/provider interfaces, no new scanner dependency, external upload, third-party data service or native owner-profile access. Do not print candidate secret values, message them to agents, persist raw sensitive snippets in probes/tasks/notes, or test credentials against services. Report only safe classification and minimal locators. Work with necessary public copies; do not import private owner profiles to compare them. Keep any indispensable candidate inspection local and bounded, never stage it.

A current-file deletion alone cannot establish removal from public history/tags/artifacts. No force-push/history rewrite, mass artifact/release deletion, credential rotation/revocation or unrelated cleanup is authorized by this checking task. Escalate any confirmed exposed value with safe source locations/affected surfaces and a concrete remediation plan to manager/owner; preserve minimal non-sensitive evidence. Separate routine synthetic data from actual exposures. Use targeted prevention only if justified, not a new security framework.

## Acceptance criteria
- [ ] Record actual audited source/public-ref identities, surface categories and material access/retention limits using concise existing task evidence; no duplicate archive/secret inventory or unsupported universal absence claim.
- [ ] Review current publishable content plus reachable public history and relevant public distributions/CI evidence for real history-testing/credential/private-data leakage. Distinguish false positives and known synthetic fixtures without quoting sensitive values.
- [ ] Confirmed findings are safely disclosed and release remains blocked until required remediation is authorized/completed and affected surfaces independently rechecked. Old historical exposure is not marked resolved merely because current source is clean; any unavailable material surface is explicitly dispositioned rather than silently assumed clean.
- [ ] Independent reviewer checks proportional scan/inspection coverage, findings classification and final release source/artifacts; safely documented residual limits are clear. No product/Native test replay or destructive public cleanup is implied.081 cannot publish until085 closes.

## Progress
Audit complete for independent review: public main8d785409 (works identical0d6db1fe), accepted cleaned probes e5726229/12f9c147; public refs reconfirmed unchanged2026-12-22T17:15:56Z. Twelve public tips/2,601 commits, fourteen PyPI distributions, JSONL/SQLite+WAL/JSON/archives, four PRs and eight selected material CI runs inspected. No confirmed exposure; fixed fixtures, local proof identifiers, upstream documentation and human permission prose classified without publishing candidate values. [FINDINGS](../../../../probes/TASK-085-public-repository-sensitive-data-audit/FINDINGS.md) records exact scope, methods, safe locators and residual limits. No product edits/Native replay/destructive cleanup.080 remains frozen ENV hold;081 must recheck subsequent source/docs/final-artifact privacy deltas before publishing.
Mind: reused NORM001, native-result-retention and public-native-report-permissions; captured `agents/developer/.notes/public-data-audit-boundaries.md` (shared role store, no candidate values).

## Review request
Initial submission to review/.unassigned, intended reviewer2. Check scope/provenance and false-positive classification proportionally against public8d/ref closure, PyPI1.0.0–1.0.6 and original CI links/IDs in FINDINGS. No confirmed finding requires remediation; this is not a universal absence claim. Explicit limits: selected rather than all CI history, opaque encodings/forensic slack, nonexistent failed-upload artifact, private owner material excluded, and subsequent081 release deltas still mandatory. No new scanner, archive inventory, raw values or product-test replay. Corrections directly original reviewer; manager owns any release/remediation disposition.

## Review
Pending.

## Estimation
Developer/1 proposes **5 points**; manager initial **5** preserved. Named reviewer reviewer/2. Current publishable source alone is insufficient: relate actual public refs/reachable history, distributions and relevant accessible CI/history-test evidence, distinguish synthetic fixtures/private local data, and record bounded access limits without copying candidates or testing credentials. No exact completed privacy-audit analogue exists; partial comparables TASK-074 (5, bounded source/discovery uncertainty) and TASK-071 (5, coherent source/artifact/release evidence reconciliation) support5. Confirmed exposure remediation/history rewriting is NOT included: safe escalation and authorized recheck are explicit, so materially broader remediation reopens scope rather than being guessed into this estimate.
Mind(developer estimation): reused NORM001, no-secret evidence and native retention boundaries; capture none (planning only, no candidate sensitive values inspected).
Reviewer/2 agrees **5 points** (manager initial 5 preserved). Auditing four distinct public surfaces (current publishable source/probes, public remote branches/tags and reachable Git history, published distributions/assets, and relevant public CI/PR history-test evidence), classifying real exposures versus synthetic fixtures/local files with safe locators only, and documenting material access/retention limits fits `TASK-074` (5) and `TASK-071` (5) — broader than a 3-point single-surface task while explicitly excluding confirmed-exposure remediation/history rewriting (which escalates and reopens scope if triggered). Mind(reviewer/2): reused `NORM-001` and `rules/tasks/QUALITY.md`; capture none.

## Decisions
Owner requests this check before release.081 depends085;084 cleanup does not establish privacy compliance or sanitize public history. Routine read-only inspection authorized after estimation/activation, no new PR/push/destructive history changes. Any suspected compromised credential requires confidential owner notice and concrete rotation/removal disposition, not publication of the value or live validation. Preserve unrelated owner/index changes.

Manager activation (2026-12-22): remove nontechnical080 scheduling dependency while source is frozen;084 closed after independent acceptance. Technical audit scope/agreed5 unchanged. No destructive remediation/historyrewrite/credentialvalidation authorized. Confirmed exposure blocks release until concrete owner/manager disposition and independent recheck.081 must reconcile any source/docs/distribution/public-artifact changes after this audit against its recorded baseline before publishing; unavailable surfaces remain explicit limits, not silently clean. No Native/watch/CIretry needed for this task.

Manager reviewer-availability reassignment: owner confirmed reviewer/2 temporarily unavailable; observed pane42 is shell after quota refusal, no substantive085verdict recorded. Reviewer/1 verified idle in existing native channel; reassign same review stage to reviewer/1, preserving all prior estimate/review history and agreed5. No new session, re-estimate or gate waiver. Corrections now return directly to reviewer/1 while assigned.
