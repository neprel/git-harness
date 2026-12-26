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

`NativeSession` carries the actual Native SID, cwd, action endpoints and an
optional process association captured in memory. A PID and creation time bind
that process; constructing the dataclass does not verify it. Current actions
must pass the owning adapter's process, profile, target and recipient checks.
Saved addressing or history data grants no current process authority.

`history_context` is optional opaque, noncredential source metadata. Core does
not parse Native schemas. Existing per-harness descriptor fields retain necessary
read coordinates and exact import identity. An owning reader validates those
coordinates against the selected environment, Native SID and source. A first
unbound lookup can establish the actual cwd; later reads with captured context
or path must keep that cwd. No runtime generation or saved owner is reconstructed.

`ProbeRequest.registration_path` and `SendRequest.registration_path` carry the
canonical selected file. Native target validation remains inside the adapter;
Core does not append a filename again. `LaunchRequest` separately carries cwd,
registration path, environment and an optional exact requested SID. Launch
planning is read-only and returns argv/cwd/environment. Common code inherits
Native terminal streams, spawns the plan and preserves the child's nonzero status.
A saved SID must not silently become a new conversation.

`Capabilities.identity_environment` declares the adapter's identity variables.
Core removes the declared union before launch planning and preserves unrelated
model, provider, auth and configuration values. An adapter may supply verified
identity for its requested child. Versions reported by capability metadata are
test evidence, not a version-number admission list.

`history.py` owns the portable event model, chronological event-ID union, existing
JSONL/index storage, loss accounting and short locked saves. Native cursors are
reader-local RAM values; ordinary full-source collection never saves a cursor,
offset, source hash or graph checkpoint. Existing legacy cursor/journal readers
serve guarded recovery only. See [history](history.md#portable-history-and-local-source-data).

`HistoryStore` reads actual segments and rebuilds derived summaries. The existing
index retains authoritative content-free loss metadata. Its writer validates
identity/content and tool links before publishing additions through adjacent
atomic files. A later full scan completes interrupted saves by ID. Preview
performs validation in memory without locks, recovery, temporary files or Native
writes. Read-only status never enables storage.

`synchronize` is the common sync/run operation; it invokes owning readers directly,
not another CLI process. Native I/O happens outside short history/target locks.
Selection and history pins are rechecked before collection or launch publication.
`launch.py` owns the serial five-second parent loop, startup/final collection and
exact resources created by that parent. There is no detached collector or durable
read-progress tree. Direct callbacks remain lightweight.

`session.py` owns target resolution, selected addressing and fresh Native
discovery; see [registration](registration.md). `processes.py` owns actual worker
records, resource locks/startup/stop; see [workers](workers.md). `delivery.py`
owns typed delivery outcomes and guarded dispatch. `tmux.py` owns separately
attested terminal fallback; see [delivery](delivery.md). Native formats, hooks,
configuration and resources remain in each harness package. Packaged OpenCode
`plugin.ts` and Pi `extension.ts` use `importlib.resources`.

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

Native readers return validated `ReadHistoryResult`, `Unsupported` or exact
`MissingHistory(session, reason)`. An empty event tuple or transport error does
not prove missing history. Full reads bind SID/cwd/profile/provenance and preserve
complete supported events, Native clocks, branch selection and omission totals.
Core reconciles full-source loss totals by source/reason. Missing/invalid ordering
clocks use deterministic Native order; writers still require valid serialized
clocks where their Native format requires them.

Native writers create a new inactive destination without editing an existing
conversation. They return its actual SID, requested projection, losses and exact
copied Native events after owning validation. Core stores copied IDs/content
identities and original canonical IDs, then validates readback. Only proven copied
events are excluded from export; new own turns in the same read remain collectable.
Missing copies cannot count as coverage or silently cause a replacement import.

One unresolved creation outcome is saved in the existing descriptor before the
Native call. Unknown outcomes block only automatic recreation of that import.
Known candidate readback can complete identity mapping without another write;
older verified SID maps survive later attempts. There is no new import broker,
progress file or global launch/message veto. Owning mutation inactivity checks
remain separate from ordinary read availability.

Portable receiving preparation uses actual receiving environment/target and
existing materialization outcomes. Copied provenance alone does not establish a
local source. Same-context lost-source continuation requires the saved-history
choice; corruption and unresolved imports cannot bypass it. Disclosure distinguishes
saved context from latest source catch-up. See [handoff](history.md#git-handoff).

`SyncResult.history_pin` is internal launch data, excluded from public JSON. It
binds current common files and any legacy recovery data; selected descriptor
identity is checked independently. Final spawn briefly holds the same history
serialization and target lock, then releases both before waiting. Native reads,
terminal prompts and child exit waits never run under those locks.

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
