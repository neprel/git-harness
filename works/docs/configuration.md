# Local configuration and usage

See the [CLI reference](cli.md#config) for complete options, outputs and errors.
`config` prints required native trust/consent and non-inherited nested setup
actions on stdout unless quiet; success stderr is empty. These are setup results,
separate from suppressed nonfatal warnings. Normal config gives a short file-count
summary; verbose and dry-run retain selected edit paths/descriptions. Dry-run
reports required actions without writes.
Normal `run` uses the same selective setup operation for its explicit or saved
harness at the resolved target launch directory. Other adapters remain untouched;
`config` grants no Native trust; launch retains Native-owned policy and prompts. Run previews plan setup without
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

`config` manages one directory-ignore block in `.gitignore` in the command
launch directory. It does not create AGENTS.md or inject communication guidance;
project-local MCP supplies tools, and CLI help/prime remain available. An exact
previous generated communication block is removed on explicit setup, preserving
all surrounding bytes. Customized, unknown or malformed markers remain untouched
with a manual-review message; they do not block native setup. It calls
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
definitions. Config does not grant that trust. Callbacks publish only verified Native observations; they do no bulk history work
or borrowed worker cleanup. Shared-daemon callbacks can refresh the same selected
SID; changing it requires an explicit managed/user selection. A shell's
`CODEX_THREAD_ID` alone is insufficient discovery. Same-location package updates
keep configured commands valid; if the executable moves, rerun config.

Codex managed run uses the supported Native-owned local daemon and remote TUI,
or joins an already validated selected backend. The foreground view detaches on
exit; Git Harness does not stop that shared backend or other views. Check/message
do not start a backend. Fresh intent may create a real zero-turn Native root;
Continue/resume retains its exact saved SID. Receiving cwd/HOME/profile, loader,
model/gateway and Native policy remain in effect. Native may apply its own project
trust rule during root creation; Git Harness supplies no trust/permission override.
Actual mode/platform results remain version-scoped in the verification guide.
Unknown interfaces refuse rather than select a substitute client or conversation.
Completed queue submission is distinct from model processing; no terminal fallback
is enabled from visible composer text. Managed cleanup covers exact workers the
parent created. For later external CLI workers, use their exact selectors/normal
stop or GC; a callback does not acquire them from today's SID.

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
Shell `init` cannot reconstruct the plugin's current frontend association from a
manual session ID. Native queued send is also verified on Linux ARM64, including
idle/busy admission. A validated completed queue response remains success when
the view later retires; future operations must revalidate the current recipient.
Installed Linux first-start `run` is verified for two explicit files with one cwd,
default names and a custom non-JSON FILE in nested project directories. Each has
native parent binding, fresh public check and actual Core message delivery.
Saved-session `run` is verified after normal view exit while the same captured
backend remains alive and reports the session inactive. Preview preserves target
configuration; the resumed Native TUI uses the saved SID and context. A verified
live session gets the common continue/cancel choice; stale or unconfirmed
addressing is not an independent launch veto. Native writer/attach refusals remain
real refusals, with existing conversation bytes preserved. Linux live-backend history checkpoint/repeat and former
session reads are verified. Linux imports create a fresh native session on a
verified running managed service through the official import API and exact
readback. Installed public CLI import, interrupted candidate recovery and a
receiving native TUI with prior context plus one new turn are verified with a
synthetic source. This is not a native cross-harness Core migration result.
Earlier release observations after backend stop retain their original scope.
Current cold history uses the exact saved persistent origin through the supported
read interface; historical process records are not current action authority.
The foreground client retains its normal Native service/attach behavior.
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
and durable read-origin records contain no credential.
Plugin cleanup callbacks do not look up successor worker handles or do bulk history work.
Managed `run` checkpoints after its foreground child exits. After an ordinary
direct launch, use explicit `sync` or the next managed run to checkpoint retained
native history. The native host may not await plugin cleanup on TUI quit: use
explicit `stop` to reconcile triggers. The managed parent retains the exact
worker records it created and cleans those resources independently of later
selection; helpers keep the Native startup environment snapshot.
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
grant Claude Inbox policy or enable development Channels. Exactly recognized old
Claude delivery declarations are removed separately; existing user servers,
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
changes no approval policy or existing file modes. Native callbacks preserve their stdout protocols and perform lightweight
publication/delegation. The managed parent serially checkpoints supported stable
history on a five-second cadence, before resume/switch and after exit. It keeps
its exact created worker handles for cleanup even after a history failure or
selection change. Direct sessions use explicit sync or later startup catch-up;
SID-only callbacks do not borrow current worker handles. Native stderr/diagnostics
and actual mode/lifecycle limits are described in the verification guide.

## Nested directories and files

Legacy AGENTS.md cleanup and .gitignore use the command launch directory; integrations use the separately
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

The managed ignore block contains only `.harness/` by default: no leading slash,
temporary prefix or individual file patterns. A custom `GIT_HARNESS_DIR` produces
its literal escaped directory name followed by `/`. The unanchored rule covers
that directory at any depth and all its descendants: public descriptor, saved
triggers, history and private runtime. `GIT_HARNESS_FILE` does not add a rule.
Names containing line breaks cannot be represented literally and configuration
refuses before writing rather than broadening the rule.

Reconfiguration replaces only the old managed block. Unrelated user rules and
tracked files remain unchanged; config never deletes data, untracks files or
performs a Git operation. Deliberately include selected descriptor/saved-config
or portable history files with `git add -f` when untracked; see
[Git handoff](history.md#git-handoff). Do not include the entire private runtime.

Direct FILE layouts outside the configured directory, atomic temporary files
beside other configuration destinations, external `--config-dir` destinations
and external symlink referents are outside this rule. Manage their ignore policy
explicitly if needed; config adds no extra patterns or external ignore files.
Atomic writers retain their existing cleanup behavior.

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

Claude uses Native session metadata and its Inbox Socket. Configure the actual
launch directory with `git-harness config --harness claude`, then use
`git-harness run --harness claude` or an ordinary `claude` launch. Fresh/resumed
managed children no longer select development Channels. Normal Native project
trust and inbound accept/hold/refuse/authentication policy remain authoritative;
Git Harness does not enable flags, borrow recipient tokens or approve permissions.

Configuration selectively merges direct `SessionStart`/`SessionEnd` callbacks into
local `.claude/settings.json` and keeps the general `git-harness-tools` MCP server.
It removes only the exact previous Python stdio `git-harness` Channels declaration.
Customized/unknown declarations and unrelated hooks/MCP/settings remain untouched,
with a setup action for customized legacy entries. Dry-run changes no bytes;
repeated setup is idempotent. Native trust decisions and user profiles are not
copied or rewritten. Configure each nested launch directory or provide its normal
Native settings link; no recursive setup is performed.

The Native `SessionStart` hook exports `CLAUDE_CODE_MESSAGING_SOCKET`. The callback
binds it to the actual Native SID/process/cwd/profile and selected registration;
there is no MCP helper or endpoint registry. The managed supervisor preserves an
endpoint published by the same child. Missing socket metadata does not manufacture
a connection or require a model prompt. Check/send re-observe the current selected
session and exact socket; an old URL, file or another session is not a receiver.
The same Native association supports managed periodic/final history and cold
catch-up without a persisted activation ledger. Actual receiving, transcript,
restart and bothOS results require the release's matching qualification evidence.

Delivery sends one newline-delimited Native user frame over that local Unix socket.
Unicode/multiline text and the existing JSON `--from` envelope remain literal.
Completed submission returns accepted/exit0 and `Message sent.` without an extra
acknowledgement. This is submission, not proof of model completion or policy
acceptance. Native hold/refuse behavior remains Native-owned; an empty socket
response is not a receipt. Connection failure before a write is unavailable;
a failed or timed-out write is uncertain/exit5 and is never retried automatically.
No socket is opened by a readiness probe, and no screen/composer, terminal input,
headless replacement session or Channels fallback is used.

Existing ordinary and legacy Channel JSONL codecs keep their literal content,
branch/cursor/provenance checks and history compatibility. No Native peer envelope
is stripped or guessed from provider requests. Synthetic socket/configuration/
startup controls are separate from actual Native receiving, reply, persisted Inbox
history and bothOS compatibility; those remain release-integration qualifications.
Prior release reports keep their original Channels/version/mode scope.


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

A readonly SDK snapshot is available independently of Core publication; a
publication-only refusal does not close a healthy Native listener. The parent
verifies its actual Node/Unix peer before explicit selection. SEND validates the
current target's logical ID, SID and same socket against the current SDK scope;
a probe cannot activate or adopt a target. Same-SID extension reload can replace
its actual endpoint without a private generation. Normal managed exit checkpoints
the captured source and cleans only the parent's created worker records. A stale
callback cannot borrow a successor's handles. Completed supported Native
submission returns success; partial/unknown submission is not retried. See
[delivery](delivery.md). Changed Native startup/receiving behavior still requires
its separate actual platform qualification.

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
