# TASK-010 resume notes at TASK-009 round-3 verification

No TASK-010 product code is active. Draft is 2bc9408; exact three-file product
patch/hashes are in draft-product.patch and draft-state.json. Restore a0b9490
removed only those files. Apply the patch to the NEW accepted/current product;
never restore the whole old works/ tree over TASK-009 corrections. The patch has
ordinary unified blank context lines; preserve its literal bytes as evidence.
The draft is unverified, not submitted. Prime is a stub again until patch resume.

## Draft corrections needed

- invocation.py GUARD embedded string still has two overlong source lines; wrap
  string code/message while preserving runtime syntax. No tests have run yet.
- json_edit must distinguish missing file from existing empty/invalid JSON. Plan
  FileEdit bytes snapshot first, then parse before=None as {}, existing b'' as
  invalid, and produce a replaced immutable edit. Do not use a racy earlier exists
  check or let FileEdit.text's empty-string conversion erase that distinction.
- Validate dangling parent symlinks/parent files. Preserve symlink objects and
  existing referent modes; atomic writes must revalidate captured bytes/alias/mode.
- Add owned_resource(path, body, marker) helper or equivalent: conflicting user
  TypeScript refuses, same content is a byte/no-mtime no-op, documented owned
  marker permits upgrades. No native-specific file paths or branches in common.

## Remaining implementation

Config command currently remains its original stub. Common code owns only
managed AGENTS.md block (specified text, <100 words) in command launch cwd and
configured-name artifact ignore block in launch .gitignore. Integrations go to
--config-dir; pass exact fixed launch dir separately. No recursive modification
of arbitrary nested directories. Native adapters own paths/schema/fragments and
importlib.resources assets through Harness.configure. All built-ins stay
unsupported; explicit fake selection proves extensibility. Preflight all selected
adapters dry_run=True and common file plans before any actual install; unsupported
must return clear exit4 with no common writes. Deduplicate repeated selection in
order. Dry-run creates no locks, dirs, temporary files or native writes. Validate
result types/absolute action paths/overlap, report changes without config contents.
Only after preflight/guard verification call actual native configure and apply
common edits; no global atomic transaction across different adapter files is
promised. Native adapters must revalidate their file plans before atomic writes.

Ignore only temporary artifacts: direct and configured-directory watcher/timer
*.pid plus .FILENAME.* private runtime/temp namespace. Escape Git pattern special
characters in configured components. Preserve unrelated ignore lines, do not add
history/index/agent.json ignores or undo user ignore choices. Stable marked blocks
make instructions/ignore updates idempotent; reject duplicate/incomplete/inline
markers. Preserve outside text, CRLF and mode/symlink objects.

installed_invocation draft already uses absolute sys.executable WITHOUT resolving
its venv symlink, -I -B -c, expected distribution version/origin and source package
digest. Guard validates before import/dispatch, fails clear exit4 on mismatch or
missing/replaced installation, ignores cwd/PYTHONPATH, downloads nothing. Config
must verify guarded --version with a bounded 15s subprocess and fixed diagnostic,
then pass tuple via ConfigureRequest.executable; native quoting stays adapter-owned.
Stable signature is '# git-harness:managed-command:v1' in the guard prefix, reserved
for adapter-owned command recognition. Report exact installed path/version and
required trust; never grant trust or install global config. Updates require config
rerun. Tests must include correct version, wrong version/origin/digest/missing,
shadow module in cwd/PYTHONPATH, and no side effects after failed guard.

Generic JSON FileEdit/owned_entries helpers must not recursively merge arrays or
know native fields. Test-only adapter defines a synthetic JSON schema, owns entries
by stable command signature, preserves unrelated entries/matchers/order and data,
loads its own resource with importlib.resources, and rejects incompatible config.
Do not invent real Codex/Claude hook structure in common or ship JSON templates.

## Verification to add

- Prime <=200 words with all ten command examples + --help; parser-check examples,
  default target, -b/foreground and --from ./reply-from guidance; no filesystem
  writes/model calls. Quiet does not hide its primary Markdown output.
- File helper text/JSON/array ownership/resource/mode/symlink/concurrency/failure
  tests; existing empty/invalid/duplicate-key/nonfinite JSON must fail before write.
- Public config first/repeat/upgrade/unrelated hooks/invalid config/dry-run; custom
  config root, normal and agents/role/1 and /2 share config but independent AGENTS
  and fixed launch target; no arbitrary recursive installs. Temporary fixtures only.
- Existing test_cli foundation unsupported execution must skip newly implemented
  config/prime; test_interfaces fake config assertion currently expects4, change
  to success with appropriate common-file assertions. Built-in config stays4.
- Installed-wheel resource/guard/prime/fake-interface checks. Existing distribution
  verifier runs installed test_interfaces and real packaged reserved TS resource
  access; extend its checks as needed without pretending built-ins install hooks.
- Docs: config/trust/timeouts/nested instructions, managed signatures, guard pinning,
  no native support, local scope and atomic/per-file limits. Use requirement map.
- Full portable actual branch>=85, Ruff/format/requirements, builds/source equality,
  clean distribution and exact committed Docker Linux. Preserve owner root LICENSE,
  no new deps/paid inference/tags/push/publication. TASK-006 policy and TASK-018 remain
  open. Returned TASK-009 corrections retain priority at a clean preserved boundary.

## Confirmed default selection interpretation

Manager confirmed during final TASK-009 R3 verification: omitted --harness selects
registry entries declaring Capability.CONFIGURE at execution time. Preserve public
parser choices/default representation and keep explicit-selection distinction
internal. Empty supported set returns unsupported4 with no writes. Explicit
unsupported selection returns4 during full preflight with no common writes. If a
declared supported adapter fails/returns Unsupported during preflight, surface it;
do not silently skip. Use metadata only, no native-name conditions. This is the
current FEATURE-001 R6 interpretation, no separate spec/change document. Add tests
for default supported fake alongside unverified scaffolds, empty supported set,
explicit unsupported and falsely declared support failure. An internal Namespace
selection marker from SelectHarness plus ConfigCommand.set_defaults is one simple
way to distinguish omission without changing public flags or args.harness values.
