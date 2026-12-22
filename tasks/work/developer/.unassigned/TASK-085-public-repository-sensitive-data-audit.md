---
id: TASK-085
title: Audit public repository for sensitive test and history data
priority: 1
estimate_status: pending
points: 5
worker: developer/1
reviewer: reviewer/2
specs: []
depends_on: ["TASK-080", "TASK-084"]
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
Queued after080 and084; manager proposal5points pending developer/R2 task-estimate before task execution.080 continues unaffected. Audit final cleaned source; public historical surfaces remain in scope despite084 deletions.
Mind(manager): reused existing minimal-evidence/no-secrets and preserved-history boundaries, plus owner privacy direction; no candidate sensitive content read or copied at planning.

## Review request
Initial submission review/.unassigned, intended reviewer2. Safe locators/surface and revision coverage, classified findings/remediation disposition, access limits; never raw secrets/transcript copies. Corrections directly original reviewer. Manager owns release blocking/remediation decisions.

## Review
Pending.

## Estimation
Pending one bounded developer/reviewer exchange; initial manager5 for source/history plus public artifact evidence breadth. Judge reachable surface coverage/access uncertainty, not file/byte counts or a promised zero-risk guarantee; escalate materially broader remediation separately.

## Decisions
Owner requests this check before release.081 depends085;084 cleanup does not establish privacy compliance or sanitize public history. Routine read-only inspection authorized after estimation/activation, no new PR/push/destructive history changes. Any suspected compromised credential requires confidential owner notice and concrete rotation/removal disposition, not publication of the value or live validation. Preserve unrelated owner/index changes.
