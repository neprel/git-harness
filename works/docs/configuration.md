# Local configuration and usage

See the [CLI reference](cli.md#config) for complete options, outputs and errors.
`config` prints required native trust/consent and non-inherited nested setup
actions on stdout unless quiet; success stderr is empty. These are setup results,
separate from suppressed nonfatal warnings. Dry-run reports them without writes.
Normal `run` uses the same selective setup operation for its explicit or saved
harness at the resolved target launch directory. Other adapters remain untouched;
native trust is never granted automatically. Run previews plan setup without
writes, and interactive setup diagnostics use the existing target log.

Configured modes depend on actual native process, entry, session and transport
contracts on Linux/macOS. The [mode table](../README.md#five-harnesses-explicit-boundaries)
is not an application-release or CPU allowlist. Native test environments and
actual verification evidence are described in [testing](testing.md).

Native formats may add fields or omit optional observations. Git Harness keeps
usable results and retains nonfatal warnings in existing structured fields and
available diagnostics, without ordinary warning lines or creating logs for
read-only commands. Warning details identify the harness, operation and field
without printing its value. JSON output remains on stdout. Missing
timestamps or diagnostic release information do not invent replacement values.
If required recipient, owner or conversation data cannot be verified, only the
requested command fails with an error. The native session and unrelated workers
remain running. Existing history-prefix, delivery and callback-authority checks
still apply; an uncertain admission never permits an automatic retry.

`git-harness prime` prints Markdown with operational commands and the MCP entry, default target `.`,
foreground/background workers and sender/reply examples. It is under 200 words
and makes no model calls or filesystem changes. Its primary Markdown remains on
stdout with `--quiet`.

`config` manages one marked block in AGENTS.md and one artifact-ignore block in
.gitignore in the command launch directory. Other text stays unchanged. It calls
Harness.configure for native integrations under `--config-dir` (default `.`).
The adapter owns its native file paths, schema, Python-built hook dictionaries
and package resources. The shared command has no native installation branches.
OpenCode uses its configured native TUI registration/probe integration. Codex
uses its owned native backend and remote TUI. Claude and Pi setup is described
below; see [Antigravity setup](antigravity.md) for its configured native commands.
Each adapter requires its documented native interfaces, configured mode and normal trust.
Portable/fake tests alone do not establish native compatibility.

`config --harness codex` selectively merges Python-generated SessionStart and
SessionEnd commands into `.codex/hooks.json`. It preserves unrelated commands,
group settings, file modes and native configuration. Enable the native hooks
feature and grant normal native trust yourself. Where Codex asks to review new or
changed hooks, use its normal Review hooks dialog or `/hooks` for the exact
definitions. Config does not grant that trust. In an owned run, managed hooks
acknowledge the verified foreground context without registering or cleaning up;
Core retains its original startup/finalization receipt. Direct ordinary shared-daemon registration and live queue delivery are verified
separately from scoped managed run/resume/finalization. A manual shell's CODEX_THREAD_ID alone
is insufficient discovery. Same-location package upgrades keep configured callback
commands valid. If the executable moves, rerun config for its new location;
do not edit live registration
or history to repair hooks. Direct native sessions require `git-harness stop`
for trigger cleanup because SessionEnd does not carry an original Core receipt.

Codex `run`, native queue and history require the actual backend/TUI and history
contracts. Each run starts an owned native backend and remote
TUI, then attempts
final history checkpoint and original-session trigger cleanup on exit. It preserves
the selected native home, settings and trust. It accepts only the directly provisioned
native executable on PATH; unverified wrappers and direct managed
shared-daemon association are unsupported. This is a native interface/identity
requirement, not a release-number or CPU allowlist. It does not stop a global daemon or
start a backend during check/message. Native queue receipts mean admission, not
model processing. No terminal fallback is enabled from visible composer text.

A real Codex history import uses a bounded temporary native backend to read the
destination's effective configuration before writing a new rollout. It records
the selected provider in that rollout; it does not create a TUI or model turn.
Preview, cold history reads, check and message do not start this backend.

`config --harness opencode` installs managed `tui.ts` and `registration.ts` under
`.opencode/plugins/git-harness/`. Ownership uses the leading
`// git-harness:managed-opencode:v1` signature. It uses native project plugin
discovery and leaves existing CLI settings and unrelated plugins unchanged.
Startup resolves the target through the installed Python helper using the native
process's `GIT_HARNESS_DIR`/`GIT_HARNESS_FILE` snapshot. No registration names are
baked into the installed plugin. For a Core `run`, the helper instead consumes
the exact canonical file selected by Core, separately from the native cwd; this
private startup selection grants no ownership authority. The helper invokes the installed package directly.
Default and overridden names, a regular project and two nested role directories
were tested with one root plugin and no nested copies. Configure the shared
project root; outside that project's discovery, run `git-harness config --harness opencode`
in the actual launch directory. OpenCode finds a Git/Hg project boundary;
without one, its project-local plugin lookup starts at the launch cwd. A non-Git
root launch with local config is verified. Non-Git nested launches do not inherit
an arbitrary ancestor's plugin; they need the local setup above. A shared plugin
inside the verified project boundary needs no per-directory copy.
The client must provide the required TUI plugin/API contract and retain its normal
plugin trust requirements.

Public checks verify the captured native view and independent backend activity.
Shell `init` cannot reconstruct the plugin's live local receipt from a
manual session ID. Native queued send is also verified on Linux ARM64, including
idle/busy admission and uncertainty when the view retires after the actual receipt.
Installed Linux first-start `run` is verified for two explicit files with one cwd,
default names and a custom non-JSON FILE in nested project directories. Each has
native parent binding, fresh public check and actual Core message delivery.
Saved-session `run` is verified after normal view exit while the same captured
backend remains alive and reports the session inactive. Preview preserves target
proofs; the resumed native TUI loads prior context and adds a turn under a fresh
Core activation. Busy backends and live or unknown views with lost endpoints
still block a new launch. Linux live-backend history checkpoint/repeat and former
session reads are verified. Linux imports create a fresh native session on a
verified running managed service through the official import API and exact
readback. Installed public CLI import, interrupted candidate recovery and a
receiving native TUI with prior context plus one new turn are verified with a
synthetic source. This is not a native cross-harness Core migration result.
After normal backend stop, installed Core run is verified to resume the same SID
and context, then accept a new turn under a fresh activation. Actual cold history
uses bounded native standalone CLI helpers for the exact saved persistent database
only after known backends and named replacements are positively absent or ended.
The ordinary foreground client starts its normal replacement managed service.
Cold import and interrupted candidate recovery are verified with a synthetic
source; it does not itself prove native cross-harness routes. Current configured-mode
evidence also covers the all-five native cycle on hosted macOS ARM64; see the configured modes above.
On the verified running backend, the exact native session-not-found response
can attest missing history after health/origin checks. Public sync restores a
validated canonical copy to a fresh SID, and repeat sync reuses it. Core same-harness
restore is verified through the real helper, prior context and one new turn.
Generic404 and transport errors stay uncertain; an absent row never replaces
the separate native activity query or the existing view ownership checks.
Managed bindings retain a noncredential native service-file/effective-database
origin. History reads and activity checks can reconnect to an already-running
replacement only after its actual process/profile/database and native SID/prefix
match. In-memory context requires the exact original live instance; older bindings
without an origin remain live-only. Probe and send do not start a service.
Strict previews refuse required cold initialization before invoking the CLI;
actual cold history leaves no persistent managed service or scoped helper.
Conflicting receiving profile/database settings remain uncertain.
Messages keep their original backend instance binding. Backend credentials come
fresh from the verified native process/profile and stay in memory; registration
and ownership records contain no credential.
Plugin cleanup stops only captured-owner triggers and does no bulk history work.
Managed `run` checkpoints after its foreground child exits. After an ordinary
direct launch, use explicit `sync` or the next managed run to checkpoint retained
native history. The native host may not await plugin cleanup on TUI quit: use
explicit `stop` to reconcile triggers. Retirement serializes cleanup of the
original owner's triggers before a successor init. Cleanup callbacks capture
the original receipt; helpers keep the native startup environment snapshot.
A surviving backend does not establish
that an exited view is still current; such checks remain unknown.

## Project-local MCP tools

Every selected adapter also installs the separate `git-harness-tools` stdio entry
for the ten operational CLI tools. Run configuration in the intended agent folder:

```sh
cd agents/developer/1
git-harness config --harness codex --dry-run
git-harness config --harness codex
```

Use the selected client's normal project/server/tool trust. General tools do not
enable Claude Channels or replace its `git-harness` server. Existing user servers,
comments where supported, native policies and settings remain; invalid/conflicting
config fails locally rather than selecting global settings. Repeating setup is
unchanged; preview does not write. The installed command binds the selected agent
target, including nested layouts/custom DIR/FILE. Native discovery must still load
the entry. See the [five-client map and MCP lifecycle](mcp.md#five-client-local-setup)
for paths, captured cwd/target bases and new-window `run` behavior.

## Selection, plans and ownership

Omitting `--harness` selects all registered adapters declaring configuration
support, in registry order. Explicit selection is repeatable and deduplicated in
order. No supported adapter, or an explicitly selected unsupported adapter,
returns exit 4 without writing common files. Declared support that fails preflight
is surfaced, not silently skipped.

Use `config --dry-run` to show paths/actions without creating directories, locks,
temporary files or native configurations. Every selected adapter preflights before
actual configuration. Invalid/incompatible JSON, managed markers, unsupported
operations, out-of-root paths, overlapping plans and user-owned conflicting
resources refuse installation. Diagnostic descriptions contain no config contents.

Managed instruction ownership is the complete unique lines
`<!-- git-harness:begin -->` / `<!-- git-harness:end -->`; the block is under 100
words. Ignore ownership uses `# git-harness:begin` / `# git-harness:end`.
Repeated installation is a byte/mtime no-op when configuration already matches.
Unknown or incomplete/duplicated markers fail rather than rewriting user text.
Unrelated instructions, ignore lines, hook entries, matchers, order, plugins and
other settings remain intact. Updates replace only adapter-identified owned entries,
not entire native lifecycle arrays. There is no recursive merge of arbitrary arrays.

Adapters recognize generated callbacks by the isolated `-I -B -m` form, exact
adapter module and supported callback arguments. Native stdio entries use the
same command/argument form. Helper resource updates require the adapter's stable leading ownership
signature. A conflicting user-owned TypeScript file is never overwritten.
Codex/Claude fragments must be Python dictionaries, not packaged settings.json or
hooks.json templates. OpenCode/Pi resources stay in their own harness packages.

## Installed invocation and trust

Hooks use the absolute installed Python path with `-I -B -m` and an adapter module.
Each callback is one direct command; there is no inline program, package-version,
origin or digest binding. Project/PYTHONPATH shadow modules remain excluded.
Supported callback entry points, arguments and input/output contracts stay compatible
across package updates at the same installed location. Runtime handlers still verify
the actual native process, session, target and original owner.
Config checks that the installed invocation runs with a bounded command smoke test.
It grants no native trust and performs no hook-time download or global install.
Keep the installed environment available. A moved or missing executable requires
normal configuration of its actual location; an upgrade alone does not require
regenerating callbacks.

Review and grant native hook/plugin trust yourself. Config grants no trust and
changes no approval policy or existing file modes. Native adapters must budget
registration and original-worker stop within their verified native timeout and
preserve native stdout protocols; diagnostics use stderr. Bulk checkpoints run on
explicit sync, before managed resume/switch and after normal managed exit; owned
foreground cleanup still attempts stop after a checkpoint failure. Native
lifecycle behavior, timeout values and ownership proof require the corresponding
adapter acceptance tests before support can be advertised.

## Nested directories and files

AGENTS.md always uses the command launch directory; integrations use the separately
selected config root. For a shared project config, invoke config from each intended
launch directory with the same explicit `--config-dir` path. No arbitrary nested
directory is modified recursively. Each launch still registers independently in
its own configured target. Shared integration commands must not bake in the config
root or the last configuration invocation's working directory as a session target.
A native startup integration obtains verified per-runtime launch evidence and
freezes that target for its lifecycle. Where a native client does not inherit ancestor config,
the adapter must report exact tested local-link/explicit-config instructions;
common code does not guess inheritance or native loading paths. Follow the
adapter-specific nested setup below and in [Antigravity setup](antigravity.md).

Ignore rules cover direct and nested watcher/timer `*.pid` files, configured
`.FILENAME.*` runtime/temp namespaces, the configuration writer's temporary prefix
and portable `history/` directories beside the registration. With defaults, the
history rules are `/history/` and `/.harness/history/`, relative to the launch
`.gitignore`. `GIT_HARNESS_DIR` and `GIT_HARNESS_FILE` are snapshotted at startup;
Git pattern characters are escaped literally. The public descriptor (including
saved triggers) remains visible unless an unrelated user rule ignores it.

Reconfiguration replaces only the managed block, including obsolete managed
rules. It never deletes history, untracks existing files or commits data. To
transfer history deliberately, include the intended index and JSONL files
explicitly; see [Git handoff](history.md#git-handoff). Existing user rules are
preserved, with no generated negation overriding them. If a broad rule would hide
the public descriptor or its directory, config omits or narrows that rule. For
example, `GIT_HARNESS_DIR=history` omits `/history/` while retaining
`/history/history/`; review other artifacts in that colliding namespace before
staging them.

Configuration writers still create temporary files beside each destination.
The generated recursive prefix rule covers these within the launch directory,
including integration subdirectories. A collision with configured public names
selects an underscore-extended prefix. Line breaks in path components use
single-character wildcards confined to artifact patterns, never raw rule lines.
A launch-directory ignore file cannot cover external `--config-dir` destinations
or external symlink referents. Config does not add ignore files in those unrelated
directories; manage their ignore policy separately.

Existing regular-file symlinks and directory links are preserved; edits atomically
replace a validated referent with its existing mode. Dangling/looping aliases,
invalid parent layouts or changed file bytes/modes/aliases refuse. Each file is
revalidated before replacement. A failed replacement cleans only its own temporary
file. These are per-file atomic edits, not a transaction across multiple native
adapters/files. A concurrent change or later I/O error can leave earlier owned
changes installed; inspect the reported error and rerun after resolving it. No
rollback may overwrite newly edited user data. Only explicitly selected local
paths are written; do not use tests or config to modify a user's real home/global
native settings implicitly.

Claude uses the documented native process interfaces; Channels is explicit opt-in. Use
`git-harness config --harness claude`, then `git-harness run --harness claude`.
Configuration selectively merges Python-generated `SessionStart`/`SessionEnd`
entries in the selected local `.claude/settings.json`; unrelated hooks/settings
remain intact. Normal native project trust is still required. No trust flags,
global settings or credentials are installed. Nested native settings discovery
is unverified; configure that launch directory or arrange a native settings link.

The foreground helper retains its original registration receipt in memory. At its
child's OS exit it checkpoints history, then attempts original-worker cleanup even
if sync fails. Direct `SessionStart` separately observes the actual native
PID/birth, SID, cwd and selected profile once and registers that Claude identity;
it does not wait for MCP or a model turn. Same-SID reload retains the current
logical ID, private generation and endpoint. A verified native SID change retires
the private generation while preserving the logical ID.
Missing essential PID publication reports an integration error, never a made-up
registration. Actual publication/hook ordering remains a native acceptance gate.
Owned foreground startup retains the existing supervisor handoff and original
receipt; this change does not add an owned clear/fork registration protocol.
Direct versus owned SID/event behavior needs separate native qualification.

Direct `SessionEnd` does no bulk history work. It checks native parent
PID/birth/UID, target, SID and profile before capturing an owner for bounded worker
stop; owned runs retain their foreground finalizer. An unpaired callback does
nothing. Changes after capture cannot transfer cleanup to a successor. A delayed
SID-only event entering after A→B→A in the same process does not identify the
original generation. Existing saved source locators that show another private generation for
that process make direct End refuse cleanup, including after reload. These
locators only refuse ambiguous pairing; they never grant cleanup authority.
No callback nonce or enrollment registry is added. Native qualification must
establish actual ordering for the single-root pairing; managed original
finalization and explicit worker stop remain available. Direct history checkpoints
use explicit sync or the next managed run. A cold `run` resumes saved context from its captured native home.

An ordinary configured MCP connection without Channels is inert: initialize,
empty standard tools/resources/templates/prompts discovery, ping and stdin EOF
succeed without the experimental capability, ingress, notifications, registration
or worker cleanup. Actual startup registration belongs to the native hook.

Configure the actual native launch directory with `git-harness config --harness
claude`, then start an ordinary native TUI with:

```sh
claude --dangerously-load-development-channels server:git-harness
```

Keep the native development-channel option first in examples. The bounded parser
also accepts preceding `--model VALUE`, `--model=VALUE` and UUID
`--session-id`, `--resume` or `-r` options. It consumes option values as data;
unknown prefixes, literal prompts, `--`, missing values and ambiguous forms do
not establish selection. This is not a general native argument parser.
Normal project trust, MCP
consent, local-development confirmation and native Channels eligibility/policy
still apply. Configuration preserves unrelated entries and installs no permission
or entitlement override. An MCP connection without verified native selection is
insufficient. Existing `git-harness run` argv stays unchanged; automatic native
opt-in is deferred.

For the explicitly opted-in Claude TUI, Core selects
Channels first. Exact Unicode/multiline text and `--from` survive native receipt
and portable history. A possible write returns `uncertain`/exit5 because the
native protocol has no admission receipt. Busy input returns deferred/exit3;
native busy queuing is unsupported. No retry or fallback follows a possible
write. Definite pre-write unavailability can use the accepted safe tmux fallback
at an ordinary idle manual-mode120x40 composer. Unsent/busy/unverified input,
changed ownership or uncertain submission refuses or defers. Approval prompts
remain native; no headless session or second Claude is launched by delivery.

Direct normal-exit lifecycle and fresh graph-v3 channel history were verified
with fixed local mocks and normal native consent. Existing graph-v2 canonical
history continues ordinary reads/appends but conflicts on selected channel
history; no automatic cursor migration or canonical rewrite is performed. The
Linux evidence alone does not establish other platforms/builds; the
current hosted macOS qualification has separate recorded scope. Neither establishes
real-account eligibility, clear/resume re-enrollment or arbitrary native settings
discovery. Captured original callbacks cannot acquire a replacement owner's authority;
pre-entry SID-only replay has the ordering limitation described above.


## Pi native extension

`git-harness config --harness pi` installs the owned project-local
`.pi/extensions/git-harness.ts` without replacing unrelated native settings.
Configure the project root. Pi default extension discovery is tied to the actual
launch directory; arbitrary ancestor inheritance is not verified. For a nested
role directory, use native explicit loading, for example
`pi -e /absolute/project/.pi/extensions/git-harness.ts`. Core `run` supplies an
explicit verified extension and the exact selected registration file. Native
project trust stays manual. Symlink attachment and Windows socket integration
remain unverified; see current hosted macOS qualification in [testing](testing.md).

Managed `run` accepts a direct npm-declared entry or the known managed installer
launcher. It verifies that launcher's recipe, local version pointer and selected
package without executing preflight. The wrapper remains the executable, so its
Node/PATH/install-root choices and the captured profile, explicit extension and
resume file stay effective. No user PATH workaround is required for this layout.
Unknown or modified launch recipes fail with a named diagnostic; no other install
is searched as fallback. This does not initialize an unused native profile.

The installed helper binds the actual Node executable, package-declared Pi entry,
managed extension, native process and selected owner before registration. Ordinary configured
interactive Pi and Core foreground run are supported; RPC/headless sessions and
caller-supplied endpoints are not verified attachments. The extension publishes
a bounded Unix socket with restrictive permissions. Probe and message operate
on that existing TUI and never start a replacement conversation.

Same-SID reload preserves the Core owner and timer while replacing the extension
endpoint; the retired endpoint cannot act. Normal quit attempts final sync and
stops workers bound to its original receipt within the hook budget. Shutdown
sync is best effort; incomplete cleanup remains visible as a diagnostic. A stale
receipt cannot clean a successor. Native sends always remain uncertain; see
[delivery](delivery.md). These qualified operations do not establish every
cross-harness route or release-matrix acceptance.

## Install an owner-reviewed patch for bootstrap

A candidate wheel is not a published release. Use only the owner-selected,
independently reviewed artifact and verify its reported SHA256. Set
`harness_patch_wheel` to that wheel's exact local path, then install it with:

```sh
uv tool install --reinstall "$harness_patch_wheel"
git-harness --version
```

For the transition from old inline version-bound integrations, the owner manually
deletes the old generated integrations before running config. There is no automatic
old-command migration or compatibility wrapper; preserve unrelated user settings.
After this one-time reset, same-location upgrades preserve the direct callbacks.
The owner runs configuration from each actual
launch directory, first with `--dry-run`, then applies it and grants normal native
project trust. For the supervisor's Codex directory:

```sh
git-harness config --harness codex --dry-run
git-harness config --harness codex
```

Before starting the managed supervisor, the owner exits an existing TUI in that
pane normally and preserves its history. The owner starts only the authorized
supervisor pane with `git-harness run --harness codex`. Do not enable triggers or
import history as an upgrade shortcut. Verify actual registration and native
communication before declaring managed-fleet readiness. A successful config or
portable test is not native session verification. Publication, tags, trust and starting sessions remain owner
operations, coordinated separately from the repair's isolated tests.

Pi foreground launch requires both `pi` and `node` on the launch PATH and the
managed project extension. A missing entry/Node or missing/changed extension
reports its setup reason. Run configuration for the intended project and check
those executables before retrying a definite preflight refusal. A saved-origin
conflict remains a refusal; never replace it with a new session implicitly.
