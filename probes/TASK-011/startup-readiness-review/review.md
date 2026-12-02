# Bounded startup readiness correction review

Reviewer: reviewer/1. Exact9e81c95 scoped source/portable correction accepted.
No blocking defect found. This does not accept corrected native composition,
runtime capabilities, TASK-011 or CHANGE-008 completion.

Independent exact Git archive snapshot /tmp/git-harness-review-TASK-011-9e81c95:
locked uv/Python3.13 macOS185 focused launch/runtime/API/handoff tests pass4.49s;
changed source/test Ruff passes. Offline no-mount/network-none Linux ARM Docker
Python3.12.12 passes the same185 tests5.45s and full source/tests/scripts Ruff.
linux/ stores source archive SHA, commands, JUnit, coverage and logs; linux-check.py
reproduces it from works/ with revision9e81c95. Container removed; no native client
or model invoked. Subset actual branch coverage12.2737% is diagnostic only, not a
full-project85% gate. No whole portable matrix/build/package result is transferred
from prior dba/6317 evidence or executor's pending new checks.

Captured-regression.json independently executes the exact corrected owned.root
AST with5da42af's saved DTO: otherwise eligible notLoaded/emptyflags now returns
None, meaning not ready. Changing only status to idle/active still returns the
fully checked row. Seven adversarial loaded/direct/parent/ephemeral/nonemptyflags/
unknown/systemError variants still refuse. No Core/native process is replayed.

Source checks:

- loaded inventory cardinality/requested SID and existing API thread identity,
  native version/cwd/typed metadata checks precede classification. Existing
  loaded/direct/non-parent/non-ephemeral eligibility remains mandatory. Only
  notLoaded with empty active flags yields no ready candidate. Unknown/error
  states or nonempty flags in that state still raise. Idle/active behavior is
  unchanged; notLoaded never supplies registration/admission authority.
- Existing _bootstrap rechecks native children and fresh metadata using its
  original Budget. Ready transitions notLoaded->idle and ->active pass; permanent
  notLoaded exhausts the same budget. No timeout reset, inference/prompt/thread
  creation, native feature/config change or fallback.
- Git diff confirms api.py/runtime.py/handoff.py/launch.py unchanged. Ordinary
  live probe independently refuses notLoaded/unknown; API.queue refuses before
  enqueue. Handoff's existing first/after root None checks still refuse before
  successor acceptance. Readiness is therefore a private startup wait outcome,
  not weaker live availability or a newly active writer/owner.
- No Core/public interface, dependency, optional activation, history origin,
  native endpoint/peer, writer lock, receipt/finalizer or ownership CAS changes.
  The correction addresses this captured5da readiness state only. It does not
  reconstruct the old8fa/97ec refusal or guarantee eventual native readiness.

Checks use fresh private fake homes/UDS and literal Python child fixtures. Native
Codex/Claude/version/help calls0 and no owner native config/history/socket access.
The portable Linux container is not a native replay. Product code is unmodified
by reviewer; root LICENSE, owner AGENTS.md and peer changes preserved.

Next gates remain the corrected exact full matrix/build/installed package and
new source/wheel/capsule/observer/bootstrap preflight before any coordinated
native execution. Preserve original failures and bounded4views/6USER/12HTTP,
95/103/120 with27startup observation if that objective is reused by manager.
No native clearance, automatic retry or broader scope follows from this scoped
source/portable verdict; full TASK-011 acceptance stays pending actual evidence.
