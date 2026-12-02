# Cold native origin: source-only options, not implementation authorization

Existing history/resume acceptance remains unmet when the captured backend is
gone or an imported candidate has no durable context. No new schema/interface is
implemented here. Live captured-backend export is independent and can proceed.

## Verified source facts

At official pin0fd7e2829449b052abf0078666669302923d77af:

- [session export](https://github.com/anomalyco/opencode/blob/0fd7e2829449b052abf0078666669302923d77af/packages/cli/src/commands/handlers/session/export.ts)
  takes a SID and calls ServerConnection.resolve before exporting. It is not an
  offline reader bound to a saved Core reference.
- [server connection](https://github.com/anomalyco/opencode/blob/0fd7e2829449b052abf0078666669302923d77af/packages/cli/src/services/server-connection.ts)
  uses an explicit server when provided; otherwise reuses/starts the native
  managed service or starts native standalone mode. Those choices use the
  command's native profile, not the former Core enrollment.
- [service configuration](https://github.com/anomalyco/opencode/blob/0fd7e2829449b052abf0078666669302923d77af/packages/cli/src/services/service-config.ts),
  [global paths](https://github.com/anomalyco/opencode/blob/0fd7e2829449b052abf0078666669302923d77af/packages/util/src/global.ts)
  and [XDG roots](https://github.com/anomalyco/opencode/blob/0fd7e2829449b052abf0078666669302923d77af/packages/util/src/global-roots.ts)
  place native connection state and stored data in native profile roots.
  Service.Info contains a current PID/URL/version and private credential.
  Managed startup can replace that instance while native history persists.
- Current private Core responder identityv1 stores the original backend PID/birth,
  URL and view witness/setup. It contains no stable native state/data origin
  locator. Captured process environment is available while that backend lives;
  after it exits there is no verified profile environment to recover from it.
- Current bound-backend-dead probe result is not an independent attestation that
  a logical SID has no restarted writer. Native backend/profile lifetime must be
  resolved before claiming cold history/resume support; no caller-profile fallback
  or backend-death-equals-no-writer assumption is authorized by these findings.

No cold restart/CLI experiment is claimed here. The actual observed public resume
preview after a dead view/live backend remains unknown5; it is a separate fact.

## Smallest source-supported choices to coordinate

1. Keep this checkpoint live-context-only: use official API export/import through
   a positively captured live backend, fail uncertain when its origin is unavailable,
   and keep cold restoration/resume incomplete. Existing native CLI export can be
   used with a verified explicit endpoint; it cannot recover an unknown profile by
   itself. This needs no new persistent/interface fields and is not full acceptance.
2. If full cold support is required now, retain the minimum noncredential native
   origin at verified capture: canonical native state connection locator and data
   origin, plus proven native backend mode where necessary. On restart, inspect
   only that native locator and verify the actual new process UID/birth/profile,
   URL/version/SID/cursor through existing official interfaces. Never revive the
   old Core token, infer CURRENT, read unrelated auth stores or use caller defaults.
   No password belongs in those records. This would change the owning private
   responder format/compatibility and needs explicit coordination before edits.

The existing native session reference fields are insufficient to distinguish all
cold origins. Fresh import candidates also need their native readback/projection
context to survive interruption; WriteHistoryResult.session is transient, while
the existing durable candidate stores SID/losses/boundary without that context.
Any required persisted candidate/interface change must be identified and reviewed
before implementation. Do not hide context in cursor digest/branch fields or
create a side registry, broker, auth framework or new public setting.

For multiple live retained contexts that differ in TUI identity, an owning adapter
may still prove shared backend/session/cursor origin using existing native data;
the generic equality checkpoint intentionally makes no such native claim. A
concrete existing-field approach should be assessed before common changes.
