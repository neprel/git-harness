---
id: TASK-024
title: Implement manual cleanup of orphan watchers and timers
role: developer
review_role: reviewer
developer: developer/1
worker: developer/1
reviewer: reviewer/1
priority: 1
specs: ["git-harness/FEATURE-002", "git-harness/FEATURE-004", "git-harness/FEATURE-001", "CHANGE-005"]
depends_on: ["TASK-003", "TASK-005", "TASK-023"]
---

# Implement manual cleanup of orphan watchers and timers

Owner requested system-wide one-shot cleanup through stop. Follow the concise
[CHANGE-005 contract](../../../specs/archive/CHANGE-005-stop-garbage-collection/CHANGE.md).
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
[Source verdict](../../../specs/archive/CHANGE-005-stop-garbage-collection/CHANGE.md#independent-source-review-reviewer1-2026-11-28).
No product tests/native probes needed for this source-only review. TASK-024
remains assigned/incomplete; implementation and required local regressions
will receive separate independent review. No owner approval request.


### Verified execution, developer/1

Implemented at b8df1438ab76b032b910ab09755ce4c71b1a2761. Dependencies003/005/023
verified in done/. Source-contractfbf43b0 read. Compatible stop --gc interface
uses explicit-target tracking and actual current-user worker discovery, existing
proof/record/PID/birth/argv/lease checks, orphan selection without registration
or native socket, shared graceful deadline and current/unknown preservation.
Ordinary targeted/hook stop unchanged. No daemon/registry/auth/dependency change.

193 focused/1432 full macOS3.12.13+LinuxARM3.12.12 pass, no skips/one native
deselection. Standalone actual CLI removed-registration worker smoke passes;
current/native/unrelated processes preserved in routine regressions. Actual
branch85.5705/85.7569%; lint/format/workflows/build/29dist and3wheel/4sdist exact
source comparisons pass. [Results, commands, qualifications](../../../probes/TASK-024/findings.md),
[exact verification](../../../probes/TASK-024/verification.json). All own
checks/container ended; native clients0, root LICENSE owner modification untouched
and unstaged. Return to original reviewer/1 for independent acceptance; no own
acceptance or current-spec/archive change. TASK-013 remains paused at099412f.

Evidence checkpoint8615f969622c5cd3e136f726dc84063681e04088.
Review location: tasks/review/reviewer/1/TASK-024.md.

### Independent review, reviewer/1, round 1

Correction required at `b8df143`/evidence `8615f96`: R1 P2 normal uv launcher
is misclassified as an actual worker. Separate real CLI cleanup stops the real
worker/removes its record but returns exit5 for the launcher's nonexistent
worker record. [Concrete reproduction and review](../../../probes/TASK-024/review/review.md).
Independent1432 macOS/LinuxARM tests and Ruff/format pass; existing smoke misses
launcher parents. Build/distribution deferred. Return to original developer/1
and original reviewer/1; no requirement/owner approval change, product edits
or native runs. LICENSE and prior evidence preserved.


### Round1 R1 correction, developer/1

All findingsb5a532e read; R1 confirmed and corrected at
f8d9be81d79f9757802989b8dcd2e0565a2bcd61. Actual worker executable/interpreter
operand recognition excludes uv/uvx launcher parents, retains Python options/
managed invocation and real missing-record unknown. Original unchanged repro
now exit0/cleaned1/skipped0/failed0. Real uv launcher/child actualCLI regression
and3 launcher argument cases pass. No broader framework or cleanup policy change.

197 focused/1436 full macOS3.12.13+LinuxARM3.12.12 pass, no skips/one native
deselection; actual branch85.6241/85.8098%. Lint/format/workflows/build/29dist
and3wheel/4sdist byte identity pass. [Correction and commands](../../../probes/TASK-024/correction-r1/README.md),
[verification](../../../probes/TASK-024/correction-r1/verification.json).
All own checks/container ended; native0/deps0/caps unchanged, LICENSE untouched
and unstaged. Prior task/review evidence preserved. Return to original reviewer/1
thread01a220e2-cf30-7a21-bd3d-cc2b16bdf087; no self-acceptance.

R1 evidence checkpointf8863d9ea98778403e4e0f342faa2aeb07fedc46.
Review location: tasks/review/reviewer/1/TASK-024.md.

### Independent acceptance, reviewer/1, round 2

Accepted exact `f8d9be81d79f9757802989b8dcd2e0565a2bcd61` / evidence `f8863d9`.
R1 fixed: original real uv+worker+CLI reproduction exits0 with cleaned1/skipped0;
actual program recognition preserves interpreter/managed invocation and actual
unrecorded-worker unknown behavior. Independent1436 macOS3.13/LinuxARM3.12
tests, lint/format/workflows/build/29 distribution checks and3wheel/4sdist
source-byte/hash comparisons pass. [Criteria and exact evidence](../../../probes/TASK-024/review-round2/review.md).
No product edits/native runs/new deps; history/IDs/current/unrelated processes
preserved. Prior findings remain; owner LICENSE and peer changes untouched.
Move done/developer and notify manager; specification sync/archive is separate.
