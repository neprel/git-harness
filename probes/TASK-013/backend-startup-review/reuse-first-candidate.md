# Reuse-first cold IO: minimum concrete candidate

Reviewer: reviewer/1. Manager-requested source coordination after7cae9d1.
No product/native experiment; CHANGE007 remains unapproved. This replaces the
assumption that a START_BACKEND interface is necessary with a smaller candidate
using existing adapter methods and upstream standalone CLI orchestration.

## 1. Resolve first guard from known writers, not a new helper's activity map

Keep existing common guard iteration, all distinct enrollment/checkpoint refs,
selected-proof precedence, lease and shared deadline. Adapt only OpenCode probe:

- For an enrolled reference, verify captured original view/backend PID+birth/
  boot/namespace. A live or unknown required view/backend does not become dead
  because its socket/API is missing. Existing reachable live backend/activity
  path remains. A known live matching replacement is queried through its actual
  origin-backed API with existing view/instance rules.
- For a persistent managed origin whose known original processes are positively
  ended, inspect that exact named native service registration read-only. A valid
  current live replacement must be checked normally; malformed/unreadable/
  mismatched/unknown registration or unknown PID staysunknown. Positive missing
  registration or valid stale registration whose named process is positively
  dead supplies 'no current registered replacement for this known origin'.
- Together, exact known writer ended + this named-origin discovery can report
  that reference inactive. This is NOT backend death alone and NOT DB-row absence.
  Context-only imported references use their named managed origin; other known
  enrolled refs are still checked independently by the common guard. A known
  standalone backend/view elsewhere in the retained refs is not hidden or skipped.
- v1/no durable origin and lost memory instance retain existing uncertainty;
  missing service file never becomes MissingHistory. Repeat ordinary guards/CAS
  before materialization/TUI as now; snapshots do not freeze future native input.

This scope is the project's known writers/registered native origin, not a claim
about every arbitrary client sharing a database. No new all-client census, native
registry or authentication layer is required. Conversely an empty active map
from a just-created standalone helper says only that helper has no drain: never
use it as the old/replacement writer proof. Implement named discovery as a small
adapter-private result distinguishing positive absence/dead from unreadable/
unknown; do not collapse all origin.connect exceptions into inactive.

The above combined negative-discovery rule must be made explicit in revised
CHANGE007/006 interpretation before code; do not silently reverse prior
v1-dead/no-origin uncertainty. It is the concrete first-guard solution to assess,
not an indefinite requirement to detect unregistered clients.

## 2. Reuse existing read/write methods for bounded cold CLI operations

Once known-writer/origin checks permit cold access, adapt upstream conversion.py
load_opencode_session/_invoke_opencode_export/_invoke_opencode_import and official
re-export verification. Use existing codec/NativeCursor/imported-prefix/projection/
loss and durable candidate recovery, not the entire migrator/catalog framework.
Prefer existing live API when verified; cold fallback only for positively ended/
absent named backend, never for live-unreachable/unknown/wrong-origin API failure.

Bind helper to the exact intended persistent database explicitly (canonical
OPENCODE_DB plus verified native profile inputs), not arbitrary caller defaults.
Standalone bypasses managed ServiceConfig.options env overlay, but normal receiving
TUI startup may apply it: before write/launch require intended saved/requested
origin to agree with that receiving profile/mode. Fail mismatches, never silently
launch a missing SID in another database. Use existing registration_path/SID and
validated checkpoint/enrollment context inside adapter for pure launch validation;
no speculative profile fields or LaunchRequest addition is necessary merely to
locate existing data. Do not create an authority substitute from a copied context.

Fresh cold write must establish its intended effective DB from supported pinned
native routing (or exact known origin), import one newSID, check explicit success
and re-export sameSID/native prefix, then encode the SAME origin/cwd/importedcursor/
projection receipt before returning WriteHistoryResult. The current reader should
use CLI when that persisted origin has no backend, rather than insisting every
receipt remains reachable only through origin.connect. Unknown import outcome
keeps current no-retry pending behavior. A new standalone :memory: store cannot
carry a materialization across subprocess exit; do not claim a persistent receipt
or fallback for that case. Existing live memory API behavior stays unchanged.

CLI nonzero/export failure alone is not the exact typed MissingHistory attestation
already verified on HTTP. Preserve unknown until a specific native CLI absence
result or a justified pinned readonly metadata attestation is separately verified.
Upstream throws a generic export failure, not a ready MissingHistory oracle.
That remaining cold-deleted-SID case does not require assuming a new common
backend-start operation; scope it honestly, reuse current live typed absence and
prior canonical recovery where evidence permits. Do not invent a private DB writer.

## 3. Preview: one small request field or an explicit policy change

To preserve current no-change dry-run semantics, append defaulted
`ReadHistoryRequest.dry_run: bool = False` and propagate existing SyncRequest.dry_run
(the actual run path already differs from run--print there). Existing adapters can
ignore it when their reads are non-mutating. OpenCode cold read returns uncertain
before launching any helper when dry_run=True; existing live API preview stays as
is. WriteHistoryRequest already has dry_run and shared preview does not call the
writer. This is a small explicit intent field, not a new operation/lifecycle phase
or hidden environment authorization. No change to pure LaunchRequest/LaunchPlan.

Alternatively owner could adopt upstream's dry-run policy: no import/manifest
publication, but ordinary native initialization allowed. Then no new read flag is
needed for that distinction. This changes FEATURE005 R5/current approved006
semantics and must be stated explicitly, not called 'no changes'. Recommended
minimum preserves strict preview via the field above, plus a narrow006 exception
allowing owned temporary native helpers for actual read/import only. Probe/send
remain non-starting under original requirements.

## Demonstrated native initialization and lifetime

Independent pinned source supplement native-standalone/manifest.json verifies5
files against exact native tree. util/global.ts acquire mkdir's native directories;
core/database/database.ts applies WAL/checkpoint/sidecar permission work;
database/migration.ts can CREATE/INSERT migration state and run pending migrations.
So export/standalone initialization is not universally filesystem-read-only.
execution.ts explicitly defines active executions owned by this process; this
confirms the helper-map limitation without expanding the product threat model.
Standalone.start's stdio pipe/Effect scope owns backend lifetime and bypasses
managed ensure/config.env. Reuse that existing lifecycle, prove child completion,
not a new persistent daemon or arbitrary shared startup hook.

## Necessary decisions, not extra criteria

Revise CHANGE007 toward (1) combined known-writer/named-origin offline discovery,
(2) approved006 actual-read/import temporary-helper exception, (3) strict preview
read flag versus upstream initialization policy, (4) deterministic origin and
receipt fallback/receiving-profile match. Original live-owner/unknown/context/
writer/prefix/no-duplicate protections remain. No START_BACKEND assumed and no
arbitrary-client census or unrelated-profile auto-start. Source-only feasibility
is not implementation/native acceptance; concrete code/selected-gap proof follows
owner decision under the existing change process.

No product/current-spec edits or native/SIP/socket/network experiment (only public
source downloads), no new agents/framework/dependency. Task remainswork/incomplete;
all source checks ended/nativeclear, owner LICENSE/AGENTS/peer changes preserved.

## Developer candidate/view semantics follow-up (fd56095)

Latest concrete candidate is consistent with the bounded source assessment.
Clarify 'ended view' above: exact positively REVOKED activation can satisfy that
part even when its TUI process is still live, as under existing view rules. Do
not unnecessarily require every old TUI OS process to exit. CURRENT/unknown
still block, and positive revocation alone is never backend inactivity. Known
backend end plus positive named-origin absent/dead replacement evidence remains
a separate conjunction; current live replacement uses actual activity checks.
No generic discover(undefined) or arbitrary-client census shortcut.

A private CLI/storage receipt should describe verified persistent storage/profile
and prefix/projection, not pretend an actual managed backend was captured when
only a scoped child ran. Existing managed contexts remain valid; future native
init must create its own real owner binding. Receipt-version/source-routing
clarification belongs in revised owner-reviewed scope, without common profile
fields or fabricated PID. CLI error remains uncertain until independently
justified absence handling. Existing canonical registration_path is sufficient
for adapter launch's lookup of validated saved/current/checkpoint context; do
not weaken selected proof precedence. This confirms the concrete reuse-first
candidate, not implementation approval. CHANGE007 awaits revision/owner decision;
no product/native campaign and reviewer checks ended/nativeclear.
