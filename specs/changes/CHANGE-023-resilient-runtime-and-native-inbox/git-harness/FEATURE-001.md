# CLI and distribution

## R1 - Runtime

Use Python >=3.11, uv, `works/pyproject.toml` and a `works/src/` layout. Distribution and executable: `git-harness`; import package: `git_harness`. Provide a console entry point and `python -m git_harness`. Use watchdog, croniter, unique-namer and psutil. Use the standard library for other operations except the owner-approved official MCP Python SDK for FEATURE-013. Proposed dependency authorization is plain mcp>=2.4,<3 with its required locked transitive dependencies, without optional extras or another MCP framework; do not install it before this change is approved. Use session-migrate source as a reference, not a required runtime dependency by default. Keep `works/uv.lock` for reproducible development. Use a standard PEP 517 build backend. Build a wheel and source distribution.

Release numbering uses the 1.0.x series. Prepare the first release as 1.0.0;
subsequent patch releases use 1.0.1, 1.0.2 and so on. Keep package metadata,
reported version, distribution names and release examples consistent.

The console entry point is:

```toml
[project.scripts]
git-harness = "git_harness.cli:main"
```

Support `uvx git-harness`, `uv tool install git-harness`, `git-harness` and `git harness`. Use Git's native external command discovery; add no Git alias or wrapper script. The standalone utility and Git subcommand must work outside Git repositories. Test both from locally built distributions before publication. Do not retain compatibility aliases or legacy configuration names.

## R2 - CLI contract

All target commands accept `--target PATH` (default `.`, except system-wide `stop --gc` when omitted), `--timeout DURATION` (15s per transport operation unless stated otherwise), `--verbose/-v`, `--quiet/-q`, `--help/-h`. Reject conflicting verbosity flags. Root accepts `--version` and `--help`; each command has help. Bare `git-harness` and `git harness` dispatch to the same run workflow. Root `--harness H` selects that workflow explicitly; keep existing `run --harness H` syntax and all other subcommands unambiguous. Do not implement a second launcher/parser workflow. Duration syntax: positive number with ms, s, m or h; allow zero and `never` only for unavailability timeout. Reject invalid or negative values. Options are parsed as data, not shell source.

| Command | Additional parameters | Result |
|---|---|---|
| config | --config-dir PATH (.), --harness H (repeatable, default all), --dry-run | Install integration files and managed instructions |
| prime | none | Short Markdown usage on stdout |
| init | --harness H, --session ID, --claude-socket PATH, --opencode-url URL, --pi-socket PATH, --tmux-pane ID, --tmux-socket PATH, --no-tmux, internal --hook H | Register current or explicitly identified session; report registration without claiming live availability |
| check | --json | Read-only session, transport, trigger and history report |
| run | --harness H (saved or interactive choice if absent), --print | Ensure selected harness configuration, then start or resume; print mode plans setup/launch without writes |
| stop | --gc, --agent-id ID, --session ID, --watcher SELECTOR, --timer SELECTOR, --timeout DURATION (5s), internal --hook H | Stop target triggers or collect system-wide orphan workers with --gc; preserve history |
| sync | --harness H (current), --session ID, --dry-run, --json, internal --hook H | Checkpoint history and prepare requested native session |
| message | optional positional MESSAGE (stdin if absent), --from PATH (absent) | Submit one message and exit |
| watcher | --path GLOB (repeatable; required except remove), --ignore GLOB (repeatable), --events TYPES (all), --debounce 10s, --max-wait 60s, --inactive-for DURATION (absent), --message TEXT, --save, --remove NAME | Monitor changes or inactivity; optionally save/remove a named definition |
| timer | exactly one of --cron EXPR or --every DURATION except remove, --timezone ZONE (local), --message TEXT, --save, --remove NAME | Send scheduled ticks; optionally save/remove a named definition |
| mcp | --target PATH (.), standard help/verbosity; operation budgets apply to calls, not server lifetime | Serve project-local MCP tools over stdio; no interactive output on protocol streams |

Watcher and timer also accept `--name NAME` (optional), `--background/-b` (off), `--log-file PATH` (none), `--check-interval 30s`, `--unavailable-timeout 10m` (0 or never also valid). Config and prime do not accept target options. Config uses current directory for AGENTS.md. H is codex, claude, opencode, pi or antigravity. Do not expose a generic transport override. See respective features for semantics.

## R3 - Results

Exit 0: operation succeeded, no change necessary, or identical trigger already running. Exit 1: other failure. Exit 2: invalid arguments/configuration. Exit 3: confirmed unavailable. Exit 4: unsupported capability. Exit 5: timeout or uncertain delivery (do not retry blindly). Exit 6: conflict. A `check` returns 3 for confirmed offline, 5 for unknown availability, and 0 for confirmed reachable. JSON results use stable named fields. Normal human errors use a short clear result on stderr; existing internal error codes/details belong to --verbose, not the default presentation. Preserve exit categories and structured field names. Accepted/submitted now means successful completion of the supported native submission operation, not a correlated application acknowledgement; document this semantics change consistently in CLI/JSON/MCP. Absence of an extra receipt alone is not an uncertain result. A partial or failed write whose outcome is unknown remains exit5, never automatic retry. `run` returns the harness exit status if launched. A successful background command means its actual worker initialized and published its resource record. Nonfatal diagnostic warnings MUST NOT flood normal human output or diagnostic stderr. Explicit live-session continue/cancel and unavailable-latest-history choices are user interactions under FEATURE-002, not suppressed diagnostics. Retain existing diagnostic logging where available and existing structured JSON warning/result fields. Actual command errors and exit statuses remain visible. Read-only commands MUST NOT create or update files merely to log a warning. Existing verbose diagnostics may remain; add no new option or logging service. Native TUI output is not filtered. Acceptance by a transport is not proof of inference or task completion.

### Common human presentation

Apply a small common presentation at existing command/result/error boundaries for Git Harness-generated operational output. Default human text states the result, not selected adapter/backend name, transport, native API/proof terminology, absolute descriptor path or redundant status prefixes. Preserve useful user-facing agent labels, worker names/selectors/counts, event paths and requested options where relevant. Do not regex-strip arbitrary adapter prose, filter native UI streams or build a new error/logging framework.

Use existing --verbose for safe underlying reason/code/target/transport details without printing payloads, secrets or raw profiles. Existing --quiet suppresses routine successes, not failures. Existing check/sync JSON, hook outputs, MCP structured result fields and exit categories remain; the completed-submission meaning of accepted is explicitly updated above; no message --json or new flag is introduced. Explicit config/sync --dry-run and run --print keep their useful selected edit/launch/history plans, including intentionally requested paths/argv. Normal required setup/trust/recovery instructions remain actionable; identify a client only when essential to a user-requested setup action, not as routine backend disclosure.

Use short common results: "Message sent.", "Timer initialized.", "Watcher initialized.", "History synchronized." Human errors name the actual problem briefly, for example "Cannot send: no running session.", "Cannot send: messaging disabled.", "Cannot start: client not installed.", or "Message status unknown." Do not append receipt/correlation/owner explanations or a recovery sermon by default. Existing verbose diagnostics carry safe details and partial-write/no-retry limits. Do not print sent after a known failed submission. Successful submission does not mean model completion or bypass native hold/refuse policy. Destination native import must preserve other sessions and existing data; stale proof/unknown prior activity alone does not prevent choosing a supported safe new destination. Genuine inability to import has a short error or explicit saved-history continuation choice, not fabricated current context.

## R4 - Distribution checks

From `works/`, `uv sync --dev`, `uv run pytest`, `uv build` MUST work. Test install from the built wheel in an isolated environment. Verify `uvx` invocation from a local wheel or test index. Do not publish until the owner approves. Verify distribution name availability before release; do not silently rename.
## R5 - Command interface

Each of the eleven commands MUST implement the same typed Command protocol in commands/base.py. Use these members:

```python
class Command(Protocol):
    name: str
    description: str
    def configure(self, parser: ArgumentParser) -> None: ...
    def execute(self, args: Namespace) -> int: ...
```

Define command-specific parameters in its module. Define shared options once in the CLI layer. Register implementations explicitly in commands/__init__.py. The CLI dispatches only through the common interface. Command modules call shared services and do not import concrete harness packages. Keep argparse Namespace out of shared services and harness implementations. Pass typed request values to those interfaces. Use the same error mapping for all commands. Test a fake command with the common dispatcher. Add a command without changes to the dispatcher. Do not add command logic to cli.py.

## R6 - Defaults contract

Use the following defaults when the user omits an option. An absent value is not an empty string. Reject invalid explicit values. Boolean flags are false unless stated otherwise. Show applicable defaults in command help. Resolve automatic values at execution time. Do not invent discovery values.

| Scope | Parameter | Default if omitted |
|---|---|---|
| init, check, run, stop without --gc, sync, message, watcher, timer | --target | `.` |
| stop --gc | --target | absent: all recognized current-user workers; explicit PATH restricts to that target |
| Same target commands except stop | --timeout | `15s` per transport operation |
| stop | --timeout | `5s` graceful termination budget; one shared budget for --gc |
| stop | --gc | false; targeted stop |
| All commands | --verbose, --quiet | false; mutually exclusive |
| Root and command help | --help | false; print help and exit 0 if set |
| Root | --version | false; print package version and exit 0 if set |
| config | --config-dir | `.` |
| config | --harness | all registered supported harnesses |
| config | --dry-run | false |
| prime | Command-specific options | none |
| init | --harness | verified current harness |
| init | --session | verified current native session ID |
| init | --claude-socket | verified current endpoint, otherwise absent |
| init | --opencode-url | verified endpoint or supported native default, otherwise absent |
| init | --pi-socket | verified current endpoint, otherwise absent |
| init | --tmux-pane, --tmux-socket | verified current pane and server socket, otherwise absent |
| init | --no-tmux | false |
| init, stop, sync | --hook | absent; internal native hook mode only when explicit |
| check, sync | --json | false; human-readable output |
| run | --harness | explicit selection, otherwise saved registration harness; interactive choice if neither is available; noninteractive missing selection is a short argument error |
| run | --print | false |
| stop | --agent-id, --session | absent; no explicit owner filter for manual stop; hooks MUST supply verified ownership |
| stop | --watcher, --timer | absent; stop all owned triggers if neither is set |
| sync | --harness | current or most recently used harness |
| sync | --session | native ID from applicable saved harness record |
| sync | --dry-run | false |
| message | MESSAGE | read stdin if absent; reject empty input |
| message | --from | absent; no sender envelope |
| watcher | --path | required; no default |
| watcher | --ignore | empty list |
| watcher | --events | created,modified,deleted,moved |
| watcher | --debounce | `10s` |
| watcher | --max-wait | `60s` |
| watcher | --inactive-for | absent: change-event mode; positive duration selects inactivity-only mode |
| watcher, timer | --save | false; true requires --name, validates/saves and starts |
| watcher, timer | --remove | absent; explicit saved name removes configuration and stops its matching verified worker |
| mcp | --target | `.`; fixes the default target and relative-path context for tool calls |
| watcher, timer | --message | absent; omit field from event |
| watcher, timer | --name | absent; omit field from PID record |
| watcher, timer | --background, -b | false; foreground |
| watcher, timer | --log-file | absent; no persistent log |
| watcher, timer | --check-interval | `30s` |
| watcher, timer | --unavailable-timeout | `10m` |
| timer | --cron, --every | neither; require exactly one |
| timer | --timezone | system local timezone for cron |

Explicit init registration of another session MUST NOT use the caller's environment to fill missing endpoints. See FEATURE-002. The local timezone does not affect interval timers. `--check-interval` does not replace the check immediately before delivery.

### Environment variables

These are the only package-defined public environment variables for the initial release.

| Variable | Default when unset | Accepted values | Scope |
|---|---|---|---|
| GIT_HARNESS_DIR | `.harness` | Nonempty single path component; not `.` or `..`; no path separators | Target lookup, init destination, config ignore rules |
| GIT_HARNESS_FILE | `agent.json` | Nonempty single filename; not `.` or `..`; no path separators | Target lookup and init destination |
| GIT_HARNESS_HISTORY_MAX_SIZE | `256K` (262144 bytes) | Positive integer bytes or positive integer with K/M binary suffix | History rotation |

Reject empty or invalid values. Explicit file targets bypass the directory and filename conventions. Read environment values at process startup. A running trigger does not change its environment when another process changes its environment. Do not introduce environment aliases for CLI parameters. Native harness environment variables used for discovery are adapter inputs, not package configuration.

### Fixed runtime defaults

| Setting | Value |
|---|---|
| Maximum distinct filesystem changes per batch | 50; send rescan notification on overflow |
| Pending watcher batches per process | 1 |
| Pending timer ticks per process | 1 |
| First timer notification | After first interval or next cron match |
| History rotation timezone | UTC |
| History retention | Unlimited; no automatic deletion |
| History compression | None |
| History synchronization | Enabled automatically by normal managed run; one incremental collection every5s, startup catch-up and best-effort final sync; explicit sync also enables it |
| Transport priority | Native only for all built-ins; shared safe tmux fallback only for future no-native-SEND adapters |
| Agent identifier | unique-namer animal category, four alphanumeric suffix characters |

Define shared defaults once in code. Test actual behavior with omitted arguments, explicit overrides and invalid values. Test help output against the same defaults. Do not require the user to set an environment variable or pass an optional parameter to obtain the documented default behavior.

## R7 - Saved-trigger and MCP CLI forms

`--save` and `--remove NAME` are mutually exclusive. `--save` requires a nonempty --name; foreground/background still selects immediate execution, while later managed restoration is always background. Plain watcher/timer commands remain transient. Remove requires no watcher paths or timer schedule and rejects simultaneous execution options; it accepts target and normal operational/verbosity options. No --add alias is introduced. FEATURE-004 R5/R6 and FEATURE-013 define the new behavior. Config/prime retain their existing target-option exceptions; mcp uses its explicit launch context.

## R8 - Readable public overview

Keep root README concise and scannable with quickstart near the top, accurate five-client/setup references and links to detailed guides. Provide one informative overview diagram plus a compact Mermaid flow for each messaging, watcher, timer and history feature; each feature has one working command and a concrete outcome/important limit. Show directory-addressed existing conversations, change/inactivity behavior, interval/cron with saved restoration, and periodic-collection/restart-catch-up/destination continuation respectively. Do not imply universal delivery, completed work from admission, lossless history or Git auto-commit. Reuse available Mermaid rendering/link/CLI checks, add no dependency/site/framework. Native/internal implementation tables do not replace readable user flows. Use current published-release references and distinguish unreleased behavior truthfully.
