# Optional foreground run: immutable original receipt — developer/1

New harness-local foreground.py reuses the existing Claude one-child foreground
pattern and common synchronize/stop_workers. No new daemon, registry, dependency
or common interface. Adapter launch plans invoke a package-guarded foreground
helper with canonical target/cwd/client/requested ID/local settings arguments.
The actual Native child inherits terminal I/O and fixed environment. Fresh Native
gets no manufactured ID/prompt; capture can wait for a natural ID beyond the init
warning budget. Exact-ID resume restores one consistent saved Native workspace/
HOME from retained/canonical history context, not a later caller's HOME.

The helper captures a Core NativeSession only when original PID/birth, selected
source ID (if requested), target, workspace, live current view and unchanged Core
descriptor agree. The first receipt is immutable in memory and never refreshed
from a newer label. Actual child exit gates finalization; Ctrl-C and Native Stop
are not exit. Final sync carries original owner+source, enable=False; stop always
runs in finally with original label/ID/owner, including after sync failure.
Existing Core checks refuse a successor descriptor instead of adopting it.
Native nonzero/signal status is preserved; zero status with unconfirmed startup
or failed cleanup returns failure and diagnostic. No automatic resend/resume.

39 focused foreground/integration checks pass, including real installed helper
plan structure, simulated no-receipt/late natural ID/interrupt/native failure,
failed sync still stops, stop failure, changed target/build refusal and saved
origin disagreement. Wider272 Antigravity/config/interfaces/Pi inventory checks
passed before the final HOME validation (the final39 pass after it). All are
portable simulations; no new Native exit or worker-cleanup acceptance follows.
The existing WorkerSession._current already refuses ended/original-owner drift,
so actual automatic worker exit must be observed rather than replaced with a
new service. Direct Native launch still lacks a verified paired shutdown event;
owned-run finalization is separate and cannot substitute for primary user launch.

One new product module requires Pi inventory108->109 in its private capsule and
unit test. No Pi behavior/native replay claim. Capabilities remain CONFIGURE only
on pinned LinuxARM (fa04f40f accepted a6686bba); LAUNCH/lifecycle/full task unclaimed.
Final full/package/Linux/public config/run+normal exit composition is next.
