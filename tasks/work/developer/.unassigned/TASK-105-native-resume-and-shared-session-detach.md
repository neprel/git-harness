---
id: TASK-105
title: Use native resume and preserve shared sessions when views exit
priority: 1
points: 5
estimate_status: pending
worker: developer/1
reviewer: reviewer/1
change: CHANGE-023
specs: ["git-harness", "git-harness/FEATURE-002", "git-harness/FEATURE-003", "git-harness/FEATURE-007", "git-harness/FEATURE-008", "git-harness/FEATURE-009", "git-harness/FEATURE-010", "git-harness/FEATURE-012"]
depends_on: ["TASK-104"]
---
# Objective
Use native resume and preserve shared sessions when views exit.

## Scope
Implement Native mode-aware resume/attach after advisory Continue and adapter-specific frontend/backend cleanup. Do not force newSID/fork, bypass native writer rejection or invent synchronized independent contexts. Reconcile Codex per-launch ownedbackend versus joined/shared backend, OpenCode prior SID-wide managed-quit cancellation and AG standalone/shared mode. Sharedfrontend close must not cancel a conversation or stop backend/otherviews. Preserve explicit Native stop scope and stop only exclusivelycreated unused resources. No new lifetime registry, backend census or ownercredentials.

Approved full023 artifact revision e3c70b8e/PASSfc566720; owner approval b000de1e. Use proposed change contracts during execution, recordedbase for unaffected clauses; current specs apply only after readinessclosure. Preserve logical identity, existinghistory/userconfig/index and acceptedhistoricalevidence. No productwork until managerverifies ONE scopedimplementationestimatebatch and activateseligibleassignment.

## Acceptance criteria
- [ ] Continue uses supported selected-client native resume/attach, preserving explicitsession choice and realNative refusals; no automaticfork/newSID/falseattachment.
- [ ] Codex shared/remote frontend detach leaves joinedbackend/otherconnections alive; trulyexclusive backend resources are cleaned through supported native lifecycle.
- [ ] OpenCode sharedview exit does not issue sessionwide cancel/interrupt; prior1.0.9 rule is explicitly replaced forsharedattachment while explicitNative stop scope remains truthful.
- [ ] AG/Pi/Claude modes and unqualified shared/concurrent behavior are stated accurately; independent writers are not silently merged or owner profiles used to bypass test prerequisites.
- [ ] Owning lifecyclescenarios/source/docs and meaningful sharedconnection/exit/refusal controls pass; fullrequired nativebothOS routes belong108, with any essential componentNative verification confined toexistingapproved mocks.

## Progress
Queued for the single approved023 estimate batch; not an implementation activation. Dependencies must be completed successful closures. Manager owns assignments/delivery; original reviewer directcorrection loops apply. Mind: recall NORM001, TASK102 source/Native/mode limits and relevantrole notes beforework; capture meaningful newfinding only.

## Estimation
Initial manager proposal 5, pending. TASK0938 introduced cancellation/status/finalization coupling; this5 scoped adapter-lifecycle replacement depends on104 removing shared old state. Existing native APIs/modes are reused, no new daemon or arbitrary concurrent merge. Developer proposes scoped Fibonacci points with comparable completedwork; reviewer one response/counter, resolutionorboundedmanagerescalation. No elapsedtime/LOC inflation, newobligations or re-estimateofacceptedwork.

## Review request
Pending component/integration submission through normal firstreviewinbox; component acceptance doesnot imply finalNative/release qualification.

## Review
Pending.

## Decisions
Ownerapprovedexact023packet; task-estimate/activation remains separate. No duplicateproof/receipt/substituteframework or silentrequirement/gate waiver.
