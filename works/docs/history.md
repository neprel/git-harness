# Canonical history storage

For command parameters, JSON fields and errors, see [sync and run](cli.md#sync).

Normal managed runs enable history, catch up supported persisted conversation
before resume/switch, checkpoint once every five seconds while waiting for their
frontend, and attempt a final checkpoint on observable exit. The parent uses one
bounded child wait followed by one synchronous operation; a slow export finishes
before another five-second wait starts. There is no backlog, extra process,
background observer or public interval. Native UI and model calls remain Native.
Killing the parent stops this loop even if the Native process survives. The next
invocation reads the exact saved Native origin; it does not need a clean-exit
receipt, old PID or boot proof. Bytes Native never persisted remain unrecoverable.

Only the selected frontend/source publishes. Ticks use fresh owning discovery and
validate the selected descriptor around reads and publication, without registering
or adopting another view. A changed selection stops the old parent's publication.
Two views sharing the same backend and SID are not claimed distinguishable; they
read the same canonical source. Transient read failures retain the last valid
prefix and leave the UI running, with a bounded notice rather than repeated
terminal warnings. Exact created-worker cleanup and nonzero Native status remain
independent of history success.

A validated imported prefix may grow by completed Native turns while its writer
is live or after its process disappears. Owning readers retain branch, physical
prefix, projection, provenance and loss checks. Incomplete records/tool pairs wait;
rewinds, changed prefixes and divergent branches refuse. A verified fresh
zero-turn source adds no fabricated cursor or event. Known missing nonempty history
remains an error. Uncertain imports retain their identified recovery record and
are never repeated blindly.

If latest Native data is missing or a typed read operation is unavailable but a
valid canonical snapshot exists, interactive run offers an explicit saved-history
choice before creating a destination. This choice happens outside storage locks
and is bound to the selected source, descriptor and history pin. Cancel or
noninteractive execution does not silently restore stale context. Yes continues
from the saved snapshot, without claiming it is current or deleting the unavailable
Native source. Corrupt history/Native prefixes and changed selection remain errors.
`--print` never asks or writes. Explicit `sync` retains its structured restoration
semantics.

Native status/start callbacks update selection; they do not perform bulk exports
or borrow worker handles. Configuration removes only the recognized obsolete
Antigravity bulk-checkpoint Stop command and preserves user hooks/general MCP.
After an ordinary direct launch, use explicit `sync` or the next managed run.
These changed parent/cold-read paths have controlled Python/SQLite/socket proofs;
actual Native persistence, restart and bothOS qualification remain TASK-108.

Managed Codex `run` attaches a remote TUI to a Native-owned backend. Core observes
the actual frontend separately from the action backend and finalizes the captured
original source. Closing a view can leave its thread loaded and writer held; it
does not authorize stopping the daemon. Finalization reads the supported stable
prefix. For an absent zero-turn source, a live backend must supply an explicit
complete empty legacy-history read; omitted or paginated turns are not empty
proof. Known nonempty or corrupt history remains an error. Fresh relaunch retains
its separate inactive-writer requirement. Direct End has no captured managed
source for bulk checkpointing. Changed Native modes require TASK-108 execution.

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
Local records are read origins, not runtime authority. Native actions and cleanup
require a fresh actual Native association or exact captured resource, respectively.
Cold history reads do not depend on an old process or boot proof. Copying a local
origin does not authorize messaging or revive a registration. Known local references and pending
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
the expanded pin and relevant exact local activity/cursors, before creating the actual child. No launch receipt is persisted and no lease
descriptor is inherited by the child. No preview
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

On normal managed OpenCode view exit, Core validates its captured frontend,
selected session, backend and profile before reading the stable persisted prefix.
It does not interrupt or wait for shared session work to become idle. Other views,
the backend, active turns and pending inputs remain Native-owned. Selection or
backend changes still refuse the original-source checkpoint. The parent cleans
only its exact created workers. This replaces the 1.0.9's managed-quit SID cancellation
policy. An explicit Native session interruption remains SID-wide and is separate
from view detach; it does not mean the backend or other sessions were stopped.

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
require their actual originating Native session/process. Selection is rechecked
after the history lease and under short target locks before publication; delayed
hooks cannot checkpoint over another selected frontend. A managed parent keeps
its original read source in memory. A validated same-frontend Claude clear can
change the selected SID while its ended original source is finalized under a
separate current-selection guard. Other frontend publication refuses old writes.
Worker cleanup uses only parent-captured resources and still runs after history
failure; see the installed [lifecycle integrations](configuration.md).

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

Run validates the canonical history and retained read/import origins needed by
the operation. Portable source IDs do not become source-machine process lookups.
Native materialization still validates exact prefix/projection/readback and its
candidate's activity boundary. Pi's ownerless sealed-file absence observation is
limited to the exact verified pending import; it does not grant SEND or ordinary
current-session availability.

A positively observed open Native session produces one Continue/cancel choice
before configuration/history changes. Noninteractive execution reports the
conflict; cancellation preserves state. Missing, old-boot or unknown former
runtime metadata is not an additional admission veto. No separate private launch
lease, activation ledger or spawn intent is created. The owning Native launch
still applies its own writer/session rules; Git Harness does not silently fork
the saved SID or repair Native records.

Interactive execution uses an argument array, target cwd and inherited terminal
I/O. Verified adapter identity environment keys are stripped from inherited values;
other user/auth/configuration settings are preserved. Missing init confirmation
warns once after the operation budget or early exit; it does not kill/relaunch the
child or impose an interactive lifetime. Run waits for and returns the child's
status, with signal termination mapped to 128 + signal. A changed selection during child discovery prevents stale publication. No
automatic retry or unrelated Native termination follows startup uncertainty.

A prepared launch binds a content-free digest of the validated shared index,
local checkpoints and pending import state, including absence. Planning rechecks
that binding after obtaining the adapter's arguments. Guarded spawn takes the
existing history/target locks only for final pin/selection validation and child
creation; neither Native initialization nor lifetime waiting holds those locks.
No lock is inherited by the child. The parent then discovers its captured actual
child/descendant and publishes only if the selected descriptor has not changed.
There is no persisted handoff to adopt after parent death.

A copied descriptor retains logical identity and Native IDs, not current process
authority. Required local read origins and import contexts remain distinct from
liveness. Explicit init or managed selection may update addressing without
manufacturing a process. Invalid source data, changed history pins and unresolved
imports remain errors; deleting old runtime files is not a recovery operation.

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

The Claude reader preserves supported Channel USER text and persisted Native
Inbox peer USER text, including the complete Native decoration. Inbox recognition
uses the observed2.1.358 USER/role/isMeta, peer-origin/turnOrigin/promptSource and
plain-text shape; it does not promote arbitrary metadata or interpret historical
peer fields as current process or permission authority. Fresh reads/imports use
graph-v4. Native UUIDs, text, source identity and provenance remain unchanged.

An older `last-prompt` leaf anchors the selected parent chain. The reader may
extend it through one unambiguous appended chain beginning with a recognized
Channel or Inbox USER and reaching a completed assistant (`stop_reason=end_turn`).
Parent links, complete tool pairs and supported metadata remain validated.
Ordinary USER turns retain their existing selection rules. A newer explicit
selection, competing continuation, compaction or unsupported ancestry cannot be
replaced by a file-tail guess. Pending suffixes remain outside the stable cursor;
incomplete physical records refuse without cursor advancement. Full, incremental
and later live reads use the same interpretation. Process exit is not branch
selection authority. No Native transcript, bookmark or saved cursor is repaired.

Existing graph-v3 ordinary/Channel reads keep their exact format on ordinary
append and repeat. Before a first unread Inbox suffix can move to v4, the owning
reader validates the saved physical prefix under both interpretations: graph,
events/provenance and omission/loss accounting must agree exactly. Only then may
new suffix events append. A previously consumed omitted Inbox USER refuses before
canonical publication; it is never inserted before committed events or silently
removed from recorded losses. The narrow owning format relation also permits
storage reload with an original imported-v3 cursor and current-v4 checkpoint.
That original imported cursor, canonical projection and import identity stay
unchanged. Other adapters/formats retain default exact-format refusal.

Graph-v2 keeps its original ordinary selection and lineage. Selected Channel or
Inbox input refuses under that older interpretation; unrelated inactive metadata
does not cause blanket refusal. Native bytes and committed canonical prefixes
remain unchanged. There is no cursor reset or general history normalizer.

Retained Native graphs connect external USER input through attachment parents to
its assistant. The reader preserves those edges. Managed parent periodic/final
checkpoints provide automatic durability; direct Native lifecycle callbacks do
not bulk-sync history. Direct-session verification uses explicit sync. The old
Channel End behavior is historical evidence, not the current export mechanism.
Changed actual Native receiving/persistence/resume/busy and bothOS qualification
remain TASK-108 gates; codec controls alone do not establish them.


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

Cold Pi reads use the exact saved profile/file/cwd and validate its import or
checkpoint prefix. The supported suffix is one linear parent-linked chain; no
last-file-leaf tie-break resolves a fork. This bounded rule follows the pinned
[Pi1.11 SessionManager load/append behavior](https://github.com/earendil-works/pi/blob/968e93846beaa5c881d32ed95dd8b7be072e323f/packages/coding-agent/src/core/session-manager.ts#L1046).
A current SDK leaf remains authoritative for live exports. Without that SDK,
completed LF records can be read independently of old owner liveness, while a
partial final line waits without cursor advancement. The same new data-only
import origin is retained; no legacy PID authority is restored. Rewind, competing
branches, changed sealed/cursor prefixes and unsupported edits refuse. An exact
unchanged historical SDK checkpoint may no-op even with a previously known inactive
branch; that does not relax the separate cold-resume branch guard. Native files
are never repaired, and this read does not prove inactivity or authorize SEND.
The source/controlled cold-import regression is covered independently of actual
Native restart qualification, which remains TASK-108.
