# Configuration and lifecycle integration

## R1 - config

Do not create or inject an agent-communication block into AGENTS.md. General project-local MCP tools provide agent access; CLI help/prime remain available for deliberate use. Preserve user-authored instructions. On explicit config or run's existing configuration step, remove only a recognized previous Git Harness communication block between its known markers, idempotently and without modifying surrounding bytes. Do not create AGENTS.md when absent. Unknown/customized/malformed marker content remains untouched with a concise actionable result rather than being treated as owned text or blocking unrelated native setup; no broad instruction-file rewrite is allowed.

--config-dir selects the harness integration directory (default current directory); --harness is repeatable, default all. --dry-run reports exact selected edits without writes. Preserve unrelated hooks/plugins/settings and normal trust. Use installed direct callback invocations; do not install global configuration or alter permissions.

The managed launch-directory .gitignore block contains ONLY an unanchored escaped configured registration-directory pattern followed by slash: with defaults, exactly .harness/. No leading slash, temporary-prefix, history/worker/file patterns or negations are generated. All descendants of that directory, including agent.json, saved triggers, history and private runtime, are ignored by default. Honor a custom GIT_HARNESS_DIR with its literal escaped name. This directory rule does not hide explicit direct-file layouts outside that directory, external config destinations or symlink referents; document the actual scope rather than adding extra patterns. Preserve unrelated user rules and replace only the previous managed block. Existing tracked files remain tracked; no auto-untracking/deletion, and deliberate git add -f remains available for selected portable/config files. Atomic temporary producers keep their existing cleanup guarantees; removing the ignore prefix does not authorize changing unrelated files.

For Codex, Claude Code, OpenCode, Pi and Antigravity, each generated hook command
MUST be one direct launch command with normal argument quoting. Do not embed a
Python or shell program, installation-version argument, package digest, expected
package origin or file-enumeration/hash check in that command. Do not perform the
same version/hash admission checks behind its entry point. A package upgrade at
the same installed executable/module location MUST NOT alone invalidate configured
hooks or require regenerating them. A moved or missing executable still requires
normal configuration of its actual location. Native plugin/extension code retains
its existing integration behavior; its Git Harness callback calls follow this
same direct, unbound invocation rule.

Keep supported hook entry points and required input/output semantics backward
compatible when Git Harness is updated. Continue supporting previously accepted
native event/payload forms alongside newer compatible forms; follow FEATURE-003
R6 for unknown or missing optional fields and clear command-scoped errors for
missing essential data. Do not add release allowlists, compatibility registries or
extra processes. Runtime/session/target validation remains inside the existing
handlers and MUST NOT gain package version/hash checks.

The owner will delete the previously generated integrations and run config again
for this release. Do not add automatic migration or support wrappers for the old
inline version-bound commands. Preserve unrelated user hooks, normal trust and
all existing lifecycle, registration, delivery and history behavior.

The obsolete communication block is cleanup input only, never emitted. Its removal does not remove native status/Stop callbacks or the general MCP configuration. Preserve the separate existing legacy inline-hook policy; this change authorizes no compatibility wrapper or user hook migration beyond the recognized instruction block.

Required native trust/consent actions and exact non-inherited nested setup steps
MUST appear as concise setup results on config stdout unless --quiet. Keep stderr
empty on success and keep ordinary nonfatal adapter warnings suppressed by
default. Dry-run shows required actions without changing files or trust. Reuse
this same selected-adapter setup operation from run; do not configure every
harness during one selected launch. Run's interactive diagnostics follow
FEATURE-003 R6; never inject setup chatter into the native UI.

## R2 - prime

Print concise Markdown (target <=200 words) covering init, check, run, stop, message, watcher, timer, sync, config, MCP and help; show saved-trigger lifecycle and generic inactivity with links to full examples; explain default target and foreground/background. Use `--from .` when a reply is necessary. To reply, use the received `from` value as `--target`. No model calls or filesystem mutation.

## R3 - Lifecycle

Keep deterministic native hooks/plugins small. Startup records verified native
SID/process/cwd and the fixed selected target. Exit stops only workers bound to the captured original private generation/process/SID; repeated or stale callbacks cannot replace a successor or stop its workers. Follow FEATURE-003 R5 without enrollment/challenge protocols or adoption from the newest descriptor. Same admitted-runtime reload refreshes endpoints without changing generation or restarting workers; public agent_id remains stable across all valid transitions.

Native hooks must not perform bulk history sync/import/export or wait for a model
turn, endpoint handshake or repeated process attestation before allowing user
input. Keep native stdout/event semantics and consent. Preserve the original
owner in the foreground wrapper for lazy post-exit sync then worker cleanup;
ordinary direct launch uses explicit sync/next managed run if no verified
checkpoint was available. FEATURE-005 R5 defines durability limits and allowed
existing completed-turn checkpoints. No background observer is introduced.

Distinguish turn completion, root/session switch, compaction, reload and actual
exit using actual native events. A turn-end Stop is not process exit and cannot
stop current workers. An MCP EOF is not a new owner's cleanup permission.
If startup identity is not yet available, retain a pending lightweight discovery
without generating a prompt or busy-polling indefinitely. Publish registration
when actual SID arrives; until then report unavailable/unknown truthfully.
Native UI lifetime is not the startup timeout. Missing optional native fields
must not abort the TUI. Diagnose essential integration failures without silently
leaving registration attributed to a new harness that never registered.

## R4 - Nested and regular projects

No role names or directory conventions beyond target resolution in core. Test standard repo and repo/agents/role/1 and /2 with common config. Register each launch directory independently, never the config root. Where discovery is not inherited, config must report the required local link/config and provide exact tested instructions. Do not recursively modify arbitrary nested directories. Existing agent role skills remain optional consumers.
## R5 - Resource ownership

The config command calls the common Harness.configure interface. Each harness owns its integration resources in its Python package and knows the native installation paths. Use importlib.resources to read packaged files. Build Codex and Claude hook fragments as Python dictionaries in their adapters. Do not ship hooks.json or settings.json templates. Keep OpenCode TypeScript with OpenCode and Pi TypeScript with Pi. Keep additional helper assets with the harness that uses them. Do not put these resources in a shared templates directory. Keep prime output and narrowly recognized legacy instruction-block cleanup in command modules or harness-neutral functions; do not generate AGENTS.md guidance. The config command MUST NOT contain harness-specific installation branches. Test resource access from an installed wheel.

## R6 - Selective configuration merge

Read the existing user configuration before a write. Create a file only if it does not exist. Update only entries owned by git-harness. Identify these entries by the stable direct absolute Python/PyPy interpreter-token plus exact isolated module/argument signature documented by configuration. Reconfiguration replaces a moved or missing historical interpreter location without executing it; non-Python, relative, wrapped and unrelated-module commands remain foreign. Preserve any documented interpreter-naming limitation; no executable hash or old-path equality is required. Preserve unrelated hook entries, matchers, order and other settings. Do not replace a complete lifecycle event array. Do not use a generic recursive merge for arrays. Reject invalid JSON or incompatible structures before a write. Do not change files that already have the required configuration. Use atomic writes. Do not change a user-owned TypeScript file that has a conflicting name. Test first install, repeated install, upgrade, unrelated hooks, invalid JSON and dry-run.

## R7 - Restore saved triggers after managed registration

Only an explicit `git-harness run` (including MCP run's terminal command) automatically restores definitions. Native hooks, ordinary direct native launch, reload and same-process session changes do not become restart supervisors. Confirm the actual fresh managed registration through existing Core launch/current-owner state, outside native hooks and mutation locks held by those hooks; no model prompt or endpoint handshake is a prerequisite.

With no definitions retain ordinary blocking child waiting. Otherwise observe until the first verified current launch receipt or native exit, reconcile saved definitions once, then return permanently to ordinary blocking child waiting. Do not busy-poll a registered TUI or restart a worker after a user's stop in that same run. No total interactive lifetime deadline is introduced.

Start missing definitions detached through the installed invocation and typed saved settings. Reuse equivalent-current-worker exclusion, captured private owner generations, PID/birth checks and target locks; public agent_id alone is not current-worker authority. Safely retire positively stale records; unknown records remain untouched. A concurrent save/start cannot duplicate a worker. A fast-exiting native child cannot leave restored workers behind: recheck the captured owner before each start and preserve original-owner final cleanup. Unconfirmed registration starts no workers.

One operational definition failure must not kill the TUI or block restoration of independent valid definitions. Preserve its configuration, put a named failure in the existing target diagnostic log, and let check distinguish saved-but-not-running from running/unknown. Preserve native exit/finalization error semantics. Invalid saved configuration detected before spawn follows existing invalid-setup refusal. No new stdout/stderr noise in the native UI, log service or recovery registry.

Intervals and inactivity restart from fresh worker initialization; cron uses the next future scheduled instant. Never replay missed flight/offline ticks or events.

## R8 - Project-local general MCP setup

Configure the general FEATURE-013 server under a distinct `git-harness-tools` key at the selected agent launch directory for each requested harness. Use documented project/workspace-local configuration; preserve unrelated entries, normal workspace/server/tool consent and existing Claude `git-harness` Channels server. Do not write user/global MCP registrations or approve tools/workspace trust. Native-owned trust/log/cache state is not represented as Git Harness global configuration.

Use direct installed executable/module invocation without inline programs, credentials, version admission hashes or optional remote services. Bind the configured default target/relative-path context to the actual selected agent, including nested folders and configured DIR/FILE. Do not infer per-agent scope solely from repository root or host cwd: verify each selected client's actual project discovery. Selective config/run remains selective and idempotent; dry-run shows exact setup and required native trust without writes. A missing/unsupported native config interface gets an actionable scoped error, not a silent global fallback.
