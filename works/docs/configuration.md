# Local configuration and usage

`git-harness prime` prints Markdown with all ten commands, default target `.`,
foreground/background workers and sender/reply examples. It is under 200 words
and makes no model calls or filesystem changes. Its primary Markdown remains on
stdout with `--quiet`.

`config` manages one marked block in AGENTS.md and one artifact-ignore block in
.gitignore in the command launch directory. Other text stays unchanged. It calls
Harness.configure for native integrations under `--config-dir` (default `.`).
The adapter owns its native file paths, schema, Python-built hook dictionaries
and package resources. The shared command has no native installation branches.
No native harness currently declares verified configuration support. The four
scaffolds remain unsupported; placeholder TypeScript resources install no hooks.
Portable/fake tests do not establish native compatibility.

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

Adapters recognize generated commands by the reserved stable signature
`# git-harness:managed-command:v1` in the isolated Python guard argument, after
validating the command form. Native adapters must document their exact ownership
rule. Helper resource updates require the adapter's stable leading ownership
signature. A conflicting user-owned TypeScript file is never overwritten.
Codex/Claude fragments must be Python dictionaries, not packaged settings.json or
hooks.json templates. OpenCode/Pi resources stay in their own harness packages.

## Installed invocation and trust

Hooks receive the current absolute installed Python path and an isolated `-I -B`
bootstrap. It pins the expected Git Harness distribution version, package origin
and Python/TypeScript package bytes. It ignores project/PYTHONPATH shadow modules
and checks the pin before importing/dispatching product code. A missing, moved,
upgraded or modified installation fails clearly without performing the operation.
There is no hook-time download or global installation. Config verifies this
invocation with a bounded 15-second version smoke check and reports its path/version.
Keep the installed/cached environment available. Reinstall the expected version
and rerun config after moving/upgrading/changing the installation; rerun config to
adopt an intentional upgrade. This is operational pinning, not protection against
a hostile account that can replace the Python executable itself.

Review and grant native hook/plugin trust yourself. Config grants no trust and
changes no approval policy or existing file modes. Native adapters must budget
init/sync/stop within their verified native timeout and preserve native stdout
protocols; diagnostics use stderr. They must call stop even if enabled shutdown
sync fails. Do not depend on shutdown synchronization for durability. Native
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
common code does not guess inheritance or native loading paths. Real native nested
instructions remain unavailable until their adapters are verified.

Ignore rules cover direct/conventional watcher/timer *.pid files, configured
`.FILENAME.*` local runtime/temp namespaces and the helper's temporary config-file
prefix. `GIT_HARNESS_DIR` and `GIT_HARNESS_FILE` are snapshotted at startup, with Git
pattern characters escaped literally. Persistent agent.json and history/index.json
or JSONL segments are not added to ignore rules. Existing user ignore choices are
preserved; review them before opting in to tracked history. If a generated rule
would also hide a valid configured descriptor or its directory/history, config
omits that rule or narrows it to actual UUID worker names excluding the descriptor.
It adds no negation that could override a user rule. Other safe artifact rules remain; in a colliding namespace review temporary artifacts before
staging them. Configuration helpers choose an underscore-extended temporary
prefix when the usual prefix collides with configured persistent names, and the
ignore block covers their actual staging names. Line breaks in path components
use single-character wildcards confined to artifact patterns; raw line breaks are
never inserted into an ignore rule. Config never commits
or pushes data.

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
