# History synchronization

## R1 - Source and policy

Use xhluca/session-migrate as the source reference for neutral events, readers, writers, validation, loss accounting and test approach. Pin the reviewed upstream revision. Preserve its MIT copyright and license in copied or adapted substantial code; identify provenance and modifications. Do not copy proprietary harness code. No LLM inference or background Keeper. Common history MUST be enabled automatically by normal managed `run`, including an existing configured target without history/index.json. Explicit `sync` also enables it. Configuration, check, run --print and sync --dry-run do not enable or write history. Direct-native callbacks retain their enabled-target rule; they do not enable storage merely because a native hook fires. Follow R5 for lazy checkpoints and normal managed final sync; add no background Keeper, new CLI option or environment variable. Native transcripts remain untouched. Document that a resumed cloud harness can submit historical content to its provider; retain existing structured transfer warnings and available diagnostics under the quiet-warning policy in FEATURE-003 R6. No automatic redaction promise.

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
Persistent history remains trackable through explicit inclusion despite the default generated ignore rules (FEATURE-006 R1); no automatic Git operation, untracking or deletion is introduced.

## R3 - Portable event model

Model selection and model configuration are not part of portable history.
Transfer conversation content needed to continue the context. The user selects
the receiving harness's model at launch, independently of the source harness
or previous model. Import must not restore or override that selection. Any
model fields required by a native receiving format are adapter-local runtime
initialization from that receiving launch, not portable events or source
configuration carried between harnesses.

Adopt the upstream validated event model where practical; define and document a versioned serialization mapping before implementation. At minimum preserve ordered user/assistant text, linked completed tool calls and results, supported images and compatible compaction summaries. Each record has stable canonical event identity and source provenance (harness, native session, native event identity or validated cursor). Preserve repeated identical text as separate events. Do not migrate private/signed reasoning, auth stores, pending approvals, shell state, caches or runtime configuration. Record omitted/transformed event counts and reasons without content. Preserve source files for unsupported content. Do not claim lossless migration.

### Pi v3 context-edit control records

Recognize legitimate context_edit records as typed native tree entries, not a malformed session header. Validate required IDs/parents/timestamps, prior editable target and selected compaction-aware branch before projection. The observed supported minimal case is replacement=null targeting an earlier assistant error message whose content is empty and contributes no canonical text/tool/image event. Preserve physical prefix/cursor/provenance and canonical events, and report the unrepresented control through existing loss/omission accounting; never rewrite the native file or earlier canonical events.

A context edit changing nonempty semantic content, unsupported replacement/target, unknown control type, orphan/duplicate link or divergence remains a precise named history refusal until its mapping is separately approved. Do not silently ignore arbitrary edits, choose a file-tail leaf, reset a cursor or invent a new SID to bypass the conflict. Repeated checkpoint/resume of the supported case must be idempotent and retain previous canonical content. New diagnostics identify the actual unsupported record/precondition without printing private content.

## R4 - Index and transaction

Keep a versioned portable index for canonical revision, source/event provenance,
projection boundaries, segments and content-free loss counters. Keep native
paths, cursors, receiving profiles, process identity and incomplete-import
metadata in ignored local state, not shared history. Source session IDs in a
Git snapshot are provenance, not receiving-machine liveness or resume authority.

Use atomic writes and one target/history lock with durable, recoverable ordering.
Detect incomplete records and uncommitted tails without discarding published
canonical conversation. Retain only recovery metadata needed for these real
publication/import failure cases; no enrollment transaction or duplicate proof
ledger is required. Document the serialization mapping before code changes.
Existing valid portable history remains readable with stable event IDs and
loss/projection information. Do not rewrite canonical JSONL or Git history to
simplify local metadata; previews perform no conversion.

Maintain local source bindings needed for saved native sessions, not only the
current harness. Validate the already imported canonical prefix and cursor so
re-exported context is not duplicated. A normal appended native suffix after an
import is new conversation to checkpoint, not a malformed sealed whole file.
Rewind, changed required prefix, unsupported compaction or divergent continuation
requires a clear conflict unless the adapter can establish continuity. Determine
current writer activity independently through native process/session observations.
Do not declare a writer active/unknown solely because an import grew.

Publish import completion only after actual native creation/readback. Reuse the
same verified materialization for unchanged context. An ambiguous interrupted
import must not be repeated blindly: recover its identified candidate or return
a clear conflict/uncertainty without loss. Keep this no-duplicate recovery; do
not replace it with timestamps, text equality or a new automatic repair service.

## R5 - Direction and run

sync without --harness checkpoints the current/latest saved source. With a
receiving harness, first checkpoint the inactive source, then materialize the
latest common conversation if necessary. Up-to-date same-session synchronization
is a no-op. A stale receiving session becomes a new native session; never rewrite
an existing native transcript/database. Preserve explicit --session selection,
structured direction/source/destination/revision/count/loss results and strict
read-only --dry-run. Corrupt or divergent history fails clearly, never as empty.

Normal run configures the selected harness, enables common history and performs
this same checkpoint/resume/switch operation. On a normal managed foreground
exit, checkpoint completed native conversation after the child exits, then stop
its captured original workers even if checkpoint fails. A valid zero-turn native
session may have no conversation file: treat verified empty history as zero
added events and successful exit, not a failed mandatory transcript read. Known
lost/corrupt nonempty history remains an error. Do not manufacture a model turn.

Do bulk history work on explicit sync, before managed resume/switch and after
normal managed exit. Native SessionStart/SessionEnd callbacks must not perform
bulk read/import/export or block ordinary TUI input. They do lightweight
registration/owned-worker stop under FEATURE-006. Existing enabled-target
completed-turn checkpoints may remain only where a native integration offers
that small supported callback without disrupting input; no background history
observer or timer is added. Ordinary direct-native exit without a verified
checkpoint is documented: explicit sync or the next managed run checkpoints
retained native history. Abrupt death cannot promise all displayed turns persisted.

A valid Git history snapshot received without local bindings must materialize a
new local native session using the receiving launch directory/home/profile and
user-selected model. No remote process query, copied profile or manual export/
import is required. Never silently start empty when conversation exists. Shared
metadata excludes machine paths, endpoints, processes and model selection; do
not rewrite paths inside user content. The owner stops A before commit/push,
pulls on B, then runs the chosen harness. Automatic Git operations, live shared
writers and divergent cross-computer merging remain excluded.

For an existing local source, use native process/session evidence to avoid active
writers. Positively ended local owners can be checkpointed even if their imported
transcript has normally grown or old enrollment records are absent. Preserve
validated prefix/projection/cursor continuity, ordinary lock races and incomplete
import recovery. Unknown real activity remains a clear error. Only authorized
actual history operations may invoke a scoped official CLI/backend where native
export/import requires it; probe/send/previews cannot start native services or
perform hidden initialization. Keep adapter-specific history mechanics inside
its package and verify all owned scoped processes exit.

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

