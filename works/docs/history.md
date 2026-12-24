# Canonical history storage

For command parameters, JSON fields and errors, see [sync and run](cli.md#sync).

Normal managed runs checkpoint completed conversation before resume/switch and
after foreground exit through the same operation as explicit `sync`. Native
startup/shutdown callbacks register or stop original workers without bulk history
work. Existing supported completed-turn checkpoints apply only to enabled targets;
there is no background history observer. After an ordinary direct launch, use
explicit `sync` or the next managed run. Abrupt death cannot guarantee that every
displayed turn reached native storage.

A validated imported prefix may grow by normal appended native turns. Once the
captured writer is positively ended, checkpoint the suffix once while retaining
the imported projection, cursor, provenance and losses. Unknown/live writers,
modified prefixes and divergent branches remain errors. A verified fresh
zero-turn managed session may have no transcript; its normal exit succeeds without
inventing a turn. Missing previously known nonempty history remains an error at
managed exit. An uncertain import retains its identified recovery record and is
never repeated blindly.

Managed Codex `run` uses a scoped backend and remote TUI so Core can associate
the chosen target and finalize the original session. Direct ordinary Codex uses
its shared daemon for cwd registration/live native queue. Closing that TUI can
leave the thread loaded and its writer held; it neither authorizes stopping the
shared daemon nor proves the history safe to checkpoint. Observe the native
writer state and retain uncertainty; use the scoped managed route for controlled
resume/finalization. Direct End has no managed receipt for bulk checkpointing.

## Portable metadata and local checkpoints

The CHANGE-015 serialization mapping received independent review before source
implementation. Portable receiving has ordinary synthetic and isolated Native
Git-handoff evidence at commit `7f04057b65bc7162ecaa55a976bcd476487cfcd8`.
The [independent hosted qualification](../../probes/TASK-057-portable-history-continuation/reviewer-1/ci-50148134761/ATTEMPT2-ASSESSMENT.md)
covers Linux ARM64 and hosted macOS Intel in the tested configured modes.
Formal task acceptance and final release gates remain separate. Earlier Native
evidence described below retains its recorded scope.

### Git handoff

The supported handoff is normal checkpoint/exit on A, deliberately include and
commit/push the shared history, pull it on B, then run the chosen harness. Run imports the saved context
into a new local session using B's current target, launch directory and selected
default/custom profile and model. No separate sync/export/import or migration
command is needed. No source-machine Native files, credentials, model settings or
remote inactivity proof are used. This is an independent snapshot, not live shared
storage or an automatic merge of divergent histories.

Generated rules ignore history by default. For an untracked default-layout
snapshot, add only the portable files you intend to share, for example:

```sh
git add -f -- .harness/history/index.json .harness/history/*.jsonl
```

Adjust the directory for a custom registration or direct-file layout. Do not
force-add the whole history directory: its `.index.json.runtime/` contains private
local state. Already tracked files stay tracked; config neither untracks nor
deletes them. Review conversation content before sharing it. The existing Git
commit/checkout handoff is unchanged; Git Harness performs no Git operation.

Saved watcher/timer definitions live in the public descriptor, separately from
history. Include that descriptor only if you intend to carry its configuration.
Receiving managed run restores missing definitions after its own fresh verified
registration; copied settings/history do not grant live process authority.
Never carry PID/lease records or native account/profile files as portable state.

### Shared index version2 and unchanged events

Keep the existing history directory beside the resolved registration file and
the existing deterministic version1 event JSONL, event IDs, provenance, order,
segments, rotation and loss semantics. Do not rewrite segments for conversion,
redact path text in conversation, or rewrite Git history. No project-location hint
is needed: the receiving command already supplies its target and launch directory.

The version2 shared index has the same top-level fields as version1, with
`version: 2`. Their meanings remain canonical publication data:

| Field | Version2 shared representation |
| --- | --- |
| generation, revision, event_count | Existing validated publication generation, canonical revision and count. |
| segments, identities, last_date | Existing relative segment names, sizes/hashes/counts/closure, event payload digests and UTC publication date. No absolute file paths. |
| source | Existing harness/session ID pair or null; provenance at the canonical tip, never local process or resume authority. |
| sessions | Existing SourceIdentity.key map. Each entry contains exactly source, boundary, projection, source_losses, projection_losses, generation. |
| losses | Existing content-free aggregate omission/transformation counters. |

Each shared session boundary and optional imported projection remains the exact
canonical revision/event_count/last_event_id tuple. Keep every retained shared
entry; do not collapse to one session per harness. Validate key/source agreement,
generation, canonical prefixes, event identity/content digests, provenance identity
and source-at-tip as before. A projection may exist without a local Native cursor:
on another machine it describes a past transformation, not an accessible session.
Native cursor record-count/prefix validation belongs to the local binding, not a
new portable authority inferred from source IDs. Public provenance remains stable;
do not synthesize a Native cursor from it.

Version2 shared session entries omit cursor, imported_cursor, history_context and
import_id. These Native lookup/receipt fields are private. In particular, do not
serialize opaque cursor format/branch/last-record values into shared metadata
merely because a particular adapter currently uses path-free strings. Shared
metadata contains no native home/cwd/file/database, socket, PID, boot identity,
profile configuration or model selection. Core does not parse adapter contexts.

### Local checkpoint record in the existing history runtime

Extend the existing HistoryStore persistence with one private
`history/.index.json.runtime/checkpoints.json`, under the same history lease,
permissions and self-ignore as transaction.json and import.json. This is the local
part of that store, not another registry or per-harness service. Derive the path
through HistoryStore.runtime; configured directory/file names and explicit targets
continue to resolve through the existing Target rules. Descriptor owners, process
proofs and adapter-native import receipts stay in their existing locations.

The local record has exactly these top-level fields:

| Field | Local version1 representation |
| --- | --- |
| version | Integer1, independently versioned from shared index2 and event1. |
| shared_sha256 | SHA256 of the exact shared index bytes at the last paired publication. A consistency fence, not owner authority. |
| boundary | Canonical boundary at that paired publication. |
| canonical_sha256 | SHA256 of the concatenated canonical encoded event lines through that boundary; binds an exact prefix, including content and provenance. |
| sessions | SourceIdentity.key map of the complete existing version1 SessionCheckpoint records. |

Retain every complete local checkpoint: source, cursor, boundary, imported_cursor,
projection, source_losses, projection_losses, import_id, generation and optional
opaque history_context. This deliberately preserves the existing record codec
locally rather than inventing five new origin schemas. Keep older sessions,
ownerless verified imports and refs not present in the latest owner slot. A later
checkpoint with no context preserves its known context; a different known context
conflicts. Adapters keep their exact prefix/branch/cursor/origin validation.

The shared projection view is derived from these local entries when writing.
Incoming shared entries without local records remain portable metadata; they do
not become NativeSession values through default paths or copied descriptors.
Keep full local SessionCheckpoint values in the operational sessions view and
retain the portable projection map separately in the same HistorySnapshot. A
portable source-at-tip may therefore have no operational local checkpoint; Core
must not checkpoint or resume that remote source merely because source is set.
Local records do not confer owner authority: live resume, cleanup and callbacks
still require the exact existing target/owner/boot/process/native proofs. Losing
or copying proof cannot revive a registration. Known local references and pending
imports cannot be discarded to manufacture the unbound-snapshot path.

A missing local checkpoint file is valid for a complete version2 snapshot only
after checking existing receiving-local import/journal/runtime/owner state.
Any unresolved local import, malformed local file, unsafe alias or ambiguous local
activity remains conflict/uncertainty. Do not treat a malformed or disappeared
required receipt as an empty checkpoint map. Independent adapters retain their
current absent-versus-unknown rules; no missing-file heuristic replaces them.

### Pulling a new snapshot over an existing local checkpoint

Exact shared_sha256 equality permits the normal coherent paired read. A mismatch
can also be an ordinary Git pull, so it does not by itself erase local state or
impose a permanent digest-equality requirement. With no transaction pending,
validate the local record's saved boundary and canonical_sha256 against an exact
prefix of the incoming shared events. Its known shared session projections must
agree with retained incoming entries; changed known mappings conflict. Validate
all retained local checkpoints, including locally known refs without a matching
incoming entry. Their activity/changed-prefix/import guards remain applicable.

If the incoming stream is an exact extension of that prefix, keep all local refs
and treat newly encountered remote session IDs only as portable provenance.
Select a new destination when the old local session is behind; do not append an
independent old Native extension over the new canonical tip. An incoming rewind,
changed prefix, disagreeing known projection or unresolved local transaction
conflicts with its bytes retained. This is prefix validation, not branch merging
or rebasing Native paths. The next successful write pairs the retained local map
with the new exact shared bytes. Previews may validate this relation in memory.

Publication generations on independent copies can differ even when their events
form an exact prefix. Keep each complete local checkpoint's original generation;
do not reject local-only references against B's lower shared generation. Shared
session generations remain bounded by the shared publication: when pairing a
retained local entry, bound its portable generation to that publication without
changing the local binding. Compare known source/projection/loss data across the
two parts, not equality of their generation counters. No conversation branch is
merged by this metadata reconciliation.

### One recoverable publication for shared and local metadata

Use the existing logical-history writer lease, private staging, fsync and
transaction.json. Extend its private journal to version2 with the existing
version/id/base_sha256/index/files fields plus base_local_sha256 and local. The
local field is the full proposed local record; its shared_sha256 must hash the
journal's exact serialized index bytes. base_local_sha256 is null only when no
local file existed. Validate both old digests and the prospective shared/local
cross-check before any publication. Version1 journals retain their existing
recovery decoder and must finish before conversion.

1. Stage any appended event files and fsync them. Compute the shared index, local
   map and exact canonical prefix digest without changing event content.
2. Persist/fsync the existing private transaction journal containing both future
   metadata records and the original shared/local digests.
3. Publish/fsync event data, then atomically publish/fsync checkpoints.json, then
   publish/fsync shared index.json last. A metadata-only conversion has no event
   publications. The journal remains the fence across the two metadata renames.
4. Validate the finished pair and segment boundaries, then remove staging and
   the journal with the existing durable cleanup ordering.

Readers do not use a half-published pair: a pending journal conflicts in read-only
operations; only a mutation under the existing lease may recover. Recovery accepts
each metadata file only at its exact recorded base or future digest, validates
staged data and completes the same publication idempotently. Wrong/missing staged
bytes, unknown tails, unrelated metadata and incomplete records preserve evidence
and refuse. Do not delete local state to force a retry. A local record already at
its future digest with the shared index still at base is recoverable via the
journal, not a portable-snapshot absence case.

The existing import.json stays private with its version1 intent/candidate format.
Durably record intent before a Native write and its known exact candidate before
readback. Complete import by publishing the shared projection and complete local
checkpoint as the paired transaction, then remove the intent. If interrupted
after pair publication but before intent removal, resolve the identical local
import_id/cursor/context/projection without another Native write. Unknown outcomes
remain pending; a new Git snapshot cannot overwrite or abort them. No new import
service, separate lock or Native receipt format is introduced.

A surviving checkpoints.json without its shared index is a conflict, just like
an orphaned private import. Do not overwrite that known local state by enabling
an empty store. Normal operation leaves a pending transaction as its recovery
fence; it does not attempt another pairing after interrupted publication.

Read-only snapshot/pin checks bind shared bytes, local checkpoint bytes and import
bytes, including file absence, and reject pending transactions. Re-read those
physical states after validation as existing coherent-read rules require. Final
guarded spawn holds the existing history lease and target mutation lock, rechecks
the expanded pin and relevant exact local activity/cursors, then publishes the
existing spawn proof. No lease descriptor is inherited by the child. No preview
creates locks/logs/runtime directories, converts metadata or initializes Native
storage; uncertain cold reads keep their current refusal.

### Version1 reading and normal-write conversion

Keep strict valid version1 index/checkpoint/event reading and existing guarded
local operations. Preserve every exact legacy binding, including older and
ownerless checkpoints, without stripping context or guessing a new origin.
Malformed/incomplete version1 still fails clearly; it is not an empty history.
Read-only status, dry-run and run --print perform no conversion.

On the first successful normal writing operation, including the approved source
checkpoint/normal exit on A, separate the validated complete legacy checkpoints
into the local record and derive the version2 shared view. Publish them using the
paired transaction above. Keep all canonical event bytes/IDs/order/provenance,
losses, boundaries and usable local bindings; no version1 segment is rewritten.
Metadata conversion advances publication generation but does not fabricate a
conversation revision/event. Existing pending imports recover under their exact
legacy rules before conversion; uncertainty cannot be erased by upgrading.

This normal source operation makes the owner's next commit portable. An arbitrary
version1-only remote copy without that successful source checkpoint does not gain
a new recovery promise: retain legacy guards rather than declassify missing refs
as foreign. No extra owner migration step/command is introduced. Older strict
binaries may reject shared version2; no downgrade or compatibility wrapper exists.

### Receiving run, reuse and adapter boundary

For a validated version2 snapshot, enumerate local checkpoint/proof/import refs
separately from portable session metadata. Check every applicable local writer
before materialization, including older refs. Do not query the source computer or
require B to reconstruct remote Native bindings. Current local descriptor state
is still validated; a copied foreign descriptor is not a receiving activation.
Explicit receiving harness and the existing saved-harness selection rules remain;
automatic configuration belongs to TASK-056, not this change.

With no usable receiving local binding and no local conflict, materialize all
canonical events through the selected adapter's existing write/readback interface
using B's current target/cwd/default or custom profile. Native system/model fields
required by that format come from B's current configuration; source model/auth
configuration is never restored. Record the new exact SID/cursor/context and
projection losses locally, and only portable provenance/projection metadata in
the shared index. Register the receiving descriptor only through verified init.

An unchanged verified local projection at the canonical tip is reused after
exact local checks, for same-harness and cross-harness receiving alike. The
imported prefix is consumed via its retained imported_cursor/projection, not
re-appended as new events. New local turns get their actual B provenance. If a
local session is behind or absent, retain existing verified absence/activity
rules before creating a new SID; uncertain import or changed native prefix still
refuses. Never silently start empty when canonical conversation exists.

All five adapters retain opaque origin codecs and existing native import-prefix
receipts. They receive exact local context only for local reads/resume; portable
provenance alone must not trigger fallback construction from source paths or
ambient home. Common event conversion and loss accounting stay unchanged. No
runtime registry, dependency, public option, remote activity census, background
sync or all-pairs Native matrix is added.

Mapping verification will cover exact version1 conversion/read-only bytes, every
retained local ref, paired crash/recovery phases, Git-copy missing-runtime receive,
pull over older compatible local state and divergence/refusal, same/different
harness, profiles/names/explicit targets, unchanged reuse, literal path text and
origin-free metadata, local uncertainty and pin races. Reuse owning adapters'
common-format controls. One later authorized composed isolated mock-backed Git
handoff supplies actual Native evidence; no such run is claimed or granted here.

`history.py` provides shared storage for adapter orchestration. It does not parse
native transcripts. `sync` and `run` share its synchronization operations. All
native compatibility requires adapter-specific verification; synthetic tests
establish only the common contract. OpenCode reads and fresh imports
have bounded installed-wheel evidence. Cross-harness verification combines twenty
synthetic Core/codec directions, per-adapter native proofs and one all-five native
Core cycle; it does not claim twenty native pair executions.

On normal managed OpenCode quit, Core settles the original session before its
history checkpoint. It verifies the captured owner generation, backend birth and
profile, and sends at most one SID-wide interrupt with `resume=false` if the
session is active. It waits for inactivity and checks again around export and
publication. An unknown state, changed association or observed restart fails the
checkpoint; Core does not retry the interrupt or stop the shared server or other
sessions. Original workers are still cleaned up. This stops current execution,
not a durable pause or deletion of pending native work. Later activity can require
manual recovery before another `run` or retained-history write.

OpenCode imports prefer an already-running verified managed service in the
requested profile. They create a fresh session through its official API, verify
the actual native prefix and retain a noncredential origin/prefix/projection
receipt. Timestamp additions and other transformations are reported as losses.
OpenCode also reports timestamp format normalization and native qualification of
tool IDs, including when the physical tool ID is preserved. Claude reports extra
portable event boundaries when a mixed text/image message becomes separate
native content blocks. These transformations can preserve content bytes while
changing portable representation; they are not lossless event round trips.
A known returned candidate can recover without another write; an unknown import
outcome stays pending and is not retried. When the known persistent backend and
its named replacement have positively ended or are absent, actual history commands
can use the native `session export/import --standalone` CLI. These temporary
helpers must exit with their command; history operations do not start a persistent
managed service. The receiving profile and exact database must match the saved
origin. Unknown processes/configuration and in-memory cold history stay uncertain.
Strict previews, including `run --print`, refuse required cold initialization
before invoking the native CLI. Installed public CLI import/recovery and receiving TUI continuation
are verified with a synthetic source, not a native cross-harness Core migration.
The exact required session-not-found DTO for the requested SID, bracketed by native
health and origin checks, can attest native absence. Generic404, malformed replies
and unavailable backends cannot. The activity query remains independent of row
absence. An owned idle native-session deletion followed by public CLI restore to
a fresh SID, repeat reuse and Core same-harness continuation is verified. This
is separate from the verified stopped-backend path: ordinary Core run resumes the
same saved SID and context after bounded cold verification, then the native
foreground command starts its normal replacement service. Cold import candidate
recovery is verified once with a synthetic source. That individual import proof
is separate from the cross-harness verification above. Historical configured
macOS Intel results retain their recorded scope; current hosted macOS ARM64 modes
are listed in testing. See the
[configured modes](../README.md#five-harnesses-explicit-boundaries).

Normal managed `run` enables common history automatically, including an existing
configured target without an index. Explicit `sync` (without `--dry-run`) also
creates `history/index.json` beside the resolved registration file. A fresh run
prepares empty storage; verified registration and lifecycle checkpoints establish
the actual source and completed conversation. Direct-native callbacks retain their
enabled-target rule. Configuration, check, `run --print` and `sync --dry-run`
do not enable storage or create diagnostic logs. `check --json` reports status and validated counts without
transcript content. Recovery runs only inside a mutation lease.

Version-1 events contain source-qualified identities and provenance, user or
assistant text, completed linked tools/results, PNG/JPEG/GIF/WebP image data and
compaction summaries. The codec rejects unknown fields, duplicate keys, invalid
Unicode/base64 and incomplete records. It omits reasoning, credentials, pending
approvals, raw runtime data and arbitrary native payloads. Adapters must filter
unsupported/private content before constructing events and supply content-free
loss counters. The storage layer cannot infer whether supplied text is private.
Antigravity auxiliary omissions can grow without a new conversation step. `sync`
can update those counts while adding zero events; repeating the same read does not
count them twice. A decreased cumulative count conflicts instead of resetting the
recorded history or omitting an earlier loss.

Files use deterministic UTF-8 JSONL with LF endings. Publication uses UTC dates
and numeric sequences: `YYYY-MM-DD.001.jsonl`, `.002.jsonl`, and so on. The startup
environment snapshots `GIT_HARNESS_HISTORY_MAX_SIZE`, default `256K` (262144 bytes).
Positive integer bytes or K/M suffixes are supported; empty or invalid values fail
with exit 2. Rotation occurs before the next record exceeds the limit or the UTC
date changes. An oversized record remains whole in its own segment. A backward
publication date conflicts. Event timestamps do not control file placement.
Closed segments are immutable. There is no automatic truncation, compression,
pruning, transcript deletion or inference.

Writers share one bounded OS lease for the history directory, even when different
registration filenames share that directory. A checkpoint requires the exact
source session and validated previous native cursor. Identity derives from source
position or native ID, never text equality. Repeated identical text remains
distinct. Adapters must validate native prefixes and branch ancestry; shared
storage does not guess continuity. A native import records a verified projection
covering all canonical events, including omissions. Its consumed native prefix is
not appended again. Independent extensions from an older canonical tip conflict.

An opted-in store can have a saved native source with zero canonical events,
including when all source content was omitted. To select a newly started session
as the first content source, call `writer.checkpoint(source, events, cursor,
initialize_source=True)` explicitly. An empty checkpoint can select that session
before its first real event. This preserves previous session cursors and loss
counters and creates no synthetic event or native materialization. The option is
rejected once any canonical event exists; ordinary unmapped sessions still
conflict, and pending-import and exact-cursor checks remain in force.

Private staged data and a durable journal precede data publication; data precedes
the index. Recovery finishes only when index/data hashes and boundaries match.
Unrelated edits, unknown tails and incomplete staging remain conflicts with their
bytes preserved. A pending native import requires verified adapter resolution or
definite failure before another mutation. Never delete recovery files to force a
retry. The writer API exposes the pending intent for adapter recovery.

History can contain private prompts, code, tool output and images. Review it before
tracking or sharing it. Git retains earlier committed content after deletion.
Large histories also consume native context when materialized; adapters report
losses, and storage does not use an LLM to reduce that cost. Local runtime staging
is ignored and must not be force-added. POSIX durability is tested on macOS and
Linux; Windows filesystem durability is not a native integration claim.

## Synchronization and launch

`sync` checkpoints the current/last locally bound native session. `sync --harness H` first reads
the locally bound authoritative source and relevant local sessions, rejects independent native
extensions, then reuses a verified current projection or creates a new H session.
Older or missing native sessions remain untouched. Only exact native identity,
validated cursor and canonical projection establish continuity. Event timestamps
and repeated text do not select direction. Native absence is a typed adapter
attestation. If no portable canonical copy exists, report `no_history`; invent no
context. A deliberately selected session may become the first source only while
the canonical event set is empty.

Use `sync --dry-run` for a read-only plan. It performs the same portable validation
in memory and never creates locks, temporary files, history indexes, import intents
or native histories. Destination ID and loss counts remain unknown until actual
verified import. JSON output reports only direction, IDs, revision, added counts,
omission counters and warnings. It contains no transcript or environment values.
Cross-provider materialization warns before native writing; resumed cloud clients
can send earlier context to their providers. No automatic redaction is promised.

Managed shutdown `sync --hook H` does nothing for disabled targets. Enabled hooks
require the exact current session and locally cached expected owner. Ownership is
rechecked after the history lease and under short target leases before publication;
delayed hooks cannot checkpoint over a replacement runtime. Hooks must still
attempt stop even when synchronization fails; see the installed native
[lifecycle integrations](configuration.md).

After a native import reports a verified created session, a durable private intent
stores its exact ID and projection loss counters, never transcript/auth contents.
The native cursor and canonical projection must verify on readback before the
mapping is committed. Transport failure, unknown activity or corruption leaves the
intent for investigation. A repeated sync resolves a known candidate using reads
only. An unknown outcome requires explicit exact-session/projection evidence;
deleting intent files or repeating the writer can duplicate native histories.

Normal `run` enables shared history and synchronizes before launch or switching.
Codex can start a new empty SID at the same configured registration after positive
native-history absence and verified captured-owner/writer inactivity, with a
[diagnostic warning](cli.md#run). Saved history resumes normally; missing previously
known, unreadable/corrupt sources and unknown activity still block that exception.
This exception also works with newly enabled empty common storage, but never
replaces canonical conversation or previously verified native history.
A new target requires `--harness H`. Run uses the synchronized native ID; failure
never becomes a fresh-session fallback. Repeated unchanged sync adds no duplicates.
`run --print` performs read-only sync/launch planning. A migration plan lists steps
rather than inventing an ID or pretending destination losses are known.

Run checks the locally bound canonical source and relevant local destination even if
agent.json is absent, before native writing or launch. Portable-only source IDs
do not trigger source-machine lookups. An activity check runs again
at the shared operation's materialization boundary. Unknown/unsupported/failed
source proof refuses the switch without a destination write.

A separate private launch lease serializes attempts while allowing init to acquire
the target mutation lock. Confirmed or uncertain active ownership blocks launch.
A durable spawn intent binds exact previous descriptor, boot, launcher/child process
identity and requested harness/session. A restored cross-harness init can use this
live handoff only to authorize a fresh old-session activity probe, even when the
old local process proof is dead/stale. The check routes through the old
harness's own adapter under the target lock. Active/unknown/unsupported/error
results still refuse replacement. Direct unrelated init gets no exception.

Interactive execution uses an argument array, target cwd and inherited terminal
I/O. Verified adapter identity environment keys are stripped from inherited values;
other user/auth/configuration settings are preserved. Missing init confirmation
warns once after the operation budget or early exit; it does not kill/relaunch the
child or impose an interactive lifetime. Run waits for and returns the child's
status, with signal termination mapped to 128 + signal. Lost parent/unknown spawn
outcomes remain conservative conflicts; no automatic retry or native termination.

A prepared launch binds a content-free digest of the exact validated index and
private import state while synchronization still holds its writer lease. This
binds enabled/disabled state, canonical boundary and every cursor/projection/
mapping, including changes that keep the integer revision unchanged. Planning
checks the binding again after the adapter returns its arguments. The final spawn
holds the same history lease as writers, then the target mutation lock, verifies
that binding, and performs read-only cursor/prefix synchronization plus activity
checks. Changed or unresolved state conflicts without another import or launch.
No file descriptor for these leases is inherited by the child. Both leases end
immediately after guarded spawn/proof publication, before child init and waiting;
the separate launch lease remains responsible for duplicate attempts.

Activity proof covers the local descriptor binding and every exact retained local
native identity, including older projections that may still have a writer.
Checks share the operation's activity-proof budget and fail closed when it runs
out. These checks do not scan unrelated histories or invent endpoints; they rely
on each named adapter's verified inactivity attestation for the recorded session.
Unsupported, unknown and failed proof never count as inactivity.

A copied descriptor with only portable provenance and no local checkpoint/owner
binding does not authorize resume or a source endpoint query. Replacing it during
init still requires the exact current managed launch handoff and verified new
local process/enrollment. Direct init, stale spawn proof, retained activation
state loss and actual local bindings keep their existing refusal rules.

A surviving private native-import intent without its canonical index is a conflict,
not disabled history. Read-only status reports that conflict. Final spawn refuses
an unresolved import even when a caller holds a matching physical-state pin;
resolution must complete through the verified shared import-recovery operation.

Claude reads the captured native project JSONL and writes
fresh UUID projections; it does not rewrite an existing live transcript. Import
readback binds the canonical projection, native byte prefix and captured profile.
An ownerless candidate is inactive only while its full fresh projection is sealed
and stable protected native publication snapshots establish no known writer or
replacement. A live known writer blocks import; malformed/foreign/changing evidence
stays unknown. A missing sidecar or missing PID file alone is not inactivity.
After native extension, that fresh-only observation cannot be reused as offline.

Actual common pending-import recovery and reuse, a native receiving request with
ordered prior context, a new turn, unchanged imported prefix and original-owner
normal finalization are verified with a file-only canonical fixture. That fixture
is not a running source harness or proof of all twenty ordered native routes. Native
metadata omissions and projection transformations remain explicit loss counters.

The Claude reader recognizes the required user/isMeta channel envelope
from the managed git-harness server as literal user text. It keeps the normal
active graph, sidechain and metadata rules. Fresh cursors use graph-v3.
In graph-v3, an older `last-prompt` leaf anchors the selected parent chain; it
need not be the final completed Channel turn. The reader can extend that anchor
through one unambiguous appended chain beginning with a recognized Channel user
and reaching a completed assistant (`stop_reason=end_turn`). Required parent
links, complete tool pairs and supported metadata remain validated. Ordinary
USER turns still require their existing selection; this rule does not generalize
bookmark inference beyond recognized Channel turns and their tool results. A newer
explicit selection, competing continuation, compaction or unsupported ancestry
cannot be replaced by a file-tail guess. Pending suffixes remain outside the
stable cursor. Full, incremental and later live reads use the same rule; process
exit is not branch-selection authority. Existing physical-prefix hashes, graph
heads, canonical event identities and provenance must still agree before a new
suffix is published. No Native transcript, bookmark or saved cursor is repaired.
Existing graph-v2 history keeps its original selection and v2 lineage for ordinary no-ops and
appends. It cannot automatically become v3. A selected channel user in either an
old prefix or new suffix reports a history conflict before canonical publication;
unselected metadata alone does not cause blanket refusal. The Native bytes and
committed canonical prefix remain unchanged. There is no implicit migration,
relabeling or backfill of legacy history.
The verified native graph connects the channel user through four attachment
parents to its assistant; the reader retains those actual edges. Normal direct
End appends a previously unsynced assistant and advances the original cursor
before any manual sync. Other native metadata and pending command-tail rows keep
their existing exclusion/prefix rules.


## Pi captured tree history

Pi reads its native version3 JSONL tree at the active SDK
branch. A live view must attest SID, file, profile, launch directory and leaf;
physical tail order alone cannot identify the active branch. Captured origins
and import-prefix receipts stay unchanged across registration and reload. An
ownerless former read may recover its canonical directory from fully validated
saved context; this grants no live-owner, cleanup, launch or delivery authority.
All known writers still require independent activity checks.

Native system instructions and tool declarations are runtime context. Pi reports
their omission as `pi.native_context_message`; they do not become portable
conversation or configure the receiving harness. Their physical records still
participate in prefix and cursor validation.

Pi `context_edit` tree records have one supported no-content mapping: a null edit
of an earlier empty assistant error on the verified branch, with its target still
in the selected model context. The control contributes no conversation event;
`pi.empty_error_context_edit` counts its omission. Its physical bytes and tree ID
still advance the validated cursor, so repeated checkpoint/resume does not repeat
content or losses. Nonempty semantic edits, replacements, unverified targets or
links, and unknown tree kinds fail by named precondition. The source file and
previous canonical events are never rewritten to make an edit pass.

Fresh imports create a new native session, preserve canonical originals and
report native metadata/content transformations. Validated canonical history can
restore an absent ended source to a fresh Pi SID; repeat sync reuses it. Receiving
Pi loaded the imported prior conversation and added a turn, which Core reconciled
as exactly two new events with B provenance while preserving the canonical and
native prefixes. Rich/tool and compaction conversions have separate qualified
fixtures and explicit loss accounting; no unchanged token-cost or universal
context-restoration promise is made.

An ended view can read only its exact saved full checkpoint/known branch. An
unsaved native tail cannot be cold-resumed through Core by guessing its leaf or
repairing its cursor. Resume that same native session normally with its configured
extension to obtain a fresh SDK view before sync. Other versions/platforms,
unsupported record types, mismatched prefixes and unknown writers remain guarded.
