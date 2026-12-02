# TASK-028 internal callback allocation correction consultation

Reviewer: reviewer/1. Date: 2026-12-02.
Exact source: `634bb13844e46dbe9b495aa6b63d9b2ce1bf1dbf`.
Baseline: `6ba03c8f63b1eebe7a6450106baa4c46a6ec571e`.

Qualified SOURCE/CONTROLS PASS. The measured one-second allocation mismatch is
addressed by the manager-approved three-second cap. No concrete source blocker
found to manager's next bounded two-case hosted validation. This is partial source
work, not real callback completion or TASK-028/native parity acceptance.

## Requirement and scope

FEATURE-012/approved CHANGE-011 require verified existing native ownership,
bounded operations, original-source best-effort checkpoints and truthful delivery.
They do not specify the private1s cap. Source85d67dbe introduced it as an internal
allocation;150f9c8b copied it for completed_turn;0a0b9b39 exposed diagnostic outcomes.
Actual hosted parent validation1054/1544/1336ms exceeded that allocation before
locking. This is aggregate mandatory work, not isolated hash cost or contention.

Manager explicitly authorized only min(DEFAULTS.timeout,1)->min(DEFAULTS.timeout,3)
in registration.main and completed_turn on both OSes. Independent byte comparison
proves registration.py equals baseline with exactly those two substitutions.
Only its two owning unit files also change in works/. Every other product file,
configuration/public default, native transport, hook, runtime/checkpoint guard,
composed fixture, workflow and diagnostic format is unchanged.

## Independent controls

Exact isolated source passed **569 controls in11.13s**. From works/:

```
uv run --locked pytest -o addopts= -q tests/unit/test_antigravity*.py tests/unit/test_native_isolation.py tests/unit/test_ci_release.py
```

[Raw controls](agy-callback-budget-review-controls.log), [independent scope facts](agy-callback-budget-review.json).
Three-file Ruff check/format passed. Deterministic status work1.6s reaches register,
capture and after_status with strictly decreasing remaining values from the same
3s budget. A smaller default0.5s remains honored. Work3.1s expires, prevents Core
registration and delegates the exact original command/stdin with unchanged error
classification; no reset, retry or fabricated successful observation.

The actual private on_stop/Core path with modeled1.5s parent work records the
original pending Stop while working, without syncing. Smaller default0.5s and
elapsed3.1s refuse publication, preserve history and retain completed-turn JSON
output. Existing owner/generation/stale/model/uncertainty and negative controls
pass. No extra hash/query/request, cache, process or guard bypass is introduced.

## Bounds and result limits

One shared remaining budget still covers each status invocation's phases. The
native status-command envelope (documented5s) and configured Stop3s are unchanged;
public default15s remains unchanged. Status nominal observation allocation grows
1->3s and nominal user-command reserve shrinks4->2s. Those are not guaranteed
wall-clock windows: native limits include startup/output and mandatory operations
are checked at existing boundaries. The original command is still delegated on
handled failure. The separate Stop3s caller includes startup, so usable work can
be less than the internal cap.

Further mandatory validation during after_status/on_stop/current may still exceed
3s; this source proof does not guarantee full checkpoint completion or durability.
No other timeout, hash reuse/cache, model/identity weakening or public SLA follows.
Actual validation must retain all existing receiving-context, automatic checkpoint,
watcher/timer/liveness/history/normal-cleanup criteria and uncertainty/no fallback.
All earlier failed artifacts remain failed, including the still unresolved watcher
and nested-checkpoint observations from46897742951.

Reviewer made no product edit, coding-client/version/help invocation, user-profile
access, paid inference, hosted dispatch, push, release build/publication or account
action. Only isolated Python/unit/OS controls ran. TASK-028 stays with developer/1
in work pending actual all-five/shared-cycle evidence and whole-task review-queue
submission; TASK-016 held. No new requirement/change document/framework or
standalone preflight gate is introduced by this correction.
