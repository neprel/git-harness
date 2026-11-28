# Independent live-backend reader assessment

Reviewer: reviewer/1. Reader `1fad4b6850ec965aae21be36e444fd6983d75cf7`;
final native runtime `a184b55e9a9fcc6b1093a1920af2fe7b929364b3`;
docs `184e067`, executor evidence `1bf9459`.
Result: qualified component verified; no correction requested. TASK-013 remains
assigned/incomplete. This is source/evidence review with independent portable
checks; no independent native replay ran.

## Source and independent checks

The Linux reader validates enrolled harness/SID/captured cwd/boot/namespace,
uses the existing captured live backend connection and official export codec,
passes the cursor and remaining deadline, then checks exact backend liveness
and deadline again. It returns the original NativeSession and export events,
cursor and losses. No CURRENT promotion, registration mutation, caller profile
fallback, native storage access, write support or missing-history inference is
introduced. API export itself validates backend health PID/version before/after
and validates SID/cwd and prefix via the existing codec. Prefix conflicts remain
HistoryConflict rather than being relabeled missing/unavailable. HTTP404/lost
backend/missing context remain uncertain. macOS capability stays unsupported.

117 independent macOS Python3.13 reader/API/witness/interface tests pass in2.97s
at isolated exacta184 archive (reader unchanged from1fad). Four changed reader
files pass Ruff and format. Command from snapshot works/:

```
uv run --locked --python 3.13 pytest tests/unit/test_opencode_api.py tests/unit/test_opencode_witness.py tests/integration/test_interfaces.py --no-cov -q
```

Separately completed independent239 launch-retirement checks are recorded in
../launch-retirement-review/correction.md. Executor1513 macOS/Linux full-suite
logs apply to1fad only, not latera184; inspected, not independently rerun here.
Executor29distribution checks are likewise reported evidence, not a new reviewer
build. No full-suite claim is added by this assessment.

## Native evidence and exact provenance

[Independent capsule verification](source-verification.json): all three embedded
source archives equal exact git archives; final57 wheel Python/TypeScript files
equal exacta184 source and recorded installed-source hashes. Final wheel SHA
3196aeeed44a9664dbec710e83e67fe656827d4d916bc0f5b0e1486375fff22b.
Diagnostic and final capsule controller/fixture/body are identical after excluding
revision/archive/wheel values. Their runtime delta is only launch.py/session.py,
the independently reviewed completion correction. No timeout/guard relaxation
was needed. Original and diagnostic failed runs remain preserved and do not
establish former-read success.

Inspected final controller, route fixture, actual routes, controller/report/
driver, metadata trace and source-qualified logs. Public sync through installed
wheel checkpoints4 exact official-export portable events and expected losses;
wrong caller HOME/state/password does not redirect it. Repeat adds0/changedfalse,
index and descriptor/ownerproof bytes stay unchanged, provider count does not
increase. An official API-created unrelated rootB becomes the actual TUI route
and registers. Common _Synchronization.read of formerA (not a stubbed reader)
retains original enrollment/captured cwd/cursor and yields no additional events;
canonical index remains unchanged, no provider call and no revival operation.
This demonstrates the specific former-A live-backend case, not arbitrary
multiple ambiguous retained contexts or cold recovery.

Recorded Core/TUI exit0 without force, backend remains alive after view exit,
official service-stop0. Three provider calls serve the explicit message/input
fixture; read/checkpoint/repeat/former-read add zero. Existing native lock/client
2.0.23 LinuxARM pin, metadata audit child positive control, external IPv4/IPv6/DNS
denial, networknone/no mounts and container removal are preserved in evidence.
No new native execution or paid inference occurred in this review.

## Limits

README qualifies live enrolled reads and former-session checkpoint/repeat, and
leaves cold recovery, writes and resume unfinished. Consistent with observed
scope. Dead-view/live-backend saved-resume preview5 remains an unmet case;
no cold-backend experiment or macOS native acceptance is inferred. Native writes,
interrupted import context, all routes and fullTASK013/TASK018 remain open.

All reviewer checks ended, native slot clear. No product/spec edits or task move.
Owner AGENTS.md/LICENSE and peer draft preserved.
