# Source-only cold-origin options assessment

Reviewer: reviewer/1. Requested by manager/1; no implementation authorization.
Product inspected: `1fad4b6850ec965aae21be36e444fd6983d75cf7`.
Draft: `probes/TASK-013/former-context/cold-origin-options.md`, uncommitted when read.

Result: live captured-backend read is the smallest existing-interface checkpoint.
It is not full TASK-013 acceptance. No sufficient general cold-recovery route is
established by the existing durable records. The draft identifies the real gap;
its proposed state/data minimum needs the database-override qualification below.
No product/spec edits, native runs, or new policy are part of this assessment.

## Facts and existing-interface route

The private responder v1 parser requires exactly version/setup/endpoint/backend/url.
It has no durable profile locator. `native_client` obtains the original backend's
environment and managed connection file only while its exact PID/birth is live.
Native export first resolves an explicit endpoint or caller-profile service;
without the former origin, substituting the caller defaults is not recovery.

For a positively captured live backend, existing ReadHistoryRequest/Result and
NativeSession.enrollment suffice. Explicit-endpoint CLI export adds no missing
origin information; the existing direct official API avoids an extra process.
Keep missing/unverified origin uncertain. Native Service.discover is read-only;
Service.ensure and ordinary CLI export without an endpoint can start a service.
A reconnect to an already restarted managed service is a possible next bounded
implementation, but requires a saved origin and actual process/profile/SID/cursor
verification; source inspection alone does not verify that implementation.

## Minimum information, without prescribing a schema

For reconnecting to an already running replacement managed backend, the concrete
missing information is (a) the canonical native service registration file, and
(b) the effective persistent database identity, plus sufficient backend-mode
information to distinguish managed from stdio/explicit-server cases. Existing
SID/launch-directory and process/URL fields still serve their existing purposes.
The new backend PID/birth and password are obtained fresh, not saved credentials
or a revived Core activation. The service file locates a process; it does not by
itself prove the same history database. Verify the new process's actual origin.

**Data root alone is insufficient in the general pinned native behavior.** Native
`databasePath(data)` honors OPENCODE_DB (including absolute paths and `:memory:`)
and channel selection. Capture the resolved database identity or the exact small
set of inputs that derives it. A canonical effective database path can avoid
persisting redundant data-root/channel inputs for comparison. In-memory history
has no persistent cold origin. This is a source-supported limitation, not a new
public requirement or a proposal to manipulate native database contents.

If run must start a replacement backend when none exists, that is a separate
operation from read-only discovery. Merely persisting service-file/database
locators does not yet prove that the chosen CLI invocation starts in the same
native profile: config/state/data selection and service-config env overrides
must be accounted for. An implementation should demonstrate the smallest
necessary launch inputs through the existing LaunchPlan.environment mechanism;
no full environment/credential snapshot or new public setting is justified here.
This remains a candidate route, not a source-only acceptance of cold startup.

## Compatibility and import interruption

For former enrolled sessions, an adapter-private versioned responder addition
can carry noncredential origin through the existing opaque enrollment field;
no new common harness method is inherently necessary for that subset. Existing
v1 records remain useful for live reads and must not acquire invented cold
origins. Core CURRENT proof remains separate. Do not alter old owner bindings to
attach origin later. If a new format is chosen, review its actual compatibility
and equality behavior before implementing it; generic former-context ambiguity
is not solved merely by adding origin fields.

Fresh imported candidates have a separate persistence gap: SourceIdentity is
only harness/SID; record_import_result stores source/losses/verified and boundary
is in the pending intent. WriteHistoryResult.session is available for immediate
readback, but recovery calls read(source) after restart. No retained enrollment
necessarily exists for this not-yet-launched imported session. Existing
NativeSession.endpoints/history_path can carry transient adapter context but
are not persisted or reconstructed by this recovery path. Therefore a responder
version change alone does not solve interrupted imports. If that workflow needs
saved context, identify a minimal generic opaque read-context field in the
existing pending/projection records and request/result plumbing, with old-record
behavior explicit. Do not use cursor digests, SID encoding or a side registry as
an undocumented context store. Exact design remains for coordinated review.

## Observations versus untested cases

The recorded resume preview returned uncertain5 after the view exited while its
backend was still alive; no launch occurred. That is an observed unmet resume
case, not evidence of a cold-backend failure. No cold stop/restart, replacement
profile, missing-history attestation, or cold resume oracle ran in this review.
Bound backend death alone does not establish absence of another logical writer.
TASK-013 and its history/resume acceptance remain incomplete.

## Sources and reproduction

Read the named product functions and pending-import recovery at exact revision
above. Five local upstream files (export/import/server-connection/server-process/
client effect service) match SHA256 entries in the selected-native-source manifest
at native pin `0fd7e2829449b052abf0078666669302923d77af`.
Additional pinned primary sources inspected directly:

- [Native database path](https://github.com/anomalyco/opencode/blob/0fd7e2829449b052abf0078666669302923d77af/packages/cli/src/database-path.ts)
- [Native XDG roots](https://github.com/anomalyco/opencode/blob/0fd7e2829449b052abf0078666669302923d77af/packages/util/src/global-roots.ts)
- [Native global paths](https://github.com/anomalyco/opencode/blob/0fd7e2829449b052abf0078666669302923d77af/packages/util/src/global.ts)
- [Native service configuration](https://github.com/anomalyco/opencode/blob/0fd7e2829449b052abf0078666669302923d77af/packages/cli/src/services/service-config.ts)

Requirements: FEATURE-005 R4/R5/R7, FEATURE-009 R1/R2 and approved CHANGE-004.
No tests/build needed for this source-only assessment; live-bound read verification
is separate. Owner AGENTS.md/LICENSE and developer's uncommitted draft preserved.

## Concrete proposal assessment (602c19d)

Source-only follow-up requested by manager/1 and developer/1. Assessed
former-context/cold-origin-proposal.md at602c19d against existing source and
pinned native sources. No product/schema/interface edits or native experiment.

Result: bounded reconnect plus durable import/read-context proposal has no
identified material conflict with FEATURE-005 R4/R5/R7, FEATURE-009 R1/R2 or
CHANGE-004 D4, subject to the boundaries below. It is ready for a **scoped owner
decision**, not implementation authorization or proof of feasibility of all
cold-start behavior. Do not describe this as completing cold recovery/resume.

### Concrete subset for decision

1. Versioned adapter-private origin for managed persistent history; retain exact
   native service-file locator and effective database identity with mode. Capture
   from the positively verified backend, obtain replacement credentials fresh,
   and compare actual replacement UID/process birth/version/URL/profile/database
   before and after official API read under the existing deadline. `:memory:`
   remains live-instance-only. No inferred origin for old records.
2. Private responder v2 with exact v1 live behavior preserved. Common code keeps
   it opaque; no new enrollment authority or changed CURRENT/cleanup semantics.
3. Optional opaque history_context through NativeSession, pending candidate and
   checkpoint, preserving it across initial readback, recovery and completion.
   Harness/SID stay separate. Include adapter-bound import-prefix cursor and
   projection receipt so a later read can prove its projection. This addresses
   an actual missing input to current recover/read/verify_import, not a new
   migration mechanism. Malformed provided context cannot become absent/default.
   Old absent fields remain None and continue current behavior; new fields are
   not readable by the existing strict old binary. Omit absent fields on disk
   for old-shaped records; establish the exact parser/version compatibility in
   the approved design rather than claiming downgrade support.
4. Reconnect only to an already-running, verified matching managed replacement.
   No implicit ensure/start from probe, read, preview or planning. No backend
   death-as-no-writer rule. Public native writes remain gated on complete
   projection/recovery/activity behavior and actual verification, not merely
   adding context fields.

### Keep implementation scope explicit

The proposed data_directory can distinguish the native data profile when an
absolute OPENCODE_DB lies outside it. A concrete read/profile validation can
justify retaining that value; effective database identity must not be replaced
by data-directory equality. The config_directory and LaunchRequest extension
are not demonstrated necessities for **read-only reconnect/candidate recovery**:
replacement credentials come from service_file and actual process origin is
queried, not reconstructed by spawning. They are justified candidate inputs to
saved-profile launch only if that launch subset is included and demonstrated.
Recommend deciding these launch additions separately, or explicitly listing
and proving their present operation, rather than reserving fields for future
cold startup. This is scope advice, not a new acceptance criterion or a defect
in existing product. Do not encode unnecessary full native configuration/env.

An import receipt needs the exact SID/origin plus imported cursor/boundary;
it must validate the native prefix even after later turns, return the original
projection only for that verified prefix, and preserve loss accounting. Current
complete_import already persists imported_cursor/projection separately. Reuse
those existing concepts rather than introducing another projection store or
proof protocol. Candidate-context equality and promotion into the existing
checkpoint must preserve exactly the same native locator; never retry an
unknown write. The pre-candidate crash window correctly remains unresolved.

Context routing must preserve current exact registration/proof precedence.
An optional saved checkpoint or retained origin is a read/launch locator, not
a way to repair a malformed selected binding or pick a different SID/profile.
An adapter can prove read-origin equivalence; adding v2 alone does not change
generic ambiguity handling or authorize selecting one context by recency.

### Startup facts and limit verified against primary source

The pinned native service-contender merges its env overlay after process.env;
PtyHandoff.environment preserves that overlay except its owned handoff key.
ServiceConfig.options supplies config env. Thus the draft's warning about
contradictory overlay is correct. Native default handler resolves/starts the
service before its session-existence lookup, and a missing --session can become
a freshly created session on first prompt. CLI invocation success is not a
resume oracle. Shared run currently probes/syncs before spawn; persistence does
not supply a no-running-backend read route. Absent-backend startup remains open,
not an approved hidden mutation in read or dry-run. Normal live-backend resume5
is a separate observed problem and can be source-assessed independently.

Primary sources checked at0fd7e2829449b052abf0078666669302923d77af:
[service contender](https://github.com/anomalyco/opencode/blob/0fd7e2829449b052abf0078666669302923d77af/packages/client/src/service-contender.ts),
[PTY env](https://github.com/anomalyco/opencode/blob/0fd7e2829449b052abf0078666669302923d77af/packages/client/src/pty-handoff.ts),
[default handler](https://github.com/anomalyco/opencode/blob/0fd7e2829449b052abf0078666669302923d77af/packages/cli/src/commands/handlers/default.ts),
plus service-config/global-roots/database-path previously cited. No runtime
feasibility claim follows from this source review. Owner decision/manager change
coordination precede implementation of substantial persisted/interface changes.
TASK-013 remains work/incomplete; reviewer native slot clear and checks ended.

## Approved CHANGE-006: opaque read context and alias cwd contract

Manager requested source coordination before generic guard edits. Current draft
product changes are not a submitted revision and are not accepted by this note.
The owner-approved CHANGE-006 includes captured launch directory inside the
adapter-owned opaque read context; this can support alias recovery without
another persisted generic cwd field or a native parser in common history code.

Minimal contract consistent with that approval:

- Current selected registration and any enrolled read keep their exact validated
  captured cwd and binding precedence. A saved context cannot repair missing or
  malformed selected proof, bypass an enrollment, or redirect its read.
- For a prior candidate/checkpoint without enrollment, common code may construct
  its read request with the separately persisted exact harness/SID/context while
  target.launch_directory is only the ordinary fallback location. The adapter
  must decode and validate the provided context, reconstruct the captured cwd,
  verify actual native origin/SID/location/prefix and return that verified cwd.
  A malformed/unknown supplied context is an error, never a fallback selector.
- On this specific stored-context read path, result harness/SID and context must
  round-trip exactly; resulting cwd must be a valid canonical absolute Path.
  Common code can trust the owning adapter's verified captured cwd as it trusts
  the adapter's native-history attestation. It need not parse OpenCode JSON or
  require an alias-derived caller cwd to equal a different captured native cwd.
  Opaque-string equality is a routing/continuity check only, not proof that the
  adapter actually validated origin/location/content. Adapter tests/native
  verification must demonstrate that separate obligation.
- Keep the existing strict target cwd rule for a newly returned WriteHistoryResult
  and newly requested launch. Saved recovery context does not authorize writing
  to another directory or changing LaunchRequest/cwd. Immediate fresh import
  still validates the written session before readback; candidate recovery passes
  the persisted context and checks the same original projection/prefix. Do not
  relax all calls to identity merely because some context is present.
- Preserve exact context on repeated candidate completion and checkpoint
  promotion, and use the reconstructed read context consistently in subsequent
  verify_import/inactive_import operations. Do not accidentally recheck a
  verified saved cwd against the alias's fallback cwd later in recovery.

This is a narrow generic read-result contract within approved CHANGE-006, not a
blanket removal of launch-directory identity. No extra public API/setting or
new native-context store is needed. Exact implementation remains to review.

Meaningful focused checks: persisted candidate and completed checkpoint recover
through an explicit-file alias with different fallback cwd; wrong/missing/context
mutation and harness/SID mismatch fail; a current/enrolled selected binding never
falls back to stored context; malformed provided adapter context/wrong actual
native origin/cwd fail; new-write target mismatch still fails; recovered prefix/
projection and inactive-writer proof remain required. Existing launch and
captured-cwd alias regressions must remain unchanged. No native run, product/spec
edit or implementation acceptance occurred in this source coordination; reviewer
checks ended/nativeclear.
