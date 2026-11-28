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
