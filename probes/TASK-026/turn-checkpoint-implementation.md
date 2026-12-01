# TASK-026 owner-approved completed-turn checkpoint implementation

Owner approval70beae4b and independent spec coherence d8e2a591 update FEATURE006R3/
approved CHANGE010 FEATURE012R2. Direct ordinary agy WITHOUT running workers now
has best-effort enabled-history completed-turn durability; no separate exit-time
attempt is required, incomplete abrupt-close turn may be absent. Stop is NOT End.

Minimal owning changes only. The existing status registration saves the FIRST
Core owner/source returned by its OWN successful verified registration into the
existing per-Native view. It never reads a newer descriptor as Stop authority;
that first receipt survives empty/changed/returned IDs. The saved original owner,
source, native process/origin/generation and existing callback-pair ordering are
compared on Stop. No new registry, daemon, observer, credential store or dependency.
No floating process-birth-vs-Enter precision requirement is added.

Managed Stop is selectively merged into local config-dir/.agents/hooks.json;
other namespaces, events and user commands remain. Configure reports both files,
keeps status delegation/HOME settings, is byte-idempotent and gives the required
per-launch local configuration instruction. Parent status settings alone are not
claimed as inherited-hook discovery. No recursive nested directory writes.

Only actual pinned Native parent, associated workspace, original source,
fullyIdleTrue/noncontinuation and current original idle view are eligible. Owned
run keeps its existing separate exit finalizer. Running/unknown workers cause a
skip; no worker signal/stop is performed. Disabled history creates/enables no
store. Eligible flow reuses common synchronize(enable=False,require_owner=True,
expected_owner=FIRSTowner,expected_source=FIRSTsource) and native-parent history
environment. Hook failure is best effort/content-free; user's status stdin/stdout
and original run/worker finalizers are unchanged.

272 owning Antigravity checks PASS2.62s, including17new cases. Actual SQLite/Core
opt-in checkpoint adds2 complete events and duplicate adds0/preserves index bytes;
changed Core owner refuses without mutation. Disabled/unpaired/old/cross-source/
new-generation/returned-SID/current-busy/worker/owned-run paths do not checkpoint;
parent HOME/original expected owner+source and best-effort entry tested. Hook
namespace/event/user-command preservation and dry-run/idempotent paths pass.
Ruff/format pass17owning files. These are isolated source/Core checks, not actual
Native turn durability or regular/nested hook discovery claims.

Original source review, fresh installed package and actual current-runtime Native
proof next. Source-only reusable suite WIP is separate/unsubmitted and will prove
real regular/nested hook/disabled/enabled/repeat behavior without a new inference
or common matrix. Current capabilities remain CONFIGURE-only; root LICENSE intact.
No fullTASK026, actual-auto-compaction identity or route/hosted acceptance claim.

## Independent source component acceptance — reviewer/1

Accepted source component150f9c8b against owner decision70beae4b/spec reviewd8e2a591.
Isolated snapshot /tmp/git-harness-review-checkpoint-150f9c8b/works matches all367
tracked product files byte-for-byte.272 owning checks pass3.65s; Ruff passes and
17files are formatted. Tests include actual common sync with generated SQLite:
first append2, repeated append0/indexbytes unchanged, replaced Core owner refuses
without mutation. Disabled/ineligible/unpaired/source-generation/current-busy/
worker/owned-run cases and selective hook configuration pass.

Source trace confirms capture consumes only its own successful register result,
verifies native process/runtime/source and saves FIRST binding in the existing
view. Subsequent views carry it unchanged; Stop does not adopt latest descriptor.
Verified actual parent HOME/cwd, fullyIdle/noncontinuation, callback ordering,
originalgeneration/currentidle and no live/unknown worker precede the guarded
common synchronize(enable=False,require_owner=True,expected_owner/source) call.
Common expected-owner/source guards remain authoritative during publication.
No new registry/process/dependency or common lifecycle/storage/delivery change;
existing owned-run/worker exit finalizers and CONFIGURE-only staging unchanged.
Local hook merge preserves other namespaces/events/usercommands, dry-run and
idempotence; native HOME and delegated status remain preserved. Documentation
marks this lifecycle integration as undergoing independent verification.

This is source/Core-test acceptance only. Installed hook dispatch/discovery in
regular/nested actual Native launches, completed-turn durability and repeat/
disabled behavior still require current-runtime evidence. Reusable native-suite
WIP is separate and unreviewed; no fullTASK026/platform/capability promotion.
[Independent evidence](review-turn-checkpoint-implementation.json). Reviewer
Native executions0; no product/owner AGENTS/LICENSE or peer edits.
