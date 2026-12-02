# Normal saved resume with a live captured backend: source assessment

Source checkpoint: reader1fad4b6 plus reviewed launch correctiona184b55. No product
edit, new schema, native run or resume acceptance is part of this assessment.

Observed earlier: public resume --print returned unknown5/no spawn after normal
view exit while the managed backend remained alive. The new live read does not
change this activity guard; that recorded refusal remains authoritative.

The exact cause is now source-supported: launch.guard first confirms the selected
local runtime is dead, then separately probes all retained logical sources.
WitnessAdapter.probe freshly checks native backend identity/profile and official
SID/location/activity; if the backend is idle it still calls external verify.
exchange rejects any nonlive exact key.process before socket access, so a dead
original TUI always becomes UNKNOWN even though the backend activity query was
positively inactive. The current/revoked cases distinguish live idle/revoked
views, but there is no dead-original-view + positively inactive-live-backend case.
Changing the backend-dead branch or treating lost endpoints in live processes as
revocation would not be the same correction.

Candidate smallest correction within existing interfaces: only after the exact
captured live backend's official activity query returns inactive, and after its
PID/birth remains live, permit inactive/offline when the original captured view
PID/birth is positively dead. Unknown process proof remains unknown. Busy backend
still blocks even when its old view is dead. A live process with an unavailable
endpoint remains unknown; do not infer death from socket failure. Existing
backend-dead result is unchanged and grants no cold-origin/restarted-writer claim.
This is an activity result, not a forged CURRENT/REVOKED binding response, and
must not alter verify_activation or old enrollment state.

This can reuse existing Enrollment.owner.key.process and native_client without
persistent origin/interface changes. Shared launch still checks every distinct
former writer, keeps its lease/target-lock/CAS rules and rechecks before spawn.
Activation _old_guard permits replacement only when the old process is positively
dead or existing same-process revocation rules pass; normal fresh Core launch
still needs its exact original handoff. No new owner token is synthesized.

Before implementation, request focused manager/reviewer source coordination on
whether the existing requirements allow this activity inference. It addresses
FEATURE-005 R5 saved resume, existing FEATURE-002 ownership/launch rules and
CHANGE-004 D4's separation of view retirement from backend activity; neither
view death alone nor idle API alone is proposed as sufficient. Native API
session.active reports running drains, not a lease over every possible external
client; this is the same bounded activity source used for current/revoked probes,
not a claim to discover arbitrary unregistered clients.

If coordinated, test busy/idle backend against dead/unknown/live original view,
PID reuse and endpoint loss using existing mocked native boundary and actual OS
process identities where appropriate. Preserve prior endpoint-loss tests. Then
one bounded native saved-resume controller: real Core.run A, fixed turn, normal
view exit/backend alive, read-only preview unchanged, second actual Core.run
same SID/fresh label/activation, loaded old context and one new fixed turn,
old callback refusal, normal exits/service stop/audit/provider accounting. Do
not repeat full live-read or cold/import campaigns. No native slot is held.

## Independent source coordination result

Original reviewer source assessment in [launch-review/review.md](../launch-review/review.md) found the bounded conjunction consistent with existing requirements. Pinned protocol session.active describes foreground Session drains owned by that native process and absent sessions as inactive; server handler returns exactly session.active mapped to running. Client.busy validates own native PID/version and exact SID/location around that response. This supports the existing captured-backend activity result without treating a lost socket, view revocation or backend death as inactivity. Required implementation order is busy-first, original exact process death only after inactive response and still-live backend check, deadline/postidentity and all former-source guards unchanged. No product change or new native proof is recorded here.

## Focused correction submitted

Product `3a86674a10825723d3feefa5687223c4cc1df582` adds only the bounded inactive return after busy handling and backend identity recheck; it checks positive original-view PID/birth death and remaining budget. verify_activation is unchanged.357 focused API/witness/launch/activation/integration checks pass on macOS3.12.13, Ruff and format pass. [Log](normal-resume-focused.log). New actual-OS view death/reused-birth plus live/unknown×idle/busy tests and backend-exit/deadline tests pass. [Immutable old control](normal-resume-control.log) at a184b55 imports old archive and produces exactly2 idle dead/reused-view failures and8 preservation passes. Reproduce from works/: `uv run --locked python ../probes/TASK-013/launch/normal-resume-control.py`; focused command selects test_opencode_witness/API/unit_launch/activation/integration_run_command/launch_handoff. No full/build/Linux/new native results are claimed yet. Request original reviewer focused assessment before the single actual same-SID resume oracle.
