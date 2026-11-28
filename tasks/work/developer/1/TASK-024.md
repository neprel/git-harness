---
id: TASK-024
title: Implement manual cleanup of orphan watchers and timers
role: developer
review_role: reviewer
developer: developer/1
reviewer: reviewer/1
priority: 1
specs: ["git-harness/FEATURE-002", "git-harness/FEATURE-004", "git-harness/FEATURE-001", "CHANGE-005"]
depends_on: ["TASK-003", "TASK-005", "TASK-023"]
---

# Implement manual cleanup of orphan watchers and timers

Owner requested system-wide one-shot cleanup through stop. Follow the concise
[CHANGE-005 contract](../../../../specs/changes/CHANGE-005-stop-garbage-collection/CHANGE.md).
Manager's compatible CLI assumption is stop --gc; owner may still steer syntax.
Keep discovery/cleanup independent of that small parser choice.

## Acceptance criteria

- Find actual current-user Git Harness watcher/timer workers across targets,
  reusing psutil and existing worker records/proof; no central registry/daemon.
- Clean old owners/restarted sessions/removed registrations without requiring a
  current agent.json or available native socket. Preserve current-session work.
- A removed agent.json with valid worker record/proof is an orphan-cleanup case.
  Entirely missing/unreadable worker evidence is unknown and skipped; command
  name alone cannot distinguish an old worker from a current one.
- Recheck PID+birth+our worker command before signaling; graceful bounded wait,
  confirmed-exit/stale record cleanup, unknown/failure report without guessing.
- Keep explicit target scope and ordinary targeted stop compatible; --gc without
  explicit target scans recognized workers. Reject ambiguous gc+hook/selectors.
- Preserve history, IDs, native agents and unrelated processes. No new auth
  protocol/framework/dependency, recorded-command execution or broad disk scan.
- Focused regressions cover two targets, old/new owner, restarted owner PID,
  removed registration, stale/reused PID, uncertain inspection, partial failure,
  selector conflicts and current-worker preservation. Include a small isolated
  actual-worker smoke test; no native client/inference is needed.
- Locked macOS/Linux checks, relevant lint/build/distribution checks and concise
  exact evidence in probes/TASK-024/. No exploratory security test campaign.

## Execution and review

TASK-023 accepted0f93f87. Preserve unverified TASK-013 drafts at its checkpoint;
TASK-024 is sole active implementation. Read reviewer source-contract feedback
before finalizing the parser/behavior. Continue shared discovery/tests meanwhile.
Use works/ for product commands/files, preserve owner LICENSE and peer index.
Return exact implementation/evidence to verified reviewer/1 thread
01a220e2-cf30-7a21-bd3d-cc2b16bdf087. Do not self-accept, change current specs or
archive; manager synchronizes after independent acceptance.

### Independent source-contract review, reviewer/1

Reviewed `db6e085` CHANGE-005/task against current stop/worker/parser interfaces;
contract is coherent/feasible, no blocking finding. Preserve targeted stop and
callback semantics. Explicit versus omitted target and removed-registration
target recovery need implementation handling; they are existing criteria.
[Source verdict](../../../../specs/changes/CHANGE-005-stop-garbage-collection/CHANGE.md#independent-source-review-reviewer1-2026-11-28).
No product tests/native probes needed for this source-only review. TASK-024
remains assigned/incomplete; implementation and required local regressions
will receive separate independent review. No owner approval request.
