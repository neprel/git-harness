# CURRENT: final source31f149bf ready for original independent review

[Verification packet](verification.json): full frozen7ceb2b0f on macOS4818PASS /
Linux4812PASS,0F/E/S; branch85.667634% /85.685776%, total90.95%. Reports below
retain their original reporter commit=local; the packet binds exact source.
Final source31f149bf differs in ONLY two product files: remove the unsupported
workflow-active requirement and add four platform-neutral identity/disabled-state
counters. Final focused161PASS on EACH OS (including41CI API cases); every other
product file is byte-identical to the fully checked tree. Intervening reviewer
HANDOFF metadata is identified separately. Manager explicitly directed focused
checks for this small correction, without redundant full-suite repetition.
Ruff337, requirement map, static Native map and checksum-pinned actionlint PASS.
Runtime111 unchanged/installed-wheel111 equal; owned container removed and absence
verified. Source-derived next full counts4822Mac/4816Linux; Native12each unchanged.

Full commands from works/:
`uv run --locked pytest -q --junitxml=/tmp/task016-functional-final-macos.xml --cov-report=json:/tmp/task016-functional-final-macos-coverage.json`
Linux exact gitarchive7ceb, existing image/imageID in packet, UID1000/privateHOME,
networknone/capdropall/cpu2/mem2g/pids256/init, installed unchanged334wheel offline,
tests-root PYTHONPATH (never src), `uv run --locked --no-sync pytest -q` with XML/
coverage outputs. Final exact31f focused on both OSes:
`uv run --locked --no-sync pytest --no-cov -q tests/unit/test_release_ci_result.py tests/unit/test_ci_release.py`.
All records are ordinary Python/Node/PTY/local mock verification, not real Native
acceptance. No push/newCI/Release/ownerpair/publication; oldRelease38b staysFAILED.
TASK016WORK; this is a SOURCE/focused review request, not whole-task acceptance.

# TASK-016 functional-state waits and exact CI-result reuse

Current source scope follows owner clarification in FEATURE-011 R6/R8 and manager
records05f57c13/cc5227bf. Earlier instructions to retain fixture15/18/20/35/65 and
aggregate windows are superseded. TASK-016 remains WORK; Release47502346234 remains
FAILED with no distributions. Old38b CI success cannot replace that failed run.

## Audited categories and implementation

- Normal Native controller/capsule/runner watchdog layers and timing ledgers were
  removed together across Codex, Claude ordinary/imported/Channels, four OpenCode
  fixtures, Pi, Antigravity and the shared cycle. Required state/event predicates,
  input echo before Enter, exact outcomes, quotas, normal exit and ownership/
  delivery/history assertions remain. Terminal EOF/death and malformed/foreign
  readiness observations fail; uncertain MESSAGE is never retried.
- Portable positive readiness loops and parent process/future/CLI wrapper limits
  await actual results. Physical elapsed-time assertions were removed. Specified
  product CLI/runtime budgets remain; deadline regressions use controlled time or
  explicit I/O boundaries/readiness, not a second parent speed assertion.
- Post-expected-error observation of a child death is also a functional assertion:
  it waits for positive death, without a fixture expiry. Permanent synthetic live/
  unknown counter cases end at an explicit observation exception, never an
  unbounded growing call list. Finite TERM-to-KILL grace is confined to actual
  forced resource cleanup; normal completion has no fixture SLA.
- Existing optional, bounded diagnostic metadata snapshots retain their size/
  read limits and incomplete/unknown facts. They are not functional completion
  watchdogs. Polling/yield intervals and deliberate negative provider fault steps
  remain. Product defaults, hook/status/ownership protections and API deadlines
  were not changed. All111 runtime source/resources remain unchanged.
- Mock response barriers wait for release events. Accepted sockets are cancelled
  by existing OfflineProvider.server_close; the Antigravity fixture reuses this
  existing owned cancellation/join behavior instead of a two-second socket expiry.
  Request schemas/counts/body limits/replies remain in its original handler.
- Initial OpenCode cases/family await availableTrue for the original SID, agent,
  target, registration and owner bytes; BUSY is valid. Send awaits verified IDLE.
  Cold has no equivalent first-check change. Actual cases/family AST prefixes and
  malformed/foreign counters exercise this path without Native top-level code.
- Actual Channels Core performs one invocation with original cwd/env/DEVNULL/
  process group/arguments/product15s. Regular-file root capture and the existing
  PTY pump avoid descendant EOF and unpumped terminal dependencies. Ordinary PTY
  counters cover check0, message5, busy3, sync-any and wrong-exit refusal. The
  existing closed traceback frame field retains the caller before core.
- Normal CI/provision/build verification wrappers (including Release git/API
  reads) use the containing job watchdog. Only ci.yml and release.yml remain;
  Release no longer calls CI again. Existing identity verifies latest trusted
  default-branch push OR manual CI at exactSHA/latest overall attempt SUCCESS.
  All13 effective latest job outcomes must be SUCCESS. Carried successes in the
  same run are allowed; newer failed/pending/skipped replacements block oldgreen.
  Foreign/ambiguous/missing results and a changed run/attempt block. Build and
  guarded publish depend on identity; first manual/OIDC/artifact protections stay.

[timing-inventory.json](timing-inventory.json) records the pre-change search,
including legitimate product/negative/diagnostic timings; it is not a removal list.
Current specifications and source/task status remain authoritative.

## API evidence and limits

Primary GitHub docs distinguish all executions from the most recent execution:
https://docs.github.com/en/rest/actions/workflow-jobs#list-jobs-for-a-workflow-run
https://docs.github.com/en/rest/actions/workflow-runs#list-workflow-runs-for-a-workflow
Readonly current repo job145613356275 in run47500545970 exposes run_attempt1,
exact38b SHA, SUCCESS and required Native Linux name;13jobs. This confirms the
job-attempt field, NOT real partial-rerun carry behavior. Reviewer independently
observed legacy46837517455 attempt2 was a FULL rerun, also not partial proof.
The verifier therefore reads filter=all (including pagination) and selects the
highest run_attempt for each fixed required name within that same run/SHA.
No GitHub run was dispatched/retried to investigate semantics. Synthetic partial,
newer failure/pending/skip, duplicate and pagination counters verify the rule.

## Verification status at source checkpoint

Ruff check/format, requirement map and static Native acceptance map PASS.
Focused current ordinary-source checks PASS, including19 OpenCode readiness/
actual-prefix cases,5 Channels real PTY/root/descendant counters,233 terminal/
cleanup/input cases and effective CI API counters. Exact full portable Mac/Linux
verification and independent source review remain pending; no Native execution,
new CI/Release, artifact pair, push, publication or whole-task acceptance claimed.

Transitional tests exposed stale tests of deleted fixture expiry, a missing fake
PTY view attribute, and an incorrectly swept cleanup-observation mock. Those
failures are not passing evidence. Interrupted sweeps:18F149P,12F573P,14F1266P,
1F2034P; final transitional unit sweep3276P interrupted in that stale infinite
mock. Its counter grew during the loop; SIGINT then forced termination freed the
owned Python process. No Native client ran. The final mock uses explicit terminal
observation and the helper awaits real death, per manager clarification. Subsequent
focused corrections pass. Final exact-snapshot results will be recorded below.

## First frozen baseline e2be and confirmed follow-up

[e2be-baseline-summary.json](e2be-baseline-summary.json) retains exact full results:
macOS4816PASS/1FAIL/18deselected; offline Linux ARM4810PASS/1FAIL/24deselected,
no errors or skips. Same AST-only family-route test lacked the newly observed
closed=False global; this was a test fixture namespace defect, not Native evidence.
Both source baselines remain failed. Linux installed wheel runtime111 byte-match
PASS. Initial Linux command omitted --no-sync, attempted project build and failed
resolving hatchling in network-none BEFORE pytest; accepted wheel reinstalled
offline and corrected --no-sync execution produced the recorded full result.
No local tested owner pair resulted. Original raw XML/coverage/logs remain in /tmp.

Reviewer early read-only feedback identifies additional R6 omissions in e2be:
worker_program's bootstrap-consumption3s window, implicit30/60s Python-owner/lock/
PTY lifetimes, and the obsolete docs/testing.md verify-job paragraph. The current
follow-up removes the bootstrap expiry, waits on actual parent consumption,
replaces those artificial lifetimes with an ordinary threading.Event wait ended
by the owning test, and reconciles that paragraph. Positive Event/select/process/
thread and verification HTTP-client waits also use completion events without
secondary wrapper deadlines. Polling yields, specified product limits, deliberate
short negative I/O fault stages and actual forced cleanup escalation remain.
The actual bootstrap replace function has a state-sequence regression that forbids
consulting a fixture clock. The family-route AST namespace is repaired. Focused
194-case holder and151-case follow-up checks pass. Independent acceptance and a
new exact frozen full Mac/Linux run are still required; e2be results cannot be
represented as the corrected source's final verification.

Current follow-up targeted I/O/event/holder checks:437PASS23.22s; Ruff337format/check, requirement map and static Native selection map PASS. New full frozen checks remain pending.
