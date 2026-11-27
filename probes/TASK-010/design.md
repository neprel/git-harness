# TASK-010 preserved planning boundary

Developer/1. No product edits yet. TASK-009 review corrections have priority.
Approved requirements: FEATURE-006 R1-R6; FEATURE-001 config/prime defaults.

The config command owns only managed AGENTS.md instructions in the command launch
directory, configured-name artifact ignore rules and generic orchestration. Native
paths/fragments/selective hooks/resource installation remain adapter-owned through
Harness.configure. Preflight all selected adapters with dry_run=True and validate
common files before any actual install. Unsupported selections must fail explicitly
without common-file writes; unverified built-ins remain unsupported. Fake adapters
prove the common contract and selective merge/resource behavior without native claims.

Preserve unrelated text/hooks/matchers/order, file modes and symlink objects. Update
only entries identified by documented managed signatures. Reject malformed markers,
invalid JSON/incompatible native structures, changed plans and user-owned conflicting
TypeScript files. Atomic writes preserve validated existing state. Dry-run creates
no directories, files, temporary writes or trust entries. Do not recurse through
arbitrary nested launch directories or touch global/user config during tests.

Manager confirmed an absolute installed-interpreter/module invocation is allowed,
but a config-time version check alone is insufficient pinning. Generated invocation
must check the expected distribution version at hook runtime before any operation,
fail clearly on missing/replaced/mismatched installation and require rerun config to
upgrade. Use isolated Python resolution so cwd/PYTHONPATH cannot shadow the package.
No download, global install, auto-trust, public CLI flag or environment alias. Pass
this generic guarded executable tuple through ConfigureRequest; native command
quoting/protocol/resource construction remains adapter-owned. Test the guard in a
clean installed-wheel environment, including mismatch/missing/shadowing rejection
and no side effects after failed guard.

Managed block stays under 100 words. Prime Markdown stays at most 200 words and
includes all ten commands, help, default target, foreground/background, --from .
and reply via received from value. Prime makes no filesystem/model calls. Document
trust/native timeout and exact adapter-verified nested link/config requirements;
no guessed built-in nested behavior.
