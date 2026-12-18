# History synchronization

## R1 - Source and policy

Use xhluca/session-migrate as the source reference for neutral events, readers, writers, validation, loss accounting and test approach. Pin the reviewed upstream revision. Preserve its MIT copyright and license in copied or adapted substantial code; identify provenance and modifications. Do not copy proprietary harness code. No LLM inference or background Keeper. Common history MUST be enabled automatically by normal managed `run`, including an existing configured target without history/index.json. Explicit `sync` also enables it. Configuration, check, run --print and sync --dry-run do not enable or write history. Direct-native callbacks retain their enabled-target rule; they do not enable storage merely because a native hook fires. Reuse existing lifecycle checkpoints and guarded final sync; add no background Keeper, new CLI option or environment variable. Native transcripts remain untouched. Document that a resumed cloud harness can submit historical content to its provider; retain existing structured transfer warnings and available diagnostics under the quiet-warning policy in FEATURE-003 R6. No automatic redaction promise.

Adapt code, ideas and verified approaches into Git Harness. Do not require,
import or invoke session-migrate at runtime. Native CLI import/export remains
inside each owning adapter.

## R2 - Storage

Use history/ beside the configured registration file. UTF-8 JSONL, LF, deterministic JSON serialization, one complete event per line. Use daily UTC rotation and maximum segment size 256 KiB by default. Environment `GIT_HARNESS_HISTORY_MAX_SIZE` default `256K`; K/M mean powers of 1024, positive integer bytes also accepted. Use filenames YYYY-MM-DD.NNN.jsonl, ordered lexically by date and numeric sequence (pad to at least 3 digits; sort sequence numerically). Date is UTC publication date, not untrusted event timestamp. Rotate before appending an event that exceeds limit or when date changes. Never split event; an oversized event can occupy a larger file. No compression, pruning or automatic deletion. Retain all portable records. Append only; closed segments immutable. Handle clock rollback without reordering history (use index ordering or reject unsafe rotation). Git friendly, no automatic commit. Smaller segments do not limit total Git size or model context.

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

Preserve optional opaque history_context in pending native import candidates and
session checkpoints, including readback, interruption recovery and promotion.
A checkpoint with absent context must not erase a validated captured non-null
context; disagreeing known contexts stay unknown. Common code preserves native
context without parsing it and checks every required retained writer.
Absent context remains None and is omitted on disk; malformed provided context
must not fall back to caller defaults. Old strict binaries need not read extended
records. Bind imported context to the existing native-prefix cursor/projection
receipt and loss accounting. Verify that prefix before returning its projection,
including after later turns. A known uncertain import is never repeated blindly.
Exact selected binding/proof validation takes precedence over stored context;
context cannot repair a missing selected proof or revive an activation. Keep new
write/launch identity strict. Former reads may use verified captured context;
check every distinct required retained writer rather than discarding by SID.

## R5 - Direction and run

`sync` with no harness checkpoints current/last native session into history. `sync --harness H` first checkpoints authoritative source, then materializes latest history for H if necessary. If same session is up to date, no-op. If target native session is older, create a new native session; do not rewrite existing native transcript/database. If native history is missing and a valid canonical copy exists, materialize a new session with explicit result. If no history exists, report no history; do not invent content. If independently extended histories diverge, fail with conflict. Do not materialize into an active session or switch while another writer is active. Explicit --session identifies the requested native session; reject unrelated history unless deliberately initialized as the first source. --dry-run makes no changes. JSON result includes direction, source/target harness and ID, revision, added count, omission counters and warnings. Update destination mapping only after verified import; do not change current harness until init confirms launch. Repeated sync without changes must reuse the already verified materialization. Normal `run` enables common history by default and performs the existing synchronization before launch or a switch, including recovery after failed shutdown; a separate manual sync is not required. A fresh target creates empty canonical storage without inventing native history; verified registration establishes the actual source. Repeated unchanged synchronization reuses the validated session and appends no duplicate events. Preserve previous canonical data and all source/cursor/owner/transaction guards; never silently start fresh or discard context. For Codex, apply the inactive empty-session exception in FEATURE-007 R1. Shutdown sync is best effort; always attempt stop within hook budget. Do not use timestamps alone for direction.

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

