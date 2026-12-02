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

## Independent source review — reviewer/1

Exact9b52b349 source component accepted; no further source defect found.
Inspected plan/route/capture/supervise/finalize and existing Claude/common checks.
Receipt binds original child PID/birth, requested source, target/cwd, live Native
view and unchanged descriptor. First capture is retained, not refreshed. Child
I/O remains inherited; Ctrl-C wait handling does not establish process exit.
Actual child returncode gates original expected-owner/source final sync with
history enable=False; stop_workers runs in finally with original label/ID/owner.
Existing sync/stop checks refuse successor registration. Nonzero/signal Native
status survives cleanup failure; unconfirmed zero startup/cleanup reports failure.
Exact-ID route restores one consistent captured HOME/cwd; fresh route requires
absolute HOME and fabricates no ID/prompt. No new shared interface/service or
activation authority. Native Stop remains turn completion only.

[Independent record](review-foreground-source.json) and
[full raw output](review-foreground-full-macos.log):304 Antigravity/config/interface/
Pi inventory checks PASS17.63s; Ruff/format266files PASS. Exact isolated source
passes3038full tests/12native deselected/89.77%97.82s. All354tracked works/ files
in tested snapshot independently match committed9b52b349;109 product source files.
Developer initial macOS log reports one1s inert subprocess-wrapper timeout in
unchanged test_tmux.py; independent same-source full run includes that test passing.
No cause or product regression is inferred; preserve original failed report.

These are portable source/child simulations and common guard checks. Actual
Native original-receipt capture, process exit, suffix checkpoint, worker cleanup
and installed public config/run composition remain separate evidence. No direct
native-launch End support follows. CONFIGURE-only staging remains unchanged;
manager's individually verified capability staging avoids a circular public-test
blocker. Final package/Linux/fullTASK026/capability acceptance remain pending.
ReviewerNative0/no product or owner-file edits/no new9b39973a approval gate.
