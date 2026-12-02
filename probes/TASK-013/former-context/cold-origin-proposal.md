# Cold origin and interrupted import: proposal for coordination

Status: source-supported proposal only. No schema/interface/product edits are
authorized by this file. Manager coordinates substantial changes; reviewer
assesses them; owner approval precedes implementation. Current live reader
`1fad4b6` and native proof at `a184b55` remain independent.

## Decision requested

Approve a bounded addition that retains the native history origin, reconnects
to an already-running verified replacement managed backend, and keeps imported
candidate context across interruption. This closes concrete information gaps;
it does not by itself complete cold startup or TASK-013. Request a separate
startup decision only after the source conditions below have a native proof.
No public option, side registry, daemon, credential snapshot or new dependency.

## Proposed behavior

An enrolled or imported native history can be read through a replacement native
managed service only after its saved origin matches the actual service process,
profile and effective database, and official SID/export/cursor validation passes.
A failed lookup/HTTP404 is still uncertain, not proof of absence. Old Core tokens
remain revoked; reconnect grants no CURRENT authority. Normal registration and
all former-writer checks remain. Equivalent native origins may be proved by the
owning adapter; differing or unproved contexts are not chosen by timestamp.

If no verified backend exists, ordinary read/dry-run/launch planning does not
start one or substitute caller defaults. Missing origin on an old record retains
its current live-only behavior. The full native cold-restoration acceptance item
therefore remains open until a verified startup/read route is approved.

## Exact proposed private origin

For the pinned Linux managed-service route, use an adapter-private versioned
value with exactly these fields (names proposed, not current requirements):

```
version: 1
mode: "managed"
service_file: canonical absolute native state registration filename
database: canonical absolute effective database path, or ":memory:"
```

service_file binds the actual native registration file; its parent supplies the
pinned Global.state directory. Effective database distinguishes OPENCODE_DB and
channel behavior. Data/config roots are not needed by this bounded reconnect
operation and are not proposed persisted fields. None is a credential. Capture from the verified
live backend's actual environment, not the caller. Resolve effective roots and
database with the pinned native rules; reject unresolved/relative origin inputs.
An in-memory origin is live-only; never map it to a file or claim persistent
cold history. Remote and stdio origin formats are not guessed by this proposal.

For enrolled sessions, add this value as `origin` in a private responder v2,
keeping existing setup/endpoint/backend/url fields and existing wire envelopes.
Accept exact v1 unchanged for live context. Never rewrite old enrollment/owner
proofs to attach guessed origin. New enrollment hashes naturally include v2;
old bindings continue to verify against their original bytes. No generic
activation parser should know OpenCode's fields.

Reconnect reads only saved service_file, gets credentials fresh in memory, and
verifies native PID/creation time/UID/version/URL and actual process mode/profile/
effective database before official session access. Recheck process identity and
origin after export within the existing deadline. Do not save the fresh password
or new process as the old Core owner. Backend death alone does not prove no
restarted logical writer; activity checks must resolve the same saved origin.

## Minimum common persistence/plumbing proposal

Add optional opaque `history_context: str | None = None` to NativeSession; no
new harness methods or LaunchRequest addition for this bounded operation. The adapter owns encoding/validation and
must return only noncredential context. For OpenCode it serializes the origin
above plus the captured canonical launch_directory needed to reconstruct a
former/imported read. The exact adapter wrapper is version1, origin,
launch_directory and optional import_receipt. The receipt contains the existing
serialized ProjectionBoundary and NativeCursor captured by the successful fresh
import/readback, bound to the separate native SID and origin. On later readback,
verify that exact native prefix before returning the recorded projection; an
origin alone cannot prove which canonical boundary was imported. Never infer the
projection solely from text equality or copy a requested boundary into a result. Harness/SID remain the separate SourceIdentity. Do not put
context in SID, cursor digest/branch, endpoints or history_path.

Persist the opaque value as an optional `history_context` on an existing
SessionCheckpoint and pending import candidate. Extend the corresponding exact
record parsers with this optional field, keep absent old fields as None, and
require exact candidate context equality on repeated completion. No new file or
registry. A non-null malformed/unknown context is rejected by the owning adapter,
not treated as absent and redirected to defaults. Keep old record version if the
existing optional-field compatibility rules permit; older binaries already
reject unknown exact-shape fields, so do not claim downgrade readability.

WriteHistoryResult.session supplies context before `record_import_result` writes
the verified candidate. Immediate readback uses that same NativeSession. Recovery
loads candidate context into NativeSession before `read(source)` and validates
projection/content/cursor before completing the existing import. Complete_import
carries identical context into the checkpoint; future reads receive it. Saved-profile launch plumbing is a separate decision,
not part of this bounded proposal. A known candidate with unverifiable origin remains pending; do not
repeat the native write. The preexisting crash window before a candidate result
is recorded retains unknown-outcome behavior. Existing owner/current/provenance
checks remain independent and take precedence over a locator.

Without enabled history, former enrolled sessions can obtain bounded reconnect
origin from their private responder. Existing selected-binding precedence remains:
a missing/corrupt selected binding is never repaired from a checkpoint locator.
No common launch context field is added for a future startup use.

## Existing CLI startup feasibility and unresolved boundary

Pinned native Global uses XDG roots and OPENCODE_CONFIG_DIR; databasePath also
honors OPENCODE_DB and channel selection. Existing LaunchPlan.environment can
copy the current caller environment and set XDG_STATE_HOME, XDG_DATA_HOME,
OPENCODE_CONFIG_DIR and absolute OPENCODE_DB if a later approved startup operation
requires verified roots (derive XDG parent only after checking the exact pinned
app suffix). The bounded origin proposed above intentionally does not reserve
data/config fields for that future operation. No full environment
or auth snapshot is necessary for this candidate. Preserve unrelated caller
variables and never print values. Current native service configuration is read
fresh from a positively established config directory if startup is later designed; do not copy its password or env map.

However, ServiceConfig.options passes its env overlay to Service.ensure, and
spawnServiceContender merges that overlay after inherited process.env. Thus a
LaunchPlan.environment override alone cannot defeat a contradictory current
service-config env. Before claiming startup, determine the effective profile
under that native overlay and require it to match the saved origin, or establish
a smaller native-supported invocation that does so. Do not silently edit native
configuration or change the requested profile. A source-supported possibility
is normal native managed startup when its effective overlay already matches;
it is not an experiment result and is not general cold startup acceptance.

Read-only launch planning cannot call native Service.ensure. Shared run also
performs history/activity checks before the foreground spawn. Starting a backend
as a hidden side effect of ReadHistoryRequest would violate dry-run's no-change
requirement, and that request currently has no dry-run/start policy. Therefore
origin persistence alone does not close the no-running-backend route. Any change
to that ordering or an offline native read path needs a concrete reviewed design
before edits; no generic broker or new policy is proposed here. Native --session
for a missing SID creates a new session on first prompt, so never use it as proof
of successful restoration. Verify saved existence and contents first.

## Bounded verification after approval

Use isolated native profiles and fixed mock-provider steps. Prove same SID/cursor
through an actual stopped/restarted managed service with a changed PID, while
caller profile differs; wrong database/service/profile and :memory: stay uncertain.
Verify old v1 live compatibility, revoked token stays revoked, no ledger repair,
foreign writer blocks, preview causes no service start or file change. Force an
import interruption after verified candidate persistence and prove readback from
the saved origin and exactly one native write. Include old-record behavior and
existing portable parsers/launch/history regressions. No paid inference or full
native matrix is authorized by this proposal.

## Primary source basis

Official native pin: 0fd7e2829449b052abf0078666669302923d77af. Read directly:
[database-path.ts](https://github.com/anomalyco/opencode/blob/0fd7e2829449b052abf0078666669302923d77af/packages/cli/src/database-path.ts),
[global.ts](https://github.com/anomalyco/opencode/blob/0fd7e2829449b052abf0078666669302923d77af/packages/util/src/global.ts),
[global-roots.ts](https://github.com/anomalyco/opencode/blob/0fd7e2829449b052abf0078666669302923d77af/packages/util/src/global-roots.ts),
[service-config.ts](https://github.com/anomalyco/opencode/blob/0fd7e2829449b052abf0078666669302923d77af/packages/cli/src/services/service-config.ts),
[service-contender.ts](https://github.com/anomalyco/opencode/blob/0fd7e2829449b052abf0078666669302923d77af/packages/client/src/service-contender.ts),
[pty-handoff.ts](https://github.com/anomalyco/opencode/blob/0fd7e2829449b052abf0078666669302923d77af/packages/client/src/pty-handoff.ts),
[default handler](https://github.com/anomalyco/opencode/blob/0fd7e2829449b052abf0078666669302923d77af/packages/cli/src/commands/handlers/default.ts).
Existing selected native-source copies cover server-connection, server-process,
and client/effect/service. Common gap: history.py record_import_result/recover/
SessionCheckpoint; base.py existing request/result; session.py
NativeSession. [Prior independent assessment](../cold-origin-review/review.md)
qualifies the database and import recovery gaps. No native experiment supports
this proposed schema or cold-start behavior yet.

## Requirement trace and remaining work

- FEATURE-005 R4: exact native checkpoint identity and durable interrupted-import
  recovery motivate the origin/context and prefix-bound projection receipt. R7
  keeps their native interpretation in the owning package.
- FEATURE-005 R5: checkpoint last source, explicit missing-history behavior,
  no duplicate materialization, no active writer, final sync before switching,
  exact saved resume and dry-run no changes remain existing requirements. The
  proposed bounded reconnect does not relax them or satisfy absent-backend startup.
- FEATURE-009 R1/R2 and TASK-013: implement and verify real OpenCode lifecycle/
  history/resume through existing interfaces; no full compatibility claim yet.
- Approved CHANGE-004 D4: retain former logical writer references; old view
  revocation is distinct from native writer inactivity. Never revive old tokens.

Separate unfinished items: public native write_history and durable projection
readback; candidate interruption recovery; absence attestation for exact history;
normal saved resume after view exit while backend remains alive; cold backend
read/startup; macOS and full native acceptance/routes. Prior private codec/API
import/resume experiments do not satisfy their public integration acceptance.

Independent existing-interface work available while this decision is pending:
source-assess normal saved resume on the already captured live backend: combine
positive native activity with exact original-view process/lifecycle facts and
find why the current helper loss yields unknown5. Keep that observed refusal and
existing writer guards until a bounded source/native proof supports a correction.
This needs no new persisted origin or generic field and can be coordinated as a
separate existing-behavior correction. Private codec and official API import
already exist; do not duplicate them or enable public write_history until its
projection/context/recovery path is complete. No extra native campaign, test
framework or unrelated task is justified while this proposal is reviewed.

## Source-review revision

The original reviewer assessed602c19d and requested separating speculative
startup config-directory/LaunchRequest additions from the presently demonstrated
reconnect/import-recovery need. This revision removes persisted data/config roots
and LaunchRequest context from the proposed subset. Startup discussion remains
qualified feasibility, not reserved fields or implementation authority. See
[review](../cold-origin-review/review.md). Candidate equality, prefix-bound
projection and selected-binding precedence remain required. Owner decision is
still pending before any schema/interface implementation.
