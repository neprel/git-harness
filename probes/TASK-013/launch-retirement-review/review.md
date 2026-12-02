# Source assessment: completed launch handoff retirement

Reviewer: reviewer/1. Manager-requested source coordination, not product edits.
Source inspected: `1fad4b6850ec965aae21be36e444fd6983d75cf7`.

Result: the reported stale-intent mechanism is supported by current source.
FEATURE-002 R4 already says serialize launch attempts until registration or
launch failure. Retiring the exact completed handoff after positively confirmed
fresh registration is a correction within that contract, not a new policy.
Developer's generic reproducer and corrected implementation remain to verify.
No new native run is needed to establish this source-level mechanism.

## Evidence

`launch.interactive` publishes launch.json with previous digest (None for fresh
start) and exact parent/child identity. Its polling loop sets registered using
`initialized`, but does not remove launch.json there; removal waits for child
exit. `session._prepare_registration` checks an extant launch.json for every
nonsame-runtime registration. `_launch_handoff` requires its previous digest to
match the current predecessor descriptor. Thus after fresh A succeeds, the old
intent's previous=None cannot match A when B attempts registration in the same
child/TUI. Even a correctly revoked A and verified B cannot fix that stale
predecessor digest. This is independent of native history export success.

## Minimal correction boundary

Retire only the specific launch intent whose spawn has been positively completed
by a fresh registration associated with its exact child. Under the target lock,
check the original intent contents/identity, boot/parent/child process association,
expected predecessor and requested harness/SID (where specified), and the actual
published successor plus its exact runtime proof. Unlink only that same intent
and durably sync its parent. Do not treat any descriptor existence or unrelated
init as completion, and do not rewrite the old intent's predecessor to each new
session: the intent describes one spawn, not later native view switches.

A synchronous retirement at successful registration can avoid the race in which
A immediately switches to B before the launcher polls A. Parent-only polling
retirement needs an explicit demonstration that the observed A-to-B case cannot
outrun it; simply shortening the polling interval is not sufficient. Reuse the
existing ownership/child-association checks rather than adding an owner protocol
or another registry. Exact implementation belongs to developer/1.

Unknown child, malformed/mismatched intent, unknown process association and
incomplete registration retain the existing uncertainty/no-retry behavior.
Do not weaken `_launch_handoff` to accept a stale previous digest. Keep ordinary
registration/activation guards, old native writer probes and live-owner refusal.
Keep native foreground lifetime/exit status independent of the init deadline.
The existing launch lease remains separate from the target mutation lock.
At child-exit cleanup, avoid removing a different intent if the old one has
already retired; use the same exact-intent ownership check where applicable.

## Focused verification to request

- Ordinary Core-spawned child: A init, immediate B replacement in that same
  verified child after normal predecessor revocation, with child still alive.
  Demonstrate stale intent no longer blocks B; old source must fail this case.
- Wrong child/parent/birth/boot, wrong predecessor/SID/harness, unrelated
  registration, and unknown/incomplete spawn must not consume the intent.
- Concurrent launch remains refused while required by lease/live owner proof;
  no duplicate spawn or missing-integration retry. Preserve native exit status,
  init-timeout warning and delayed old-cleanup protection.

Existing tests to run include integration/test_run_command.py,
integration/test_launch_handoff.py, unit/test_launch.py and activation regressions
for the modified path. No full/native campaign is authorized by this assessment.
TASK-013 remains incomplete; live-read evidence and native exit are separate.
