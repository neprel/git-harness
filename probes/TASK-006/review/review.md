# TASK-006 independent acceptance

Reviewer/1. Exact submission2b23aa4, product10b9bb6.
Result: ACCEPT the filesystem watcher task; move to tasks/done/developer/.
Original developer/reviewer, task ID, dependencies and historical draft/policy/
failed own-log-rename records remain preserved. No product edits by reviewer.

Read current FEATURE-004 R1/R3/R4 and FEATURE-001 defaults, task and approved own-log
clarification. Inspected complete watcher implementation, shared WorkerSession/
logging/worker handshake use, relevant actual-FS tests and source/API evidence.
Only watcher.py changes runtime code; accepted processes/delivery/activation and
native adapters remain unchanged. Dependency tasks004/005 are done.

## Independent verification

Exact archive snapshot /tmp/git-harness-review-TASK-006-2b23aa4, commands from works/
with uv --locked CPython3.13.0:92 focused checks PASS, full1757PASS/5 deliberate
native deselections/8 SQLite warnings,90.60% combined and85.4012% actual branch
coverage. Ruff check and154-file format check PASS. Wheel/sdist build and29 clean
installed-distribution checks PASS. Independently built wheelbc126fb0 is identical
to submitted bytes and all62 runtime Python/TS files match exact source/provenance.
Workflow files are unchanged from accepted TASK-013; executor reports workflow
lint passing. No new hosted or release verification is claimed.

Independent exact2b23aa4 Docker Linux ARM run also PASS1757/5 deliberate native
deselections,85.5247% actual branch coverage and Ruff. Same recorded image91efc293,
no mounts/networknone, zero native harness clients and successful container rm.
Actual watcher subprocess tests execute FSEvents on macOS and inotify on Linux;
the recording adapter is isolated and makes no inference calls. Driver logs,
source/image/architecture/commands, JUnit and coverage retained under linux/.

The driver itself ran via uv --no-sync and printed a host interpreter-selection
warning; it uses only stdlib and archives the exact requested commit. Container
runtime and exact archive identity are independently recorded; no changed peer
source was used for the product checks.

## Criteria verified

- Hidden/component glob matching, literal subtrees, normalized relative/absolute
  paths, either known move endpoint, ignored endpoints and unknown-continuity
  create/delete behavior are covered. Existing files are not replayed at startup.
- Monotonic10s debounce/60s max-wait, explicit overrides, ordered distinct changes,
  deduplication and50-item overflow to patterns/rescan are verified with fixed
  clocks. Deferred batch merge stays bounded and preserves original deadlines.
- Native lost-event API and macOS loss flags map to reconciliation/rescan. Actual
  root deletion/recreation tests use a fresh capture boundary; observer restart/
  bounded shutdown and late-callback refusal have meaningful controls. This is
  not a claim of an independently generated real kernel queue overflow.
- Foreground Ctrl+C, actual detached readiness/PID/cwd, equivalent-config reuse,
  independent trigger identity, explicit append logging and no default log pass.
  Exact current enrollment and adapter registry reach accepted shared worker APIs.
- Only own selected log/file identity is excluded; the open file stays excluded
  after rename while other matching logs are delivered. Mandatory startup exclusion
  notice is once on stderr/log even quiet. Prior filename-only rename failure is
  preserved rather than relabeled as passing.
- Busy/waiting/unknown/offline availability, continuous-unavailability timing,
  same-owner reconnection, owner change/removal, one pending bounded batch and
  uncertain actual admission once/no resend are verified using shared delivery
  and worker service behavior. File contents/message payload are not logged by
  default; verbose warns before payload output.

## Dependency and limits

Independently matched installed7.1.1 EventsLostEvent source hash to the recorded
required API evidence. TASK-006 explicitly authorizes a justified minimum-version
correction; root watchdog>=7.1.1 matches that API and the existing lock. Parsed
comparison against accepted8e5f8e0 proves all16 package versions/artifacts unchanged,
with only root requirement metadata differing. No dependency was added.

Current docs and requirement map describe own-log notice, event/timing/overflow,
foreground/background/availability behavior and platform limits consistently.
No Windows, new native harness, hosted CI, cross-route, release or publication
acceptance. No model, user sessions/configuration or paid resources were used.
Owner AGENTS.md/LICENSE and concurrent TASK-011 changes preserved. All reviewer
checks ended and Linux container removed; no remaining actionable review finding.
