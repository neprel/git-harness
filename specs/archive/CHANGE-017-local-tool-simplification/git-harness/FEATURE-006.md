# Configuration and lifecycle integration

## R1 - config

Write a short managed block to AGENTS.md in current directory. --config-dir selects directory for harness integrations (default current directory). --harness repeatable selects one or more, default all. --dry-run shows files and changes without writes. Merge valid existing settings and preserve unrelated hooks/plugins. Refuse invalid files; do not overwrite user-owned content. Repeated config is idempotent. Use an installed Git Harness executable or module entry point for hook calls; report a missing executable or required native trust. Do not auto-trust hooks, install global config, or change permissions. Add Git ignore rules for temporary session artifacts without ignoring persistent history; honor configured directory names. Preserve symlinks. Document how to install links or explicit config at nested launch directories where harness does not inherit ancestor config.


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

Managed block (keep under 100 words):

```markdown
<!-- git-harness:begin -->
## Agent communication
Use `uvx git-harness message --target PATH "TEXT"` to contact a running agent. Use `uvx git-harness check --target PATH` to check availability. Run `uvx git-harness prime` for usage. Lifecycle integrations register sessions. If registration is missing, run `uvx git-harness init` inside the session.
<!-- git-harness:end -->
```

Required native trust/consent actions and exact non-inherited nested setup steps
MUST appear as concise setup results on config stdout unless --quiet. Keep stderr
empty on success and keep ordinary nonfatal adapter warnings suppressed by
default. Dry-run shows required actions without changing files or trust. Reuse
this same selected-adapter setup operation from run; do not configure every
harness during one selected launch. Run's interactive diagnostics follow
FEATURE-003 R6; never inject setup chatter into the native UI.

## R2 - prime

Print concise Markdown (target <=200 words) with init, check, run, stop, message, watcher, timer, sync, config and help examples; explain default target and foreground/background. Use `--from .` when a reply is necessary. To reply, use the received `from` value as `--target`. No model calls or filesystem mutation.

## R3 - Lifecycle

Keep deterministic native hooks/plugins small. Startup records verified native
SID/process/cwd and the fixed selected target. Exit stops only workers bound to
the captured original session label/process; repeated or stale callbacks do not
replace a live session or stop a successor's workers. Follow FEATURE-003 R5's
simple identity model; do not enroll activation nonces or reconstruct callback
ownership from the newest descriptor. Same-SID reload may refresh an endpoint
without changing the label or destroying workers.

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

The config command calls the common Harness.configure interface. Each harness owns its integration resources in its Python package and knows the native installation paths. Use importlib.resources to read packaged files. Build Codex and Claude hook fragments as Python dictionaries in their adapters. Do not ship hooks.json or settings.json templates. Keep OpenCode TypeScript with OpenCode and Pi TypeScript with Pi. Keep additional helper assets with the harness that uses them. Do not put these resources in a shared templates directory. Keep managed AGENTS.md text and prime output in their command modules or shared harness-neutral functions. The config command MUST NOT contain harness-specific installation branches. Test resource access from an installed wheel.

## R6 - Selective configuration merge

Read the existing user configuration before a write. Create a file only if it does not exist. Update only entries owned by git-harness. Identify these entries by the stable direct absolute Python/PyPy interpreter-token plus exact isolated module/argument signature documented by configuration. Reconfiguration replaces a moved or missing historical interpreter location without executing it; non-Python, relative, wrapped and unrelated-module commands remain foreign. Preserve any documented interpreter-naming limitation; no executable hash or old-path equality is required. Preserve unrelated hook entries, matchers, order and other settings. Do not replace a complete lifecycle event array. Do not use a generic recursive merge for arrays. Reject invalid JSON or incompatible structures before a write. Do not change files that already have the required configuration. Use atomic writes. Do not change a user-owned TypeScript file that has a conflicting name. Test first install, repeated install, upgrade, unrelated hooks, invalid JSON and dry-run.
