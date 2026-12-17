# History synchronization

## R1 - Source and policy

Use xhluca/session-migrate as the source reference for neutral events, readers, writers, validation, loss accounting and test approach. Pin the reviewed upstream revision. Preserve its MIT copyright and license in copied or adapted substantial code; identify provenance and modifications. Do not copy proprietary harness code. No LLM inference or background Keeper. Common history MUST be enabled automatically by normal managed `run`, including an existing configured target without history/index.json. Explicit `sync` also enables it. Configuration, check, run --print and sync --dry-run do not enable or write history. Direct-native callbacks retain their enabled-target rule; they do not enable storage merely because a native hook fires. Reuse existing lifecycle checkpoints and guarded final sync; add no background Keeper, new CLI option or environment variable. Native transcripts remain untouched. Document that a resumed cloud harness can submit historical content to its provider; retain existing structured transfer warnings and available diagnostics under the quiet-warning policy in FEATURE-003 R6. No automatic redaction promise.

Adapt code, ideas and verified approaches into Git Harness. Do not require,
import or invoke session-migrate at runtime. Native CLI import/export remains
inside each owning adapter.

## R2 - Storage

Use history/ beside the configured registration file. UTF-8 JSONL, LF, deterministic JSON serialization, one complete event per line. Use daily UTC rotation and maximum segment size 256 KiB by default. Environment `GIT_HARNESS_HISTORY_MAX_SIZE` default `256K`; K/M mean powers of 1024, positive integer bytes also accepted. Use filenames YYYY-MM-DD.NNN.jsonl, ordered lexically by date and numeric sequence (pad to at least 3 digits; sort sequence numerically). Date is UTC publication date, not untrusted event timestamp. Rotate before appending an event that exceeds limit or when date changes. Never split event; an oversized event can occupy a larger file. No compression, pruning or automatic deletion. Retain all portable records. Append only; closed segments immutable. Handle clock rollback without reordering history (use index ordering or reject unsafe rotation). Git friendly, no automatic commit. Smaller segments do not limit total Git size or model context.

Shared history MUST be sufficient to continue the conversation after a Git
commit/push/pull between computers and harnesses. Keep event content, event IDs,
order, source provenance, projection boundaries and loss accounting portable.
Newly written shared metadata MUST NOT contain absolute native home, project,
session-file or database paths, local sockets, PIDs, boot identity, native profile
configuration or model selection. Prefer omitting redundant location hints; any
necessary project location hint MUST be relative to a verified project anchor.
Do not rewrite paths inside user/tool conversation content or old Git commits.
Persistent history remains trackable; no automatic Git operation is introduced.

## R3 - Portable event model

Model selection and model configuration are not part of portable history.
Transfer conversation content needed to continue the context. The user selects
the receiving harness's model at launch, independently of the source harness
or previous model. Import must not restore or override that selection. Any
model fields required by a native receiving format are adapter-local runtime
initialization from that receiving launch, not portable events or source
configuration carried between harnesses.

Adopt the upstream validated event model where practical; define and document a versioned serialization mapping before implementation. At minimum preserve ordered user/assistant text, linked completed tool calls and results, supported images and compatible compaction summaries. Each record has stable canonical event identity and source provenance (harness, native session, native event identity or validated cursor). Preserve repeated identical text as separate events. Do not migrate private/signed reasoning, auth stores, pending approvals, shell state, caches or runtime configuration. Record omitted/transformed event counts and reasons without content. Preserve source files for unsupported content. Do not claim lossless migration.

## R4 - Index and transaction

index.json contains version, canonical revision, active source harness/session, per-session imported boundary and validated native cursor, segment publication metadata if necessary, and content-free loss counters. A checkpoint binds to exact native session identity, not merely harness or event count. Track canonical-to-native projection boundary, including omitted events; a re-export of imported content is not new history. Use durable staged writes under one target/history lock; publish index only after data is durable. Recovery must detect uncommitted tails, incomplete records and incomplete native imports without duplicating events or clobbering source. Never guess based on timestamps or text equality. If cursor validation fails due to rewind, branch, compaction or transcript replacement, stop with conflict unless adapter can prove continuity. Keep one authoritative writer for the logical history.

Separate portable conversation/projection metadata from machine-local native
bindings. Use the existing history runtime/checkpoint/import persistence boundary,
under its existing lease and ignored runtime directory. Do not add a registry,
service, background observer, dependency, public option or transfer command.
Native origins, opaque history_context, native lookup cursors, process/owner proofs
and pending import receipts needed for local operations remain machine-local.
Portable source session/event IDs identify provenance; they do not grant authority
to resume or inspect processes on the receiving computer. Preserve portable
canonical-to-native event boundaries and loss accounting without requiring the
remote native files. Common code treats native context as opaque and each adapter
validates its own exact local origin.

Retain bindings for every required local checkpoint/import, including older saved
sessions and ownerless pending imports; do not replace them with only the latest
per-harness owner slot. Preserve known context when a later local checkpoint omits
it, reject disagreeing known contexts, verify local native prefixes, and never
repeat an uncertain local import blindly. Missing or copied proof cannot revive
an owner or authorize a stale callback.

Document a versioned index/local-record serialization mapping before source
implementation. Read valid existing version1 history without losing events,
provenance or usable local bindings. On a normal writing operation, separate its
machine-local metadata under the existing history transaction/lease without
rewriting canonical JSONL or Git history; previews perform no conversion. Publish
shared/local metadata durably with recoverable consistency and retain exact local
native validation. Reject malformed or incomplete history with a clear command
error rather than treating it as empty. Existing strict older clients may reject
the new format; add no compatibility wrapper or migration command.

## R5 - Direction and run

`sync` with no harness checkpoints current/last native session into history. `sync --harness H` first checkpoints authoritative source, then materializes latest history for H if necessary. If same session is up to date, no-op. If target native session is older, create a new native session; do not rewrite existing native transcript/database. If native history is missing and a valid canonical copy exists, materialize a new session with explicit result. If no history exists, report no history; do not invent content. If independently extended histories diverge, fail with conflict. Do not materialize into an active session or switch while another writer is active. Explicit --session identifies the requested native session; reject unrelated history unless deliberately initialized as the first source. --dry-run makes no changes. JSON result includes direction, source/target harness and ID, revision, added count, omission counters and warnings. Update destination mapping only after verified import; do not change current harness until init confirms launch. Repeated sync without changes must reuse the already verified materialization. Normal `run` enables common history by default and performs the existing synchronization before launch or a switch, including recovery after failed shutdown; a separate manual sync is not required. A fresh target creates empty canonical storage without inventing native history; verified registration establishes the actual source. Repeated unchanged synchronization reuses the validated session and appends no duplicate events. Preserve previous canonical data and all source/cursor/owner/transaction guards; never silently start fresh or discard context. For Codex, apply the inactive empty-session exception in FEATURE-007 R1. Shutdown sync is best effort; always attempt stop within hook budget. Do not use timestamps alone for direction.

For a valid shared snapshot with no receiving-machine native binding, normal run
MUST materialize its conversation into a new verified local native session using
the current target/launch directory and selected default/custom native profile.
This applies to the same or a different receiving harness. Do not require a manual
sync, export/import, remote process query, remote shutdown proof, copied native
profile, authentication file or restoration of the source model. Never silently
start with empty context when the snapshot contains conversation. Update the
receiving descriptor only through verified local registration; keep remote IDs
as provenance rather than local session authority. Repeated unchanged local runs
reuse the validated receiving materialization instead of importing it again.

If an exact receiving local binding exists, use the existing guarded local
checkpoint/resume path. Conflicting or unknown local activity, changed native
prefixes and unresolved local imports retain their clear failure/recovery behavior.
Do not require B to recreate A's local bindings or inspect A's native files before
continuing the validated snapshot. The owner workflow ends A normally before
commit/push; B need not contact A to prove that exit. A later independent change
on A cannot mutate B's fixed Git snapshot. Concurrent mutation of one live shared
store and automatic merging of divergent continued histories are outside scope.
Never erase or reseal an existing uncertain owner import as a portability repair.

For actual authorized history operations, an owning adapter may use a bounded
official CLI with a temporary scoped backend, adapting the verified upstream
approach. Preserve exact native origin, database, SID, version, prefix and process
cleanup checks. Do not add a persistent service or hidden startup to probe/send.
Strict previews cannot run native initialization that creates directories, WAL
state or migrations; report uncertainty if cold reading requires such changes.
Keep ordinary foreground harness startup and final Core guards unchanged.

Inactivity for each known reference requires its existing view/local-owner rules
plus independent backend evidence. Positively ended known backend processes and
positive absence/death of the exact origin's registered replacement can establish
backend inactivity. Unknown discovery is not absence; a temporary helper's empty
activity map does not prove another writer inactive. Live verified replacements
use fresh native activity checks. No arbitrary client census is required.

## R6 - Verification

Verify the portable Git handoff with independent checkout roots and native homes:
normal source exit/checkpoint, commit/push to a local synthetic Git remote, clone
or pull into the receiving root, then actual Core run with the chosen harness.
Exclude all ignored local runtime/native state from the transferred files. Prove
receiving prior conversation, one new mocked turn and one canonical suffix with
no duplicate imported events. Cover each adapter's portable export and local
import boundary; reuse existing common-model and shared-cycle evidence rather
than introducing another all-pairs native matrix. Use isolated Linux Docker and
hosted macOS native tooling with local mock endpoints, never owner profiles or
paid inference. Synthetic tests cover same-harness/different-machine continuation,
changed checkout/HOME, default/custom profiles and registration names, valid legacy
metadata reading, local resume/no-op, interrupted metadata publication/import,
conflicting local writer and divergent history. Read-only previews must leave
both portable and local stores unchanged. Inspect newly written shared metadata
for machine-specific origin paths without redacting paths in conversation content.

Test all 20 ordered source/destination combinations through actual Core and
owning adapter codecs with synthetic native fixtures and independent target
parsing. Cover direction, projection, provenance, identical messages, large
records, rotation, compaction, interrupted publication, recovery/no-op and no
duplicates. Compare portable content, linked tool IDs and explicit loss counters.

For each adapter, native evidence must prove export/import through the common
model, receiving prior context, a new completed mocked turn and correct exported
suffix. Reuse accepted current-version/mode evidence where it proves these
requirements. Execute one real Core sync/run/switch cycle through all five
harnesses and back to the first, checking native prior context/new turn/exported
suffix at each of its five switches, prefix/provenance/losses and no duplicates.
Use Codex -> Claude -> OpenCode -> Pi -> Antigravity -> Codex. Do not substitute
manually prepared destination files or relabel this cycle as 20 native pair runs.
Add a native pair only for a concrete unresolved integration issue. Keep existing
lifecycle, queue, nested, cleanup, event and transaction-fault verification at its
appropriate boundary. Use isolated mock endpoints, never paid inference. Do not
promise full context restoration or unchanged token costs.
## R7 - Source ownership

The shared history.py owns the portable event model, JSONL storage, rotation, index, synchronization direction, transaction recovery and conflict detection. The sync command calls these common operations. The run command uses the same operations before launch. The shared module MUST NOT parse or generate native harness formats. Each Harness implementation provides read_history and write_history. Put all adapted session-migrate native readers and writers inside the corresponding harness package. Put only harness-neutral model and validation code in the common module. Preserve applicable upstream copyright and license notices. Both native and common components exchange typed portable records and cursor results. Do not create a second native adapter registry.

