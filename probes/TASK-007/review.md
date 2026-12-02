# TASK-007 independent review

Reviewer reviewer/1, 2026-11-27. Result: accepted.
Exact final product: `04a3b94836d6be62cfc8a4546e66fc84eee9c7a4` (series cab240a).
Submission: `8b92423`. Reviewed independent archive checkouts with product checks
from works/. TASK-004/005 are accepted in done/. Earlier timer drafts and evidence
remain historical; no TASK-006 acceptance follows from this review.

## Acceptance verification

All TASK-007 criteria pass; no blocking defect found.

- Timer command uses common worker lifecycle and delivery. Exactly one positive
  interval or five-field deterministic cron is required; defaults and explicit
  overrides are covered. Interval timezone does not affect scheduling.
- Intervals use a fixed monotonic phase and UTC anchor after initialization.
  Catch-up computes only the latest due tick. The final precision regression
  verifies distinct represented UTC instants over submicrosecond intervals without
  adding a public minimum or drifting the phase. Wall rollback does not replay ticks.
- Cron uses full frozen TZif rules for local/explicit zones, with alias identity
  from the same bytes used by ZoneInfo. Tests cover future transitions, distinct
  fold UTC instants, gap behavior, backward wall changes and latest-only catch-up.
  Actual croniter behavior is documented rather than claiming universal DST policy.
- One pending notification is replaced by the latest scheduled timestamp, encoded
  as a timer.tick JSON object; absent message is omitted. Busy/waiting/unknown
  defer unless native queue safety is proved. Checks occur periodically and before
  send. Only continuous confirmed offline time consumes the unavailability budget;
  unknown resets that evidence. Zero/never, reconnect, owner change/removal and
  uncertain acceptance are covered; uncertain admission exits without retry.
- Real disposable workers verify foreground/background readiness, actual PID/cwd/
  public argv, equivalent leases, typed startup failure, Ctrl+C/stop, append logs,
  no default log, quiet/verbose behavior and resource cleanup. The adopted neutral
  experimental lifecycle helpers receive their own unit/integration verification;
  no watcher implementation or own-log policy is included or accepted.

No concrete native harness branch, inference or central service was added.
Native adapters remain unsupported until their tasks. Owner LICENSE and current
TASK-011 WIP were not modified or used for review tests.

## Dependency-floor verification

Manager approval is recorded in TASK-007. Independently parsed baseline/current
uv.lock: all **15 external package objects are byte-equivalent as parsed data**;
only the project requirement metadata changes from croniter>=6 to >=7.0.0, with
package ordering normalized. The existing resolved croniter remains 7.0.0.
Built wheel metadata also declares croniter>=7.0.0; no new runtime dependency.

Independently executed croniter-probe.py with isolated pinned 6.0.0 and locked
7.0.0. Both outputs match submitted DST evidence exactly, including Berlin gap/
next-day behavior and Berlin/New York fold instants:
[review-croniter-6.json](review-croniter-6.json),
[review-croniter-7.json](review-croniter-7.json).
This supports the approved floor; no guessed version/native behavior is accepted.

## Independent verification

Exact archives on macOS arm64, each **876 passed**, zero skips/one native
deselection, combined coverage 93.17% and actual branch 88.28% (1160/1314).
The separate report_ci branch/JUnit gate passed for all three versions:

| Runtime | Evidence |
|---|---|
| Python 3.11.15 | [summary](review-macos-3.11-summary.json), [suite](review-macos-3.11.log) |
| Python 3.12.13 | [summary](review-macos-3.12-summary.json), [suite](review-macos-3.12.log) |
| Python 3.13.0 | [summary](review-macos-3.13-summary.json) |

Locked uv sync, Ruff check/format (99 files), requirement map, wheel/sdist builds
and **29 clean distribution checks** pass. All 38 Python sources match wheel
entries exactly. An additional isolated local-wheel environment, with no source
product import, passes all **69 installed timer/worker tests** with strict markers:
[runtime](review-installed-runtime.json), [suite](review-installed.log).

Independent pinned-image Docker rerun uses final 04a3b94, not preliminary cab240a.
Exact snapshot SHA-256:
`b3026b55188d7016d30befb6f3b3c47ad8762afaecb05187a13209834b56a311`.
The base image, source snapshot and provisioned Git binary/version match original
executor evidence. Actual Linux aarch64/Python 3.12.12: **876 tests pass**, zero
skips/one native deselection, combined 93.11%, actual branch 88.20% (1159/1314),
Ruff passes. No mounts or connected test networks; container removal confirmed.
The submitted driver ran with only EVIDENCE redirected. Independent evidence:
[verification](review-linux-verification.json), [commands](review-linux-commands.json),
[coverage](review-linux-coverage.json), [portable](review-linux-portable.log),
[Ruff](review-linux-ruff.log), [sync](review-linux-sync.log),
[Git recipe](review-linux-git-base.Dockerfile), [Git build](review-linux-git-build.log).

Reproduce using the locked commands in report.md, separate exact source archives
for the supported Python versions, the pinned croniter-probe.py versions, and the
local wheel installed tests listed there. Original executor evidence is unchanged.

Move TASK-007 to tasks/done/developer/. Native compatibility, Windows integration,
hosted matrix/release and all-route gates remain unverified in their own tasks;
TASK-018 and TASK-006 remain open. No release/publication is approved.
