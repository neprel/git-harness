# TASK-007 implementation and verification

Developer/1, 2026-11-27. Final product:
`04a3b94836d6be62cfc8a4546e66fc84eee9c7a4` (initial implementation `cab240a`).
Independent acceptance is pending. Dependencies TASK-004/TASK-005 are accepted.
TASK-010 is independently accepted and its corrections remain intact.

## Implemented behavior

Timer command orchestration uses shared processes.py and delivery.py. Pure
scheduling lives in timers.py. Exactly one five-field cron or positive interval
is required. Default target, foreground mode, operation/check/unavailability
budgets and optional message/name/log values follow FEATURE-001. Background
startup binds the exact owner/configuration, uses the original launch directory,
reports the actual worker PID only after proof publication and preserves typed
initialization failure. Equivalent normalized configurations share an OS lease;
name/log/background do not create another trigger. Shared stop/records/ownership
checks remain in processes.py; no central service or native implementation branch.

The first schedule starts after the bounded initial availability check. Intervals
use a monotonic anchor; scheduled UTC timestamps use the initial UTC anchor plus
interval index. Wall adjustments do not move the phase. Arithmetic catch-up
retains only the latest due tick, not a loop over the backlog. UTC timestamp
rounding coalesces submicrosecond ticks into distinct represented instants, with
no new public minimum. New regressions reproduce the original duplicate and
verify phase/uniqueness over successive tiny intervals. No immediate startup tick.

Cron uses timezone-aware croniter and compares UTC instants, including both sides
of a DST fold. A late poll uses one previous/next lookup rather than replaying all
missed matches; an exact matching minute retains that current instant. Backward
clock changes do not redeliver an earlier scheduled instant. Full TZif data is
loaded at startup from explicit IANA rules, normal system TZ or /etc/localtime;
optional installed stdlib tzdata fallback is supported without installing a
package. The same bytes construct ZoneInfo and its identity hash, including
future/DST rules. Identical alias/local/explicit data deduplicate; equal current
offsets alone do not. Invalid/unavailable rules refuse without inventing a zone.
Random cron fields are rejected for deterministic scheduling.

The actual locked 7.0.0 behavior is documented/tested: Berlin missing 02:30 clamps
to the first valid 03:00, returns to 02:30 next day, and fall 02:30 has two distinct
UTC instants; New York's fall 01:30 is also distinct. Do not infer one universal
cron policy. Isolated 6.0.0 probes show wrong-hour and extra-match behavior.
Manager approved the existing floor >=7.0.0; the resolved version and all other
16-package lock data are unchanged. [Floor proof](dependency-floor.json),
[6.0.0](croniter-6.json), [7.0.0](croniter-7.json), [probe](croniter-probe.py).
Primary references: [croniter 7.0.0 changes](https://github.com/pallets-eco/croniter/blob/7.0.0/CHANGELOG.rst)
and [Python ZoneInfo data/constructors](https://docs.python.org/3.12/library/zoneinfo.html).

One latest pending tick defers while busy/waiting/unknown unless native queue
safety is proved. Checks run on the configured monotonic interval and immediately
before send. Continuous confirmed offline time has the configured budget; unknown
breaks that evidence, zero stops immediately and `never` disables the deadline. Same-
owner reconnection resumes pending work. Owner removal/change exits. Uncertain
admission exits without automatic resend. Notifications are one UTF-8 JSON object
with scheduled UTC timestamp and an omitted message when absent; no timer.idle.

Foreground/Ctrl+C, detached readiness, duplicate leases, original cwd, public argv,
actual PID/creation time, explicit append logs, typed startup failures, safe stop,
unknown/busy/offline recovery and owner removal run through real disposable Python
workers with a synthetic file-backed adapter. PID/native owner/history safety also
receives the existing shared lifecycle suite. No default persistent log. Verbose
warns before payload output; quiet suppresses routine output. Explicit logs retain
one fixed error after cleanup, without repeating detached tee writes.

## Final exact-source checks

| Runtime | Portable suite | Actual branch coverage |
|---|---:|---:|
| macOS arm64 Python 3.11.15 |876 passes, zero skips, one native deselection|88.2801%|
| macOS arm64 Python 3.12.13 |876 passes, zero skips, one native deselection|88.2801%|
| macOS arm64 Python 3.13.0 |876 passes, zero skips, one native deselection|88.2801%|
| Docker Linux aarch64 Python 3.12.12 |876 passes, zero skips, one native deselection|88.2040%|

Actual branch gate passes separately from combined coverage (93.17% macOS,
93.11% Linux). Ruff/format (99 files), requirement map and source diff checks pass.
Wheel/sdist build and all 29 clean distribution checks pass on Python 3.13.0.
An additional **69 installed timer/worker tests** pass without source-package
imports, with declared strict markers and no warnings/skips. Installed runtime
metadata records the exact package origin and croniter minimum. All 40 wheel
product files and 14 explicitly listed source-backed sdist non-package files equal
checkout. Only PKG-INFO is generated. [Package hashes/equality](package-verification.json),
[build](build.log), [distribution](distribution-3.13.log),
[installed runtime](installed-runtime.json), [installed timer checks](installed-timer-tests.log),
[lint](lint.log), [focused checks](focused-final.log).

Per-version macOS logs, runtime/summary/coverage evidence use the macos-3.11,
macos-3.12 and macos-3.13 prefixes in this directory.
[Linux summary](linux-verification.json), [suite](linux-portable.log),
[coverage](linux-coverage.json), [commands](linux-commands.json), [Ruff](linux-ruff.log),
[locked setup](linux-sync.log), [image recipe](linux-git-base.Dockerfile),
[image build](linux-git-build.log), [driver](linux-verify.py).
Docker archives the exact source, starts from the pinned base, provisions the
existing Git prerequisite in a disposable image and records its package/version/
binary hash. Tests have no host mounts or networks, no capabilities and no-new-
privileges, with CPU/memory/PID limits. Container removal is confirmed.

Reproduce from works/:

```sh
uv sync --locked --dev
uv run --locked pytest
uv run --locked ruff check src tests scripts
uv run --locked ruff format --check src tests scripts
uv run --locked python scripts/report_ci.py --requirements
uv build
uv run --isolated --python 3.13 --locked python scripts/verify_distribution.py
uv run --locked python ../probes/TASK-007/linux-verify.py
```

Use `uv run --isolated --python 3.11 --locked pytest` and corresponding 3.12/3.13
values for the supported macOS matrix. The additional installed check uses a
no-project isolated local-wheel environment, pytest==9.2.0, strict unit/integration
markers and tests/unit/test_timers.py, test_worker_session.py, test_timer_command.py,
tests/integration/test_timer.py and test_worker_lifecycle.py. Runtime evidence
asserts its package origin is outside works/src.

## Provenance and limits

Neutral WorkerSession and optional cwd/bootstrap/quiet/log lifecycle pieces were
adapted from the unaccepted TASK-006 experiment af366d2, then independently tested
for this task. No watcher implementation, watchdog floor or own-log policy was
restored. TASK-006 remains pending. [Initial design/provenance](design.md).

The initial unverified draft 8ca2f17 and four-path restoration 79e7ffe preserved a
safe boundary for accepted TASK-010 corrections. It resumed only its exact patch.
Initial cab240a verification is unchanged under [preliminary-cab240a](preliminary-cab240a/README.md).
The additional [timestamp duplicate reproduction](timestamp-precision-before.json)
was corrected before submission; old results do not replace final 04a3b94 evidence.

No native compatibility/Windows integration, paid inference, owner configuration
installation, new dependency, tag, push or publication is claimed. Built-in
adapters remain unsupported pending their tasks. TASK-018 native/hosted gates are
open. Root owner LICENSE is unchanged and excluded from commits. Submit to
original reviewer/1; developer verification does not approve this task.
