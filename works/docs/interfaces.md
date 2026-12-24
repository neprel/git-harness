# Command and Harness interfaces

Paths below are relative to `works/`. Run development commands here.

`commands/base.py` defines `Command` with `name`, `description`,
`configure(ArgumentParser)` and `execute(Namespace) -> int`. Each command has a
separate module and is listed in `commands/__init__.py:COMMANDS`. The CLI owns
common target/verbosity options; `options.py` holds shared worker declarations.
Command-specific parameters stay in their owning command. No concrete harness
is imported into the CLI or commands. Errors use `GitHarnessError` and the
shared `ExitCode`; parser errors are exit 2. An unimplemented operation returns
an explicit unsupported error, never a success.

To add a command, create its implementation module and add one explicit registry
entry. The dispatcher calls only the Command protocol. The test-only FakeFlow
proves this with a command unknown to the dispatcher.

`harnesses/base.py` defines the typed Harness protocol: `discover`, `probe`,
`launch`, `send`, `read_history`, `write_history`, `configure` and
`configure_options`. Each operation has a concrete request and result type.
Results can be `Unsupported(capability, reason)`; delivery also distinguishes
accepted, unavailable, deferred and uncertain admission. Capabilities declare
tested versions explicitly. The five built-in adapters have verified configured
capabilities at the [documented modes/interfaces](../README.md#five-harnesses-explicit-boundaries).
A registry entry alone is not support evidence.

To add a harness, create one package implementing that protocol and add one
entry in `harnesses/__init__.py:HARNESSES`. Declare optional native flags with
`Option(command, flags, help, value_type, choices)`. The CLI builds the parser;
adapters never import argparse or use CLI exit codes. The test-only FakeHarness
provides discovery, probe, launch planning, delivery, portable history read/write,
configuration and an extra option without modifying common code.

NativeSession.history_context is optional opaque noncredential adapter metadata.
Common history storage preserves it in verified import candidates and checkpoints,
with exact candidate equality and unchanged promotion; None stays omitted on disk.
The owning adapter must verify the actual origin/SID/native prefix, not just
context equality. A persisted read without enrollment can reconstruct its captured canonical
directory; selected/enrolled reads and new write results retain their exact
directory checks. Context grants no current owner authority and cannot repair a
missing selected proof. Old-shaped records remain valid; older binaries can reject
records that use the new optional field.

ProbeRequest has optional registration_path after expected_input, defaulting to
None. Core forwards its already selected canonical Target.path through session,
delivery, worker, launch and import-activity checks. It does not complete a suffix
again or infer a target from the cwd. Existing constructors retain their meaning;
dataclass equality and asdict include the additional field. Other adapters may
ignore it. A harness uses this path only to select independently validated
pending/checkpoint/owner records; it is not ownership or inactivity evidence.
Internal calls with no selected target retain None. Ambiguous Pi associations
remain unknown, including a foreign file sharing the canonical history directory.

LaunchRequest carries the selected canonical registration_path separately from
launch_directory, environment and optional session_id. Each target folder uses
one configured registration; directory and filename follow GIT_HARNESS_DIR and
GIT_HARNESS_FILE. Preserve explicit file selection and canonical aliases without
another suffix completion. Launch planning is read-only. It produces an argument tuple, cwd and environment;
it does not spawn or write native configuration/history. A saved session ID means
resume that exact session; never silently fall back to a fresh one. Common launch
code validates the plan, inherits terminal I/O and returns the child status.
Capabilities.identity_environment declares verified identity variable names owned
by the adapter. Common code removes the declared union before planning, preserves
other auth/configuration variables and never prints environment values. An adapter
may explicitly supply identity for the requested launch. OpenCode declares its
private child-startup file selection so inherited selections are removed before
a fresh one is supplied; it is not a public environment setting or owner proof.
Send requires a native session, timeout and expected runtime owner. Discovery
receives an explicitly scoped environment/hook payload. A process ID plus its
creation time and a runtime identifier distinguish same-ID resumes. These typed
values carry evidence; a dataclass constructor does not verify OS ownership.
Adapters must validate liveness/identity before admitting operations.

`history.py` owns the version1 event model, version2 shared index, version1 local
checkpoint record, native cursor, projection and loss contracts. Valid legacy
version1 indexes remain readable under their existing local guards. Kinds admit
user/assistant text, linked tools/results, supported images
and compaction summaries. The types intentionally omit arbitrary reasoning,
system/developer context and raw native payloads. `HistoryStore` implements strict
versioned JSONL, index validation, source checkpoints, verified projection mapping,
rotation and journal recovery. Use its lock-scoped writer for history mutations;
read-only status does not enable storage. See [history](history.md) for the storage
contract. `synchronize` is the shared sync/run operation; neither command invokes
another CLI parser or process for synchronization. `HistoryStore.preview()` uses
the same checkpoint/rotation/publication validation in memory, with no temporary
files, lock creation, recovery or native writes. Concurrent snapshot changes fail
with conflict. `launch.py` owns generic interactive process/lease orchestration. The accepted TASK-001 mapping is
in the [probe report](../../probes/TASK-001/report.md).

HistorySnapshot.portable_sessions contains provenance/projection metadata;
HistorySnapshot.sessions contains complete operational local SessionCheckpoint
values. A portable source-at-tip can have no local cursor or Native binding.
Never construct a receiving NativeSession or inspect source-machine paths from
that provenance alone. Retain all older local references and exact opaque context
in the existing ignored HistoryStore runtime, with paired shared/local journal
recovery under its existing lease. Normal durable version1 conversion changes
metadata only; preview performs no conversion. See the versioned
[serialization mapping](history.md#portable-metadata-and-local-checkpoints).

`session.py` implements target resolution, registration, local runtime proof and
read-only inspection; see [registration](registration.md). `processes.py` owns
worker leases/startup/records/stop; see [workers](workers.md). `delivery.py`
defines common delivery outcomes. `delivery.py` also owns
serialized native-first delivery, and `tmux.py` owns guarded terminal fallback;
see [delivery](delivery.md). Native formats, hooks,
configuration merge and resources remain inside each harness package. Load
resources with `importlib.resources`; the wheel contains the reserved OpenCode
`plugin.ts` and Pi `extension.ts`. No Codex/Claude JSON templates are shipped.
Future implementation must preserve this boundary and verify supported native
versions before enabling a capability.

ProbeResult.safe_queue attests that the native transport can safely admit queued
messages in the reported state. ProbeResult.safe_terminal defaults to false;
adapters may set it only after verifying that the associated native foreground
terminal is at an idle text-input prompt with input exactly equal to
ProbeRequest.expected_input (None means empty), with no unrelated partial input,
shell, or approval prompt. The post-paste probe receives the complete expected
pasted text; it must verify that exact text and never submit or modify input.
Pane presence is insufficient. Delivery requires this separate attestation plus
OS foreground and bracketed-paste checks before tmux submission. No built-in
adapter currently attests a safe native terminal state.

Native readers return either validated ReadHistoryResult, Unsupported or exact
MissingHistory(session, reason). MissingHistory attests absence of that requested
native history. Transport errors and empty event tuples are not missing evidence.
Readers must bind events to exact session/cursor/provenance, validate the entire
consumed prefix and return new portable events with incremental source omissions.
An adapter can explicitly set internal `losses_cumulative=True` for full validated
prefix totals. Core compares those totals with the exact same-source loss ledger,
adds only nonnegative differences and refuses a decreased or missing prior count.
Loss-only updates preserve conversation events and do not select another source;
other readers retain incremental behavior. This flag is not a CLI or JSON field.
An imported prefix must carry the verified canonical ProjectionBoundary needed to
resolve an interrupted import; never infer lineage from text equality.

Native writers create a new inactive native session and return a verified exact
identity, requested canonical projection and transformation/omission counts. They
must not edit an active or existing native history. Shared code persists a private
content-free known candidate before readback, reads its exact cursor/projection,
checks ordered portable payload digests when no transformations were reported,
then probes inactivity before completing the mapping. Lossy projection verification
requires trustworthy adapter-native prefix/projection evidence. An uncertain writer
or readback leaves the import unresolved. Retrying synchronization reads a known
candidate; it never repeats a potentially completed native write. An unknown
candidate requires an explicit exact session and verified full projection proof.

Run supplies a neutral pre-materialization guard to the shared synchronization
operation; direct sync uses that same activity guard at the common boundary.
Both check every exact retained local source/destination/writer, including older
projections when agent.json is absent, before creating another import intent or
Native write. Portable-only source IDs require no source-machine query. Explicit
sync retains its independent checkpoint behavior. Native probes remain
inside their adapters; the guard introduces no native format or name logic.

SyncResult.history_pin is private launch metadata and excluded from public JSON.
HistoryPin binds physical shared-index, local-checkpoint and import digests,
including absence. A missing index is disabled only when no conflicting local
checkpoint/import/recovery evidence survives. Normal run enables storage under the existing writer lease;
the positively verified empty-session plan also binds its empty store under that
lease. The pin is captured before the lease ends; preview pins
its physical initial state while computing planned changes in memory.
HistoryStore.unchanged(pin) acquires the same OS lease as all history writers and
validates the pinned state without enable/recovery. Launch nests the target lock
inside that lease only for final proof/spawn, then releases both before waiting.


ConfigureRequest separates the fixed launch directory (for legacy instruction cleanup and ignores)
from the selected integration directory. Its executable tuple is an installed,
isolated, version/origin/code-bound public invocation; adapters own native quoting,
paths, dictionaries, resources and native timeout budgeting. Runtime guard failure
is stderr-only and dispatches no operation. Use importlib.resources for packaged
assets; no Codex/Claude JSON templates or concrete installation branches belong in
common code.

Configure dry-run must perform all validation without writes. ConfigureResult lists
absolute file paths/actions and content-free descriptions/warnings. Preview/apply
results must remain stable for one plan. Common code preflights every selected
adapter before actual configuration, rejects overlapping/out-of-root plans and
validates common edits. Each adapter must revalidate its native file state before
writing, preserve unrelated entries/matchers/order and protect user-owned resources.
There is no cross-file or cross-adapter rollback transaction. The generic
configuration.py helpers provide snapshot/atomic edits, one-array owned-entry
replacement, strict JSON object I/O and signature-protected resource updates; they
know no native schema/path. See [configuration](configuration.md).
